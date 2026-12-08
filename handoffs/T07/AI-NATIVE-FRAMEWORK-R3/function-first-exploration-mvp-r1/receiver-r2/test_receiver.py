import hashlib, json, tempfile, unittest, warnings, zipfile
from pathlib import Path
from workspace_r2 import Workspace, sha

BUNDLE = Path(__file__).with_name('historical-subset.json')

def make_bundle():
    scope='riftbreaker'; rev='rb-r3-wiki-adoption-receiving-1'; p='riftbreaker:'; base='github:s10459020/generic_game_knowledge/'
    def ref(id,revision=rev):return {'scope':scope,'id':p+id,'revision':revision}
    def qty(token,num,resource):return {'token':token,'numeric':num,'quantityKind':'declared_token','dimension':'unknown','unit':'unknown','basis':'unknown','resourceRef':resource}
    def field(name,line,token,num,resource):return {'name':name,'presence':'present','entries':[{'line':line,'value':qty(token,num,resource)}]}
    records=[]
    for id,i,entry,cost,t,c,s in [('K00',0,[21,28],[25,27],23,26,None),('P00',2,[22,30],[26,29],24,27,28)]:
        defRef=ref('definition:default-build-entry-projection'); subRef=ref('object:building:'+id,'rb-r3-native-converter-registry-1');claim=ref('claim:default-build-entry-projection:'+id); obj=p+'property:default-build-entry-projection:'+id
        number='50' if id=='K00' else '100'; fields=[field('building_time',t,'10','10','not_applicable'),field('carbonium',c,'"'+number+'"',number,ref('object:resource:carbonium','rb-r3-energy-pilot-3-native-registry')),field('steel',s,'"20"','20','unknown') if s else {'name':'steel','presence':'unobserved','entries':[]}]
        records.append({'id':obj,'schema':'ggk.record.r3','kind':'game.property','scope':scope,'context':{'sourceSnapshot':ref('source:snapshot','rb-r3-energy-pilot-1'),'knowledgeRevision':rev},'status':'ok','qualification':'supported','content':{'definitionRef':defRef,'subjectRef':subRef,'value':{'entryLines':entry,'costBlock':cost,'fields':fields,'requireReferences':[{'line':15,'native_key':'require','native_token':'"headquarters"'}],'siteReferences':[{'line':31,'native_key':'resource_requirement','native_token':'"carbon_vein"'}] if id=='K00' else []},'presence':'present','analysisClaimRef':claim},'inputs':[defRef,subRef,claim],'evidence':[{'location':base+'handoffs/T04/ENERGY-COLLAB-R1/return/R2_OBSERVATIONS.json','revision':'5d7b4f3d2c3135761538f82f1ec75ef892ad2ad4','digest':'925e4f9447d78effe6683078ae7d4a82bd67415e','selector':'/observations/core_parent_hierarchy/'+str(i)},{'location':base+'handoffs/T07/AI-NATIVE-FRAMEWORK-R3/wiki-integrated-r1/admission-review/return/REVIEW.json','revision':'2fbc4b823bca7a730d30b2c5a388069751fba0b6','digest':'4924b725b26e884a49306a9f03e444d141006eaf'}],'coverage':{'state':'partial','demandRefs':[],'limits':['Seven selected historical native member occurrences, six distinct blueprint names; no effective loader, payment, duration unit, operational rate or capacity semantics. Missing selected evidence is not absence.']},'priorRef':ref('property:default-build-entry-projection:'+id,'rb-r3-wiki-admission-review-r1'),'reason':'Receiver bounded literal admission after independent semantic review and direct fixed projection check; synchronize versioned dependencies. No effective semantics.'})
    bundle={'schema':'ggk.historical-subset.r1','scope':scope,'asset':{'location':base+'handoffs/T07/AI-NATIVE-FRAMEWORK-R3/wiki-adoption-receiving-r1/contribution.json','revision':'b9ad83ad607fd7bdf8c6a98529d3afe851fa45b2','digest':'b8b268481bea58693d5046c20eb586ccae563608'},'records':records}
    BUNDLE.write_text(json.dumps(bundle,ensure_ascii=False,separators=(',',':'))+'\n',encoding='utf-8')
    raw=BUNDLE.read_bytes(); blob=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\x00'+raw).hexdigest()
    assert blob=='2195bedad521eaab73837ed77e925637b3e431bd',blob
    return sha(raw)

class ReceiverTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name);self.source=self.root/'source';self.source.mkdir();self.w=Workspace(self.root/'ws');self.w.init('riftbreaker','new questions',self.source)
    def tearDown(self):self.tmp.cleanup()
    def test_no_overwrite(self):
        before=self.w.path.read_bytes()
        with self.assertRaises(ValueError):self.w.init('other','replace')
        self.assertEqual(before,self.w.path.read_bytes())
    def test_real_history_query_and_resume(self):
        h=make_bundle();self.assertEqual(self.w.import_history(BUNDLE,h)['inserted'],2)
        self.assertEqual(self.w.import_history(BUNDLE,h)['inserted'],0)
        k='riftbreaker:property:default-build-entry-projection:K00';p=k[:-3]+'P00'
        a=self.w.query(k,'carbonium');self.assertEqual(a['answer']['entries'][0]['value']['numeric'],'50');self.assertTrue(a['evidence'])
        self.assertEqual(self.w.query(k,'steel')['status'],'unknown')
        self.assertEqual(self.w.query('unrelated','carbonium')['status'],'unknown')
        resumed=Workspace(self.root/'ws');self.assertEqual(resumed.query(p,'steel')['answer']['entries'][0]['value']['numeric'],'20');self.assertEqual(len(resumed.load()['questions']),4)
    def test_history_scope_and_hash(self):
        h=make_bundle();before=self.w.path.read_bytes()
        with self.assertRaises(ValueError):self.w.import_history(BUNDLE,'wrong')
        self.assertEqual(self.w.path.read_bytes(),before)
        other=Workspace(self.root/'other');other.init('other','other')
        with self.assertRaises(ValueError):other.import_history(BUNDLE,h)
    def test_archive_duplicate_and_resume(self):
        with warnings.catch_warnings():
            warnings.simplefilter('ignore')
            with zipfile.ZipFile(self.source/'pack.zip','w') as z:
                z.writestr('nested/x.ent',b'first');z.writestr('nested/x.ent',b'second');z.writestr('../escape',b'bad')
        r=self.w.explore();self.assertEqual(len(r['entries']),1)
        m=self.w.members('pack.zip');self.assertEqual(m['total_central_entries'],3);self.assertEqual(m['entries'][1]['occurrence'],2);self.assertFalse(m['entries'][2]['safe_name'])
        new=Workspace(self.root/'ws');self.assertEqual(new.read('pack.zip',member='nested/x.ent',occurrence=2)['text'],'second');self.assertEqual(len(new.search('x.ent')['hits']),2)
        with self.assertRaises(ValueError):new.read('pack.zip',member='../escape')
        self.assertEqual(len(new.load()['reads']),1)
    def test_bounds_and_path(self):
        (self.source/'a').write_bytes(b'abcdef');self.assertEqual(self.w.read('a',start=1,length=3)['sha256'],sha(b'bcd'))
        with self.assertRaises(ValueError):self.w.read('../x')
        with self.assertRaises(ValueError):self.w.read('a',length=2097153)
        (self.source/'link').symlink_to(self.root)
        with self.assertRaises(ValueError):self.w.read('link/a')
        with zipfile.ZipFile(self.source/'big.zip','w',compression=zipfile.ZIP_DEFLATED) as z:z.writestr('x',b'a'*2097153)
        with self.assertRaises(ValueError):self.w.read('big.zip',member='x')
    def test_candidate_noop_conflict(self):
        r={'id':'c','schema':'ggk.record.r3','kind':'analyze.claim','scope':'riftbreaker','context':{},'status':'ok','qualification':'candidate','content':{'x':1},'inputs':[],'evidence':[],'coverage':{'state':'unknown','demandRefs':[],'limits':[]}}
        self.w.submit(r);self.w.submit(r);before=self.w.path.read_bytes()
        with self.assertRaises(ValueError):self.w.submit({**r,'content':{'x':2}})
        self.assertEqual(before,self.w.path.read_bytes());self.assertEqual(len(self.w.load()['candidates']),1);self.assertEqual(self.w.query('c')['status'],'unknown')

if __name__=='__main__':unittest.main(verbosity=2)
