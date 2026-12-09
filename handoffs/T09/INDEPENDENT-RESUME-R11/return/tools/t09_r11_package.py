import json, pathlib, re, sys

root = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path('t09_r11_return')
required = ['INDEX.json','QUESTION_RESULT.json','SOURCE_EVIDENCE.json','VERSION_TEST.json','INDEPENDENT_CHECK.json','EXECUTION.json','COLLABORATION.md','LIMITATIONS.md','RAW_RUN','tools']
checks = []
def check(name, ok, detail): checks.append({'name': name, 'passed': bool(ok), 'detail': detail})
for item in required: check('exists:'+item, (root/item).exists(), 'required return artifact')
def load(name):
    try: return json.loads((root/name).read_text(encoding='utf-8'))
    except Exception as exc: check('json:'+name, False, str(exc)); return {}
idx=load('INDEX.json'); q=load('QUESTION_RESULT.json'); v=load('VERSION_TEST.json'); i=load('INDEPENDENT_CHECK.json'); e=load('EXECUTION.json')
check('question:initial-before-history', q.get('saved_before_historical_verification') is True, 'initial result ordering recorded')
check('question:unknown-not-absent', q.get('final_result',{}).get('status') == 'unknown_not_absent' and q.get('final_result',{}).get('not') == 'global source/game absence', 'no global absence claim')
check('context:same-conversation-disclosed', q.get('context_separation',{}).get('established') is False, 'independent context unavailable and disclosed')
check('framework:404-disclosed', '404' in idx.get('framework',{}).get('note',''), 'full framework compliance not claimed')
check('version:pass', v.get('result',{}).get('status') == 'PASS' and v.get('failed') == 0, 'controlled copy passed')
check('independent:pass', i.get('status') == 'PASS' and i.get('failed') == 0, 'independent native/input check passed')
check('execution:no-runtime', e.get('runtime_execution') is False and e.get('gameplay') is False and e.get('manual_intervention') is False, 'no runtime/gameplay/manual')
check('raw:present', (root/'RAW_RUN').is_dir() and any((root/'RAW_RUN').iterdir()), 'raw command output preserved')
check('tools:present', (root/'tools').is_dir() and any((root/'tools').iterdir()), 'tool sources preserved')
bad=[]
for p in root.rglob('*'):
    if p.is_file():
        s=p.read_text(encoding='utf-8', errors='ignore')
        if re.search(r'(?i)(D:\\Gamer_Platform|[A-Z]:\\Users\\|steamapps\\common)', s): bad.append(str(p))
check('privacy:no-private-path', not bad, 'public package does not expose local private paths')
passed=sum(x['passed'] for x in checks); failed=len(checks)-passed
out={'schema':'ggk.t09.independent_resume_r11.package_check','status':'PASS' if failed==0 else 'FAIL','passed':passed,'failed':failed,'checks':checks,'bad_private_path_files':bad}
(root/'PACKAGE_CHECK.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(out,ensure_ascii=False,separators=(',',':')))
sys.exit(0 if failed==0 else 1)
