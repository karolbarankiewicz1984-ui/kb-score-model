"""Private optional MM-06 enrichment from existing artifacts; no sports requests.

Replay ONLY the reviewed pre-holdout baseline. Future holdout forecasts are excluded
from every metric and detail table on this screen. The newly settled historical report has its own cutoff. An error
leaves the live base ZIP untouched, including its original freshness safeguards.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from zipfile import ZipFile
from github_models.panel_export import decode, encode, inspect_zip, stamp
from github_models.quality_audit import report
from github_models.quality_holdout import BASELINE_SHA, START, exclusions
from github_models.quality_progress import progress
from tools.panel_prepare import REPO, api, fetch, verified_run
from tools.panel_publish import check
from tools.panel_quality_attach import attach

ENGINE_SHA='aff5610842803417f6823f0d08bfd3e62eca06bf'


def checkout(path,sha):
    subprocess.run(['git','init','-q',str(path)],check=True)
    subprocess.run(['git','-C',str(path),'fetch','--quiet','--depth=1',
        'https://github.com/'+REPO+'.git',sha],check=True)
    subprocess.run(['git','-C',str(path),'checkout','--quiet','--detach','FETCH_HEAD'],check=True)


def download_odds(root,at):
    listing=api(f'/repos/{REPO}/actions/artifacts?name=oddspapi-daily&per_page=100')
    items=sorted((a for a in listing['artifacts'] if a['name']=='oddspapi-daily' and not a['expired']
                  and stamp(a['created_at'])<=stamp(at)),key=lambda a:a['id'],reverse=True)[:35]
    proofs=[]
    for artifact in items:
        run=api(f"/repos/{REPO}/actions/runs/{artifact['workflow_run']['id']}")
        if not verified_run('odds',run):continue
        target=root/str(artifact['id']);target.mkdir()
        path=target/'source.zip'
        if not artifact.get('digest'):raise ValueError('missing_odds_digest')
        actual=fetch('odds',run['id'],path,attempt=run['run_attempt'])
        if actual!=artifact['id']:raise ValueError('odds_attempt_artifact_changed')
        with ZipFile(path) as z:
            inspect_zip(z)
            for name in ('market_overlay.json','pitch_queue.json'):
                matches=[n for n in z.namelist() if Path(n).name==name]
                if len(matches)>1:raise ValueError('duplicate_archive_member')
                if matches:(target/name).write_bytes(z.read(matches[0]))
        proofs.append(dict(run_id=run['id'],run_attempt=run['run_attempt'],artifact_id=actual,sha256=hashlib.sha256(path.read_bytes()).hexdigest()))
    if not proofs:raise ValueError('no_verified_historical_odds')
    return proofs


def receipt_progress(root,at):
    listing=api(f'/repos/{REPO}/actions/workflows/mm-split-audit.yml/runs?branch=main&per_page=100')
    observations=[]
    for run in listing['workflow_runs']:
        if not (run.get('path')=='.github/workflows/mm-split-audit.yml' and run.get('head_branch')=='main'
            and run.get('repository',{}).get('full_name')==REPO and run.get('head_repository',{}).get('full_name')==REPO):
            raise ValueError('untrusted_collector_run')
        if stamp(run['created_at'])<stamp(START):continue
        artifacts=api(f"/repos/{REPO}/actions/runs/{run['id']}/artifacts?per_page=100")
        if artifacts['total_count']!=len(artifacts['artifacts']):raise ValueError('incomplete_receipt_listing')
        for artifact in artifacts['artifacts']:
            if artifact['expired'] or not artifact['name'].startswith('multimodel-holdout-') or stamp(artifact['created_at'])>stamp(at):continue
            # Artifact creation is stronger than receipt self-reported time. Its
            # existence is allowed even if the later audit fails or is cancelled.
            if not artifact.get('digest') or not 0<artifact['size_in_bytes']<20_000_000:raise ValueError('invalid_receipt_artifact')
            path=root/(str(artifact['id'])+'.zip')
            with path.open('xb') as f:subprocess.run(['gh','api',f"/repos/{REPO}/actions/artifacts/{artifact['id']}/zip"],stdout=f,check=True)
            sha=hashlib.sha256(path.read_bytes()).hexdigest()
            if artifact['digest']!='sha256:'+sha:raise ValueError('receipt_digest_mismatch')
            with ZipFile(path) as z:
                inspect_zip(z)
                if len(z.namelist())!=1:raise ValueError('ambiguous_receipt')
                receipt=decode(z.read(z.namelist()[0]))
            source=api(f"/repos/{REPO}/actions/runs/{receipt['source_run']}/attempts/{receipt['source_attempt']}")
            if not verified_run('forecast',source):raise ValueError('untrusted_receipt_source')
            prefix=f"multimodel-holdout-{source['id']}-{source['run_attempt']}-{run['id']}-"
            if not artifact['name'].startswith(prefix) or not artifact['name'][len(prefix):].isdigit():raise ValueError('receipt_source_mismatch')
            observations.append(dict(receipt=receipt,proof=dict(verified_main_collector=True,collector_run=run['id'],
                source_run=source['id'],source_attempt=source['run_attempt'],source_sha=receipt['source_sha'],
                artifact_id=artifact['id'],artifact_sha256=sha,artifact_created_at=artifact['created_at'])))
    result=progress(observations,as_of=at)
    result['coverage']='latest_100_collector_runs; 90_day_artifact_retention; not_a_lifetime_counter'
    return result


def prepare(base,out):
    manifest=check(base)
    with ZipFile(base) as z:
        audit=decode(z.read('AUDIT.json'));results=decode(z.read('RESULTS.json'))
    # The split audit has exact verified labels; the rolling priced audit may have
    # an older cutoff. Never silently move that cutoff or any original price.
    at=audit['abc']['as_of_utc']
    with tempfile.TemporaryDirectory() as d:
        root=Path(d);engine=root/'engine';frozen=root/'frozen';odds=root/'odds';odds.mkdir()
        checkout(engine,ENGINE_SHA);checkout(frozen,BASELINE_SHA)
        hp=root/'history.json';ep=root/'events.json'
        hp.write_bytes(encode(results['source_results']));ep.write_bytes(encode(results['source_events']))
        proof=download_odds(odds,at)
        replay_path=root/'replay.json';script=Path(__file__).with_name('mm_quality_replay.py').resolve()
        env=dict(os.environ,PYTHONPATH=str(engine))
        subprocess.run([sys.executable,str(script),'--archive-dir',str(frozen),'--history',str(hp),'--events',str(ep),
            '--as-of',at,'--out',str(replay_path),'--engine-sha',ENGINE_SHA,'--archive-sha',BASELINE_SHA],cwd=root,env=env,check=True)
        queues=[decode(p.read_bytes()) for p in (frozen/'queues').glob('*/*.json')]
        ids,_=exclusions(queues)
        r=report(decode(replay_path.read_bytes()),odds,audit['priced_shadow'],START,
                 registered_baseline=BASELINE_SHA,baseline_exclusions=ids)
        r['delivery_provenance']={'historical_artifacts':proof,'future_holdout_forecasts':'excluded_from_metrics_and_details',
            'baseline_registration_commit':'9bc8cb469b722ee43378e5551e347a8cf5338652',
            'label_source_run':manifest['sources'].get('abc_audit',manifest['sources']['abc'])['run_id']}
        # Progress is observational at delivery time, not backdated to model freeze.
        from datetime import datetime,timezone
        pr=receipt_progress(root,datetime.now(timezone.utc).isoformat())
        return attach(base,r,pr,out)


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--base',required=True,type=Path);p.add_argument('--out',required=True,type=Path)
    a=p.parse_args();print(json.dumps(prepare(a.base,a.out)))

if __name__=='__main__':main()
