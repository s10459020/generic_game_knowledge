import json, pathlib, re, sys
root=pathlib.Path(sys.argv[1]) if len(sys.argv)>1 else pathlib.Path('t20_r13_return'); checks=[]
def c(n,p,d): checks.append({'name':n,'passed':bool(p),'detail':d})
required=['INDEX.json','CHOICE.json','KNOWLEDGE_RESULT.json','SOURCE_EVIDENCE.json','REFERENCE_GRAPH.json','INDEPENDENT_CHECK.json','EXECUTION.json','COLLABORATION.md','LIMITATIONS.md','RESEARCH_LOG.json','RAW_RUN','tools']
for x in required:c('exists:'+x,(root/x).exists(),'required artifact')
def j(n):
    try:return json.loads((root/n).read_text(encoding='utf-8'))
    except Exception as e:c('json:'+n,False,str(e));return {}
i=j('INDEX.json');ch=j('CHOICE.json');k=j('KNOWLEDGE_RESULT.json');s=j('SOURCE_EVIDENCE.json');ind=j('INDEPENDENT_CHECK.json');e=j('EXECUTION.json');log=j('RESEARCH_LOG.json')
c('selection:autonomous',ch.get('selection',{}).get('selected_id')=='terrain_buildability' and ch.get('saved_before_new_derivation') is True,'choice saved before derivation')
c('index:fixed-scope',i.get('source',{}).get('appid')=='780310' and i.get('source',{}).get('buildid')=='22623738','fixed local scope')
c('source:new-members',len(s.get('members',[]))==8 and i.get('coverage',{}).get('new_unique_native_identities')==8,'eight new native identities')
c('knowledge:sufficient-narrow',k.get('answer',{}).get('sufficiency','')=='Sufficient to repair the narrow R12 Guide with explicit terrain and construction boundaries; insufficient for actual placement success, rate, research execution, energy network behavior or complete world feasibility.','sufficiency judgment preserved')
c('knowledge:unknowns',len(k.get('reopened_or_deferred',[]))>=2 and len(k.get('not_claimed',[]))>=6,'reopen conditions and non-claims preserved')
c('independent:pass',ind.get('status')=='PASS' and ind.get('failed')==0,'independent check passed')
c('execution:no-runtime',e.get('runtime_execution') is False and e.get('gameplay') is False and e.get('manual_intervention') is False,'no runtime/gameplay/manual')
c('log:events',len(log.get('events',[]))>=6,'choice/reuse/read/analysis/sufficiency events preserved')
c('raw:present',(root/'RAW_RUN').is_dir() and any((root/'RAW_RUN').iterdir()),'raw outputs preserved')
c('tools:present',(root/'tools').is_dir() and any((root/'tools').iterdir()),'tool sources preserved')
bad=[]
for p in root.rglob('*'):
    if p.is_file():
        x=p.read_text(encoding='utf-8',errors='ignore')
        if re.search(r'(?i)(D:\\\\Gamer_Platform|[A-Z]:\\\\Users\\\\|steamapps\\\\common)',x):bad.append(str(p))
c('privacy:no-private-path',not bad,'no private paths in public package')
passed=sum(x['passed'] for x in checks);failed=len(checks)-passed;out={'schema':'ggk.t20.autonomous_selection_r13.package_check','status':'PASS' if failed==0 else 'FAIL','passed':passed,'failed':failed,'checks':checks,'bad_private_path_files':bad}
(root/'PACKAGE_CHECK.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps(out,ensure_ascii=False,separators=(',',':')));sys.exit(0 if failed==0 else 1)
