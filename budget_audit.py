"""Exact two-contrast budget audit; no human or model data."""
import benchmark as b,json,itertools,statistics
from pathlib import Path
P=Path(__file__).parent; rows=[]; ts={t.name:t for t in b.S}
for f in map(json.loads,(P/'candidate_choices.jsonl').read_text().splitlines()):
 t=ts[f['construct']]; x=f['anchor']; qs=b.neighborhood(t,x); vs=[b.vector(t,x,q) for q in qs]; pairs=list(itertools.combinations(range(len(vs)),2))
 if not pairs: continue
 def sig(pair):
  a,c=pair; return tuple((vs[a][i][0],vs[a][i][1],vs[c][i][1]) for i in range(5))
 vv=[sig(p) for p in pairs]
 for h in range(1,5):
  tr=[i for i in range(1,5) if i!=h]; inds=[0]+tr
  def score(v):return (sum(v[0]!=v[i] for i in tr),b.separation(v,inds))
  best=max(map(score,vv)); selected=[v for v in vv if score(v)==best]
  onebest=max(map(score,vs)); ones=[v for v in vs if score(v)==onebest]
  for method,bank in [('one diagnostic',ones),('two uniform',vv),('two diagnostic',selected)]:
   rows.append(dict(family=f['family'],held=h,method=method,overall=statistics.mean(sum(v[0]!=v[i] for i in range(1,5))/4 for v in bank),withheld=statistics.mean(v[0]!=v[h] for v in bank),pair=statistics.mean(b.separation(v,range(5))/10 for v in bank)))
summary={m:{k:100*statistics.mean(r[k] for r in rows if r['method']==m) for k in ['overall','withheld','pair']} for m in ['one diagnostic','two uniform','two diagnostic']}; out=dict(families=len(set(r['family'] for r in rows)),folds=len(rows)//3,summary=summary,rows=rows); (P/'budget_audit.json').write_text(json.dumps(out,indent=2)); print({k:v for k,v in out.items() if k!='rows'})
