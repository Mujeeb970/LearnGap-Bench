#!/usr/bin/env python3
"""Exact equal-budget entropy extension and anchor-collision audit of LearnGap-Bench v0.5.

The original benchmark is unchanged. All inputs and outcomes are deterministic authored rules.
Run in the supplementary artifact directory: python extended_budget_audit.py
"""
import collections
import itertools
import json
import math
from fractions import Fraction as F
from pathlib import Path
import benchmark as b

P = Path(__file__).resolve().parent
METHODS = ('one uniform', 'one entropy', 'one diagnostic', 'two uniform', 'two entropy', 'two diagnostic')
METRICS = ('overall', 'withheld', 'pair')

def average(xs):
    xs = list(xs)
    return sum(xs, F(0)) / len(xs)

def metrics(sigs, h):
    return (F(sum(sigs[0] != sigs[i] for i in range(1, 5)), 4), F(sigs[0] != sigs[h]), F(b.separation(sigs, range(5)), 10))

def select(bank, h, method):
    train = [i for i in range(1, 5) if i != h]
    inds = [0] + train
    def diagnostic(v):
        return (sum(v[0] != v[i] for i in train), b.separation(v, inds))
    def entropy(v):
        return -math.prod(n**n for n in collections.Counter(v[i] for i in inds).values())
    if method == 'uniform':
        return bank
    score = {'diagnostic': diagnostic, 'entropy': entropy}[method]
    scores = [score(v) for v in bank]
    best = max(scores)
    return [v for v, s in zip(bank, scores) if s == best]

def report(rows):
    return {m: {k: float(100*average(r[k] for r in rows if r['method'] == m)) for k in METRICS} for m in METHODS if any(r['method'] == m for r in rows)}

def main():
    fs = [json.loads(l) for l in (P/'candidate_choices.jsonl').read_text().splitlines()]
    ts = {t.name:t for t in b.S}
    rows = []
    all_one = []
    for f in fs:
        t = ts[f['construct']]
        x = f['anchor']
        vs = [b.vector(t,x,q) for q in b.neighborhood(t,x)]
        assert len(vs) == f['count'] and len(vs) > 0
        # A signature in vs is a (gold, error1..error4) tuple of two responses.
        # A pair of contrast indices yields a three-response signature, sharing the anchor.
        pairs = [tuple((vs[a][i][0],vs[a][i][1],vs[c][i][1]) for i in range(5)) for a,c in itertools.combinations(range(len(vs)),2)]
        for h in range(1,5):
            collision = vs[0][0][0] == vs[0][h][0]
            assert all((v[0][0] == v[h][0]) == collision for v in vs)
            for label, bank in [('one',vs),('two',pairs)]:
                if not bank: continue
                for objective in ('uniform','entropy','diagnostic'):
                    selected = select(bank,h,objective)
                    vals = list(zip(*(metrics(v,h) for v in selected)))
                    row = dict(family=f['family'],domain=t.domain,construct=t.name,held=h,method=f'{label} {objective}',anchor_collision=collision,pool=len(bank),ties=len(selected),**dict(zip(METRICS,map(average,vals))))
                    if label == 'one': all_one.append(row)
                    if pairs: rows.append(row)
    assert len(rows) == 6000 and len(all_one) == 3072
    # Cross-check exact expectations against the three methods in the original budget audit.
    old=json.loads((P/'budget_audit.json').read_text())
    summary=report(rows)
    for method, expected in old['summary'].items():
        for k,v in expected.items(): assert abs(summary[method][k]-v)<1e-9,(method,k,v,summary[method][k])
    original=json.loads((P/'robustness.json').read_text())['summary']
    for method,orig in [('one uniform','uniform'),('one entropy','entropy'),('one diagnostic','diagnostic')]:
        for k,o in [('overall','overall'),('withheld','heldout'),('pair','pair')]:
            assert abs(report(all_one)[method][k]-original[orig][o])<1e-9
    collided=[r for r in all_one if r['anchor_collision']]
    # All methods share the anchor; if it already separates the held-out rule, all have coverage 1.
    assert all(r['withheld']==1 for r in all_one if not r['anchor_collision'])
    nc=len(collided)//3
    cs={m:float(100*average(r['withheld'] for r in collided if r['method']==m)) for m in METHODS[:3]}
    matched_collided=[r for r in rows if r['anchor_collision']]
    out=dict(families=250,folds=1000,summary=summary,anchor_collision_all_folds=nc,anchor_collision_all_one=cs,anchor_collision_matched_folds=len(matched_collided)//6,anchor_collision_matched={m:float(100*average(r['withheld'] for r in matched_collided if r['method']==m)) for m in METHODS},rows=rows,all_one=all_one)
    (P/'extended_budget_audit.json').write_text(json.dumps(out, default=str,indent=2)+'\n')
    print(json.dumps({k:v for k,v in out.items() if k not in ('rows','all_one')},indent=2))
if __name__ == '__main__': main()
