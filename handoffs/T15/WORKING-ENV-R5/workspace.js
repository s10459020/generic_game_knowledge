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
return session(v);
}

function makeWorkspace(study,view,assetSpecs,restored){
 const clone=x=>JSON.parse(JSON.stringify(x)),canon=x=>JSON.stringify(x);
 const k=clone(view),work={schema:"ggk.working.r1",revision:k.revision,scope:k.scope,assets:clone(assetSpecs),view:k,ledger:restored?clone(restored.ledger):[],pending:restored?clone(restored.pending):[]};
 function command(req,evidence){
 if(!req||typeof req.op!=="string")return {status:"rejected",reason:"operation"};
 if(req.revision!==undefined&&req.revision!==work.revision)return {status:"rejected",reason:"revision"};
 const add=(op,result)=>{work.ledger.push({seq:work.ledger.length+1,op,status:result.status});return result};
 if(req.op==="query"){
 const hits=k.claims.filter(c=>(!req.subject||c.subject===req.subject)&&(!req.role||c.role===req.role));
 const r={status:hits.length?"supported":"unknown",claims:clone(hits),qualification:"preserved claim qualifications"};
 return add(req.op,r)
 }
 if(req.op==="solve"){
 const result=study(k).solve(req.problem);if(result.status!=="rejected"){const incoming=result.demands??[];const key=d=>JSON.stringify([d.kind,d.subject,d.role]);for(const d of incoming){const prior=work.pending.find(x=>key(x)===key(d));if(!prior)work.pending.push(clone(d));}}return add(req.op,result)
 }
 if(req.op==="research"){
 if(!evidence||evidence.revision.manifest_sha256!==k.revision)return {status:"rejected",reason:"evidence revision"};
 const sources=evidence.obligations.O04.context.native;const items=[];
 for(const [source,x] of Object.entries(sources)){
 const root=x.roots.find(r=>r.native_name===req.subject);if(!root?.resource_converter_claims)continue;
 if(!evidence.source_locators[source]||canon(x.locator)!==canon(evidence.source_locators[source]))return {status:"rejected",reason:"locator"};
 const rows=root.resource_converter_claims;
 for(let i=0;i<rows.length-1;i++){const a=rows[i],b=rows[i+1],resource=a.context.match(/^resource\s+"([^"]+)"$/),value=b.context.match(/^value\s+"([^"]+)"$/);
 if(!resource||!value||b.line!==a.line+1)continue;
 items.push({id:"converter.observation:"+source+":"+a.line,subject:req.subject,role:"converter.resource_value_observation",value:{resource:resource[1],token:value[1],direction:"unknown",unit:"unknown",rate:"unknown"},context:"bounded_native_definition:"+source,qualification:"native_observation",evidence:[{asset:assetSpecs.evidence.blob,source,locator:x.locator,line:a.line},{asset:assetSpecs.evidence.blob,source,locator:x.locator,line:b.line}]})
 }
 }
 return add(req.op,{status:items.length?"supported":"unknown",items,limit:"adjacent resource/value observations only; no input/output role or effective conversion rule"})
 }
 if(req.op==="update"){
 // Only accept an exact regenerated observation set, not arbitrary AI claims.
 const derived=command({op:"research",subject:req.subject},evidence);
 if(derived.status!=="supported"||canon(derived.items)!==canon(req.items))return add(req.op,{status:"rejected",reason:"update does not match qualified source"});
 let inserted=0;for(const item of derived.items){const existing=k.claims.find(c=>c.id===item.id);if(existing&&canon(existing)!==canon(item))return add(req.op,{status:"rejected",reason:"conflict"});}
 for(const item of derived.items)if(!k.claims.some(c=>c.id===item.id)){k.claims.push(item);inserted++}
 return add(req.op,{status:"supported",inserted,claimCount:k.claims.length})
 }
 if(req.op==="status")return {status:"supported",revision:work.revision,claims:k.claims.length,pending:clone(work.pending),ledger:clone(work.ledger)};
 return {status:"unsupported",reason:"operation"}
 }
 return {command,export:()=>clone(work)}
}

