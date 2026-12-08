"""GGK receiver repair: local exploration and historical projection workspace.
Not an R3 admission authority; no inferred game effects. Single local writer.
"""
import argparse, base64, hashlib, json, os, tempfile, zipfile
from pathlib import Path, PurePosixPath

VERSION = 'ggk.workspace.receiver.r2'
LIMIT = 2 * 1024 * 1024

def require(ok, message):
    if not ok:
        raise ValueError(message)

def parse_json(text):
    def pairs(items):
        result = {}
        for k, v in items:
            require(k not in result, 'duplicate JSON key')
            result[k] = v
        return result
    def bad(value):
        raise ValueError('invalid JSON constant: ' + value)
    return json.loads(text, object_pairs_hook=pairs, parse_constant=bad)

def load_json(path):
    return parse_json(Path(path).read_text(encoding='utf-8'))

def encoded(value):
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2, allow_nan=False)+'\n').encode('utf-8')

def sha(data):
    return hashlib.sha256(data).hexdigest()

def safe(root, relative):
    require(isinstance(relative, str) and relative and '\\' not in relative and ':' not in relative, 'unsafe path')
    parts = PurePosixPath(relative).parts
    require(not PurePosixPath(relative).is_absolute() and '..' not in parts, 'unsafe path')
    p = root
    for part in parts:
        p = p / part
        require(not p.is_symlink(), 'symlink refused')
    require(p.resolve().is_relative_to(root), 'path escapes root')
    return p

def stamp(p):
    s = p.stat()
    return [s.st_size, s.st_mtime_ns]

def native_name_ok(name):
    return bool(name and '\\' not in name and ':' not in name and not PurePosixPath(name).is_absolute() and '..' not in PurePosixPath(name).parts)

