"""LearnGap-Bench v0.5: deterministic matched-task generation and synthetic
misconception stress tests. Python >=3.10, standard library only.
No human data, model outputs, or external network access.
"""
from __future__ import annotations
import ast, json, random, hashlib, math, operator
from fractions import Fraction as F
from pathlib import Path
from itertools import combinations
from collections import Counter, defaultdict
from dataclasses import dataclass

ROOT=Path(__file__).resolve().parent
SEED=20261231
DOMAINS=("Programming","Quantitative reasoning","Data science","Cybersecurity")
ROLES=("baseline","practice","immediate","delayed","transfer","invariant","contrast")
@dataclass
class Template:
    name:str
    domain:str
    level:str
    answer_type:str
    ranges:dict
    prompt:str
    transfer:str
    invariant:str
    gold:str
    mutants:tuple  # three design proxies + one untouched audit proxy
    labels:tuple

def R(a,b): return list(range(a,b+1))
def T(name,domain,level,typ,ranges,prompt,transfer,invariant,gold,mutants,labels):
    return Template(name,DOMAINS[domain],level,typ,ranges,prompt,transfer,invariant,gold,tuple(mutants),tuple(labels))
# Ordered domains; every gold and misconception is a bounded, fixed expression.
# Difficulty labels describe intended complexity, not measured difficulty.
S=[
T("branch_update",0,"foundation","integer",{"x":R(3,12),"t":R(4,10),"a":R(1,5),"b":R(1,5)},
 "x={x}; if x >= {t}, add {a}; otherwise subtract {b}. Final x?",
 "A controller starts at {x}. At or above {t} it increases by {a}, otherwise decreases by {b}. Final value?",
 "For initial value {x}, subtract {b} when below {t}; in all other cases add {a}. Final value?",
 "x+a if x>=t else x-b",["x+a if x>t else x-b","x-b if x>=t else x+a","x+a","x-b"],["strict threshold","reversed branch","always increment","always decrement"]),
T("range_count",0,"foundation","integer",{"s":R(0,4),"e":R(7,15),"k":R(2,5)},
 "How many iterations does range({s}, {e}, {k}) execute?",
 "A scheduler triggers at tick {s}, repeats every {k}, and stops before tick {e}. Count events.",
 "Count ticks starting at {s}, stepping by {k}, strictly below {e}.",
 "max(0,(e-s+k-1)//k)",["max(0,(e-s)//k)","max(0,e-s)","max(0,(e-s)//k+1)","max(0,(e-s-1)//k)"],["floor count","ignore stride","include endpoint","omit final event"]),
T("floor_division",0,"foundation","integer",{"x":R(4,20),"d":R(2,7)},
 "Compute Python integer division {x} // {d}.",
 "A batch processor fills groups of {d} from {x} records; discard any incomplete batch. How many full batches?",
 "From {x} records, count only complete groups of size {d}.",
 "x//d",["(x+d-1)//d","x%d","x//d+1","(x+1)//d"],["ceiling","remainder","extra group","off-by-one numerator"]),
T("modulo_test",0,"foundation","boolean",{"x":R(2,15),"d":R(2,6)},
 "Is {x} % {d} == 0? Answer true or false.",
 "A shipment of {x} must fit into identical packs of {d} with none left. Is this possible?",
 "Can exactly {x} be split into full packs of size {d}, without leftovers?",
 "x%d==0",["x%d==1","x>=d","x==d","x%(d+1)==0"],["one remainder","size comparison","only first multiple","wrong divisor"]),
T("nested_iterations",0,"intermediate","integer",{"a":R(2,7),"b":R(2,7),"c":R(0,2)},
 "An outer loop runs {a} times and inner loop {b} times per outer. One action per inner iteration plus {c} actions per outer. Total actions?",
 "A batch has {a} jobs, each with {b} subtasks and {c} setup actions. Total actions?",
 "There are {a} jobs; each requires {c} setups and {b} subtasks. Total?",
 "a*(b+c)",["a*b+c","a+b+c","a*b","(a+c)*b"],["setup once","add loop counts","omit setup","setup at wrong level"]),
T("array_index",0,"intermediate","integer",{"a":R(1,5),"b":R(6,10),"c":R(11,15),"d":R(16,20),"i":R(1,2)},
 "Given xs=[{a},{b},{c},{d}], what is xs[{i}] in zero-based indexing?",
 "A four-slot register stores [{a},{b},{c},{d}]; read offset {i}, with first slot offset 0. Value?",
 "Read the element at zero-based offset {i} from [{a},{b},{c},{d}].",
 "[a,b,c,d][i]",["[a,b,c,d][i-1]","[a,b,c,d][i+1]","[a,b,c,d][3-i]","i"],["one-based","shift right","reverse indexing","return index"]),
T("boolean_logic",0,"intermediate","boolean",{"a":R(0,3),"b":R(0,3),"c":R(0,3)},
 "Values {a}, {b}, {c}; true means value >= 2. Evaluate (A AND B) OR NOT C.",
 "An alarm activates when both readings {a},{b} are >=2, or when override reading {c} is below 2. Is active?",
 "Override reading {c}; sensors {a}, {b}. Is override below 2 OR both sensors at least 2?",
 "(a>=2 and b>=2) or c<2",["(a>=2 or b>=2) and c<2","(a>=2 and b>=2) or c>=2","a>=2 and (b>=2 or c<2)","a>=2 or b>=2 or c<2"],["operator swap","negation omitted","wrong precedence","replace conjunction"]),
T("recurrence_steps",0,"advanced","integer",{"x":R(1,5),"a":R(2,4),"b":R(1,4),"n":R(1,4)},
 "Start x={x}. Repeat x={a}*x+{b} exactly {n} times. Final x?",
 "A recurrence begins at {x}; each round multiplies by {a} then adds {b}. After {n} rounds?",
 "Apply multiply-by-{a} then add-{b} for {n} rounds starting at {x}. Final value?",
 "a**n*x+b*(a**n-1)//(a-1)",["a**n*x+b*n","a*x+b*n","a**(n-1)*x+b*(a**(n-1)-1)//(a-1)","a**n*x+b"],["linear addition","multiply once","one fewer round","add once"]),
T("percentage_remaining",1,"foundation","rational",{"x":R(20,40),"p":R(5,25)},
 "Remove {p}% from {x}. Remaining amount? Give exact fraction or integer.",
 "A reservoir holds {x} units; {p}% drains. What remains exactly?",
 "Of {x} units, {p}% is removed; report the amount left.",
 "F(x*(100-p),100)",["F(x*p,100)","F(x-p,1)","F(x*(100+p),100)","F(100-p,100)"],["removed amount","percent as units","wrong sign","fraction only"]),
T("weighted_mean",1,"intermediate","rational",{"a":R(2,9),"b":R(5,13),"m":R(1,5),"n":R(1,5)},
 "Mean of {m} copies of {a} and {n} copies of {b}?",
 "Group A has {m} scores of {a}; group B has {n} scores of {b}. Combined mean?",
 "Combine {n} observations of {b} and {m} of {a}. Mean?",
 "F(a*m+b*n,m+n)",["F(a+b,2)","F(a*m+b*n,2)","F(a*n+b*m,m+n)","F(a+b,m+n)"],["unweighted","divide groups","swap weights","omit weights"]),
T("two_discounts",1,"intermediate","rational",{"x":R(20,45),"p":R(5,20),"q":R(5,20)},
 "Price {x}; discount {p}% then {q}% of the reduced price. Final price?",
 "A ticket costs {x}; first reduce by {p}%, then apply {q}% off remaining amount. Final?",
 "Apply sequential discounts of {p}% and {q}% to initial price {x}. Final exact amount?",
 "F(x*(100-p)*(100-q),10000)",["F(x*(100-p-q),100)","F(x*(100-q),100)","F(x*(100-p),100)","F(x*(100-p)*(100+q),10000)"],["add percentages","second only","first only","second increase"]),
T("unit_rate",1,"foundation","rational",{"x":R(8,24),"t":R(2,8),"n":R(2,8)},
 "A process makes {x} items in {t} minutes at constant rate. Output in {n} minutes?",
 "A pump moves {x} litres in {t} minutes; same rate for {n} minutes. Volume?",
 "At constant rate {x} units per {t} minutes, total for {n} minutes?",
 "F(x*n,t)",["F(x*t,n)","F(x,n)","F(x+t+n,1)","F(x*n,1)"],["invert time ratio","wrong divisor","add values","omit original duration"]),
T("mean_change",1,"intermediate","rational",{"m":R(3,12),"n":R(2,7),"x":R(3,18)},
 "Mean of {n} values is {m}; append value {x}. New mean?",
 "A team has {n} scores averaging {m}; a new score {x} joins. New mean?",
 "A set of {n} observations with mean {m} receives {x}. Updated mean?",
 "F(m*n+x,n+1)",["F(m+x,2)","F(m*n+x,n)","F(m+x,n+1)","F(m*n+x,n+2)"],["average of means","old denominator","ignore old count","extra observation"]),
T("probability_both",1,"intermediate","rational",{"a":R(1,5),"b":R(1,5),"n":R(6,10),"m":R(6,10)},
 "Independent events A and B have probabilities {a}/{n} and {b}/{m}. Probability both?",
 "Independent devices pass with chances {a}/{n} and {b}/{m}. Probability both pass?",
 "Find probability of both independent successes with probabilities {a}/{n}, {b}/{m}.",
 "F(a*b,n*m)",["F(a,n)+F(b,m)","F(a+b,n+m)","F(a,n)*F(m-b,m)","max(F(a,n),F(b,m))"],["add","pool counts","complement second","choose larger"]),
T("simple_interest",1,"foundation","rational",{"p":R(20,60),"r":R(2,8),"n":R(1,5)},
 "Principal {p}, simple annual interest {r}% for {n} years. Ending balance?",
 "An account starts at {p}, adds {r}% of original principal yearly for {n} years. Balance?",
 "No compounding: after {n} annual additions of {r}% of {p}, what is balance?",
 "F(p*(100+r*n),100)",["F(p*r*n,100)","F(p*(100+r),100)","F(p*(100+r)**n,100**n)","F(p*(100-r*n),100)"],["interest only","one year","compound","subtract interest"]),
T("bayes_count",1,"advanced","rational",{"a":R(1,8),"b":R(1,8),"c":R(2,9)},
 "Of observations, {a} are positive with condition, {b} positive without condition, {c} negative with condition. P(condition | positive)?",
 "A screen flags {a} affected and {b} unaffected cases; misses {c} affected. Among flags, fraction affected?",
 "Among {a}+{b} flagged cases, {a} have condition; {c} other affected cases were missed. Fraction affected among flags?",
 "F(a,a+b)",["F(a,a+c)","F(a,a+b+c)","F(b,a+b)","F(a,b+c)"],["reverse conditional","all listed","false positive fraction","wrong denominator"]),
T("precision",2,"foundation","rational",{"tp":R(2,14),"fp":R(1,8),"fn":R(1,8)},
 "TP={tp}, FP={fp}, FN={fn}; compute precision.",
 "Of alerts, {tp} are real positives and {fp} false alarms; {fn} actual positives were missed. Fraction of alerts correct?",
 "Given {fp} false alarms, {tp} true alerts and {fn} misses, precision?",
 "F(tp,tp+fp)",["F(tp,tp+fn)","F(tp,tp+fp+fn)","F(fp,tp+fp)","F(tp,fp+fn)"],["recall denominator","include misses","false discovery","exclude true positives"]),
T("recall",2,"foundation","rational",{"tp":R(2,14),"fp":R(1,8),"fn":R(1,8)},
 "TP={tp}, FP={fp}, FN={fn}; compute recall.",
 "Among actual incidents, {tp} caught, {fn} missed; {fp} false alarms. Fraction of actual incidents caught?",
 "Given {fn} missed positives and {tp} detected positives, plus {fp} false alarms, recall?",
 "F(tp,tp+fn)",["F(tp,tp+fp)","F(tp,tp+fp+fn)","F(fn,tp+fn)","F(tp,fp+fn)"],["precision","include false alarms","miss rate","wrong denominator"]),
T("specificity",2,"intermediate","rational",{"tn":R(2,14),"fp":R(1,8),"fn":R(1,8)},
 "TN={tn}, FP={fp}, FN={fn}; compute specificity.",
 "Among benign samples, {tn} rejected and {fp} falsely flagged; {fn} positives missed. Fraction benign correctly rejected?",
 "Given {fp} false positives, {tn} true negatives and {fn} false negatives, specificity?",
 "F(tn,tn+fp)",["F(tn,tn+fn)","F(fp,tn+fp)","F(tn,tn+fp+fn)","F(tn,fp+fn)"],["negative predictive denominator","false-positive rate","include false negatives","wrong denominator"]),
T("accuracy",2,"foundation","rational",{"tp":R(2,10),"tn":R(2,10),"fp":R(1,6),"fn":R(1,6)},
 "TP={tp}, TN={tn}, FP={fp}, FN={fn}; compute accuracy.",
 "A classifier gets {tp} positives and {tn} negatives right, with {fp} false alerts and {fn} misses. Fraction correct?",
 "From {tn} true negatives, {tp} true positives, {fn} false negatives and {fp} false positives, find overall accuracy.",
 "F(tp+tn,tp+tn+fp+fn)",["F(tp,tp+fp)","F(tp+tn,tp+tn+fp)","F(tp+tn,fp+fn)","F(fp+fn,tp+tn+fp+fn)"],["precision","omit misses","correct/error ratio","error rate"]),
T("f1",2,"advanced","rational",{"tp":R(2,12),"fp":R(1,8),"fn":R(1,8)},
 "TP={tp}, FP={fp}, FN={fn}; F1 score?",
 "A detector catches {tp} incidents, makes {fp} false alerts and misses {fn}. Compute F1.",
 "Given {fn} misses, {fp} false alerts and {tp} correct alerts, find F1.",
 "F(2*tp,2*tp+fp+fn)",["(F(tp,tp+fp)+F(tp,tp+fn))/2","F(tp,tp+fp+fn)","F(tp,tp+fp)","F(2*tp,tp+fp+fn)"],["arithmetic mean","Jaccard","precision only","omit factor in denominator"]),
T("cost_sensitive",2,"advanced","integer",{"fp":R(1,7),"fn":R(1,7),"a":R(2,6),"b":R(2,6)},
 "FP={fp} at cost {a} each; FN={fn} at cost {b} each. Total error cost?",
 "False alarms ({fp}) cost {a} each, missed incidents ({fn}) cost {b} each. Total cost?",
 "Multiply {fn} misses by {b} and {fp} false alarms by {a}, and calculate total loss.",
 "fp*a+fn*b",["fp*b+fn*a","(fp+fn)*(a+b)","fp*a","(fp+fn)*a"],["swap costs","double count","ignore misses","uniform false-positive cost"]),
T("threshold_predictions",2,"intermediate","integer",{"a":R(1,5),"b":R(3,7),"c":R(5,9),"d":R(7,10),"t":R(3,10)},
 "Scores [{a},{b},{c},{d}]; predict positive when score >= {t}. Number predicted positive?",
 "Four cases have scores {a},{b},{c},{d}; an alarm triggers at or above {t}. How many alarms?",
 "For scores [{d},{c},{b},{a}], count cases with score at least {t}.",
 "int(a>=t)+int(b>=t)+int(c>=t)+int(d>=t)",["int(a>t)+int(b>t)+int(c>t)+int(d>t)","int(a<t)+int(b<t)+int(c<t)+int(d<t)","a+b+c+d","int(a>=t)+int(b>=t)+int(c>=t)"],["strict boundary","invert threshold","sum scores","omit case"]),
T("model_selection",2,"advanced","categorical",{"a":R(1,9),"b":R(1,9),"c":R(1,4),"d":R(1,4)},
 "Model A validation error {a}, cost {c}; model B validation error {b}, cost {d}. Choose lower error; tie choose lower cost; exact tie A. Answer A or B.",
 "Two classifiers have error/cost A=({a},{c}), B=({b},{d}). Prefer lower error, then lower cost, then A. Select.",
 "B has error {b}, cost {d}; A error {a}, cost {c}. Minimise validation error, break ties by cost then A.",
 "'A' if (a,c)<=(b,d) else 'B'",["'A' if a<=b else 'B'","'A' if (c,a)<=(d,b) else 'B'","'A' if (a,c)>=(b,d) else 'B'","'A' if (a+c)<=(b+d) else 'B'"],["tie ignores cost","cost first","maximize error","add incomparable values"]),
T("access_policy",3,"foundation","boolean",{"r":R(0,3),"m":R(0,3),"d":R(0,2)},
 "Toy policy grants access iff role level {r} >=2, verified factors {m} >=2, block count {d}=0. Granted?",
 "A portal requires role level at least 2, at least 2 verified factors, and no blocks. Given {r},{m},{d}, granted?",
 "Block count {d}, role level {r}, factors {m}. Access requires zero blocks, level >=2 and factors >=2. Granted?",
 "r>=2 and m>=2 and d==0",["r>=2 or m>=2","r>=2 and m>=2","r>=2 and (m>=2 or d==0)","r>=2 and m>=2 and d>0"],["OR checks","ignore block","OR override","invert block"]),
T("recovery_lag",3,"foundation","integer",{"i":R(10,24),"b":R(1,9),"r":R(1,9)},
 "Incident at hour {i}; last recoverable backup at hour {b}; recovery duration {r} hours. Possible data-loss window in hours?",
 "A service fails at {i}; saved state from {b}; restoration takes {r} hours. How old was the saved state at failure?",
 "Backup hour {b}, failure hour {i}, restoration duration {r}. Elapsed time from backup to failure?",
 "i-b",["i-b+r","r","i","i-r"],["include restore duration","RTO confusion","absolute incident time","subtract restore"]),
T("restore_total",3,"foundation","integer",{"d":R(1,8),"c":R(1,8),"v":R(1,8)},
 "Sequential detect={d}, contain={c}, restore={v} minutes. Time from incident to completed restoration?",
 "An incident response completes detection in {d}, containment in {c}, and restoration in {v} minutes, sequentially. Total?",
 "Three sequential durations are {d}, {c}, {v} minutes. Total completion time?",
 "d+c+v",["c+v","max(d,c,v)","d+v","d+c"],["omit detection","assume parallel","omit containment","omit restore"]),
T("risk_tier",3,"intermediate","categorical",{"l":R(1,5),"i":R(1,5),"t":R(4,15)},
 "Toy risk score=likelihood {l}×impact {i}; high if score >= {t}, else low. Answer high/low.",
 "A training risk matrix rates likelihood {l}, impact {i}. Classify high at product ≥ {t}; otherwise low.",
 "Threshold {t}; multiply impact {i} by likelihood {l}. High if at least threshold, otherwise low.",
 "'high' if l*i>=t else 'low'",["'high' if l*i>t else 'low'","'high' if l+i>=t else 'low'","'low' if l*i>=t else 'high'","'high' if max(l,i)>=t else 'low'"],["strict threshold","sum risk","invert category","max risk component"]),
T("permission_intersection",3,"intermediate","integer",{"a":R(0,7),"b":R(0,7)},
 "Two 3-bit permission masks {a} and {b}, decimal notation. Effective rights = bitwise AND. Give decimal mask.",
 "A service enforces both policy masks {a} and {b} over read/write/execute bits. Decimal effective mask?",
 "Using three-bit masks {b} and {a}, keep only permission bits present in both. Decimal?",
 "a & b",["a | b","a ^ b","a","b"],["union","exclusive-or","first only","second only"]),
T("quorum",3,"intermediate","boolean",{"v":R(1,7),"n":R(4,8)},
 "A quorum requires strictly more than half of {n} members. {v} votes received. Quorum? (If votes exceed members, disregard item.)",
 "A replicated service has {n} members and {v} votes. Requires a strict majority. Is quorum reached?",
 "For {n} members, decide whether {v} votes are more than half.",
 "2*v>n",["2*v>=n","v>=n","v>=2","2*v<n"],["non-strict majority","unanimity","fixed minimum","reverse comparison"]),
T("log_retention",3,"intermediate","integer",{"x":R(2,8),"h":R(2,8),"d":R(2,8),"r":R(1,4)},
 "A log source writes {x} MB/hour for {h} hours/day, retained {d} days, {r} identical copies total. Storage MB?",
 "An audit collector ingests {x} MB per active hour, {h} hours each day, keeps {d} days in {r} identical copies. MB?",
 "For {r} total copies, store {d} days × {h} active hours/day × {x} MB/hour. Required MB?",
 "x*h*d*r",["x*h*d","x*d*r","x*24*d*r","x*h*d*(r+1)"],["ignore copies","ignore active hours","always 24 hours","extra original copy"]),
T("alert_capacity",3,"advanced","categorical",{"a":R(2,10),"b":R(2,10),"n":R(2,8),"c":R(1,6)},
 "Two sources emit {a} and {b} alerts/hour. Team has {n} analysts at {c} alerts/hour each. Is workload strictly above capacity? Answer overloaded/within.",
 "SOC receives {a}+{b} alerts per hour; {n} analysts each handle {c} per hour. Classify overloaded only when demand exceeds capacity.",
 "Team capacity is {n}×{c} alerts/hour; demand is {b}+{a}. overloaded if strictly greater, else within.",
 "'overloaded' if a+b>n*c else 'within'",["'overloaded' if a+b>=n*c else 'within'","'overloaded' if max(a,b)>n*c else 'within'","'overloaded' if a+b>n+c else 'within'","'overloaded' if a+b<c else 'within'"],["boundary","ignore smaller source","add resource counts","invert and omit team"])
]
assert len(S)==32
# Reference evaluator separately interprets AST, restricted to authored literals/operations.
BIN={ast.Add:operator.add,ast.Sub:operator.sub,ast.Mult:operator.mul,ast.Div:operator.truediv,ast.FloorDiv:operator.floordiv,ast.Mod:operator.mod,ast.Pow:operator.pow,ast.BitAnd:operator.and_,ast.BitOr:operator.or_,ast.BitXor:operator.xor}
CMP={ast.Eq:operator.eq,ast.NotEq:operator.ne,ast.Lt:operator.lt,ast.LtE:operator.le,ast.Gt:operator.gt,ast.GtE:operator.ge}
FUN={"F":F,"int":int,"max":max,"min":min,"abs":abs}
def canonical(x):
    # bool separated from numeric to avoid True==1.
    if type(x) is bool: return ("boolean",str(x).lower())
    if isinstance(x,(int,F)): return ("number",str(F(x)))
    if isinstance(x,str): return ("label",x)
    raise TypeError(x)
