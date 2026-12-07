// node study.js rule-composition-result.json
function study(v){
const K="buildings/resources/carbonium_factory",P="buildings/energy/plant_biomass_powerplant",S="buildings/resources/steel_factory",H="gui/menu/research/name/buildings_handling",B="gui/menu/research/name/basic_structures",E="gui/menu/research/name/basic_energy_production";
const clone=x=>JSON.parse(JSON.stringify(x)),eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const claims=v.claims,objects=new Set(v.objects.map(x=>x.id));
const tests=[];
function session(view){
 const idx=new Map();for(const r of view.rules){if(!idx.has(r.output))idx.set(r.output,[]);idx.get(r.output).push(r)}
 function solve(problem){
 const trace=[],demands=new Map(),used=new Set(),active=new Set(),memo=new Map(),deps=new Map();
 const reject=reason=>({status:"rejected",reason,results:[],demands:[],trace});
 if(!problem||!Array.isArray(problem.goals)||!problem.goals.length||!Array.isArray(problem.owned)||!problem.owned.every(x=>typeof x==="string")||!problem.state||typeof problem.state!=="object"||Array.isArray(problem.state))return reject("problem format");
 if(problem.revision!==undefined&&problem.revision!==view.revision)return reject("revision");
 if(Object.keys(problem).some(k=>!["goals","owned","state","revision"].includes(k)))return reject("unknown problem field");
 for(const [k,val] of Object.entries(problem.state)){const s=view.slots[k];if(!s||s.kind!=="input"||(val!==null&&(typeof val!==s.type||(s.type==="number"&&(!Number.isFinite(val)||(s.min!==undefined&&val<s.min)||(s.exclusiveMin!==undefined&&val<=s.exclusiveMin))))))return reject("invalid state "+k)}
 const demand=(kind,subject,role,reason,goal)=>{const key=JSON.stringify([kind,subject,role]);if(!demands.has(key))demands.set(key,{kind,subject,role,reason,goals:[]});const d=demands.get(key);if(!d.goals.includes(goal))d.goals.push(goal)};
 const known=x=>({status:"known",value:x}),unknown=()=>({status:"unknown",value:null});
 function resolve(key,goal){
 if(memo.has(key)){const r=memo.get(key);for(const d of r.demands??[])demand(d.kind,d.subject,d.role,d.reason,goal);return r}
 if(active.has(key)){demand("processing",key,"cycle","cyclic dependency",goal);return unknown()}
 const slot=view.slots[key];if(slot?.kind==="input"){const x=problem.state[key];if(x==null){demand("state",key,"input","required input missing",goal);return unknown()}return known(x)}
 const rs=(idx.get(key)??[]).filter(r=>r.revision===view.revision&&r.scope==="construction.script_local"&&r.variants.includes("00_creator")&&r.qualification==="observed_expression");
 if(rs.length!==1){demand(rs.length?"processing":"rule",key,rs.length?"ambiguous_provider":"provider",rs.length?"multiple providers":"no qualified rule",goal);return unknown()}
 active.add(key);const r=rs[0],before=new Set(demands.keys()),x=ast(r.ast,goal);active.delete(key);used.add(r.id);
 const dependencies=[...demands.entries()].filter(([k])=>!before.has(k)).map(([,d])=>clone(d));
 const result={...x,demands:dependencies};memo.set(key,result);trace.push({goal,rule:r.id,output:key,value:x.value});return result
 }
 function ast(a,g){if(Object.hasOwn(a,"literal"))return known(a.literal);if(a.ref)return resolve(a.ref,g);const x=ast(a.args[0],g);if(a.op==="and"&&x.value===false)return known(false);if(a.op==="or"&&x.value===true)return known(true);const y=ast(a.args[1],g);
 if(a.op==="or")return x.value===true||y.value===true?known(true):x.value===false&&y.value===false?known(false):unknown();
 if(a.op==="and")return x.value===false||y.value===false?known(false):x.value===true&&y.value===true?known(true):unknown();
 if(x.status!=="known"||y.status!=="known")return unknown();if(a.op==="divide"){const z=x.value/y.value;return Number.isFinite(z)?known(z):unknown()}if(a.op==="gte")return known(x.value>=y.value);if(a.op==="eq")return known(x.value===y.value);return unknown()}
 function dependency(subject,g){
 const roots=view.claims.filter(c=>c.role==="research.declared_award"&&c.object===subject&&c.qualification==="declared_relation");
 if(roots.length!==1){demand("knowledge",subject,"research.declared_award",roots.length?"ambiguous award":"unobserved award",g);return null}
 const order=[],seen=new Set(),visiting=new Set();
 function visit(id){if(visiting.has(id)){demand("processing",id,"cycle","research cycle",g);return}if(seen.has(id))return;visiting.add(id);
 if(!view.objects.some(o=>o.id===id))demand("knowledge",id,"research.node","unresolved research node",g);
 for(const c of view.claims.filter(c=>c.subject===id&&c.role==="research.declared_prerequisite")){used.add(c.id);visit(c.object);if(problem.owned.includes(id)&&!problem.owned.includes(c.object))demand("state",id,"owned_consistency","owned state inconsistent with declared prerequisites",g)}
 visiting.delete(id);seen.add(id);if(!problem.owned.includes(id))order.push(id)}
 used.add(roots[0].id);visit(roots[0].subject);return order
 }
 // Goal vocabulary is authored, but object-specific dependencies and leaf demands are derived from view.
 const results=problem.goals.map((g,i)=>{const id="G"+(i+1);if(!g||typeof g.kind!=="string")return {id,status:"rejected"};
 if(g.kind==="evaluate"){const r=resolve(g.output,id);return {id,kind:g.kind,output:g.output,...r}}
 if(g.kind==="research_dependencies"){const order=dependency(g.subject,id);return {id,kind:g.kind,subject:g.subject,status:order===null?"unknown":"known",order}}
 if(g.kind==="declared_quantity"){const role="construction.declared_quantity."+g.resource;let total=0,refs=[];if(!Array.isArray(g.subjects)||!g.subjects.length)return {id,status:"rejected"};
 for(const subject of g.subjects){const cs=view.claims.filter(c=>c.subject===subject&&c.role===role&&c.qualification==="native_observation"&&c.context==="native_declared:default");if(cs.length!==1||cs[0].value.length!==1){demand("knowledge",subject,role,"missing or ambiguous declared component",id);continue}let n;try{n=Number(JSON.parse(cs[0].value[0]))}catch{n=NaN}if(!Number.isFinite(n)){demand("knowledge",subject,role,"invalid lexical quantity",id);continue}total+=n;refs.push(cs[0].id);used.add(cs[0].id)}
 return {id,kind:g.kind,status:refs.length===g.subjects.length?"known":refs.length?"partial":"unknown",knownSubtotal:total,total:refs.length===g.subjects.length?total:null,refs}}
 if(g.kind==="achieve_world_state"){demand("rule",g.subject,"runtime_action_effect","no qualified action provider for requested world state",id);return {id,kind:g.kind,status:"unknown",subject:g.subject}}
 return {id,status:"unsupported",kind:g.kind}});
 for(const x of problem.owned)if(!view.objects.some(o=>o.id===x&&o.kind==="research_reference"))demand("state",x,"owned_identity","unresolved owned technology","problem");
 const ds=[...demands.values()],knownCount=results.filter(x=>x.status==="known"||x.status==="partial").length;
 const researchUnion=[...new Set(results.flatMap(x=>x.order??[]))];
 return {status:results.some(x=>x.status==="rejected")?"rejected":ds.length||results.some(x=>x.status!=="known")?(knownCount?"partial":"blocked"):"supported",results,demands:ds,researchUnion,used:[...used],trace,qualification:"declared relationships and conditional expressions only",worldEffects:"unproved"}
 }
 return {solve}
}
const engine=session(v),base={owned:[],state:{}},rgoal=subject=>({kind:"research_dependencies",subject}),quantity=(subjects,resource)=>({kind:"declared_quantity",subjects,resource}),ev=output=>({kind:"evaluate",output}),world=subject=>({kind:"achieve_world_state",subject});
const cases=[
["G01",{...base,goals:[rgoal(K),rgoal(P),quantity([K,P],"carbonium")]},"supported",[],r=>r.results[2].total===150&&eq(r.researchUnion,[H,B,E])],
["G02",{...base,goals:[rgoal(K),quantity([K,P],"steel")]},"partial",["knowledge"],r=>r.results[1].knownSubtotal===20&&r.results[1].total===null],
["G03",{...base,state:{duration:2,limit:10,componentExists:true},goals:[ev("branchCondition")]},"blocked",["state"],r=>r.demands[0].subject==="mode"],
["G04",{...base,state:{duration:2,limit:10,componentExists:true,mode:2},goals:[ev("branchCondition"),ev("progress")]},"supported",[],r=>r.results[0].value===true&&r.results[1].value===.2&&r.trace.length===2],
["G05",{...base,state:{duration:10,limit:10},goals:[rgoal(K),ev("branchCondition"),world(K)]},"partial",["rule"],r=>r.results[1].value===true&&r.worldEffects==="unproved"],
["G06",{...base,goals:[rgoal(S),quantity([S],"carbonium")]},"partial",["knowledge"],r=>eq(r.researchUnion,[H,B])],
["G07",{...base,owned:[H],goals:[rgoal(K),rgoal(P)]},"supported",[],r=>eq(r.researchUnion,[B,E])],
["G08",{...base,goals:[quantity([K],"steel"),quantity([K,P],"steel")]},"partial",["knowledge"],r=>r.demands.length===1&&r.demands[0].goals.length===2],
["G09",{...base,state:{duration:10,limit:10},goals:[ev("worldCompleted"),ev("effectivePayment")]},"blocked",["rule"],r=>r.demands.length===2],
["G10",{...base,goals:[rgoal(K)],revision:"wrong"},"rejected",[],()=>true],
["G11",{...base,state:{progress:1},goals:[ev("branchCondition")]},"rejected",[],()=>true]
];
for(const [id,p,status,kinds,verify] of cases){const a=engine.solve(p);tests.push({id,problem:p,expected:{status,kinds},actual:a,pass:a.status===status&&eq([...new Set(a.demands.map(d=>d.kind))],kinds)&&verify(a)})}
// Real held-back rule recovery: same goal, previously saved rule restored, no invented semantics.
const withheld=clone(v);withheld.rules=withheld.rules.filter(r=>r.output!=="progress");const p={...base,state:{duration:5,limit:10,componentExists:false},goals:[rgoal(K),ev("branchCondition")]};const before=session(withheld).solve(p),after=engine.solve(p);tests.push({id:"R01",problem:p,expected:"held-back rule recovered; research result unchanged",actual:{before,after},pass:before.status==="partial"&&before.demands.some(d=>d.kind==="rule"&&d.subject==="progress")&&after.status==="supported"&&after.results[1].value===false&&eq(before.results[0],after.results[0])});
return {tests,passed:tests.filter(t=>t.pass).length,total:tests.length,limitations:["Authored typed goal vocabulary; no natural-language autonomous interpretation or arbitrary high-level goal decomposition","Runtime action goal only identifies absent provider; no discovery of detailed action prerequisites","Real knowledge and expression projection with hypothetical state inputs","Recovery re-solves; no fine-grained persisted continuation","Research coverage and completeness limited to existing projection; no new Source acquisition","No independent original game evidence reread"]};
}
const fs=require('node:fs');const r=study(JSON.parse(fs.readFileSync(process.argv[2],'utf8')).view);console.log(JSON.stringify(r,null,2));process.exitCode=r.passed===r.total?0:1;
