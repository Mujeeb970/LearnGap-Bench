"""Extended exact-tie, leave-one-rule-out study; no student/model observations."""
import json, math, csv, collections, statistics, itertools
from fractions import Fraction as F
from pathlib import Path
import benchmark as b
P=Path(__file__).parent
families=[json.loads(l) for l in (P/'candidate_choices.jsonl').read_text().splitlines()]
templates={t.name:t for t in b.S}
rows=[]
def entropy_rank(sigs,inds):
    # With equally likely deterministic profiles, maximising response entropy
    # is equivalent to minimising product of multiplicities raised to themselves.
    # Integer criterion eliminates floating-point tie artefacts.
    c=collections.Counter(sigs[i] for i in inds)
    return -math.prod(n**n for n in c.values())
def average(xs):return sum(xs,F(0))/len(xs)
for f in families:
    t=templates[f['construct']]; x=f['anchor']; pool=b.neighborhood(t,x)
    assert len(pool)==f['count']
    vecs=[b.vector(t,x,q) for q in pool]
    delta=[b.delta(t,x,q) for q in pool]
    for held in range(1,5):
        train=[i for i in range(1,5) if i!=held]; inds=[0]+train
        scores={
          'uniform':[0]*len(pool),
          'max_change':delta,
          'entropy':[entropy_rank(v,inds) for v in vecs],
          'diagnostic':[(sum(v[0]!=v[i] for i in train),b.separation(v,inds)) for v in vecs],
          'withheld_oracle':[int(v[0]!=v[held]) for v in vecs]}
        for method, score in scores.items():
            top=max(score); sel=[v for v,s in zip(vecs,score) if s==top]
            rows.append(dict(family=f['family'],construct=t.name,domain=t.domain,withheld=held,method=method,pool_size=len(pool),tie_count=len(sel),
              heldout=average([int(v[0]!=v[held]) for v in sel]),
              design=average([F(sum(v[0]!=v[i] for i in train),3) for v in sel]),
              overall=average([F(sum(v[0]!=v[i] for i in range(1,5)),4) for v in sel]),
              pair=average([F(b.separation(v,range(5)),10) for v in sel])))
methods=['uniform','max_change','entropy','diagnostic','withheld_oracle']
def summary(rs):
    a={}
    for m in methods:
        filt=[r for r in rs if r['method']==m]
        a[m]={k:float(100*average([r[k] for r in filt])) for k in ('heldout','design','overall','pair')}
    return a
out={'families':len(families),'folds':4*len(families),'summary':summary(rows),'by_domain':{d:summary([r for r in rows if r['domain']==d]) for d in b.DOMAINS},'by_withheld':{str(i):summary([r for r in rows if r['withheld']==i]) for i in range(1,5)},'candidate_evaluations':sum(f['count'] for f in families)}
# Per-family expected values, then cluster bootstrap by construct.
import random
rng=random.Random(b.SEED+117);clusters=sorted(templates)
out['bootstrap']={}
for metric in ('heldout','overall','pair'):
    for m in methods[:3]:
        diff=[]
        for k in clusters:
            q=[r for r in rows if r['construct']==k]
            diff.append(float(100*(average([r[metric] for r in q if r['method']=='diagnostic'])-average([r[metric] for r in q if r['method']==m]))))
        v=sorted(sum(rng.choice(diff) for _ in clusters)/len(clusters) for _ in range(5000))
        out['bootstrap'][f'{metric}_{m}']={'delta_pp':statistics.mean(diff),'lo':v[124],'hi':v[4874]}
with (P/'robustness.csv').open('w',newline='') as fp:
    w=csv.DictWriter(fp,fieldnames=rows[0]);w.writeheader()
    for r in rows:w.writerow({k:str(v) if isinstance(v,F) else v for k,v in r.items()})
(P/'robustness.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
print(json.dumps(out['summary'],indent=2));print(json.dumps(out['bootstrap'],indent=2));print('candidate eval',out['candidate_evaluations'])
