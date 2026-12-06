"""Independent original-byte verifier for single-disk ZIP and ZIP64 (stored/deflate).
No import from reader, no zipfile, no shared parser; unsupported ZIP variants fail closed.
Private expected output is frozen before reader run. No game content to stdout.
"""
import argparse, base64, binascii, hashlib, json, pathlib, struct, sys, zlib
LIMIT=2*1024*1024
class Reject(Exception):
    def __init__(self, code, details=None):
        super().__init__(code)
        self.details=details


def take(f,n):
    b=f.read(n)
    if len(b)!=n: raise Reject('TRUNCATED_ZIP')
    return b

def central_directory(f,total,tail,tail_len,pos):
    _,disk,cd_disk,n_disk,n,size,off,_=struct.unpack('<4s4H2IH',tail[pos:pos+22])
    eocd=total-tail_len+pos
    fields={'disk':disk,'cd_disk':cd_disk,'n_disk':n_disk,'n':n,'size':size,'off':off}
    sentinel=disk==65535 or cd_disk==65535 or n_disk==65535 or n==65535 or size==0xffffffff or off==0xffffffff
    locator=None
    if eocd>=20:
        f.seek(eocd-20); loc=take(f,20)
        if loc[:4]==b'PK\x06\x07': locator=struct.unpack('<4sIQI',loc)
    if locator is None:
        if sentinel: raise Reject('ZIP64_LOCATOR_MISSING',fields)
        if disk or cd_disk or n_disk!=n: raise Reject('MULTIDISK_UNSUPPORTED',fields)
        bound=eocd
    else:
        _,loc_disk,zoff,disks=locator
        if loc_disk or disks!=1: raise Reject('MULTIDISK_UNSUPPORTED',dict(fields,locator_disk=loc_disk,total_disks=disks))
        if zoff+56>eocd-20: raise Reject('INVALID_ZIP64_RECORD_OFFSET',fields)
        f.seek(zoff)
        sig,rsize,_,_,zd,zcd,zn_disk,zn,zsize,zcd_off=struct.unpack('<4sQ2H2I4Q',take(f,56))
        if sig!=b'PK\x06\x06' or rsize<44 or zoff+12+rsize!=eocd-20: raise Reject('INVALID_ZIP64_RECORD',fields)
        if zd or zcd or zn_disk!=zn: raise Reject('MULTIDISK_UNSUPPORTED',dict(fields,zip64_disk=zd,zip64_cd_disk=zcd,zip64_n_disk=zn_disk,zip64_n=zn))
        for old,new,marker in zip((disk,cd_disk,n_disk,n,size,off),(zd,zcd,zn_disk,zn,zsize,zcd_off),(65535,65535,65535,65535,0xffffffff,0xffffffff)):
            if old!=marker and old!=new: raise Reject('ZIP64_EOCD_MISMATCH',fields)
        n,size,off,bound=zn,zsize,zcd_off,zoff
    if off+size>bound or n>size//46: raise Reject('INVALID_CENTRAL_DIRECTORY',fields)
    return n,size,off

def resolve_entry_zip64(extra,us,cs,local,ds):
    values=[us,cs,local,ds]; markers=[0xffffffff,0xffffffff,0xffffffff,65535]; widths=[8,8,8,4]
    if not any(v==m for v,m in zip(values,markers)): return values
    i=0; payload=None
    while i<len(extra):
        if i+4>len(extra): raise Reject('INVALID_ZIP64_EXTRA')
        tag,length=struct.unpack_from('<HH',extra,i);i+=4
        if i+length>len(extra): raise Reject('INVALID_ZIP64_EXTRA')
        if tag==1:
            if payload is not None: raise Reject('DUPLICATE_ZIP64_EXTRA')
            payload=extra[i:i+length]
        i+=length
    if payload is None: raise Reject('ZIP64_EXTRA_MISSING')
    i=0
    for j,(marker,width) in enumerate(zip(markers,widths)):
        if values[j]==marker:
            if i+width>len(payload): raise Reject('INVALID_ZIP64_EXTRA')
            values[j]=int.from_bytes(payload[i:i+width],'little');i+=width
    return values