def gold(t,p): return eval(t.gold,{"__builtins__":{},**FUN},p)
def walk(n,p):
    if isinstance(n,ast.Expression):return walk(n.body,p)
    if isinstance(n,ast.Constant):return n.value
    if isinstance(n,ast.Name):return p[n.id]
    if isinstance(n,ast.BinOp):return BIN[type(n.op)](walk(n.left,p),walk(n.right,p))
    if isinstance(n,ast.Compare):
        l=walk(n.left,p)
        for o,r in zip(n.ops,n.comparators):
            rr=walk(r,p)
            if not CMP[type(o)](l,rr):return False
            l=rr
        return True
    if isinstance(n,ast.BoolOp):
        v=[walk(k,p) for k in n.values];return all(v) if isinstance(n.op,ast.And) else any(v)
    if isinstance(n,ast.IfExp):return walk(n.body if walk(n.test,p) else n.orelse,p)
    if isinstance(n,(ast.List,ast.Tuple)):
        v=[walk(k,p) for k in n.elts];return tuple(v) if isinstance(n,ast.Tuple) else v
    if isinstance(n,ast.Subscript):return walk(n.value,p)[walk(n.slice,p)]
    if isinstance(n,ast.Call):return FUN[n.func.id](*[walk(k,p) for k in n.args])
    raise ValueError(ast.dump(n))
