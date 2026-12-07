// Node.js, no dependencies. Run: node prototype.js path/to/native-result.json
function experiment(native) {
 const view=native.view.content, revision=native.view.revision.sha256, scope="rift.native.root";
 const groups=Object.values(view.candidate_groups), decisions=Object.values(view.adjudications);
 const subject=groups.find(x=>x.native_name==="buildings/resources/carbonium_factory").id;
 // Deliberately small candidate vocabulary. Only adapter knows native field labels.
 const roles={"construction.cost.carbonium":"carbonium","construction.cost.steel":"steel","construction.duration":"building_time"};
 const events=[], emit=(domain,action,detail={})=>events.push({domain,action,...detail});
 const key=q=>JSON.stringify([q.subject,q.role,q.qualification,q.context,q.revision]);
 const reply=(status,reason,extra={})=>({status,reason,...extra});
 class Source {
   constructor(provider){this.provider=provider;this.calls=0;this.epoch=0}
   acquire(q){emit("Source","receive",{request:q});if(q.revision!==revision||q.scope!==scope||q.operation!=="locate_static_evidence")return reply("rejected","source scope");
    this.calls++; const r=this.provider(q);emit("Source","return",{status:r.status});return r}
 }
 class Analyze {
   constructor(source){this.source=source;this.calls=0;this.epoch=0}
   analyze(q){this.calls++;emit("Analyze","receive",{request:q});const field=roles[q.role];if(!field)return reply("unsupported","mapping unavailable");
    const d=decisions.find(x=>x.candidate_group_id===q.subject&&x.field===field&&x.context==="native_declared:default");
    const ids=d?.contributing_claim_ids??[], claims=ids.map(id=>view.claims[id]);
    if(q.qualification==="native_observed"&&d?.kind==="observed_agreement"&&claims.length&&claims.every(Boolean)&&new Set(claims.map(x=>x.token)).size===1)return reply("supported","existing analysis",{claimIds:ids,decision:d.id,token:claims[0].token,revision});
    const r=this.source.acquire({scope,revision:q.revision,operation:"locate_static_evidence",selector:{candidate:q.subject,nativeField:field,needed:q.qualification},context:q.context,existingClaims:ids});
    if(r.status!=="supported")return reply("blocked",r.reason,{claimIds:ids,missing:"qualified semantic evidence"});
    // No real analysis rule for newly acquired effective payment exists yet.
    return reply("unsupported","new evidence requires an applicable semantic rule",{acquisitionRef:r.ref,claimIds:ids});
   }
 }
 class Game {
   constructor(analyze){this.analyze=analyze;this.memo=new Map();this.calls=0}
   get(q){this.calls++;emit("Game","receive",{request:q});if(q.revision!==revision||q.scope!==scope||!groups.some(x=>x.id===q.subject))return reply("rejected","version/scope");
    if(!roles[q.role])return reply("unsupported","knowledge role unavailable");
    const k=key(q), prior=this.memo.get(k);
    if(prior&&prior.epoch===this.analyze.source.epoch){emit("Game","reuse",{key:k});return prior.result}
    const d=decisions.find(x=>x.candidate_group_id===q.subject&&x.field===roles[q.role]&&x.context==="native_declared:default"), ids=d?.contributing_claim_ids??[], cs=ids.map(id=>view.claims[id]);
    if(q.qualification==="native_observed"&&q.context==="native_declared:default"&&d?.kind==="observed_agreement"&&cs.length&&cs.every(Boolean)&&new Set(cs.map(c=>c.token)).size===1){const result=reply("supported","view hit",{token:cs[0].token,claimIds:ids,decision:d.id,revision});this.memo.set(k,{epoch:this.analyze.source.epoch,result});return result}
    const result=this.analyze.analyze({subject:q.subject,role:q.role,qualification:q.qualification,context:q.context,revision:q.revision,existingClaims:ids,reason:"view insufficient"});
    this.memo.set(k,{epoch:this.analyze.source.epoch,result});return result
   }
 }
 class App {
   constructor(game){this.game=game}
   evaluate(problem){emit("App","receive",{problem});if(problem.type!=="inspect_cost"&&problem.type!=="inspect_duration"&&problem.type!=="evaluate_payment")return reply("unsupported","goal decomposition unavailable");
    const role=problem.type==="inspect_duration"?"construction.duration":"construction.cost."+problem.resource;
    const qualification=problem.type==="evaluate_payment"?"effective_payment":"native_observed";
    const r=this.game.get({scope:problem.scope,subject:problem.subject,role,qualification,context:problem.context,revision:problem.revision,purpose:problem.type});emit("App","return",{status:r.status});return r}
 }
 const s=new Source(()=>reply("blocked","local native provider unavailable")),a=new Analyze(s),g=new Game(a),app=new App(g);
 const base={subject,scope,revision,context:"native_declared:default",resource:"carbonium"};
 const cases=[
 ["D01",{...base,type:"inspect_cost"},"supported",0,0,'"50"'],
 ["D02",{...base,type:"evaluate_payment"},"blocked",1,1],
 ["D03",{...base,type:"evaluate_payment",resource:"steel"},"blocked",1,1],
 ["D04",{...base,type:"evaluate_payment"},"blocked",0,0],
 ["D05",{...base,type:"inspect_duration"},"supported",0,0,"10"],
 ["D06",{...base,type:"inspect_cost",revision:"wrong"},"rejected",0,0],
 ["D07",{...base,type:"inspect_cost",resource:"unknown"},"unsupported",0,0],
 ["D08",{...base,type:"complete_building"},"unsupported",0,0]
 ];
 const results=cases.map(([id,p,status,ac,sc,token])=>{const start=events.length, aa=a.calls,ss=s.calls;const result=app.evaluate(p);const delta=[a.calls-aa,s.calls-ss];return {id,input:p,expected:{status,analyze:ac,source:sc,token},result,actual:{analyze:delta[0],source:delta[1]},events:events.slice(start),pass:result.status===status&&delta[0]===ac&&delta[1]===sc&&(token===undefined||result.token===token)}});
 // Synthetic provider change verifies retry and refusal to promote acquisition into effective rule.
 s.provider=()=>reply("supported","synthetic acquisition only",{ref:"fixture:acquisition"});s.epoch++;
 const start=events.length, ss=s.calls, result=app.evaluate({...base,type:"evaluate_payment"});
 results.push({id:"C01",synthetic:true,expected:{status:"unsupported",source:1},result,actual:{source:s.calls-ss},events:events.slice(start),pass:result.status==="unsupported"&&s.calls-ss===1});
 // Independent interface-level controls, including Analyze reuse and Source refusal.
 const start2=events.length, s2=s.calls;const direct=a.analyze({subject,role:"construction.cost.carbonium",qualification:"native_observed",context:"native_declared:default",revision});
 results.push({id:"C02",expected:{status:"supported",source:0,token:'"50"'},result:direct,actual:{source:s.calls-s2},events:events.slice(start2),pass:direct.status==="supported"&&direct.token==='"50"'&&s.calls===s2});
 const start3=events.length,s3=s.calls;const invalid=s.acquire({scope:"other",revision,operation:"locate_static_evidence"});
 results.push({id:"C03",synthetic:true,expected:{status:"rejected",source:0},result:invalid,actual:{source:s.calls-s3},events:events.slice(start3),pass:invalid.status==="rejected"&&s.calls===s3});
 return {view:native.view.id,revision,results,passed:results.filter(r=>r.pass).length,total:results.length,limitations:["Single-process classes, not independent agents/deployments","Role vocabulary and goal decomposition are bounded manually authored rules","Game adapter still reads native field labels internally","Source stub except synthetic control; no real new native acquisition","New effective rule analysis and complete Guide are unimplemented","Expected interface behavior derived from fixed view, not independent native truth"]};
}
const fs=require('node:fs');
const result=experiment(JSON.parse(fs.readFileSync(process.argv[2],'utf8')));
console.log(JSON.stringify(result,null,2));
process.exitCode=result.passed===result.total?0:1;
