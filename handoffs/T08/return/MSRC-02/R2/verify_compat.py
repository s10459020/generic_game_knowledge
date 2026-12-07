import json,sys,hashlib
from pathlib import Path
from unittest.mock import patch
import ENGINE as E
# Independent historical FW expectations, transcribed from fixed INDEPENDENT_RAW.json.
CASES=[('plant_biomass_powerplant','energy',58520,8169,'a4e008e7a4e09c5e7586ce63d55a14738b51a0b594dfa78cc9aef887a6dd55f7',[(27,'carbonium','"100"'),(28,'steel','"20"')],(26,29),(22,30),72),('carbonium_factory','resources',63524,9056,'d2125ea01892db962a52b8e4d6e50fa43fd189625bb32f5fd037e2c578328d0b',[(26,'carbonium','"50"')],(25,27),(21,28),64)]
def run(view):
    app=E.App(view); checks={}; outputs={}; selectors={}
    def ck(key,value): checks[key]=bool(value)
    with patch.object(E.Source,'acquire',side_effect=AssertionError('source accessed')),patch.object(E,'analyze',side_effect=AssertionError('analyze called')),patch('zipfile.ZipFile',side_effect=AssertionError('zip accessed')):
        for n,category,index,size,sha,resources,cost,entry,scriptline in CASES:
            name=f'buildings/{category}/{n}'; member=f'entities/{name}.ent'; sel={'archive':'00_win_data.zip','member':member,'occurrence':1,'root_ordinal':1};selectors[n]=sel
            for line,field,token in resources+[(None,'building_time','10'),(15,'require','"headquarters"'),(scriptline,'script','"lua/buildings/resources/carbonium_factory.lua"')]:
                q=app.query(sel,field);outputs[n+':'+field]=q;t=q['content']['trace'];o=t['observation'];loc=t['locator'];d=t['definition'];prefix=n+':'+field+':'
                ck(prefix+'query',q['result_status']=='observed' and q['content']['claim']['token']==token)
                ck(prefix+'locator',(loc['member'],loc['occurrence'],loc['central_index_0'],loc['bytes'],loc['sha256'])==(member,1,index,size,sha))
                ck(prefix+'revision',loc['source_revision']==E.REVISION and view['revision']==E.REVISION)
                ck(prefix+'line',line is None or o['native']['line']==line)
                ck(prefix+'trace',t['acquisition_id']==d['acquisition_id'] and t['analysis_id'] in view['upstream'] and t['claim']['observation_id']==o['id'])
                if field in ('carbonium','steel','building_time'):
                    ck(prefix+'parent',(o['position']['line_start'],o['position']['line_end'])==(entry if field=='building_time' else cost))
                ck(prefix+'verify',app.verify(sel,field,token)['result_status']=='supported')
                ck(prefix+'contradict',app.verify(sel,field,'INVALID_TOKEN')['result_status']=='contradicted')
                ck(prefix+'explain',app.explain(sel,field)['result_status']=='observed')
                ident=d['native_identity'];ck(prefix+'identity',all(ident[k]['native_token']=='"'+v+'"' for k,v in [('outer_path_native',name),('object_name_native',n),('blueprint_native',name),('category_native',category)]) and (ident['block']['line_start'],ident['block']['line_end'])==(6,32))
            ck(n+':effective',app.query(sel,'carbonium',mode='effective')['result_status']=='unknown')
        p,k=selectors['plant_biomass_powerplant'],selectors['carbonium_factory']
        for label,l,r,f,expected in [('carbon',p,k,'carbonium','greater'),('reverse',k,p,'carbonium','less'),('steel',p,k,'steel','unknown'),('time',p,k,'building_time','equal'),('require',p,k,'require','equal')]:
            out=app.compare(l,r,f);outputs[label]=out;ck(label,out['result_status']==expected)
        ck('missing',app.verify(k,'steel','"0"')['result_status']=='unknown')
    return {'qualification':'FW historical independent expectations on R2 migrated public view; not fresh native acquisition or original FW executable rerun','expectation_blob':'db0951c7af8ab91d769b6fe09445022ecafd3074','engine_blob':'897c4a432e2205a8922dc8d56295f3ebd55f7834','view_id':view['id'],'checks':checks,'passed':sum(checks.values()),'total':len(checks),'outputs':outputs}
if __name__=='__main__':
    report=run(json.loads(Path(sys.argv[1]).read_text()));Path(sys.argv[2]).write_text(json.dumps(report,indent=2));print({k:report[k] for k in ('qualification','passed','total')}); print('failed:',[k for k,v in report['checks'].items() if not v]);sys.exit(not all(report['checks'].values()))
