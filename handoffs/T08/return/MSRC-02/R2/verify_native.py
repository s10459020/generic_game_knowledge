import argparse,json
from pathlib import Path
import ENGINE as E
from verify_compat import run
p=argparse.ArgumentParser();p.add_argument('--game-root',required=True);p.add_argument('--output',default='native-result.json');a=p.parse_args()
acq,analyses,view,app=E.pipeline(a.game_root)
r=run(view);r['qualification']='fresh local native acquisition and R2 execution';r['native_acquisitions']=[E.public_acquisition(x) for x in acq];r['analyses']=analyses;r['view']=view
k='buildings/resources/carbonium_factory';m='entities/'+k+'.ent';k0={'archive':'00_win_data.zip','member':m,'occurrence':1,'root_ordinal':1};k3={**k0,'archive':'03_win_data.zip'}
q=app.query(k,'carbonium');r['checks'].update({'native:five_definitions':len(view['content']['definitions'])==5,'native:three_groups':len(view['content']['candidate_groups'])==3,'native:agreement':q['result_status']=='observed_agreement' and q['content']['adjudication']['contributing_source_count']==2,'native:K03_quicksand':app.query(k3,'quicksand')['content'].get('claim',{}).get('token')=='"0"','native:K00_quicksand_unknown':app.query(k0,'quicksand')['result_status']=='unknown','native:shard_unknown':app.query(k+'_shard','carbonium')['result_status']=='unknown','native:effective_payment_unknown':app.query(k,'carbonium',mode='effective_payment')['result_status']=='unknown','native:wrong_build_rejected':E.Source.acquire(a.game_root,'00_win_data.zip',m,requested_buildid='0')['status']=='rejected','native:wrong_member_rejected':E.Source.acquire(a.game_root,'00_win_data.zip','entities/buildings/__ggk_nonexistent__.ent')['status']=='rejected'})
r['passed']=sum(r['checks'].values());r['total']=len(r['checks']);Path(a.output).write_text(json.dumps(r,indent=2));print(r['passed'],r['total']);raise SystemExit(not all(r['checks'].values()))