class Workspace:
    def __init__(self, directory):
        self.dir = Path(directory).resolve()
        self.path = self.dir / 'workspace.json'
        self.lock = self.dir / '.writer.lock'

    def change(self, operation, create=False):
        self.dir.mkdir(parents=True, exist_ok=True)
        fd = os.open(self.lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
        tmp = None
        try:
            os.close(fd)
            require(not self.path.is_symlink(), 'workspace symlink refused')
            require(self.path.exists() != create, 'workspace exists' if create else 'workspace missing')
            state = None if create else self.load()
            state, result = operation(state)
            with tempfile.NamedTemporaryFile(dir=self.dir, delete=False) as f:
                tmp = f.name
                f.write(encoded(state)); f.flush(); os.fsync(f.fileno())
            os.replace(tmp, self.path)
            return result
        finally:
            if tmp and os.path.exists(tmp): os.unlink(tmp)
            self.lock.unlink()

    def load(self):
        s = load_json(self.path)
        require(s.get('schema') == VERSION, 'workspace revision mismatch')
        return s

    def init(self, scope, goal, root=None):
        require(scope.strip() and goal.strip(), 'scope and goal required')
        if root is not None:
            root = Path(root).resolve(); require(root.is_dir(), 'authorized directory required')
        s = {'schema': VERSION, 'scope': scope, 'goal': goal, 'source': {'root': str(root) if root else None, 'version': 'unknown'}, 'inventory': [], 'searches': [], 'reads': [], 'history': {}, 'candidates': {}, 'questions': []}
        return self.change(lambda _: (s, {'scope': scope, 'created': True}), create=True)

    def explore(self, prefix='.', limit=2000):
        require(1 <= limit <= 10000, 'invalid limit')
        def op(s):
            require(s['source']['root'], 'no bound native root')
            root = Path(s['source']['root']); base = safe(root, prefix)
            require(base.is_dir(), 'directory required')
            entries, visited, truncated = [], 0, False
            for directory, dirs, files in os.walk(base, followlinks=False):
                dirs[:] = sorted(d for d in dirs if not (Path(directory)/d).is_symlink())
                for name in sorted(files):
                    if visited >= limit: truncated = True; break
                    visited += 1
                    p = Path(directory)/name
                    if p.is_symlink() or not p.is_file(): continue
                    rel = p.relative_to(root).as_posix()
                    entries.append({'path':rel,'stamp':stamp(p),'kind':'zip' if p.suffix.lower()=='.zip' else 'file'})
                if truncated: break
            result={'prefix':prefix,'entries':entries,'visited':visited,'truncated':truncated,'coverage':'bounded directory files; excluded symlinks and unvisited entries not absent'}
            s['inventory'].append(result); return s,result
        return self.change(op)

    def members(self, relative, limit=2000):
        require(1 <= limit <= 100000, 'invalid member limit')
        def op(s):
            require(s['source']['root'], 'no bound native root')
            p=safe(Path(s['source']['root']),relative); entries=[]; counts={}
            with zipfile.ZipFile(p) as z:
                infos=z.infolist()
                for i,x in enumerate(infos[:limit]):
                    counts[x.filename]=counts.get(x.filename,0)+1
                    entries.append({'name':x.filename,'occurrence':counts[x.filename],'index':i,'bytes':x.file_size,'compressed':x.compress_size,'safe_name':native_name_ok(x.filename),'directory':x.is_dir()})
            result={'archive':relative,'stamp':stamp(p),'total_central_entries':len(infos),'entries':entries,'truncated':len(infos)>limit,'coverage':'central directory only; not semantic knowledge'}
            s['inventory'].append(result); return s,result
        return self.change(op)

    def read(self, relative, start=0, length=4096, member=None, occurrence=1):
        require(0<=start<=LIMIT and 0<length<=LIMIT and start+length<=LIMIT and occurrence>=1,'bounded selector rejected')
        def op(s):
            require(s['source']['root'], 'no bound native root')
            p=safe(Path(s['source']['root']),relative); before=stamp(p)
            if member is None:
                require(p.is_file() and start<=before[0], 'invalid file selector')
                with p.open('rb') as f: f.seek(start); raw=f.read(length)
            else:
                require(native_name_ok(member),'unsafe member name')
                with zipfile.ZipFile(p) as z:
                    matches=[x for x in z.infolist() if x.filename==member and not x.is_dir()]
                    require(occurrence<=len(matches),'member occurrence unknown')
                    x=matches[occurrence-1]
                    require(x.file_size<=LIMIT and start<=x.file_size and x.file_size<=max(x.compress_size,1)*1000,'member quota exceeded')
                    with z.open(x) as f: f.read(start); raw=f.read(length)
            require(stamp(p)==before,'source changed during read')
            obs={'path':relative,'stamp':before,'member':member,'occurrence':occurrence,'start':start,'length':len(raw),'sha256':sha(raw),'qualification':'observed bounded bytes, effective semantics unknown'}
            s['reads'].append(obs)
            return s,{**obs,'base64':base64.b64encode(raw).decode('ascii'),'text':raw.decode('utf-8',errors='replace')}
        return self.change(op)

    def search(self, needle):
        require(needle.strip(),'empty search')
        def op(s):
            hits=[]
            for listing in s['inventory']:
                for x in listing['entries']:
                    if needle.casefold() in str(x.get('path',x.get('name',''))).casefold():
                        hits.append({'archive':listing.get('archive'),'entry':x})
            r={'needle':needle,'hits':hits,'coverage':'persisted inventories only; no match is not absence'}
            s['searches'].append(r);return s,r
        return self.change(op)

    def import_history(self, bundle_path, expected_sha):
        raw=Path(bundle_path).read_bytes();require(sha(raw)==expected_sha,'bundle digest mismatch');b=parse_json(raw.decode('utf-8'))
        def op(s):
            require(b['scope']==s['scope'] and b['schema']=='ggk.historical-subset.r1','history scope/schema mismatch')
            require(all(b['asset'].get(k) for k in ('location','revision','digest')),'fixed source required')
            count=0
            for rec in b['records']:
                require(rec['scope']==s['scope'] and rec['schema']=='ggk.record.r3' and rec['status']=='ok' and rec['qualification']=='supported' and rec['evidence'],'qualified historical record required')
                key=rec['id'];item={'record':rec,'asset':b['asset']}
                require(key not in s['candidates'],'candidate identity conflict')
                if key in s['history']: require(s['history'][key]==item,'historical identity conflict')
                else: s['history'][key]=item;count+=1
            return s,{'inserted':count,'qualification':'historical subset only; not new admission'}
        return self.change(op)

    def submit(self, record):
        def op(s):
            require(all(k in record for k in ('id','schema','kind','scope','context','status','qualification','content','inputs','evidence','coverage')),'R3 envelope incomplete')
            require(record['scope']==s['scope'] and record['schema']=='ggk.record.r3','record scope/schema mismatch')
            key=record['id'];require(isinstance(key,str) and key and key not in s['history'],'identity conflict')
            if key in s['candidates']: require(s['candidates'][key]==record,'candidate identity conflict')
            s['candidates'][key]=record;return s,{'id':key,'storage':'candidate only; no admission or semantic validation'}
        return self.change(op)

    def query(self, record_id, field=None):
        def op(s):
            item=s['history'].get(record_id)
            result={'id':record_id,'field':field,'status':'unknown','answer':None,'coverage':'imported historical subset only'}
            if item:
                rec=item['record']; result['evidence']=rec['evidence'];result['asset']=item['asset'];result['qualification']='historical supported declaration, not effective behavior'
                if field is None: result.update(status='supported_declaration',answer=rec['content'])
                elif rec['kind']=='game.property':
                    fields=rec['content'].get('value',{}).get('fields',[])
                    matches=[x for x in fields if x.get('name')==field]
                    if len(matches)==1 and matches[0].get('presence')=='present': result.update(status='supported_declaration',answer=matches[0])
            if result['status']=='unknown': result['demand']={'record_id':record_id,'field':field,'reason':'no qualified matching value in loaded subset'}
            s['questions'].append(result);return s,result
        return self.change(op)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('workspace');p.add_argument('operation',choices=['init','status','explore','members','read','search','import','submit','query']);p.add_argument('arguments',nargs='*');p.add_argument('--root');p.add_argument('--limit',type=int,default=2000);p.add_argument('--start',type=int,default=0);p.add_argument('--length',type=int,default=4096);p.add_argument('--member');p.add_argument('--occurrence',type=int,default=1)
    a=p.parse_args();w=Workspace(a.workspace);x=a.arguments
    if a.operation=='init': r=w.init(*x,root=a.root)
    elif a.operation=='status':
        s=w.load();r={k:s[k] for k in ('schema','scope','goal')};r.update({k:len(s[k]) for k in ('inventory','searches','reads','history','candidates','questions')});r['native_root_bound']=bool(s['source']['root'])
    elif a.operation=='explore':r=w.explore(*x,limit=a.limit)
    elif a.operation=='members':r=w.members(*x,limit=a.limit)
    elif a.operation=='read':r=w.read(*x,start=a.start,length=a.length,member=a.member,occurrence=a.occurrence)
    elif a.operation=='search':r=w.search(*x)
    elif a.operation=='import':r=w.import_history(*x)
    elif a.operation=='submit':r=w.submit(load_json(x[0]))
    else:r=w.query(*x)
    print(encoded(r).decode('utf-8'),end='')
