import json, pathlib, sys
root=pathlib.Path(__file__).resolve().parents[1]; ret=root/'t20_r16_return'
required=['INDEX.json','NATIVE_PROJECTIONS.json','SEARCH_RESULTS.json','REFERENCE_CHAINS.json','RESULT.json','REUSE_TRACE.json','INDEPENDENT_CHECK.json','EXECUTION.json','COLLABORATION.md','LIMITATIONS.md','RAW_RUN/core.stdout.txt','RAW_RUN/independent.stdout.txt']
checks=[]
for p in required:
 q=ret/p; checks.append({'path':p,'exists':q.exists(),'bytes':q.stat().st_size if q.exists() else 0})
ind=json.loads((ret/'INDEPENDENT_CHECK.json').read_text(encoding='utf-8'))
checks.append({'path':'INDEPENDENT_CHECK.json::result','exists':ind.get('result')=='PASS','bytes':ind.get('pass_count')})
out={'schema':'ggk.t20.acquisition_continuation_r16.package','checks':checks,'pass_count':sum(x['exists'] for x in checks),'total':len(checks),'result':'PASS' if all(x['exists'] for x in checks) else 'FAIL'}
(ret/'PACKAGE_CHECK.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(out,ensure_ascii=False,indent=2)); sys.exit(0 if out['result']=='PASS' else 1)
