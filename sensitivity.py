"""Enumerate the exact uniform expectation; audit prompt repetition."""
import json, collections, statistics
from fractions import Fraction
from pathlib import Path
import benchmark as b
P=Path(__file__).parent
pools=[json.loads(x) for x in (P/'candidate_choices.jsonl').read_text().splitlines()]
tasks=[json.loads(x) for x in (P/'tasks.jsonl').read_text().splitlines()]
names={t.name:t for t in b.S}
totals=collections.defaultdict(Fraction)
for item in pools:
    t=names[item['construct']];p=item['anchor'];pool=b.neighborhood(t,p)
    assert len(pool)==item['count']
    for q in pool:
        for metric,count in b.metrics(t,p,q).items():
            totals[metric]+=Fraction(count,len(pool))
counts=collections.defaultdict(set)
for x in tasks: counts[x['prompt']].add((x['canonical_type'],x['gold']))
den={'dev_detect':768,'holdout_detect':256,'all_detect':1024,'profile_pairs':2560}
result={'expected_uniform_counts':{k:float(v) for k,v in totals.items()},'expected_uniform_percent':{k:float(v/d*100) for k,d in den.items() for v in [totals[k]]},'distinct_prompt_strings':len(counts),'repeated_prompt_records':len(tasks)-len(counts),'conflicting_gold_prompt_strings':sum(len(v)>1 for v in counts.values()),'median_candidate_pool_size':statistics.median(i['count'] for i in pools)}
(P/'sensitivity.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
print(json.dumps(result,indent=2))