def reference(t,p):return walk(ast.parse(t.gold,mode="eval"),p)
def responses(t,p):
    return [canonical(gold(t,p))]+[canonical(eval(m,{"__builtins__":{},**FUN},p)) for m in t.mutants]
def valid(t,p): return t.name!="quorum" or p["v"]<=p["n"]
def sample(t,rng):
    while True:
        p={k:rng.choice(v) for k,v in t.ranges.items()}
        if valid(t,p):return p
def neighborhood(t,p):
    a=canonical(gold(t,p)); result=[]
    for k,vals in t.ranges.items():
        for v in vals:
            if v==p[k]:continue
            q=dict(p);q[k]=v
            if valid(t,q) and canonical(gold(t,q))!=a:result.append(q)
    return result
def vector(t,p,q):
    x,y=responses(t,p),responses(t,q);return tuple(zip(x,y))
def separation(vec,inds):
    return sum(vec[i]!=vec[j] for i,j in combinations(inds,2))
def dev_score(t,p,q):
    v=vector(t,p,q);return (sum(v[0]!=v[i] for i in (1,2,3)),separation(v,(0,1,2,3)))
def delta(t,p,q):
    a,b=gold(t,p),gold(t,q)
    if type(a) is bool or isinstance(a,str):return 1
    return abs(F(a)-F(b))