def direct(archive,member,occurrence,expected_size):
    with archive.open('rb') as f:
        f.seek(0,2); total=f.tell(); tail_len=min(total,65557); f.seek(total-tail_len); tail=take(f,tail_len)
        pos=tail.rfind(b'PK\x05\x06')
        while pos>=0 and (len(tail)-pos<22 or pos+22+int.from_bytes(tail[pos+20:pos+22],'little')!=len(tail)): pos=tail.rfind(b'PK\x05\x06',0,pos)
        if pos<0: raise Reject('NO_EOCD')
        n,size,off=central_directory(f,total,tail,tail_len,pos)
        f.seek(off); found=[]
        for idx in range(n):
            hdr=struct.unpack('<4s6H3I5H2I',take(f,46))
            sig,_,_,flags,method,_,_,crc,cs,us,nlen,xlen,clen,ds,_,_,local=hdr
            if sig!=b'PK\x01\x02': raise Reject('INVALID_CENTRAL_ENTRY')
            name=take(f,nlen); extra=take(f,xlen);take(f,clen)
            if f.tell()>off+size: raise Reject('INVALID_CENTRAL_DIRECTORY')
            us,cs,local,ds=resolve_entry_zip64(extra,us,cs,local,ds)
            if ds: raise Reject('MULTIDISK_UNSUPPORTED',{'entry_index':idx,'entry_disk':ds})
            if name.decode('utf-8' if flags&2048 else 'cp437')==member: found.append((idx,name,flags,method,crc,cs,us,local))
        if not found: raise Reject('MEMBER_ABSENT_IN_ARCHIVE')
        if not 1<=occurrence<=len(found): raise Reject('OCCURRENCE_ABSENT')
        idx,name,flags,method,crc,cs,us,local=found[occurrence-1]
        if flags&1 or method not in (0,8): raise Reject('UNSUPPORTED_MEMBER')
        if us!=expected_size or us>LIMIT or cs>LIMIT+65536: raise Reject('SIZE_LIMIT_OR_CHANGE')
        if local+30>off: raise Reject('BAD_LOCAL_OFFSET')
        f.seek(local); h=struct.unpack('<4s5H3I2H',take(f,30)); sig,_,lf,lm,_,_,lc,lcs,lus,nl,xl=h
        if sig!=b'PK\x03\x04' or lf!=flags or lm!=method or take(f,nl)!=name: raise Reject('LOCAL_HEADER_MISMATCH')
        take(f,xl)
        if f.tell()+cs>off: raise Reject('BAD_COMPRESSED_RANGE')
        compressed=take(f,cs)
        if method==0: raw=compressed
        else:
            dz=zlib.decompressobj(-15);raw=dz.decompress(compressed,LIMIT+1)
            if not dz.eof or dz.unconsumed_tail or dz.unused_data: raise Reject('INCOMPLETE_OR_OVERSIZE_DEFLATE')
        if len(raw)!=us or binascii.crc32(raw)&0xffffffff!=crc: raise Reject('CRC_OR_SIZE_MISMATCH')
        return raw,idx,len(found)

