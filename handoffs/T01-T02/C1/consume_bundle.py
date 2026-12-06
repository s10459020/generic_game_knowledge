"""Research-side consumer for an already-authorized private exchange ZIP.
Checks transport and exact private payload; does not claim original-source truth from a self-contained package.
"""
import argparse,base64,hashlib,json,pathlib,sys,zipfile
HERE=pathlib.Path(__file__).resolve().parent
SCRIPTS=('read_native.py','verify_native.py','run_bundle.py','consume_bundle.py')
FILES=('request.json','native.json','expected.json','rerun/native.json','rerun/expected.json','execution.json')
MAX_ITEM=32*1024*1024;MAX_TOTAL=100*1024*1024
class Reject(Exception):pass

def consume(path):
    with zipfile.ZipFile(path,'r') as z:
        info=z.infolist();names=[i.filename for i in info]
        if len(names)!=len(FILES)+1 or set(names)!=set((*FILES,'manifest.json')):raise Reject('WRONG_PACKAGE_MEMBERS')
        if any(i.file_size>MAX_ITEM or i.flag_bits&1 for i in info) or sum(i.file_size for i in info)>MAX_TOTAL:raise Reject('PACKAGE_LIMIT')
        data={i.filename:z.read(i) for i in info}
    m=json.loads(data['manifest.json'])
    if m.get('contract')!='ggk-native-private-exchange-v1' or set(m.get('files',{}))!=set(FILES) or set(m.get('candidate_scripts',{}))!=set(SCRIPTS):raise Reject('WRONG_CONTRACT')
    for s in SCRIPTS:
        if hashlib.sha256((HERE/s).read_bytes()).hexdigest()!=m['candidate_scripts'][s]:raise Reject('CANDIDATE_VERSION_MISMATCH')
    for n in FILES:
        if m['files'][n]!={'bytes':len(data[n]),'sha256':hashlib.sha256(data[n]).hexdigest()}:raise Reject('PACKAGE_DIGEST_MISMATCH')
    q=json.loads(data['request.json']);n=json.loads(data['native.json']);e=json.loads(data['expected.json']);rn=json.loads(data['rerun/native.json']);re=json.loads(data['rerun/expected.json'])
    if not n==e==rn==re:raise Reject('PRIVATE_EXPECTATION_MISMATCH')
    if n.get('contract')!='ggk-native-read-v1' or n['queries']!=q['queries']:raise Reject('WRONG_QUERY')
    src=n['source'];pay=n['payload'];raw=base64.b64decode(pay['raw_b64'],validate=True)
    if any(src[k]!=q[k] for k in ('archive','member','occurrence')) or not (len(raw)==src['size']==q['expected_size']) or not (hashlib.sha256(raw).hexdigest()==src['sha256']==q['expected_sha256']):raise Reject('SOURCE_IDENTITY_MISMATCH')
    if pay['complete_member'] is not True or pay['semantic_status']!='unparsed':raise Reject('WRONG_PAYLOAD_STATUS')
    try: text=raw.decode('utf-8');enc='utf-8'
    except UnicodeDecodeError:text=None;enc='not_utf8'
    if (pay['text'],pay['encoding'])!=(text,enc):raise Reject('TEXT_BYTES_MISMATCH')
    log=json.loads(data['execution.json']);stages=log.get('stages',[]);want=[f'{a}_{b}' for a in ('first','repeat') for b in ('freeze','read','compare')]
    if [x['stage'] for x in stages]!=want or not log.get('repeat_equal') or any(x['exit_code']!=0 or base64.b64decode(x['stderr_b64'],validate=True) for x in stages):raise Reject('INVALID_EXECUTION_LOG')
    for x in stages:
        o=json.loads(base64.b64decode(x['stdout_b64'],validate=True))
        if o.get('status')!='ok':raise Reject('INVALID_EXECUTION_LOG')
        if x['stage'].endswith('_compare') and (set(o.get('checks',{}))!={'frozen_matches_original','reader_matches_original','reader_matches_frozen'} or not all(v is True for v in o['checks'].values())):raise Reject('INVALID_EXECUTION_LOG')
    return n,raw

def main():
    p=argparse.ArgumentParser();p.add_argument('--bundle',required=True);p.add_argument('--private-dir',required=True);p.add_argument('--start',required=True,type=int);p.add_argument('--end',required=True,type=int);a=p.parse_args()
    try:
        out=pathlib.Path(a.private_dir).resolve(strict=True)
        if not out.is_dir() or any((x/'.git').exists() for x in (out,*out.parents)):raise Reject('UNSAFE_OUTPUT_DIRECTORY')
        # Authorized private location is an external precondition; path checks are not ACL attestation.
        n,raw=consume(pathlib.Path(a.bundle));s,e=a.start,a.end
        if not 0<=s<=e<=len(raw):raise Reject('INVALID_BYTE_RANGE')
        selected=raw[s:e]
        try: txt=selected.decode('utf-8')
        except UnicodeDecodeError:txt=None
        result={'source':n['source'],'start':s,'end':e,'raw_b64':base64.b64encode(selected).decode(),'text':txt,'semantic_status':'unparsed','evidence_status':'package_integrity_checked_not_independent_original_access'}
        with (out/'consumed.json').open('x',encoding='utf-8') as f:json.dump(result,f,ensure_ascii=False,sort_keys=True,indent=2);f.write('\n')
        print('{"status":"ok","artifact":"consumed.json","scope":"private_only"}');return 0
    except Reject as e:print(json.dumps({'status':'rejected','code':str(e)}));return 2
    except (OSError,ValueError,KeyError,TypeError,zipfile.BadZipFile):print('{"status":"rejected","code":"PACKAGE_OR_READ_ERROR"}');return 2
if __name__=='__main__':sys.exit(main())