def choose(t,p,pool,rng):
    # Same feasible candidates for all methods. Ties use fixed shuffled order.
    candidates=list(pool);rng.shuffle(candidates)
    return {"uniform":candidates[0],"max_change":max(candidates,key=lambda q:delta(t,p,q)),
            "diagnostic":max(candidates,key=lambda q:dev_score(t,p,q))}
def prompt(t,p,role):
    render=t.transfer if role in ("transfer","contrast") else t.invariant if role=="invariant" else t.prompt
    ans={"integer":" Give an integer.","rational":" Give an exact fraction or integer.","boolean":" Answer true or false.","categorical":""}[t.answer_type]
    return render.format(**p)+ans
def detect(vec,i):return int(vec[i]!=vec[0])
def metrics(t,p,q):
    v=vector(t,p,q)
    return {"dev_detect":sum(detect(v,i) for i in (1,2,3)),
        "holdout_detect":detect(v,4),"all_detect":sum(detect(v,i) for i in (1,2,3,4)),
        "profile_pairs":separation(v,range(5))}
def anchor_metrics(t,p):
    v=responses(t,p)
    return {"dev_detect":sum(v[i]!=v[0] for i in (1,2,3)),"holdout_detect":int(v[4]!=v[0]),"all_detect":sum(v[i]!=v[0] for i in (1,2,3,4)),"profile_pairs":separation(v,range(5))}
