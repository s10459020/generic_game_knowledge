import hashlib, json, os, subprocess, sys, tempfile, unittest
from pathlib import Path
RECEIVER=Path(__file__).resolve().parent.parent/'receiver-r2'
sys.path.insert(0, str(RECEIVER))
from workspace_r2 import Workspace
from manifest_sync import sync, resolve, refkey
BUNDLE=RECEIVER/'historical-subset.json'
class SyncTests(unittest.TestCase):
    def test_real_subset_roundtrip_and_conflict(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp); repo=root/'repo'; repo.mkdir(); env={**os.environ,'GIT_AUTHOR_NAME':'test','GIT_AUTHOR_EMAIL':'test@example.invalid','GIT_COMMITTER_NAME':'test','GIT_COMMITTER_EMAIL':'test@example.invalid'}
            def git(*a):return subprocess.check_output(['git','-C',str(repo),*a],env=env,stderr=subprocess.DEVNULL).decode().strip()
            def commit(name,data):
                (repo/name).write_bytes(data);git('add',name);git('commit','-m',name);return git('rev-parse','HEAD'),git('rev-parse','HEAD:'+name)
            git('init','-q'); bundle=json.loads(BUNDLE.read_text()); raw=BUNDLE.read_bytes(); c,b=commit('projection.json',raw)
            d={'domain':'game','status':'accepted_bounded_native_declaration','digest':b,'location':{'path':'projection.json','ref':c,'selector':'records'},'count':2}
            m={'scope':'riftbreaker','knowledgeRevision':'test-subset-fixture','datasets':[d]}; mc,mb=commit('manifest.json',json.dumps(m).encode())
            idx={'manifest':{'scope':'riftbreaker','revision':m['knowledgeRevision'],'path':'manifest.json','commit':mc,'blob':mb},'assets':[{'id':0,'path':'projection.json','commit':c,'blob':b}],'datasets':[{'i':0,'asset':0,'domain':'game','status':d['status'],'selectors':['records'],'recordCount':2}],'legacyMap':{},'activeRecords':[{'scope':r['scope'],'id':r['id'],'revision':r['context']['knowledgeRevision']} for r in bundle['records']],'counts':{'supported':2}}
            w=Workspace(root/'ws'); w.init('riftbreaker','test actual subset')
            self.assertEqual(sync(w,repo,idx,{'fixture':True})['inserted'],2)
            self.assertEqual(sync(Workspace(root/'ws'),repo,idx,{'fixture':True})['inserted'],0)
            result=json.loads(subprocess.check_output([sys.executable,str(RECEIVER/'workspace_r2.py'),str(root/'ws'),'query',bundle['records'][1]['id'],'steel']))
            self.assertEqual(result['answer']['entries'][0]['value']['numeric'],'20')
            self.assertEqual(len(Workspace(root/'ws').load()['questions']),1)
            r=bundle['records'][0]; self.assertEqual(w.query(r['id'],'carbonium')['answer']['entries'][0]['value']['numeric'],'50')
            self.assertEqual(resolve(repo,idx,*refkey(r))['record'],r)
            before=w.path.read_bytes(); bad=json.loads(json.dumps(idx));bad['assets'][0]['blob']='0'*40
            with self.assertRaises(ValueError):sync(w,repo,bad,{'fixture':True})
            self.assertEqual(w.path.read_bytes(),before)
            self.assertEqual(resolve(repo,idx,'riftbreaker',r['id'],'wrong')['status'],'unknown')
if __name__=='__main__':unittest.main(verbosity=2)
