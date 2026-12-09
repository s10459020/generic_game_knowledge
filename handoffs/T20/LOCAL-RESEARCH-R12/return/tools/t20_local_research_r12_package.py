import json, pathlib, re, sys
root=pathlib.Path(sys.argv[1]) if len(sys.argv)>1 else pathlib.Path('t20_r12_return')
required=['INDEX.json','KNOWLEDGE_RESULT.json','SOURCE_EVIDENCE.json','REFERENCE_GRAPH.json','INDEPENDENT_CHECK.json','EXECUTION.json','COLLABORATION.md','LIMITATIONS.md','RESEARCH_LOG.json','RAW_RUN','tools']
checks=[]
def check(name,ok,detail): checks.append({'name':name,'passed':bool(ok),'detail':detail})
for x in required: check('exists:'+x,(root/x).exists(),'required return artifact')
def load(name):
    try:return json.loads((root/name).read_text(encoding='utf-8'))
    except Exception as e: check('json:'+name,False,str(e));return {}
idx=load('INDEX.json');kr=load('KNOWLEDGE_RESULT.json');src=load('SOURCE_EVIDENCE.json');ind=load('INDEPENDENT_CHECK.json');exe=load('EXECUTION.json');log=load('RESEARCH_LOG.json')
check('index:scope',idx.get('source',{}).get('scope')=='riftbreaker' and idx.get('source',{}).get('buildid')=='22623738','fixed scope/snapshot')
check('knowledge:bounded',kr.get('schema','').endswith('knowledge_result') and len(kr.get('claims',[]))>=5,'coherent knowledge increment')
check('source:members',len(src.get('members',[]))==8,'eight bounded native members')
check('source:prior-reuse',src.get('reused_prior',{}).get('return_commit')=='0533c6d51031b8182ed5e24d92106ceb8c4cba88','prior R10 evidence reuse recorded')
check('independent:pass',ind.get('status')=='PASS' and ind.get('failed')==0,'independent check passed')
check('execution:no-runtime',exe.get('runtime_execution') is False and exe.get('gameplay') is False and exe.get('manual_intervention') is False,'no runtime/gameplay/manual')
check('log:events',len(log.get('events',[]))>=7,'execution/read-set events preserved')
check('raw:present',(root/'RAW_RUN').is_dir() and any((root/'RAW_RUN').iterdir()),'raw outputs present')
check('tools:present',(root/'tools').is_dir() and any((root/'tools').iterdir()),'tool sources present')
bad=[]
for p in root.rglob('*'):
    if p.is_file():
        s=p.read_text(encoding='utf-8',errors='ignore')
        if re.search(r'(?i)(D:\\\\Gamer_Platform|[A-Z]:\\\\Users\\\\|steamapps\\\\common)',s):bad.append(str(p))
check('privacy:no-private-path',not bad,'no local private paths in public package')
passed=sum(c['passed'] for c in checks);failed=len(checks)-passed
out={'schema':'ggk.t20.local_research_r12.package_check','status':'PASS' if failed==0 else 'FAIL','passed':passed,'failed':failed,'checks':checks,'bad_private_path_files':bad}
(root/'PACKAGE_CHECK.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(out,ensure_ascii=False,separators=(',',':')))
sys.exit(0 if failed==0 else 1)