def build():
    rng=random.Random(SEED); rows=[]; runs=[]; pools=[]; used=set()
    for t in S:
        for j in range(8):
            fid=f"{t.name}-{j+1:02d}"
            while True:
                p=sample(t,rng);key=(t.name,tuple(p.items()))
                pool=neighborhood(t,p)
                if pool and key not in used:used.add(key);break
            picks=choose(t,p,pool,rng);q=picks["diagnostic"]
            phases=[];seen={tuple(p.items()),tuple(q.items())}
            while len(phases)<4:
                v=sample(t,rng);key=tuple(v.items())
                if key not in seen:seen.add(key);phases.append(v)
            role_params=dict(zip(ROLES,[*phases,p,p,q]))
            for role,par in role_params.items():
                g=canonical(gold(t,par))
                rows.append({"id":f"{fid}-{role}","family":fid,"construct":t.name,"domain":t.domain,"intended_complexity":t.level,"answer_type":t.answer_type,"role":role,"params":par,"prompt":prompt(t,par,role),"gold":g[1],"canonical_type":g[0]})
            for name,qq in picks.items():runs.append({"family":fid,"construct":t.name,"domain":t.domain,"strategy":name,"candidate":qq,**metrics(t,p,qq)})
            runs.append({"family":fid,"construct":t.name,"domain":t.domain,"strategy":"anchor_only","candidate":p,**anchor_metrics(t,p)})
            pools.append({"family":fid,"construct":t.name,"count":len(pool),"anchor":p,"selected":picks})
    return rows,runs,pools
