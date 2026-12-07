// node study.js unified-result.json
function study(v){
 const H="gui/menu/research/name/buildings_handling",B="gui/menu/research/name/basic_structures",E="gui/menu/research/name/basic_energy_production",K="buildings/resources/carbonium_factory",P="buildings/energy/plant_biomass_powerplant";
 const rules=v.claims.filter(c=>c.role==="research.declared_prerequisite"&&c.qualification==="declared_relation").map(c=>({id:"R:"+c.id,kind:"constraint",context:c.context,qualification:"declared_relation_only",if:{key:"owned:"+c.subject,eq:true},then:{key:"owned:"+c.object,eq:true},evidence:[c.id]}));
 // Rules describe consistency against a declared graph, not an actual research action.
 const evaluate=(condition,state)=>{if(!Object.hasOwn(state,condition.key)||state[condition.key]===null)return "unknown";return state[condition.key]===condition.eq?"true":"false"};
 const implies=(a,b)=>a==="false"||b==="true"?"true":a==="true"&&b==="false"?"false":"unknown";
 const check=(state)=>rules.map(r=>({rule:r.id,status:implies(evaluate(r.if,state),evaluate(r.then,state)),evidence:r.evidence}));
 const gaps=v.gaps.filter(g=>g.subject==="mechanism:construction_candidate");
 const build={id:"construction:"+K,kind:"action_candidate",qualification:"unproved_runtime",required:["O02","O03","O04","O05","O06","O07","O08"],effects:[],observations:["M.action","M.time","M.complete"]};
 function apply(action,state){
  if(action.qualification!=="synthetic_test"&&action.qualification!=="runtime_supported")return {status:"blocked",state:{...state},missing:action.required};
  const statuses=action.conditions.map(c=>evaluate(c,state));
  if(statuses.includes("false")||statuses.includes("unknown"))return {status:statuses.includes("false")?"rejected":"blocked",state:{...state}};
  const next={...state};
  for(const e of action.effects){if(e.kind==="set")next[e.key]=e.value;else if(e.kind==="delta"){if(typeof next[e.key]!=="number"||!Number.isFinite(next[e.key])||next[e.key]+e.value<0)return {status:"rejected",state:{...state}};next[e.key]+=e.value}else return {status:"unsupported",state:{...state}}}
  return {status:"applied",state:next}
 }
 const tests=[];const t=(id,expected,actual,pass)=>tests.push({id,expected,actual,pass});
 const states=[
 ["R01",{["owned:"+H]:true,["owned:"+B]:true,["owned:"+E]:true},["true","true"]],
 ["R02",{["owned:"+H]:false,["owned:"+B]:true,["owned:"+E]:false},["true","false"]],
 ["R03",{["owned:"+B]:true,["owned:"+E]:false},["true","unknown"]],
 ["R04",{["owned:"+H]:false,["owned:"+B]:false,["owned:"+E]:false},["true","true"]],
 ["R05",{["owned:"+H]:false,["owned:"+B]:true,["owned:"+E]:true},["false","false"]]];
 for(const [id,s,expected] of states){const actual=check(s).map(x=>x.status);t(id,expected,actual,JSON.stringify(actual)===JSON.stringify(expected))}
 const initial={carbonium:150,["owned:"+H]:true,["owned:"+B]:true,["built:"+K]:false};
 const blocked=apply(build,initial);t("R06","blocked; state unchanged",blocked,blocked.status==="blocked"&&JSON.stringify(blocked.state)===JSON.stringify(initial)&&gaps.length===7);
 const token=(id,role)=>v.claims.find(x=>x.subject===id&&x.role===role)?.value?.[0];
 const c=[K,P].map(id=>Number(JSON.parse(token(id,"construction.declared_quantity.carbonium"))));
 t("R07","declared sum 150; no runtime payment rule",{sum:c.reduce((a,b)=>a+b,0),runtimePayment:"unknown"},c[0]===50&&c[1]===100&&gaps.some(g=>g.role==="O07"));
 // Synthetic effects test transactional semantics, deliberately separate from real evidence.
 const synthetic={id:"fixture",qualification:"synthetic_test",conditions:[{key:"eligible",eq:true}],effects:[{kind:"delta",key:"resource",value:-60},{kind:"set",key:"done",value:true}]};
 for(const [id,s,expected] of [["C01",{eligible:true,resource:100}, "applied"],["C02",{eligible:false,resource:100},"rejected"],["C03",{resource:100},"blocked"],["C04",{eligible:true,resource:40},"rejected"]]){const a=apply(synthetic,s);t(id,expected,a,a.status===expected&&(expected==="applied"?a.state.resource===40&&a.state.done===true:JSON.stringify(a.state)===JSON.stringify(s)))}
 const shared={eligible:true,resource:100},first=apply(synthetic,shared),second=apply(synthetic,first.state);
 t("C05","two individually legal actions jointly fail",{first,second},first.status==="applied"&&second.status==="rejected"&&second.state.resource===40);
 const partial={...synthetic,effects:[{kind:"set",key:"done",value:true},{kind:"delta",key:"resource",value:-120}]};const atomic=apply(partial,shared);t("C06","failed multi-effect leaves state unchanged",atomic,atomic.status==="rejected"&&!Object.hasOwn(atomic.state,"done")&&atomic.state.resource===100);
 return {rules,build,tests,passed:tests.filter(x=>x.pass).length,total:tests.length,limits:["declared technology graph consistency, not runtime legality","synthetic controls do not prove actual game effects","state evaluator limited to boolean equality and simple numeric delta","no time, units, concurrency or event ordering proven"]};
}
const fs=require('node:fs');const r=study(JSON.parse(fs.readFileSync(process.argv[2],'utf8')).view);console.log(JSON.stringify(r,null,2));process.exitCode=r.passed===r.total?0:1;
