"""Research-side fixed raw reader. No GUI grammar inference, no network, no execution of content."""
import argparse, base64, hashlib, json, pathlib, re, sys, zipfile
MAX_BYTES=2*1024*1024
MAX_MATCHES=512
class Rejected(Exception):
    def __init__(self, code): self.code=code

def under(p, root): return p == root or root in p.parents

def request(path):
    q=json.loads(pathlib.Path(path).read_text(encoding='utf-8'))
    if set(q)!={'archive','member','occurrence','expected_sha256','expected_size','queries'}: raise Rejected('INVALID_REQUEST_FIELDS')
    if not isinstance(q['archive'],str) or not re.fullmatch(r'[A-Za-z0-9_.-]+\.zip',q['archive']) or q['archive'] in ('.zip','..zip'): raise Rejected('INVALID_ARCHIVE')
    if not isinstance(q['member'],str) or not q['member'] or '\\' in q['member'] or q['member'].startswith('/') or any(x in ('','.','..') for x in q['member'].split('/')): raise Rejected('INVALID_MEMBER')
    if type(q['occurrence']) is not int or q['occurrence']<1: raise Rejected('INVALID_OCCURRENCE')
    if not isinstance(q['expected_sha256'],str) or not re.fullmatch(r'[0-9a-f]{64}',q['expected_sha256']): raise Rejected('INVALID_FINGERPRINT')
    if type(q['expected_size']) is not int or not 0<=q['expected_size']<=MAX_BYTES: raise Rejected('INVALID_SIZE')
    if not isinstance(q['queries'],list) or len(q['queries'])>32: raise Rejected('INVALID_QUERIES')
    for x in q['queries']:
        if not isinstance(x,dict): raise Rejected('INVALID_QUERY')
        if x.get('kind')=='bytes' and set(x)=={'kind','start','end'} and type(x['start']) is int and type(x['end']) is int and 0<=x['start']<=x['end']<=q['expected_size']: continue
        if x.get('kind')=='literal_utf8' and set(x)=={'kind','text','context_bytes'} and isinstance(x['text'],str) and 0<len(x['text'].encode('utf-8'))<=1024 and type(x['context_bytes']) is int and 0<=x['context_bytes']<=4096: continue
        raise Rejected('INVALID_QUERY')
    return q

def private_output(root,repo,folder):
    root=pathlib.Path(root).resolve(strict=True); repo=pathlib.Path(repo).resolve(strict=True); folder=pathlib.Path(folder).resolve(strict=True)
    if not root.is_dir() or not repo.is_dir() or not folder.is_dir(): raise Rejected('INVALID_DIRECTORY')
    if under(folder,root) or under(folder,repo) or any((p/'.git').exists() for p in (folder,*folder.parents)): raise Rejected('UNSAFE_OUTPUT_DIRECTORY')
    return root,folder

def encode(data): return base64.b64encode(data).decode('ascii')

def slice_record(data,s,e):
    return {'start':s,'end':e,'raw_b64':encode(data[s:e])}

def read(root,q):
    archive=(root/'packs'/q['archive']).resolve(strict=True)
    if not under(archive,root) or not archive.is_file(): raise Rejected('INVALID_ARCHIVE_LOCATION')
    with zipfile.ZipFile(archive,'r') as z:
        entries=[(i,x) for i,x in enumerate(z.infolist()) if x.filename==q['member']]
        if not entries: raise Rejected('MEMBER_ABSENT_IN_ARCHIVE')
        if q['occurrence']>len(entries): raise Rejected('OCCURRENCE_ABSENT')
        idx,entry=entries[q['occurrence']-1]
        if entry.is_dir() or entry.flag_bits&1: raise Rejected('UNSUPPORTED_MEMBER')
        if entry.file_size!=q['expected_size'] or entry.file_size>MAX_BYTES: raise Rejected('SOURCE_SIZE_CHANGED')
        with z.open(entry) as f: data=f.read(MAX_BYTES+1)
    if len(data)!=q['expected_size'] or hashlib.sha256(data).hexdigest()!=q['expected_sha256']: raise Rejected('SOURCE_FINGERPRINT_CHANGED')
    try: text=data.decode('utf-8'); encoding='utf-8'
    except UnicodeDecodeError: text=None; encoding='not_utf8'
    results=[]
    for x in q['queries']:
        if x['kind']=='bytes': results.append({'kind':'bytes','status':'observed','slice':slice_record(data,x['start'],x['end'])}); continue
        needle=x['text'].encode('utf-8'); matches=[]; pos=0
        while True:
            start=data.find(needle,pos)
            if start<0: break
            if len(matches)==MAX_MATCHES: raise Rejected('MATCH_LIMIT_EXCEEDED')
            end=start+len(needle); c=x['context_bytes']
            matches.append({'start':start,'end':end,'context':slice_record(data,max(0,start-c),min(len(data),end+c))}); pos=start+1
        results.append({'kind':'literal_utf8','status':'observed' if matches else 'not_found_in_member','matches':matches})
    return {'contract':'ggk-native-read-v1','source':{'archive':q['archive'],'member':q['member'],'occurrence':q['occurrence'],'matching_occurrences':len(entries),'central_index':idx,'size':len(data),'sha256':hashlib.sha256(data).hexdigest()},'payload':{'raw_b64':encode(data),'encoding':encoding,'text':text,'complete_member':True,'semantic_status':'unparsed'},'queries':q['queries'],'results':results}

def main():
    p=argparse.ArgumentParser(); p.add_argument('--game-root',required=True);p.add_argument('--repo-root',required=True);p.add_argument('--private-dir',required=True);p.add_argument('--request',required=True);a=p.parse_args()
    try:
        q=request(a.request); root,out=private_output(a.game_root,a.repo_root,a.private_dir); result=read(root,q)
        with (out/'native.json').open('x',encoding='utf-8',newline='\n') as f: json.dump(result,f,ensure_ascii=False,sort_keys=True,indent=2);f.write('\n')
        print(json.dumps({'status':'ok','artifact':'native.json','scope':'private_only'}));return 0
    except Rejected as e: print(json.dumps({'status':'rejected','code':e.code}));return 2
    except FileExistsError: print('{"status":"rejected","code":"OUTPUT_EXISTS"}');return 2
    except FileNotFoundError: print('{"status":"rejected","code":"INPUT_UNAVAILABLE"}');return 2
    except (OSError,ValueError,KeyError,TypeError,RuntimeError,zipfile.BadZipFile): print('{"status":"rejected","code":"INPUT_OR_READ_ERROR"}');return 2
if __name__=='__main__': sys.exit(main())
