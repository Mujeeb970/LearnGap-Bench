import benchmark as b
import json, math, collections, statistics
from pathlib import Path
P=Path(__file__).parent
fs=[json.loads(l) for l in (P/'candidate_choices.jsonl').read_text().splitlines()]; ts={t.name:t for t in b.S}; rows=[]
for f in fs:
 t=ts[f['construct']]; x=f['anchor']; vs=[b.vector(t,x,q) for q in b.neighborhood(t,x)]
 for held in range(1,5):
  tr=[i for i in range(1,5) if i!=held]; inds=[0]+tr
  def d(v):return sum(v[0]!=v[i] for i in tr)
  def s(v):return b.separation(v,inds)
  def ent(v):return -math.prod(n**n for n in collections.Counter(v[i] for i in inds).values())
  # Mutual information between binary gold/error class and deterministic signature; only gold signature has mixed classes.
  def binary(v):return d(v)
  ceiling=max(b.separation(v,range(5)) for v in vs)
  for name,fn in [('Gold only',d),('Pair only',s),('Binary information',binary),('Entropy',ent),('Diagnostic',lambda v:(d(v),s(v)))]:
   best=max(map(fn,vs)); sel=[v for v in vs if fn(v)==best]; avg=lambda fn:statistics.mean(map(fn,sel))
   rows.append(dict(family=f['family'],answer_type=t.answer_type,held=held,method=name,overall=avg(lambda v:sum(v[0]!=v[i] for i in range(1,5))/4),withheld=avg(lambda v:int(v[0]!=v[held])),pair=avg(lambda v:b.separation(v,range(5))/10),ceiling=ceiling/10,normalized=avg(lambda v:b.separation(v,range(5))/ceiling) if ceiling else None))
summary={m:{k:100*statistics.mean(r[k] for r in rows if r['method']==m) for k in ['overall','withheld','pair']} for m in dict.fromkeys(r['method'] for r in rows)}
by={t:{k:100*statistics.mean(r[k] for r in rows if r['method']=='Diagnostic' and r['answer_type']==t and r[k] is not None) for k in ['overall','pair','ceiling','normalized']} for t in sorted(set(r['answer_type'] for r in rows))}
(P/'ablation.json').write_text(json.dumps(dict(summary=summary,by_type=by,rows=rows),indent=2));print(summary,by)