function load(snapshot,expected){
 const x=JSON.parse(JSON.stringify(snapshot));
 if(x.schema!=="ggk.working.r1"||x.revision!==expected.revision||x.view.revision!==x.revision||x.scope!==x.view.scope||JSON.stringify(x.assets)!==JSON.stringify(expected.assets))throw Error("snapshot context");
 if(!Array.isArray(x.ledger)||!x.ledger.every((l,i)=>l.seq===i+1&&typeof l.op==="string"&&typeof l.status==="string")||!Array.isArray(x.pending))throw Error("snapshot ledger");
 if(!Array.isArray(x.view.claims)||new Set(x.view.claims.map(c=>c.id)).size!==x.view.claims.length||!Array.isArray(x.view.rules))throw Error("snapshot knowledge");
 return makeWorkspace(study,x.view,x.assets,x);
}


function energyInterface(base){
 function evaluate(request){
 const {producer,consumer,resource="energy",producerContext,consumerContext}=request;
 if(![producer,consumer,resource,producerContext,consumerContext].every(x=>typeof x==="string"&&x.length))return {status:"rejected",reason:"explicit identities and contexts required"};
 const get=(subject,context,direction)=>base.command({op:"query",subject,role:"converter.declared_resource_flow"}).claims.filter(c=>c.context===context&&c.value.direction===direction&&c.value.resource===resource);
 const p=get(producer,producerContext,"out"),c=get(consumer,consumerContext,"in");
 const gaps=base.command({op:"status"}).pending.filter(d=>d.subject==="mechanism:energy_joint_operation");
 if(p.length!==1||c.length!==1)return {status:"unknown",reason:"missing or ambiguous declared flow",netRate:null,worldEffect:"unknown",matches:[p.length,c.length]};
 return {status:"partial",nativeDirectionMatch:true,producer:p[0],consumer:c[0],netRate:null,worldEffect:"unknown",demands:gaps,qualification:"native declarations; effective units, rates, connectivity and operation not established"};
 }
 return {command:(r,e)=>r?.op==="energyAssess"?evaluate(r):base.command(r,e),export:()=>base.export()}
}
function loadEnergy(snapshot,expected){return energyInterface(load(snapshot,expected));}


function researchAssets(base,catalog){
 const clone=x=>JSON.parse(JSON.stringify(x)),eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 const c=clone(catalog);
 const status=base.command({op:"status"});
 if(c.schema!=="ggk.research.assets.r1"||c.revision!==status.revision||c.scope!==base.export().scope)throw Error("catalog context");
 if(!Array.isArray(c.source)||new Set(c.source.map(x=>x.id)).size!==c.source.length||!Array.isArray(c.searches)||new Set(c.searches.map(x=>x.id)).size!==c.searches.length)throw Error("catalog identity");
 const byId=new Map(c.source.map(x=>[x.id,x]));const lookup=id=>Object.hasOwn(c.refs,id)?c.refs[id]:null;
 for(const s of c.source)if(!lookup(s.asset)||s.locator.source_id!==s.id)throw Error("source reference");
 for(const s of c.searches)if(!byId.has(s.source)||!lookup(s.asset)||!lookup(s.methodRef))throw Error("search reference");
 for(const d of ["analysis","game","app","unknowns"])for(const x of c[d])if(!lookup(x.asset))throw Error("asset reference");
 function command(r,e){
 if(!r||typeof r.op!=="string")return {status:"rejected"};
 if(r.revision!==undefined&&r.revision!==c.revision)return {status:"rejected",reason:"revision"};
 if(r.op==="assetStatus")return {status:"supported",counts:{source:c.source.length,searches:c.searches.length,analysis:c.analysis.length,game:c.game.length,app:c.app.length,unknowns:c.unknowns.length},revision:c.revision};
 if(r.op==="assetLocate"){const x=byId.get(r.id);return x?{status:"supported",entry:clone(x),ref:clone(lookup(x.asset)),qualification:"projection available; local original not loaded"}:{status:"unknown"};}
 if(r.op==="assetRef"){const x=lookup(r.id);return x?{status:"supported",ref:clone(x)}:{status:"unknown"};}
 if(r.op==="searchPlan"){
 if(!Array.isArray(r.sources)||!r.sources.length||!Array.isArray(r.terms)||!r.terms.length||!r.terms.every(t=>typeof t==="string"&&t.length)||!r.sources.every(t=>typeof t==="string"&&t.length)||r.method!=="case_insensitive_literal_line_scan")return {status:"rejected",reason:"explicit bounded search required"};
 const reuse=[],missing=[];for(const id of [...new Set(r.sources)])for(const term of [...new Set(r.terms)]){
 const s=c.searches.find(x=>x.source===id&&x.method===r.method&&x.terms.some(t=>t.toLowerCase()===term.toLowerCase()));
 if(s)reuse.push({source:id,term,search:s.id,asset:s.asset,priorHits:s.hitTerms.some(t=>t.toLowerCase()===term.toLowerCase()),qualification:"reported exact literal scan only"});
 else missing.push({source:id,term});}
 return {status:missing.length?"partial":"supported",reuse,missing,qualification:"does not prove semantic absence; changed search method or source revision requires new evidence"};
 }
 if(r.op==="researchAssets")return {status:"supported",entries:clone(c[r.domain]??[]),qualification:"stored candidate assets"};
 return base.command(r,e);
 }
 return {command,export:()=>({workspace:base.export(),catalog:clone(c)})};
}
function loadResearch(snapshot,expected,catalog){return researchAssets(loadEnergy(snapshot,expected),catalog);}


