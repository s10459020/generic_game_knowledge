// Research prototype; run: node research.js G01_R2_EVIDENCE.json c188879f030e2816d59b6ec649ffd3c02884fbaf
function researchR2(e,blob){
 const rev=e.revision.manifest_sha256, scope="riftbreaker", context="bounded_native_research_tree", schema="ggk.dependency.research.r2";
 const clone=x=>JSON.parse(JSON.stringify(x));
 const canon=x=>JSON.stringify(x);
 const count={source:0,analyze:0};
 function acquire(){count.source++;return {revision:e.revision,locators:e.source_locators,trees:e.obligations.O03.context.research}}
 function analyze(a){count.analyze++;if(a.revision.manifest_sha256!==rev)throw Error("revision");
 const copies=Object.entries(a.trees).map(([name,t])=>{
 const loc=a.locators[name];if(!loc||["archive","member","occurrence","central_index_0","bytes","sha256"].some(k=>loc[k]!==t.locator[k]))throw Error("locator");
 const ids=new Set();return t.nodes.map(n=>{if(ids.has(n.research_name))throw Error("duplicate");ids.add(n.research_name);
 const rows=[...n.requirements,...n.awards];if(rows.some(r=>!Number.isInteger(r.line)||r.line<n.line_start||r.line>n.line_end))throw Error("line");
 return {id:n.research_name,requires:n.requirements.map(r=>r.research_name).sort(),awards:n.awards.map(r=>({target:r.blueprint,visible:r.is_visible})).sort((a,b)=>a.target.localeCompare(b.target)),evidence:{name,locator:loc,block:[n.line_start,n.line_end],requires:n.requirements,awards:n.awards}}}).sort((a,b)=>a.id.localeCompare(b.id))});
 if(copies.length!==3||copies.some(c=>canon(c.map(({evidence,...n})=>n))!==canon(copies[0].map(({evidence,...n})=>n))))throw Error("projection conflict");
 return {schema,scope,context,revision:rev,evidenceBlob:blob,coverage:"three selected nodes; not full tree",nodes:copies[0].map(({evidence,...n},i)=>({...n,evidence:copies.map(c=>c[i].evidence)}))}}
 // Canonical source-derived validation uses evidence reference metadata and cross-copy projected rows, not a stored answer.
 function validateSnapshot(k){
 if(!k||k.schema!==schema||k.scope!==scope||k.context!==context||k.revision!==rev||k.evidenceBlob!==blob||!Array.isArray(k.nodes))return false;
 const expected=Object.entries(e.obligations.O03.context.research);
 if(k.nodes.length!==expected[0][1].nodes.length||new Set(k.nodes.map(n=>n.id)).size!==k.nodes.length)return false;
 return k.nodes.every(n=>Array.isArray(n.evidence)&&n.evidence.length===expected.length&&expected.every(([name,t])=>{
 const orig=t.nodes.find(x=>x.research_name===n.id),r=n.evidence.find(x=>x.name===name);if(!orig||!r)return false;
 return canon(r.locator)===canon(t.locator)&&canon(r.block)===canon([orig.line_start,orig.line_end])&&canon(r.requires)===canon(orig.requirements)&&canon(r.awards)===canon(orig.awards)&&canon(n.requires)===canon(orig.requirements.map(x=>x.research_name).sort())&&canon(n.awards)===canon(orig.awards.map(x=>({target:x.blueprint,visible:x.is_visible})).sort((a,b)=>a.target.localeCompare(b.target)));
 }));
 }
 function session(snapshot){
 let k=snapshot===undefined?null:clone(snapshot);
 if(k&&!validateSnapshot(k))throw Error("invalid snapshot");
 let acquisitions=0;
 const normalize=x=>x.trim().toLowerCase().replace(/[_-]+/g," ").replace(/\s+/g," ");
 const label=id=>normalize(id.split("/").pop());
 function plan(p){
 const base={status:"rejected",order:[],missing:[],issues:[]};
 if(!p||typeof p!=="object"||Array.isArray(p))return {...base,issues:["invalid problem"]};
 const allowed=new Set(["goals","owned","constraints","qualification","scope","revision","context"]);
 if(Object.keys(p).some(x=>!allowed.has(x)))return {...base,issues:["unrecognized problem field"]};
 if((p.scope??scope)!==scope||(p.revision??rev)!==rev||(p.context??context)!==context)return {...base,issues:["scope/revision/context mismatch"]};
 if(!Array.isArray(p.goals)||!p.goals.length||!p.goals.every(g=>g&&["research","award_relation"].includes(g.kind)&&typeof g.subject==="string"&&g.subject.trim()&&Object.keys(g).every(x=>["kind","subject"].includes(x)))||!Array.isArray(p.owned)||!p.owned.every(x=>typeof x==="string"&&x.trim()))return {...base,issues:["invalid goals or owned set"]};
 const constraints=p.constraints??{};
 if(!constraints||typeof constraints!=="object"||Array.isArray(constraints))return {...base,issues:["invalid constraints"]};
 if(p.qualification!==undefined&&p.qualification!=="declared_dependency")return {...base,status:"unsupported",missing:["requested effective/runtime qualification not proved"]};
 if(!k){k=analyze(acquire());acquisitions++}
 const nodes=new Map(k.nodes.map(n=>[n.id,n])),awards=[...new Set(k.nodes.flatMap(n=>n.awards.map(a=>a.target)))];
 function resolve(q,ids){const exact=ids.filter(x=>x===q);return exact.length?exact:ids.filter(x=>label(x)===normalize(q))}
 const owned=new Set(),issues=[],missing=[],roots=[],relations=[];
 for(const x of p.owned){const ids=resolve(x,[...nodes.keys()]);if(ids.length!==1){issues.push({kind:"unresolved_owned",subject:x,candidates:ids});continue}owned.add(ids[0])}
 for(const g of p.goals){const ids=resolve(g.subject,g.kind==="research"?[...nodes.keys()]:awards);
 if(ids.length!==1){missing.push({kind:ids.length?"ambiguous_subject":"unobserved_subject",subject:g.subject,candidates:ids});continue}
 if(g.kind==="research"){roots.push(ids[0]);continue}
 const rs=k.nodes.flatMap(n=>n.awards.filter(a=>a.target===ids[0]).map(a=>({research:n.id,target:a.target,visibility:a.visible,evidence:n.evidence.map(z=>({source:z.name,locator:z.locator,line:z.awards.find(x=>x.blueprint===a.target).line}))})));
 relations.push(...rs);if(rs.length!==1){missing.push({kind:"ambiguous_award",subject:g.subject});continue}roots.push(rs[0].research);
 }
 for(const [name,value] of Object.entries(constraints))missing.push({kind:"unverified_constraint",name,value});
 const order=[],used=new Set(),active=new Set();let fatal=null;
 function visit(id){if(active.has(id)){fatal="cycle";return}if(used.has(id))return;const n=nodes.get(id);if(!n){missing.push({kind:"missing_dependency",id});return}active.add(id);for(const d of n.requires){if(owned.has(id)&&!owned.has(d))issues.push({kind:"input_conflict",id,requires:d});visit(d)}active.delete(id);used.add(id);if(!owned.has(id))order.push(id)}
 roots.forEach(visit);
 const status=fatal??(issues.some(x=>x.kind==="input_conflict")?"input_conflict":missing.length||issues.length?(roots.length?"partial":"blocked"):"supported");
 return {status,order:fatal||status==="input_conflict"?[]:order,issues,missing,relations,used:[...used],qualification:"declared_dependency",coverage:k.coverage,notProven:["runtime unlock","effective mode","research action legality","cost","duration"],snapshotUsed:true}
 }
 return {plan,export:()=>clone(k),acquisitions:()=>acquisitions}
 }
 const H="gui/menu/research/name/buildings_handling",B="gui/menu/research/name/basic_structures",E="gui/menu/research/name/basic_energy_production",K="buildings/resources/carbonium_factory",P="buildings/energy/plant_biomass_powerplant";
 const award=subject=>({kind:"award_relation",subject}),research=subject=>({kind:"research",subject});
 const cases=[
 ["U01",{goals:[award("solar panels")],owned:[]},"supported",[H,E]],
 ["U02",{goals:[award("steel factory")],owned:[H,E]},"supported",[B]],
 ["U03",{goals:[research(B)],owned:[]},"supported",[H,B]],
 ["U04",{goals:[award("headquarters")],owned:[]},"supported",[H,B]],
 ["U05",{goals:[award("headquarters lvl 2")],owned:[H]},"supported",[B]],
 ["U06",{goals:[award(K),award(P)],owned:[]},"supported",[H,B,E]],
 ["U07",{goals:[award("Carbonium Factory")],owned:[]},"supported",[H,B]],
 ["U08",{goals:[award(K)],owned:[H,B],qualification:"runtime_unlock"},"unsupported",[]],
 ["U09",{goals:[award(K)],owned:[],constraints:{mode:"survival"}},"partial",[H,B]],
 ["U10",{goals:[award(K)],owned:[],constraints:{maxCarbonium:0}},"partial",[H,B]],
 ["U11",{goals:[award(K)],owned:["unknown:tech"]},"partial",[H,B]],
 ["U12",{goals:[award(K)],owned:H},"rejected",[]],
 ["U13",{goals:[award(K)],owned:[],context:"different"},"rejected",[]],
 ["U14",{goals:[award("unobserved")],owned:[]},"blocked",[]],
 ["N01",{goals:[award(K),award("unobserved")],owned:[]},"partial",[H,B]],
 ["N02",{goals:[award(K)],owned:[B]},"input_conflict",[]],
 ["N03",{goals:[award(K)],owned:[H,B]},"supported",[]],
 ["N04",{goals:[award(K)],owned:[],maxCarbonium:0},"rejected",[]]];
 const s=session(),tests=[];
 for(const [id,p,status,order] of cases){const result=s.plan(p);tests.push({id,expected:{status,order},actual:{status:result.status,order:result.order,missing:result.missing,issues:result.issues,visibility:result.relations?.map(x=>x.visibility)},pass:result.status===status&&canon(result.order)===canon(order)&&(id!=="U04"||result.relations[0].visibility==="0")})}
 const saved=JSON.stringify(s.export()),before={...count};
 const restored=session(JSON.parse(saved));const reused=restored.plan({goals:[award(P)],owned:[H]});
 tests.push({id:"P01",expected:"new session, no acquisition or analysis",actual:{status:reused.status,order:reused.order,source:count.source-before.source,analyze:count.analyze-before.analyze},pass:reused.status==="supported"&&canon(reused.order)===canon([E])&&count.source===before.source&&count.analyze===before.analyze});
 for(const [id,mutate] of [["P02",k=>k.revision="wrong"],["P03",k=>k.nodes[0].requires=[]],["P04",k=>k.nodes[0].evidence[0].awards[0].line++],["P05",k=>k.nodes[0].awards[0].visible="wrong"]]){const k=JSON.parse(saved);mutate(k);let rejected=false;try{session(k)}catch{rejected=true}tests.push({id,expected:"reject modified snapshot",actual:rejected,pass:rejected})}
 return {tests,passed:tests.filter(x=>x.pass).length,total:tests.length,counts:count,snapshot:JSON.parse(saved),limits:["same process serialization/reload; not actual independent process or persistent storage","snapshot verification rereads provided projection in memory","bounded exact/normalized identifier resolution, not general natural-language understanding","unverified constraints recorded, not solved","no runtime unlock or action inference"]};
}
const fs=require('node:fs');const result=researchR2(JSON.parse(fs.readFileSync(process.argv[2],'utf8')),process.argv[3]);console.log(JSON.stringify(result,null,2));process.exitCode=result.passed===result.total?0:1;
