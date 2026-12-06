"""Fixed execution runner. Private package only; no network or automatic upload."""
import argparse, base64, hashlib, json, pathlib, re, subprocess, sys, zipfile
HERE=pathlib.Path(__file__).resolve().parent
SCRIPTS=('read_native.py','verify_native.py','run_bundle.py','consume_bundle.py')
FILES=('request.json','native.json','expected.json','rerun/native.json','rerun/expected.json','execution.json')
def write_json(path,obj):
    with path.open('x',encoding='utf-8',newline='\n') as f:json.dump(obj,f,ensure_ascii=False,sort_keys=True,indent=2);f.write('\n')
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def safe(p,root,repo):
    return p not in (root,repo) and root not in p.parents and repo not in p.parents and not any((x/'.git').exists() for x in (p,*p.parents))
def main():
    p=argparse.ArgumentParser();p.add_argument('--game-root',required=True);p.add_argument('--repo-root',required=True);p.add_argument('--private-dir',required=True);p.add_argument('--run-id',required=True);p.add_argument('--request',required=True);a=p.parse_args()
    stage='setup';logs=[];run=None
    try:
        root=pathlib.Path(a.game_root).resolve(strict=True);repo=pathlib.Path(a.repo_root).resolve(strict=True);parent=pathlib.Path(a.private_dir).resolve(strict=True)
        if not all(x.is_dir() for x in (root,repo,parent)) or not safe(parent,root,repo):raise ValueError('unsafe directory')
        if not re.fullmatch(r'[A-Za-z0-9_-]{1,64}',a.run_id):raise ValueError('bad run id')
        target=parent/a.run_id;target.mkdir(mode=0o700);run=target
        (run/'rerun').mkdir(mode=0o700)
        original=pathlib.Path(a.request).read_bytes()
        if len(original)>65536:raise ValueError('request too large')
        (run/'request.json').write_bytes(original)
        for prefix,output in [('first',run),('repeat',run/'rerun')]:
            common=['--game-root',str(root),'--repo-root',str(repo),'--private-dir',str(output),'--request',str(run/'request.json')]
            for name,script,extra in [('freeze','verify_native.py',['freeze']),('read','read_native.py',[]),('compare','verify_native.py',['compare'])]:
                stage=f'{prefix}_{name}';argv=[sys.executable,str(HERE/script),*extra,*common]
                try:
                    proc=subprocess.run(argv,capture_output=True,timeout=120)
                    rc=proc.returncode;stdout=proc.stdout;stderr=proc.stderr
                except subprocess.TimeoutExpired as e:rc=124;stdout=e.stdout or b'';stderr=e.stderr or b''
                logs.append({'stage':stage,'argv':argv,'exit_code':rc,'stdout_b64':base64.b64encode(stdout).decode(),'stderr_b64':base64.b64encode(stderr).decode()})
                # Preserve the actual result as well as reject unexpected outputs.
                if rc!=0 or stderr:raise RuntimeError('stage failed')
                parsed=json.loads(stdout.decode('utf-8'))
                if parsed.get('status')!='ok':raise RuntimeError('unexpected stage output')
                if name=='compare' and (set(parsed.get('checks',{}))!={'frozen_matches_original','reader_matches_original','reader_matches_frozen'} or not all(x is True for x in parsed['checks'].values())):raise RuntimeError('comparison failed')
        stage='repeat_consistency'
        n=json.loads((run/'native.json').read_text(encoding='utf-8'));r=json.loads((run/'rerun/native.json').read_text(encoding='utf-8'))
        e=json.loads((run/'expected.json').read_text(encoding='utf-8'));rexp=json.loads((run/'rerun/expected.json').read_text(encoding='utf-8'))
        if not n==r==e==rexp:raise RuntimeError('repeat mismatch')
        write_json(run/'execution.json',{'stages':logs,'repeat_equal':True,'source_version_note':'fingerprint pin checked; actual installed BuildID not measured by this tool'})
        stage='private_pack';manifest={'contract':'ggk-native-private-exchange-v1','candidate_scripts':{s:digest(HERE/s) for s in SCRIPTS},'files':{s:{'bytes':(run/s).stat().st_size,'sha256':digest(run/s)} for s in FILES}}
        write_json(run/'manifest.json',manifest)
        with zipfile.ZipFile(run/'exchange.zip','x',compression=zipfile.ZIP_DEFLATED) as z:
            for name in (*FILES,'manifest.json'):z.write(run/name,name)
        print(json.dumps({'status':'ok','stage':'private_pack','completed_stages':[x['stage'] for x in logs],'repeat_equal':True,'scope':'private_only','artifact':'exchange.zip'}));return 0
    except Exception as e:
        # No private input paths or literal content in stdout. Keep exact subprocess outputs locally.
        if run is not None:
            try:write_json(run/'failure.json',{'stage':stage,'exception_type':type(e).__name__,'stages':logs})
            except OSError:pass
        print(json.dumps({'status':'rejected','stage':stage,'exception_type':type(e).__name__,'completed_stages':[x['stage'] for x in logs if x['exit_code']==0]}));return 2
if __name__=='__main__':sys.exit(main())