def summarize(runs):
    sums={}
    for strat in ("anchor_only","uniform","max_change","diagnostic"):
        r=[x for x in runs if x["strategy"]==strat];n=len(r)
        sums[strat]={"families":n,"dev_detect":sum(x["dev_detect"] for x in r),"holdout_detect":sum(x["holdout_detect"] for x in r),"all_detect":sum(x["all_detect"] for x in r),"profile_pairs":sum(x["profile_pairs"] for x in r)}
    return sums
def bootstrap(runs):
    # Descriptive template-cluster bootstrap, not a human-population interval.
    rr=random.Random(SEED+77);r=defaultdict(lambda:defaultdict(list))
    for x in runs:r[x["construct"]][x["strategy"]].append(x)
    out={}
    for metric,den in (("dev_detect",3),("holdout_detect",1),("all_detect",4),("profile_pairs",10)):
        for baseline in ("uniform","max_change"):
            ds=[]
            for k,a in r.items():
                ds.append((sum(z[metric] for z in a["diagnostic"])-sum(z[metric] for z in a[baseline]))/(8*den)*100)
            boot=sorted(sum(rr.choice(ds) for _ in ds)/len(ds) for _ in range(5000))
            out[metric+"_"+baseline]={"delta_pp":sum(ds)/len(ds),"lo":boot[124],"hi":boot[4874]}
    return out