def expected(root,q):
    archive=q['archive']; member=q['member']; occ=q['occurrence']; size=q['expected_size']
    if not isinstance(archive,str) or not archive.endswith('.zip') or any(x in archive for x in ('/','\\',':')): raise Reject('INVALID_ARCHIVE')
    if type(occ) is not int or occ<1 or type(size) is not int or not 0<=size<=LIMIT: raise Reject('INVALID_REQUEST')
    p=(root/'packs'/archive).resolve(strict=True)
    if root not in p.parents: raise Reject('INVALID_ARCHIVE_LOCATION')
    raw,idx,count=direct(p,member,occ,size); digest=hashlib.sha256(raw).hexdigest()
    if digest!=q['expected_sha256']: raise Reject('SOURCE_FINGERPRINT_CHANGED')
    b64=lambda b:base64.b64encode(b).decode('ascii')
    def span(a,b):return {'start':a,'end':b,'raw_b64':b64(raw[a:b])}
    try: text=raw.decode('utf-8'); enc='utf-8'
    except UnicodeDecodeError:text=None;enc='not_utf8'
    results=[]
    if not isinstance(q['queries'],list) or len(q['queries'])>32: raise Reject('INVALID_QUERIES')
    for x in q['queries']:
        if x['kind']=='bytes':
            a,b=x['start'],x['end']
            if type(a) is not int or type(b) is not int or not 0<=a<=b<=len(raw): raise Reject('INVALID_QUERY')
            results.append({'kind':'bytes','status':'observed','slice':span(a,b)})
        elif x['kind']=='literal_utf8':
            n=x['text'].encode('utf-8');c=x['context_bytes']
            if not 0<len(n)<=1024 or type(c) is not int or not 0<=c<=4096: raise Reject('INVALID_QUERY')
            m=[]
            for a in range(len(raw)-len(n)+1):
                if raw[a:a+len(n)]==n:
                    if len(m)==512: raise Reject('MATCH_LIMIT_EXCEEDED')
                    b=a+len(n);m.append({'start':a,'end':b,'context':span(max(0,a-c),min(len(raw),b+c))})
            results.append({'kind':'literal_utf8','status':'observed' if m else 'not_found_in_member','matches':m})
        else: raise Reject('INVALID_QUERY')
    return {'contract':'ggk-native-read-v1','source':{'archive':archive,'member':member,'occurrence':occ,'matching_occurrences':count,'central_index':idx,'size':len(raw),'sha256':digest},'payload':{'raw_b64':b64(raw),'encoding':enc,'text':text,'complete_member':True,'semantic_status':'unparsed'},'queries':q['queries'],'results':results}

def main():
    p=argparse.ArgumentParser();p.add_argument('mode',choices=['freeze','compare']);p.add_argument('--game-root',required=True);p.add_argument('--repo-root',required=True);p.add_argument('--private-dir',required=True);p.add_argument('--request',required=True);a=p.parse_args()
    try:
        root=pathlib.Path(a.game_root).resolve(strict=True);repo=pathlib.Path(a.repo_root).resolve(strict=True);out=pathlib.Path(a.private_dir).resolve(strict=True)
        if not all(x.is_dir() for x in (root,repo,out)) or any(x==out or x in out.parents for x in (root,repo)) or any((x/'.git').exists() for x in (out,*out.parents)): raise Reject('UNSAFE_OUTPUT_DIRECTORY')
        q=json.loads(pathlib.Path(a.request).read_text(encoding='utf-8'))
        exp=expected(root,q)
        if a.mode=='freeze':
            with (out/'expected.json').open('x',encoding='utf-8') as f: json.dump(exp,f,ensure_ascii=False,sort_keys=True,indent=2);f.write('\n')
            print('{"status":"ok","stage":"freeze","scope":"private_only"}');return 0
        # Verify against freshly read original AND frozen independent expectation.
        frozen=json.loads((out/'expected.json').read_text(encoding='utf-8')); got=json.loads((out/'native.json').read_text(encoding='utf-8'))
        checks={'frozen_matches_original':frozen==exp,'reader_matches_original':got==exp,'reader_matches_frozen':got==frozen}
        print(json.dumps({'status':'ok' if all(checks.values()) else 'mismatch','checks':checks}));return 0 if all(checks.values()) else 3
    except Reject as e:
        result={'status':'rejected','code':str(e)}
        if e.details is not None: result['details']=e.details
        print(json.dumps(result));return 2
    except (OSError,ValueError,KeyError,TypeError,struct.error,zlib.error):print('{"status":"rejected","code":"INPUT_OR_READ_ERROR"}');return 2
if __name__=='__main__':sys.exit(main())
