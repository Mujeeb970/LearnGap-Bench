"""Separate procedural gold implementations: author-coded, not expert validation."""
from pathlib import Path
import json, itertools, collections, statistics
from fractions import Fraction as F
import benchmark as b
P=Path(__file__).parent
def alternate(n,p):
    # Independent procedure, not evaluation of the benchmark's expression string.
    if n=='branch_update':
        x=p['x']
        if x<p['t']:return x-p['b']
        return x+p['a']
    if n=='range_count':return len(list(range(p['s'],p['e'],p['k'])))
    if n in ('floor_division','modulo_test'):
        rem=p['x'];count=0
        while rem>=p['d']:rem-=p['d'];count+=1
        return count if n=='floor_division' else rem==0
    if n=='nested_iterations':return len([(a,j) for a in range(p['a']) for j in range(p['b']+p['c'])])
    if n=='array_index':return dict(enumerate([p['a'],p['b'],p['c'],p['d']]))[p['i']]
    if n=='boolean_logic':return True if p['c'] in (0,1) else all(i in (2,3) for i in (p['a'],p['b']))
    if n=='recurrence_steps':
        x=p['x']
        for _ in range(p['n']):x=p['a']*x+p['b']
        return x
    if n=='percentage_remaining':return p['x']-F(p['p'],100)*p['x']
    if n=='weighted_mean':return statistics.mean([F(p['a'])]*p['m']+[F(p['b'])]*p['n'])
    if n=='two_discounts':
        x=F(p['x'])
        for d in [p['p'],p['q']]:x-=x*F(d,100)
        return x
    if n=='unit_rate':return F(p['x'],p['t'])*p['n']
    if n=='mean_change':return statistics.mean([F(p['m'])]*p['n']+[F(p['x'])])
    if n=='probability_both':return F(sum(1 for i in range(p['n']) for j in range(p['m']) if i<p['a'] and j<p['b']),p['n']*p['m'])
    if n=='simple_interest':return F(p['p'])+sum(F(p['p']*p['r'],100) for _ in range(p['n']))
    if n=='bayes_count':return statistics.mean([F(1)]*p['a']+[F(0)]*p['b'])
    if n in ('precision','recall','specificity','accuracy','f1'):
        tp=p.get('tp',0);tn=p.get('tn',0);fp=p.get('fp',0);fn=p.get('fn',0)
        if n=='precision':return statistics.mean([F(1)]*tp+[F(0)]*fp)
        if n=='recall':return statistics.mean([F(1)]*tp+[F(0)]*fn)
        if n=='specificity':return statistics.mean([F(1)]*tn+[F(0)]*fp)
        if n=='accuracy':return statistics.mean([F(1)]*(tp+tn)+[F(0)]*(fp+fn))
        prec=statistics.mean([F(1)]*tp+[F(0)]*fp);rec=statistics.mean([F(1)]*tp+[F(0)]*fn)
        return 2/(1/prec+1/rec)
    if n=='cost_sensitive':return sum([p['a']]*p['fp']+[p['b']]*p['fn'])
    if n=='threshold_predictions':return len(list(filter(lambda x:x>=p['t'],[p[k] for k in ('a','b','c','d')])))
    if n=='model_selection':return sorted([(p['b'],p['d'],'B'),(p['a'],p['c'],'A')])[0][-1]
    if n=='access_policy':return all([p['r'] in (2,3),p['m'] in (2,3),p['d']==0])
    if n=='recovery_lag':return len(range(p['b'],p['i']))
    if n=='restore_total':return len([0]*p['d']+[1]*p['c']+[2]*p['v'])
    if n=='risk_tier':return 'high' if sum([p['l']]*p['i'])>=p['t'] else 'low'
    if n=='permission_intersection':
        a={i for i,c in enumerate(reversed(format(p['a'],'03b'))) if c=='1'};bb={i for i,c in enumerate(reversed(format(p['b'],'03b'))) if c=='1'}
        return sum(2**i for i in a.intersection(bb))
    if n=='quorum':return p['v']>p['n']-p['v']
    if n=='log_retention':return sum(p['x'] for _ in itertools.product(range(p['h']),range(p['d']),range(p['r'])))
    if n=='alert_capacity':return 'within' if sum([p['c']]*p['n'])>=sum([p['a'],p['b']]) else 'overloaded'
    raise KeyError(n)
# Enumerate all valid parameter combinations, not simply the realised item bank.
out={'templates':{},'total':0,'agreements':0,'disagreements':[]}
for t in b.S:
    count=ok=0
    for values in itertools.product(*t.ranges.values()):
        p=dict(zip(t.ranges,values))
        if not b.valid(t,p):continue
        expect=b.canonical(alternate(t.name,p));actual=b.canonical(b.gold(t,p))
        count+=1;ok+=int(expect==actual)
        if expect!=actual:out['disagreements'].append({'construct':t.name,'params':p,'specified':actual,'alternate':expect})
    out['templates'][t.name]={'evaluated':count,'agreed':ok};out['total']+=count;out['agreements']+=ok
(P/'semantic_audit.json').write_text(json.dumps(out,sort_keys=True,indent=2)+'\n')
print('Agreement',out['agreements'],'/',out['total'],'disagreements',out['disagreements'][:5])
assert out['agreements']==out['total']
