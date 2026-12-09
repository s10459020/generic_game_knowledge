#!/usr/bin/env python3
import argparse,json,re
from pathlib import Path
REQ=['INDEX.json','SOURCE_SHARDS.json','CONVERTER_TABLE.json','SEARCH_RESULTS.json','DIFF.json','REFERENCE_CHAINS.json','WIKI_QUERY.json','GUIDE_RESULT.json','INDEPENDENT_VERIFY.json','PACKAGE_CHECK.json','EXECUTION.json','COLLABORATION.md','LIMITATIONS.md']
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--dir',required=True);a=ap.parse_args();r=Path(a.dir);c=[];v={}
 for n in REQ:c.append({'name':'required:'+n,'passed':(r/n).is_file(),'detail':'exists' if (r/n).is_file() else 'missing'})
 for n in REQ:
  if n.endswith('.json') and (r/n).is_file():
   try:v[n]=json.loads((r/n).read_text(encoding='utf-8-sig'));c.append({'name':'json:'+n,'passed':isinstance(v[n],dict),'detail':'object'})
   except Exception as e:c.append({'name':'json:'+n,'passed':False,'detail':type(e).__name__})
 text='\n'.join(p.read_text(encoding='utf-8-sig',errors='replace') for p in r.rglob('*') if p.is_file())
 c.append({'name':'public:no-private-root','passed':not bool(re.search(r'[A-Za-z]:\\(?:Users|Gamer_Platform|Desktop|Windows)',text,re.I)),'detail':'private roots absent'})
 c.append({'name':'independent:pass','passed':v.get('INDEPENDENT_VERIFY.json',{}).get('status')=='PASS' and v.get('INDEPENDENT_VERIFY.json',{}).get('failed')==0,'detail':f"status={v.get('INDEPENDENT_VERIFY.json',{}).get('status')} failed={v.get('INDEPENDENT_VERIFY.json',{}).get('failed')}"})
 c.append({'name':'index:delivery','passed':v.get('INDEX.json',{}).get('delivery')=='T21 CONVERTER-SEMANTICS-R9','detail':v.get('INDEX.json',{}).get('delivery')})
 p=sum(x['passed'] for x in c);f=len(c)-p;out={'schema':'ggk.t21.converter_semantics_r9.package_check','status':'PASS' if f==0 else 'FAIL','checks':c,'passed':p,'failed':f};print(json.dumps(out,ensure_ascii=False,indent=2));return 0 if f==0 else 1
if __name__=='__main__':raise SystemExit(main())

