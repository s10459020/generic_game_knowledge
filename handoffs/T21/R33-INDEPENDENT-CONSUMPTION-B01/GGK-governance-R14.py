"""Research-only host broker. SQLite witness MUST be protected independently of blob store.
No production trust provisioning, remote witness, OS permission boundary, or arbitrary-code sandbox.
R13 single-effective-leaf profile only. This is an admission projection, not full research-state migration.
"""
import sys,json,hashlib,sqlite3,pathlib,os,tempfile,copy,importlib.util
P=pathlib.Path(__file__).resolve().parent

def load_module(path):
 s=importlib.util.spec_from_file_location('r13',path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
A=load_module(P/'input'/'GGK-admission-R13.py')
req=A.require; dig=A.digest

def parse(raw):
 def pairs(xs):
  d={}
  for k,v in xs:
   req(k not in d,'duplicate JSON key');d[k]=v
  return d
 x=json.loads(raw,object_pairs_hook=pairs);A.canonical(x);return x

def auth(package):
 req(set(package)=={'checkpoint','manifest','records'},'authority package shape')
 return A.Authority(package['checkpoint'],package['manifest'],package['records'])

def record_map(p):
 return {json.dumps(A.refkey(x['payload']['ref']),separators=(',',':')):dig({k:v for k,v in x['payload'].items() if k!='epoch'}) for x in p['records']}

def ledger_update(p,prior):
 m=p['manifest']['payload'];g=m['grants'];rev=m['revokedKeys'];
 req(all(type(x) is str for x in rev),'revoked issuer shape')
 history=copy.deepcopy(prior or {'refs':{},'retiredRefs':[],'issuerKeys':{},'revokedIssuers':[],'revokedPublicKeys':[],'retiredRoots':[],'activeRefs':[]})
 req(set(history['revokedIssuers'])<=set(rev),'revocation rollback')
 keys=history['issuerKeys']; dead=set(history['revokedPublicKeys'])
 for issuer in rev:dead.update(keys.get(issuer,[]))
 for x in g:
  issuer=x['issuer']; pub=x['publicKey']; req(issuer not in rev and pub not in dead,'revoked grant/key')
  keys[issuer]=sorted(set(keys.get(issuer,[]))|{pub})
 current=record_map(p); old=history['refs']; retired=set(history['retiredRefs'])|(set(history['activeRefs'])-set(current))
 for k,v in current.items():req(k not in retired,'retired Ref replay');req(k not in old or old[k]==v,'exact Ref content changed');old[k]=v
 history.update(activeRefs=sorted(current),retiredRefs=sorted(retired),revokedIssuers=sorted(set(rev)),revokedPublicKeys=sorted(dead));return history

class Broker:
 def __init__(self,objects,witness):
  self.objects=pathlib.Path(objects);self.objects.mkdir(parents=True,exist_ok=True);self.witness=pathlib.Path(witness)
 def db(self):
  # No implicit witness bootstrap on ordinary operations.
  req(self.witness.is_file(),'trusted witness absent')
  db=sqlite3.connect(str(self.witness),timeout=10,isolation_level=None);db.execute('PRAGMA synchronous=FULL');return db
 def put(self,s):
  raw=A.canonical(s);h=hashlib.sha256(raw).hexdigest();dest=self.objects/h
  if dest.exists():req(dest.read_bytes()==raw,'object collision/corruption');return h
  fd,tmp=tempfile.mkstemp(dir=self.objects,prefix='staging-')
  try:
   with os.fdopen(fd,'wb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
   os.replace(tmp,dest);d=os.open(self.objects,os.O_RDONLY);os.fsync(d);os.close(d)
  finally:
   if os.path.exists(tmp):os.unlink(tmp)
  return h
 def get(self,h):
  req(type(h) is str and len(h)==64 and all(c in '0123456789abcdef' for c in h),'object digest shape');p=self.objects/h;req(p.is_file(),'current object missing');b=p.read_bytes();req(hashlib.sha256(b).hexdigest()==h,'current object corrupted');s=parse(b);auth(s['authority']);return s
 def initialize(self,package,expected_root):
  # trusted operator only; exclusive create, no reinitialization on missing object
  req(package['checkpoint']['rootPublicKey']==expected_root,'genesis root mismatch');auth(package);req(package['checkpoint']['epoch']==1,'genesis epoch')
  s={'authority':package,'history':ledger_update(package,None),'admissions':{},'requests':{}}
  h=self.put(s);fd=os.open(self.witness,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600);os.close(fd)
  db=self.db()
  try:
   db.executescript('CREATE TABLE head (slot INTEGER PRIMARY KEY CHECK(slot=1), seq INTEGER NOT NULL, digest TEXT NOT NULL);CREATE TABLE commits(seq INTEGER PRIMARY KEY, digest TEXT NOT NULL, prev TEXT);');db.execute('BEGIN IMMEDIATE');db.execute('INSERT INTO head VALUES(1,0,?)',(h,));db.execute('INSERT INTO commits VALUES(0,?,NULL)',(h,));db.execute('COMMIT')
  finally:db.close()
  return {'seq':0,'digest':h}
 def head(self,db):
  r=db.execute('SELECT seq,digest FROM head WHERE slot=1').fetchone();req(r is not None,'uninitialized witness');last=db.execute('SELECT seq,digest FROM commits ORDER BY seq DESC LIMIT 1').fetchone();req(last==r,'head/commit mismatch');return {'seq':r[0],'digest':r[1]}
 def read(self,command):
  with self.db() as db:
   db.execute('BEGIN');h=self.head(db);s=self.get(h['digest']);op=command['op']
   if op=='head':return h
   req(op=='consume' and set(command)=={'op','demand'},'read operation')
   d=command['demand'];r=s['admissions'].get(dig(d));v=auth(s['authority'])
   if r is None or r['checkpoint']!=v.checkpoint() or not A.same(r['demand'],d):return {'state':'unknown','head':h}
   ok=v.authorize(r['decision'],r['proof'],d,d['target'],d['claim'])
   return {'state':'supported' if ok else 'unknown','head':h}
 def write(self,c,fail=None):
  req(c['op'] in ('admit','rotate'),'unsupported mutation');req(type(c['id']) is str and c['id'],'request id');ch=dig(c)
  db=self.db()
  try:
   db.execute('BEGIN IMMEDIATE');h=self.head(db);s=self.get(h['digest']);r=s['requests'].get(c['id'])
   if r is not None:req(r['requestDigest']==ch,'request id collision');db.execute('ROLLBACK');return {'state':'duplicate','commitSeq':r['seq'],'head':h}
   req(A.same(c['expected'],h),'stale head');v=auth(s['authority'])
   if c['op']=='admit':
    req(set(c)=={'op','id','expected','decision','proof','demand'},'admit shape');d=c['demand'];a=v.authorize(c['decision'],c['proof'],d,d['target'],d['claim']);req(a is not None,'no effective decision');s['admissions'][dig(d)]={'checkpoint':v.checkpoint(),'decision':c['decision'],'proof':c['proof'],'demand':d}
   else:
    req(set(c)=={'op','id','expected','package','transition','oldSignature','newSignature'},'rotate shape');p=c['package'];old=s['authority']['checkpoint'];new=p['checkpoint'];auth(p)
    req(new['epoch']==old['epoch']+1,'epoch not next');t={'previous':h,'old':old,'new':new};req(A.same(c['transition'],t),'transition binding');A.verify(old['rootPublicKey'],t,c['oldSignature'],'ggk-r14-transition');A.verify(new['rootPublicKey'],t,c['newSignature'],'ggk-r14-transition');history=ledger_update(p,s['history']);req(new['rootPublicKey'] not in history['retiredRoots'],'retired root');req(new['rootPublicKey'] not in history['revokedPublicKeys'],'revoked key cannot be root');
    if new['rootPublicKey']!=old['rootPublicKey']:history['retiredRoots']=sorted(set(history['retiredRoots'])|{old['rootPublicKey']})
    s['history']=history;s['authority']=p;s['admissions']={}
   s['requests'][c['id']]={'requestDigest':ch,'seq':h['seq']+1};nh=self.put(s)
   if fail=='before_commit':raise RuntimeError('simulated interruption before witness commit')
   db.execute('INSERT INTO commits VALUES(?,?,?)',(h['seq']+1,nh,h['digest']));db.execute('UPDATE head SET seq=?,digest=? WHERE slot=1',(h['seq']+1,nh));db.execute('COMMIT')
   if fail=='after_commit':raise RuntimeError('simulated response loss after witness commit')
   return {'state':'committed','head':{'seq':h['seq']+1,'digest':nh}}
  finally:db.close()

def main():
 b=Broker(sys.argv[1],sys.argv[2]);c=parse(sys.stdin.buffer.read());op=c['op']
 try:
  # Initialization and authority rotation require trusted operator orchestration; no production IPC ACL here.
  result=b.read(c) if op in ('head','consume') else b.write(c)
  print(json.dumps(result,sort_keys=True))
 except (ValueError,KeyError,TypeError,AttributeError,OSError,sqlite3.Error,RuntimeError) as e:print(json.dumps({'state':'rejected','reason':str(e)}));sys.exit(2)
if __name__=='__main__':main()