def verify(rows,pools):
    by_name={t.name:t for t in S};by_family=defaultdict(dict);checks=Counter()
    for x in rows:
        t=by_name[x["construct"]];p=x["params"];g=gold(t,p);c=canonical(g)
        checks["oracle_agree"]+=int(c==canonical(reference(t,p)))
        checks["schema"]+=int(c[0]=={"integer":"number","rational":"number","boolean":"boolean","categorical":"label"}[t.answer_type] and (t.answer_type!="integer" or type(g)==int))
        by_family[x["family"]][x["role"]]=x
    for f,g in by_family.items():
        assert set(g)==set(ROLES)
        checks["invariant_equal"]+=int(g["transfer"]["gold"]==g["invariant"]["gold"] and g["transfer"]["prompt"]!=g["invariant"]["prompt"])
        checks["contrast_changed"]+=int(g["transfer"]["gold"]!=g["contrast"]["gold"] and sum(g["transfer"]["params"][k]!=v for k,v in g["contrast"]["params"].items())==1)
        checks["phase_parameters_distinct"]+=int(len({tuple(x["params"].items()) for x in [g[k] for k in ROLES[:5]]})==5)
    return dict(checks)
def save_jsonl(name,rows):
    p=ROOT/name;p.write_text("".join(json.dumps(x,sort_keys=True)+"\n" for x in rows),encoding="utf-8")
    return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    rows,runs,pools=build();assert len(rows)==1792 and len({x["id"] for x in rows})==1792
    report={"seed":SEED,"templates":len(S),"families":len(pools),"items":len(rows),"domain_items":dict(Counter(x["domain"] for x in rows)),"types":dict(Counter(x["answer_type"] for x in rows)),"levels":dict(Counter(x["intended_complexity"] for x in rows)),"checks":verify(rows,pools),"pool_min":min(x["count"] for x in pools),"pool_median":sorted(x["count"] for x in pools)[len(pools)//2],"pool_max":max(x["count"] for x in pools),"strategies":summarize(runs),"by_domain":{d:summarize([x for x in runs if x["domain"]==d]) for d in DOMAINS},"bootstrap":bootstrap(runs)}
    report["digests"]={name:save_jsonl(name,obj) for name,obj in [("tasks.jsonl",rows),("stress_tests.jsonl",runs),("candidate_choices.jsonl",pools)]}
    (ROOT/"results.json").write_text(json.dumps(report,indent=2,sort_keys=True)+"\n")
    (ROOT/"constructs.json").write_text(json.dumps([t.__dict__ for t in S],indent=2,sort_keys=True)+"\n")
    print(json.dumps(report,indent=2))
if __name__=="__main__":main()
