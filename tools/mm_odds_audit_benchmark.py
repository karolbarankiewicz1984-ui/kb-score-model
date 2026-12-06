"""Full offline ABC + priced SHADOW audit with per-lookup parity transcript.

Uses existing sources only; run separately for each implementation, compare
canonical report SHA and transcript SHA, not merely aggregate numbers.
"""
import argparse
import hashlib
import json
from pathlib import Path
import socket
import ssl  # Load socket subclass definitions before disabling network.
import sys
import time


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for key in ('implementation','extension','engine','inputs','frozen','history','events','as-of','out'):
        p.add_argument('--'+key,required=True)
    a=p.parse_args();out=Path(a.out);out.mkdir(parents=True,exist_ok=False)
    sys.path[:0]=[a.implementation,a.extension,a.engine]
    def blocked(*args,**kwargs):raise RuntimeError('network_forbidden')
    socket.socket=socket.create_connection=blocked
    from github_models import oddspapi_replay_audit as abc,market_settlement as market,shadow_audit as shadow,settlement
    from github_models.priced_shadow_settlement import review_archive
    history=json.loads(Path(a.history).read_bytes());events=json.loads(Path(a.events).read_bytes())
    read=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
    sources={'history_sha256':read(a.history),'events_sha256':read(a.events),'as_of_utc':a.as_of,
             'modules':{m.__name__:{'path':m.__file__,'sha256':read(m.__file__)} for m in (abc,market,shadow,settlement)}}
    (out/'SOURCES.json').write_text(json.dumps(sources,indent=2)+'\n')
    transcript=hashlib.sha256();calls=0
    def trace(fn):
        def wrapped(fixture,pool,**kwargs):
            nonlocal calls
            calls+=1
            try:
                value=fn(fixture,pool,**kwargs);event={'result':value}
            except (ValueError,TypeError,KeyError,AttributeError) as e:
                event={'exception':[type(e).__name__,str(e)]}
                transcript.update(json.dumps(event,sort_keys=True,ensure_ascii=False).encode()+b'\n')
                raise
            transcript.update(json.dumps(event,sort_keys=True,ensure_ascii=False).encode()+b'\n')
            if calls%500==0:print('LOOKUPS='+str(calls),flush=True)
            return value
        return wrapped
    for module in (abc,market,shadow):module.matching_outcomes=trace(module.matching_outcomes)
    wall=time.perf_counter();cpu=time.process_time()
    r=abc.run(Path(a.inputs),history,events,a.as_of)
    phases={'abc_wall_seconds':time.perf_counter()-wall,'abc_cpu_seconds':time.process_time()-cpu}
    def save(name,r):
        raw=json.dumps(r,sort_keys=True,ensure_ascii=False,allow_nan=False).encode()
        (out/name).write_bytes(raw);return hashlib.sha256(raw).hexdigest()
    hashes={'abc':save('REPLAY_AUDIT.json',r)};print('ABC_COMPLETE='+json.dumps(phases),flush=True)
    wall=time.perf_counter();cpu=time.process_time()
    report,entries=review_archive(a.inputs,a.frozen,history,as_of_utc=a.as_of)
    report.update(entries=entries,as_of_utc=a.as_of)
    phases.update(shadow_wall_seconds=time.perf_counter()-wall,shadow_cpu_seconds=time.process_time()-cpu)
    hashes['shadow']=save('PRICED_SHADOW_SETTLEMENT.json',report)
    result=dict(phases=phases,report_sha256=hashes,lookup_transcript_sha256=transcript.hexdigest(),lookup_calls=calls,
                abc_settled=r['settled_selection_quotes'],abc_fixtures=r['unique_settled_fixtures'],paid_api_calls=0)
    (out/'BENCHMARK.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)

if __name__=='__main__':main()
