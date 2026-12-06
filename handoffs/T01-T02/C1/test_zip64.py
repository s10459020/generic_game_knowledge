"""Targeted synthetic regression for C1-R2. No game data."""
import base64, hashlib, json, pathlib, struct, subprocess, sys, tempfile, warnings, zipfile
import read_native as reader, verify_native as verifier
HERE=pathlib.Path(__file__).resolve().parent
raw=b'navigation\r\ngui_path=synthetic\n'+b'x'*180
results=[]
def check(name,condition):
    assert condition,name
    results.append(name); print('PASS',name,flush=True)
def rejected(name,p,code):
    try: verifier.direct(p,'unit',1,len(raw))
    except verifier.Reject as e: check(name,str(e)==code)
    else: raise AssertionError(name)
with tempfile.TemporaryDirectory(prefix='ggk-zip64-') as d:
    d=pathlib.Path(d);root=d/'game';packs=root/'packs';packs.mkdir(parents=True);repo=d/'repo';repo.mkdir();out=d/'out';out.mkdir();consume=d/'consume';consume.mkdir()
    def make(p,mode=zipfile.ZIP_DEFLATED,limit=None,dup=False,count=0):
        old=zipfile.ZIP64_LIMIT
        if limit is not None: zipfile.ZIP64_LIMIT=limit
        try:
            with warnings.catch_warnings():
                warnings.simplefilter('ignore',UserWarning)
                with zipfile.ZipFile(p,'w',compression=mode,allowZip64=True) as z:
                    for i in range(count): z.writestr(f'other{i}',b'')
                    z.writestr('unit',raw)
                    if dup: z.writestr('unit',b'other')
        finally: zipfile.ZIP64_LIMIT=old
    def match(p,idx=0,count=1,occ=1,data=raw):
        a=verifier.direct(p,'unit',occ,len(data))
        return a==(data,idx,count)
    p=packs/'standard.zip';make(p,zipfile.ZIP_STORED,dup=True)
    check('standard ZIP stored first occurrence',match(p,count=2))
    check('standard ZIP duplicate second occurrence',match(p,idx=1,count=2,occ=2,data=b'other'))
    p=packs/'zip64.zip';make(p,limit=100,dup=True)
    check('ZIP64 extra sizes and central offsets',match(p,count=2))
    check('ZIP64 duplicate second occurrence',match(p,idx=1,count=2,occ=2,data=b'other'))
    q={'archive':p.name,'member':'unit','occurrence':1,'expected_size':len(raw),'expected_sha256':hashlib.sha256(raw).hexdigest(),'queries':[{'kind':'bytes','start':0,'end':len(raw)},{'kind':'literal_utf8','text':'gui_path','context_bytes':10}]}
    check('ZIP64 independent expected equals unchanged reader',verifier.expected(root,q)==reader.read(root,q))
    original=p.read_bytes(); e=original.rfind(b'PK\x05\x06');loc=e-20
    check('fixture has ZIP64 EOCD locator',original[loc:loc+4]==b'PK\x06\x07')
    bad=packs/'bad.zip'; b=bytearray(original);b[loc:loc+4]=b'BAD!';struct.pack_into('<I',b,e+16,0xffffffff);bad.write_bytes(b);rejected('missing locator rejected',bad,'ZIP64_LOCATOR_MISSING')
    b=bytearray(original);struct.pack_into('<I',b,loc+16,2);bad.write_bytes(b);rejected('multi disk locator rejected',bad,'MULTIDISK_UNSUPPORTED')
    b=bytearray(original);struct.pack_into('<H',b,e+10,3);bad.write_bytes(b);rejected('contradictory counts rejected',bad,'ZIP64_EOCD_MISMATCH')
    p2=packs/'count.zip';make(p2,zipfile.ZIP_STORED,count=65535)
    check('real ZIP64 entry count 65536',match(p2,idx=65535))
    # Sparse archive with real >4 GiB offsets. No large content allocation.
    p3=packs/'offset.zip'
    with p3.open('wb') as f:f.seek(2**32+8);f.write(b'\0')
    with zipfile.ZipFile(p3,'a',compression=zipfile.ZIP_DEFLATED) as z:z.writestr('unit',raw)
    check('real ZIP64 central/local offsets >4GiB',match(p3))
    req=d/'request.json';req.write_text(json.dumps(q))
    args=['--game-root',str(root),'--repo-root',str(repo),'--private-dir',str(out),'--run-id','synthetic-r2','--request',str(req)]
    r=subprocess.run([sys.executable,str(HERE/'run_bundle.py'),*args],capture_output=True,text=True)
    print(r.stdout,flush=True); check('unchanged runner six stages and repeat',r.returncode==0 and json.loads(r.stdout)['repeat_equal'])
    c=subprocess.run([sys.executable,str(HERE/'consume_bundle.py'),'--bundle',str(out/'synthetic-r2/exchange.zip'),'--private-dir',str(consume),'--start','0','--end',str(len(raw))],capture_output=True,text=True)
    print(c.stdout,flush=True);check('unchanged consumer',c.returncode==0)
    actual=json.loads((consume/'consumed.json').read_text())
    check('consumed bytes equal original fixture',base64.b64decode(actual['raw_b64'])==raw and actual['start']==0 and actual['end']==len(raw))
    result={'scope':'synthetic only; no real archive','passed':len(results),'cases':results,'runner':json.loads(r.stdout),'consumer':json.loads(c.stdout)}
    (HERE/'test-results.json').write_text(json.dumps(result,indent=2)+'\n')
