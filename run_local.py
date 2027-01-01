import json, sys, datetime, platform, zipfile
from pathlib import Path
from urllib.request import urlopen
sys.path.insert(0, str(Path(__file__).resolve().parent/'prototype'))
import lgb_llm as lgb
models=['llama3.2:3b','gemma3:4b','qwen3:4b']
base='http://127.0.0.1:11434'
plan=json.loads(Path('prototype/fresh_plan.json').read_text(encoding='utf-8'))
assert plan==lgb.build_plan(plan['seed'],plan['families_per_construct'],plan['requested_constructs'])
tags=json.load(urlopen(base+'/api/tags',timeout=15))
assert all(m in {x['name'] for x in tags['models']} for m in models), 'Missing model'
version=json.load(urlopen(base+'/api/version',timeout=15))
out=Path('results_'+datetime.datetime.now().strftime('%Y%m%d_%H%M%S'));out.mkdir()
lgb.save(out/'metadata.json',{'models':tags,'ollama':version,'python':sys.version,'platform':platform.system(),'protocol':'one independent response per prompt; provider defaults; all stages'})
lgb.save(out/'plan.json',plan)
for model in models:
    print('\nRunning',model,flush=True)
    client=lgb.ChatClient(model,base+'/v1',timeout=300)
    original=client.solve
    count=[0]
    def solve(it):
        count[0]+=1
        print(f'{model}: prompt {count[0]}/219',flush=True)
        return original(it)
    client.solve=solve
    result=lgb.run_plan(plan,'live',client,1,True)
    lgb.save(out/(model.replace(':','_')+'.json'),result)
    print(json.dumps(result['summary'],indent=2),flush=True)
    if result['summary']['request_error']==result['summary']['requests']:
        raise RuntimeError('All requests failed; check Ollama before continuing')
with zipfile.ZipFile(str(out)+'.zip','w',zipfile.ZIP_DEFLATED) as z:
    for p in out.iterdir():z.write(p,p.name)
print('\nFinished. Upload '+str(out)+'.zip to ChatGPT.')
