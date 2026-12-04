"""Offline derived DC correction. Existing ZIPs are never extracted over source files.

Usage: python -m tools.dc_archive_review --evidence ... --attachments ... --out NEW_DIR
"""
import argparse
from collections import defaultdict
import hashlib
import json
from pathlib import Path
import socket
import zipfile

from github_models.oddspapi_market import complete_market_probabilities, normalize_snapshot
from github_models.oddspapi_replay_audit import run
from github_models.settlement import CachedHistoricalPool


def read(p): return json.loads(Path(p).read_text())
def write(p,x): p.write_text(json.dumps(x,ensure_ascii=False,indent=2,allow_nan=False)+'\n')
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()


def derive(evidence, attachments, out):
    out.mkdir(parents=True,exist_ok=False)
    sources=[]; checked=0; changed=0; blocked=0; unchanged=0
    for folder in sorted((evidence/'odds').iterdir()):
        matches=list(attachments.rglob('github-actions-artifact-'+folder.name+'.zip'))
        if len(matches)!=1: raise ValueError('missing_or_ambiguous_source_zip')
        source=matches[0]; before=sha(source)
        with zipfile.ZipFile(source) as z:
            if z.testzip(): raise ValueError('zip_crc')
            c=json.loads(z.read('collection.json'))
        lookup={}
        for snapshot in c['snapshots']:
            groups=defaultdict(list)
            for q in snapshot['quotes']:
                if q.get('market_type')=='doublechance':
                    groups[(q['bookmaker'],q['market_id'],q['player_id'])].append(q)
            for group in groups.values():
                # Frozen adapter already verified full catalog coverage, not inferred from overlay subset.
                if any(q['no_vig_probability'] is None for q in group): continue
                corrected=complete_market_probabilities(group)
                for i,q in enumerate(group):
                    key=(snapshot['fixture_id'],snapshot['captured_at_utc'],q['bookmaker'],q['market_id'],q['outcome_id'])
                    value=(None if corrected is None else corrected[i],q['odds'])
                    if key in lookup and lookup[key]!=value: raise ValueError('conflicting_source_quote')
                    lookup[key]=value
        files=list(folder.rglob('market_overlay.json'))
        if not files:
            sources.append(dict(artifact_id=folder.name,zip_sha256=before,status='no_overlay'))
            continue
        if len(files)!=1: raise ValueError('ambiguous_overlay')
        overlay_path=files[0]
        overlay=read(overlay_path); groups=defaultdict(list)
        for row in overlay['comparisons']:
            if row['market']!='double_chance': unchanged+=1; continue
            k=(row['odds_fixture_id'],row['odds_captured_at_utc'],row['bookmaker'],row['source_market_id'],row['source_outcome_id'])
            if k not in lookup: raise ValueError('source_quote_missing')
            value,price=lookup[k]
            if price!=row['price']: raise ValueError('price_mismatch')
            groups[(row['fixture_id'],row['forecast_frozen_at_utc'],row['odds_captured_at_utc'])].append(dict(row))
            row['market_no_vig_probability']=value
            row['market_edge_unvalidated']=round(row['p_model']-value,5) if value is not None else None
            changed+=1;blocked+=value is None
        for g in groups.values():
            if len(g)!=3 or {r['selection'] for r in g}!={'1X','X2','12'}: continue
            # Exercise the actual snapshot adapter for EVERY verified complete overlay set.
            catalog=[dict(marketId='dc',marketName='Double Chance Full Time',marketLength=3,
                          marketType='doublechance',period='fulltime',handicap=0,playerProp=False,
                          outcomes=[dict(outcomeId=str(i),outcomeName=r['selection']) for i,r in enumerate(g)])]
            payload=dict(startTime=g[0]['kickoff_utc'],statusId=0,bookmakerOdds={'superbet.pl':dict(bookmakerIsActive=True,
                markets={'dc':dict(marketActive=True,outcomes={str(i):dict(players={'0':dict(active=True,price=r['price'])}) for i,r in enumerate(g)})})})
            result=normalize_snapshot(payload,catalog,captured_at_utc=g[0]['odds_captured_at_utc'])
            p=[r['no_vig_probability'] for r in result['quotes']]
            assert all(x is not None and 0<=x<=1 for x in p)
            assert abs(sum(p)-2)<1e-7
            assert abs(sum(1-x for x in p)-1)<1e-7
            assert abs(sum(r['market_no_vig_probability'] for r in g)-1)<1e-7
            for r,v in zip(g,p):
                k=(r['odds_fixture_id'],r['odds_captured_at_utc'],r['bookmaker'],r['source_market_id'],r['source_outcome_id'])
                assert lookup[k][0]==v
            checked+=1
        dest=out/'corrected'/folder.name;dest.mkdir(parents=True)
        write(dest/'market_overlay.json',overlay)
        (dest/'pitch_queue.json').write_bytes(overlay_path.with_name('pitch_queue.json').read_bytes())
        assert sha(source)==before
        sources.append(dict(artifact_id=folder.name,zip_sha256=before,overlay_sha256=sha(overlay_path)))
    if checked!=601: raise ValueError('expected_reviewed_601_sets')
    return dict(complete_sets_tested=checked,dc_overlay_rows_changed=changed,blocked=blocked,
                exclusive_overlay_rows_unchanged=unchanged,sources=sources)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('evidence','attachments','out'): p.add_argument('--'+name,type=Path,required=True)
    a=p.parse_args()
    def blocked(*args,**kwargs): raise RuntimeError('network_forbidden')
    socket.socket=socket.create_connection=blocked
    result=derive(a.evidence,a.attachments,a.out)
    src=a.evidence/'15816509777/data/github_models'
    history=CachedHistoricalPool(read(src/'settlement_verified_results.json'))
    events=CachedHistoricalPool(read(src/'settlement_verified_events.json'))
    at='2026-12-04T07:01:42Z'
    baseline=run(a.evidence/'odds',history,events,at)
    corrected=run(a.out/'corrected',history,events,at)
    # Model-only results/census/prices must be unchanged. Compare exactly.
    for field in ('settled_fixture_ids','status_counts','unique_selection_quotes','settled_selection_quotes'):
        assert baseline[field]==corrected[field]
    for field in ('summary','by_market'):
        assert [x for x in baseline[field] if x['variant']=='model_only']==[x for x in corrected[field] if x['variant']=='model_only']
    result.update(as_of_utc=at,baseline_summary=baseline['summary'],corrected_summary=corrected['summary'],
                  baseline_by_market=baseline['by_market'],corrected_by_market=corrected['by_market'],
                  production_promotion=False,paid_api_calls=0,
                  caveat='Same 25 archives and latest existing results; differs from 23-archive Dec3 production report. Proportional margin is an assumption, not calibrated truth.')
    write(a.out/'BASELINE_REPLAY.json',baseline);write(a.out/'CORRECTED_REPLAY.json',corrected)
    write(a.out/'DC_REVIEW.json',result)
    print(json.dumps({k:v for k,v in result.items() if k not in ('sources','baseline_by_market','corrected_by_market')},indent=2))

if __name__=='__main__':main()
