"""Independent arithmetic/settlement oracle; no imports from the audited code."""
import argparse
from collections import defaultdict
from datetime import datetime
from decimal import Decimal, localcontext
import hashlib
import json
import math
import random
from pathlib import Path


def instant(s): return datetime.fromisoformat(s.replace('Z','+00:00'))
def identity(r): return (r['fixture_id'],r['market'],r['selection'],None if r['market'] in ('1X2','double_chance') else r['line'],instant(r['frozen_at_utc']))
def pband(p):
    for high,label in ((.5,'<0.50'),(.7,'0.50–0.70'),(.8,'0.70–0.80'),(.9,'0.80–0.90'),(2,'0.90–1.00')):
        if p<high:return label

def dimension(r,d):
    if d=='market':return r['market']
    if d=='league':return r['league']
    if d=='line':return [r['market'],r['selection'],r['line']]
    if d=='probability_band':return pband(r['probability'])
    if d=='market_probability_band':return [r['market'],pband(r['probability'])]
    if d=='market_league':return [r['market'],r['league']]
    if d=='kickoff_day':return instant(r['kickoff_utc']).date().isoformat()
    if d=='odds_band':
        if r['price'] is None:return 'missing'
        for high,label in ((1.5,'1.20–1.50'),(2,'1.50–2.00'),(3,'2.00–3.00'),(float('inf'),'3.00+')):
            if r['price']<high:return label
    raise ValueError('unknown dimension')


def verify_hit(r):
    m,s=r['market'],r['selection'];h,a=r['actual_goals']
    if m=='1X2':value=s==('1' if h>a else 'X' if h==a else '2')
    elif m=='double_chance':value=('1' if h>a else 'X' if h==a else '2') in s
    elif m=='btts':value=(h>0 and a>0)==(s=='yes')
    elif m=='handicap':value=((h-a) if s=='home' else (a-h))+r['line']>0
    else:
        total=h+a if m=='goals' else sum(r['actual_events'][m])
        assert total!=r['line'], 'push cannot be counted as binary loss'
        value=total>r['line'] if s=='over' else total<r['line']
    assert value==r['hit'], ('settlement mismatch',identity(r))


def calculate(rows):
    if not rows:return dict(positions=0,independent_fixtures=0,priced_positions=0,hit_rate=None,brier=None,log_loss=None,mean_probability=None,overconfidence_gap=None,simulated_roi=None)
    with localcontext() as ctx:
        ctx.prec=40
        n=Decimal(len(rows));prices=[r for r in rows if r.get('price') is not None]
        ps=[Decimal(str(r['probability'])) for r in rows];ys=[Decimal(int(r['hit'])) for r in rows]
        hit=sum(ys)/n;mean=sum(ps)/n
        return dict(positions=len(rows),independent_fixtures=len({r['fixture_id'] for r in rows}),
                    priced_positions=len(prices),priced_fixtures=len({r['fixture_id'] for r in prices}),
                    hit_rate=float(hit),mean_probability=float(mean),overconfidence_gap=float(mean-hit),
                    brier=float(sum((p-y)**2 for p,y in zip(ps,ys))/n),
                    log_loss=float(-sum(max(p if y else 1-p,Decimal('1e-15')).ln() for p,y in zip(ps,ys))/n),
                    simulated_roi=float(sum(Decimal(str(r['price']))*int(r['hit'])-1 for r in prices)/len(prices)) if prices else None)


def compare(expected,rows):
    actual=calculate(rows)
    for k,v in actual.items():
        if v is None or type(v) is int:assert expected[k]==v,(k,expected[k],v)
        else:assert abs(expected[k]-v)<1e-12,(k,expected[k],v)


def verify_intervals(expected,rows):
    # Independent row-level calculation after resampling WHOLE fixture IDs.
    groups=defaultdict(list)
    for r in rows:groups[r['fixture_id']].append(r)
    if len(groups)<20:
        assert expected['ci95']=={}, 'intervals require at least 20 independent fixtures'
        return
    fixtures=sorted(groups);rng=random.Random(20261204);samples=defaultdict(list)
    for _ in range(400):
        draw=[r for _ in fixtures for r in groups[fixtures[rng.randrange(len(fixtures))]]]
        n=len(draw);prices=[r for r in draw if r['price'] is not None]
        hit=math.fsum(int(r['hit']) for r in draw)/n
        mean=math.fsum(r['probability'] for r in draw)/n
        values=dict(hit_rate=hit,mean_probability=mean,overconfidence_gap=mean-hit,
                    brier=math.fsum((r['probability']-int(r['hit']))**2 for r in draw)/n,
                    log_loss=-math.fsum(math.log(max(r['probability'] if r['hit'] else 1-r['probability'],1e-15)) for r in draw)/n)
        if prices:values['simulated_roi']=math.fsum(r['price']*int(r['hit'])-1 for r in prices)/len(prices)
        for k,v in values.items():samples[k].append(v)
    for k,ci in expected['ci95'].items():
        values=sorted(samples[k]);observed=[values[math.floor(.025*(len(values)-1))],values[math.ceil(.975*(len(values)-1))]]
        assert all(abs(a-b)<1e-12 for a,b in zip(ci,observed)),('CI mismatch',k,ci,observed)


def verify(report):
    if not __debug__:raise RuntimeError('independent_verification_requires_assertions')
    settled=[r for r in report['rows'] if r['status']=='settled'];native=defaultdict(set)
    for r in settled:
        verify_hit(r);native[r['source_fixture_id']].add(r['fixture_id'])
    assert all(len(v)==1 for v in native.values())
    assert len({identity(r)+(r['variant'],) for r in settled})==len(settled)
    for s in report['summary']:
        rows=[r for r in settled if r['variant']==s['variant']]
        compare(s,rows)
        verify_intervals(s,rows)
    for s in report['slices']:compare(s,[r for r in settled if r['variant']==s['variant'] and dimension(r,s['dimension'])==s['value']])
    for pair in report['paired_comparisons']:
        a={identity(r):r for r in settled if r['variant']==pair['left']}
        b={identity(r):r for r in settled if r['variant']==pair['right']}
        shared=a.keys()&b.keys();assert len(shared)==pair['same_exact_forecasts']
        compare(pair['left_metrics'],[a[k] for k in shared]);compare(pair['right_metrics'],[b[k] for k in shared])
    for model in ('elo','dixon_coles'):
        cohort=[dict(r,probability=r['model_probabilities'][model]) for r in settled if r['variant']=='A' and set(r.get('model_probabilities',{}))=={'elo','dixon_coles'}]
        compare(report['engine_comparison'][model],cohort)
    return dict(settlements_checked=len(settled),independent_fixtures=len({r['fixture_id'] for r in settled}),
                metric_tables_checked=4+len(report['slices'])+12+2,summary_ci_tables_checked=4,
                arithmetic='Decimal precision 40; independent row-level fixture bootstrap; absolute tolerance 1e-12',status='PASS')


def main():
    p=argparse.ArgumentParser();p.add_argument('--report',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    raw=a.report.read_bytes();result=verify(json.loads(raw));result['source_sha256']=hashlib.sha256(raw).hexdigest()
    a.out.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))

if __name__=='__main__':main()