function applyContribution(workspace,catalog,b,expected){
 const clone=x=>JSON.parse(JSON.stringify(x)),canon=x=>JSON.stringify(x),w=clone(workspace),c=clone(catalog),v=clone(b);
 if(v.schema!=="ggk.research.contribution.r1"||v.revision!==w.revision||v.scope!==w.scope||c.revision!==w.revision||canon(v.refs)!==canon(expected.refs)||v.id!==expected.id)throw Error("contribution context");
 const unique=(arr)=>new Set(arr.map(x=>x.id)).size===arr.length;
 for(const k of ["source","searches","analysis","unknowns","claims","objects"])if(!Array.isArray(v[k])||!unique(v[k]))throw Error("invalid contribution "+k);
 let inserted={refs:0,source:0,searches:0,analysis:0,unknowns:0,claims:0,objects:0};
 for(const [k,r] of Object.entries(v.refs)){if(!r.ref||!r.path||!/^[a-f0-9]{40}$/.test(r.blob))throw Error("reference shape");if(c.refs[k]&&canon(c.refs[k])!==canon(r))throw Error("ref conflict");if(!c.refs[k]){c.refs[k]=r;inserted.refs++}}
 function merge(target,incoming,key,compatible){for(const x of incoming){const prior=target.find(y=>y.id===x.id);if(prior){if(!compatible(prior,x))throw Error("conflict "+key+":"+x.id)}else{target.push(x);inserted[key]++}}}
 const exact=(x,y)=>canon(x)===canon(y);
 for(const s of v.source)if(!c.refs[s.asset]||s.locator.source_id!==s.id)throw Error("source");
 merge(c.source,v.source,"source",(x,y)=>exact(x.locator,y.locator));
 for(const s of v.searches)if(!c.source.some(x=>x.id===s.source)||!c.refs[s.asset]||!c.refs[s.methodRef])throw Error("search");
 merge(c.searches,v.searches,"searches",exact);
 for(const k of ["analysis","unknowns"]){for(const x of v[k])if(!c.refs[x.asset])throw Error("asset");merge(c[k],v[k],k,exact)}
 for(const x of v.claims){if(x.qualification!=="native_observation"||!x.evidence?.length||!x.evidence.every(z=>Object.values(c.refs).some(r=>r.blob===z.asset)&&c.source.some(s=>s.id===z.source&&exact(s.locator,z.locator))))throw Error("claim evidence");}
 merge(w.view.objects,v.objects,"objects",exact);for(const x of v.claims)if(!w.view.objects.some(y=>y.id===x.subject))throw Error("subject");
 merge(w.view.claims,v.claims,"claims",exact);
 if(Object.values(inserted).some(Boolean)){w.view.schema="ggk.unified.candidate.energy-r3";for(const r of Object.values(v.refs))if(!w.view.inputs.includes(r.blob))w.view.inputs.push(r.blob);w.ledger.push({seq:w.ledger.length+1,op:"applyResearchContribution",status:"partial"});}
 return {workspace:w,catalog:c,inserted};
}
module.exports={loadResearch,loadEnergy,load,study,makeWorkspace,applyContribution};
