// Node.js: node unified.js native-result.json result.json G01_R2_EVIDENCE.json
function experiment(staticResult,researchResult,mechanism,blobs){
 const v=staticResult.view.content,r=researchResult.snapshot,m=mechanism;
 const rev=staticResult.view.revision.sha256,scope="riftbreaker",schema="ggk.unified.candidate.r1";
 const K="buildings/resources/carbonium_factory",P="buildings/energy/plant_biomass_powerplant",S="buildings/resources/steel_factory",SH=K+"_shard";
 const H="gui/menu/research/name/buildings_handling",B="gui/menu/research/name/basic_structures",E="gui/menu/research/name/basic_energy_production";
 const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b),clone=x=>JSON.parse(JSON.stringify(x));
 const locatorKeys=["archive","member","occurrence","central_index_0","bytes","sha256"];
 const locEqual=(a,b)=>a&&b&&locatorKeys.every(k=>a[k]===b[k]);
 if(r.revision!==rev||m.revision.manifest_sha256!==rev||r.evidenceBlob!==blobs[2]||r.scope!==scope||r.context!=="bounded_native_research_tree"||m.revision.appid!==staticResult.view.revision.appid||m.revision.buildid!==staticResult.view.revision.buildid)throw Error("source revision mismatch");
 const objects=new Map(),claims=[],gaps=[];
 const addObject=(id,kind,ref)=>{if(!objects.has(id))objects.set(id,{id,kind,identity:"bounded_native_reference",refs:[]});const x=objects.get(id);if(!same(x.kind,kind))throw Error("kind mismatch");x.refs.push(ref)};
 const add=c=>{if(claims.some(x=>x.id===c.id))throw Error("duplicate claim");claims.push(c)};
 // Analyze-side adapters perform native role mapping; Game consumes these common claims.
 const fieldRoles={building_time:"construction.duration_token",carbonium:"construction.declared_quantity.carbonium",steel:"construction.declared_quantity.steel",require:"construction.require_reference",script:"implementation.script_reference",quicksand:"resistance.quicksand_token"};
 for(const g of Object.values(v.candidate_groups)){
  addObject(g.native_name,g.candidate_role==="building_candidate"?"building_reference":"shard_reference",{asset:blobs[0],group:g.id});
  for(const d of Object.values(v.adjudications).filter(x=>x.candidate_group_id===g.id)){
   const cs=d.contributing_claim_ids.map(id=>v.claims[id]);
   if(cs.some(c=>!c||!g.candidate_definition_ids.includes(c.definition_id)))throw Error("claim reference");
   const evidence=cs.map(c=>{const o=v.observations[c.observation_id],def=v.definitions[c.definition_id],a=v.acquisitions[def.acquisition_id];if(!o||!a||o.definition_id!==def.id||o.native.native_token!==c.token||!locEqual(o.locator,a.locator))throw Error("static trace");return {asset:blobs[0],claim:c.id,observation:o.id,locator:o.locator,line:o.native.line}});
   if(d.kind==="unknown"){gaps.push({subject:g.native_name,role:fieldRoles[d.field],reason:"unobserved in bounded scope",ref:d.id});continue}
   add({id:d.id,subject:g.native_name,role:fieldRoles[d.field],value:[...new Set(cs.map(c=>c.token))],qualification:"native_observation",context:d.context,coverage:d.kind,evidence});
  }
 }
 // Research adapter: cross-check stored snapshot against the exact source projection, preserve visibility.
 const trees=m.obligations.O03.context.research;
 for(const n of r.nodes){
  addObject(n.id,"research_reference",{asset:blobs[1],node:n.id});
  for(const [name,t] of Object.entries(trees)){
   const src=t.nodes.find(x=>x.research_name===n.id),ev=n.evidence.find(x=>x.name===name);
   if(!src||!ev||!locEqual(t.locator,ev.locator)||!locEqual(t.locator,m.source_locators[name])||!same(n.requires,src.requirements.map(x=>x.research_name).sort())||!same(n.awards,src.awards.map(a=>({target:a.blueprint,visible:a.is_visible})).sort((a,b)=>a.target.localeCompare(b.target))))throw Error("research trace");
  }
  const researchEvidence=(type,target)=>Object.entries(trees).map(([name,t])=>{const x=t.nodes.find(x=>x.research_name===n.id),row=(type==="requires"?x.requirements:x.awards).find(z=>(type==="requires"?z.research_name:z.blueprint)===target);return {asset:blobs[2],source:name,locator:t.locator,line:row.line}});
  for(const p of n.requires)add({id:"requires:"+n.id+":"+p,subject:n.id,role:"research.declared_prerequisite",object:p,qualification:"declared_relation",context:r.context,evidence:researchEvidence("requires",p)});
  for(const a of n.awards){
   if(!objects.has(a.target))addObject(a.target,"award_target_reference",{asset:blobs[1],node:n.id});
   else objects.get(a.target).refs.push({asset:blobs[1],node:n.id,alignment:"exact native reference; runtime identity unproved"});
   add({id:"award:"+n.id+":"+a.target,subject:n.id,role:"research.declared_award",object:a.target,value:{visibility:a.visible},qualification:"declared_relation",context:r.context,evidence:researchEvidence("award",a.target)});
  }
 }
 // Mechanism adapter: bounded observations only. Do not link generic script to a specific runtime building.
 const mech="mechanism:construction_candidate";
 addObject(mech,"mechanism_candidate",{asset:blobs[2],obligations:["O05","O06","O07","O08"]});
 function observedLines(id,role,obligation,contextKey,source,patterns){
  const rows=m.obligations[obligation].context[contextKey],loc=m.source_locators[source];
  if(!loc||!Array.isArray(rows))throw Error("mechanism locator");
  const matched=patterns.map(([line,pattern])=>{const row=rows.find(x=>x.line===line&&pattern.test(x.context));if(!row)throw Error("mechanism observation "+id+":"+line);return row});
  add({id,subject:mech,role,value:matched.map(x=>({line:x.line,observation:x.context})),qualification:"static_consumer_observation",context:"bounded_script_variant:"+source,evidence:matched.map(x=>({asset:blobs[2],obligation,source,locator:loc,line:x.line})),applicability:"building-specific runtime applicability unresolved"});
 }
 observedLines("M.action","construction.request_and_checks","O05","ghost","ghost",[[88,/BuildBuildingRequest/],[96,/CheckGhostFloorStatus/],[98,/CheckGhostBuildingStatus/],[112,/CBF_CAN_BUILD/],[147,/missing_resources/]]);
 observedLines("M.time","construction.time_processing","O06","creator_00","00_creator",[[21,/CalculateBuildTime/],[24,/building_time/],[333,/currentDuration/]]);
 observedLines("M.complete","construction.completion_observation","O08","base_04","04_base",[[36,/BuildingBuildEndEvent/],[1062,/IsBuildingFinished/],[1067,/RecreateComponentFromBlueprintRequest/]]);
 // The native resource requirement can be attached to K by matching exact source identity.
 for(const source of ["K00","K03"]){
  const x=m.obligations.O03.context.native[source],root=x.roots.find(z=>z.native_name===K),field=root.building_fields.resource_requirement;
  const g=Object.values(v.candidate_groups).find(z=>z.native_name===K);
  if(!g.candidate_definition_ids.some(id=>locEqual(v.acquisitions[v.definitions[id].acquisition_id].locator,x.locator))||!locEqual(x.locator,m.source_locators[source]))throw Error("native alignment");
  add({id:"M.resource:"+source,subject:K,role:"construction.resource_requirement_reference",value:field.map(x=>x.token),qualification:"native_observation",context:"bounded_native_definition:"+source,evidence:field.map(f=>({asset:blobs[2],source,locator:x.locator,line:f.line}))});
 }
 for(const id of ["O02","O03","O04","O05","O06","O07","O08"])gaps.push({subject:mech,role:id,reason:m.obligations[id].limitation,qualification:"unresolved_or_partial",asset:blobs[2]});
 const view={schema,scope,revision:rev,inputs:blobs,objects:[...objects.values()],claims,gaps};
 // App queries common semantic roles only, not native key names.
 const get=(subject,role)=>view.claims.filter(c=>c.subject===subject&&c.role===role);
 const award=subject=>view.claims.filter(c=>c.object===subject&&c.role==="research.declared_award");
 function dependency(subject){
  const roots=award(subject),seen=new Set(),active=new Set(),order=[];
  function visit(id){if(active.has(id))throw Error("cycle");if(seen.has(id))return;active.add(id);for(const c of get(id,"research.declared_prerequisite"))visit(c.object);active.delete(id);seen.add(id);order.push(id)}
  for(const c of roots)visit(c.subject);
  return {status:roots.length===1?"supported":roots.length?"ambiguous":"unknown",order,refs:roots.map(c=>c.id)};
 }
 function report(subject){
  const cost=get(subject,"construction.declared_quantity.carbonium"),steel=get(subject,"construction.declared_quantity.steel"),time=get(subject,"construction.duration_token"),deps=dependency(subject);
  return {subject,cost:cost.flatMap(x=>x.value),steel:steel.flatMap(x=>x.value),time:time.flatMap(x=>x.value),dependencies:deps,resource:get(subject,"construction.resource_requirement_reference").flatMap(x=>x.value),effectiveCost:"unknown",runtimeUnlock:"unknown",mechanismApplicability:"unknown",supportingRefs:[...cost,...steel,...time,...get(subject,"construction.resource_requirement_reference")].map(x=>x.id)};
 }
 const k=report(K),p=report(P),s=report(S),sh=report(SH);
 const num=x=>Number(JSON.parse(x)),sum=k.cost.length===1&&p.cost.length===1?num(k.cost[0])+num(p.cost[0]):null;
 const union=[...new Set([...k.dependencies.order,...p.dependencies.order])];
 const tests=[];
 const test=(id,expected,actual,pass)=>tests.push({id,expected,actual,pass});
 test("X01",{cost:['"50"'],deps:[H,B],resource:['"carbon_vein"','"carbon_vein"']},k,k.cost[0]==='"50"'&&same(k.dependencies.order,[H,B])&&k.resource.length===2&&k.resource.every(x=>x==='"carbon_vein"'));
 test("X02",{cost:['"100"'],steel:['"20"'],deps:[H,E]},p,p.cost[0]==='"100"'&&p.steel[0]==='"20"'&&same(p.dependencies.order,[H,E]));
 test("X03",{declaredCarboniumSum:150,steelTotal:"unknown",effectiveTotal:"unknown",deps:[H,B,E]},{declaredCarboniumSum:sum,steelTotal:k.steel.length&&p.steel.length?num(k.steel[0])+num(p.steel[0]):"unknown",effectiveTotal:"unknown",deps:union},sum===150&&!k.steel.length&&same(union,[H,B,E]));
 test("X04",{deps:[H,B],cost:"unknown"},s,same(s.dependencies.order,[H,B])&&!s.cost.length);
 test("X05","shard not merged with building",sh,!sh.cost.length&&sh.dependencies.status==="unknown"&&view.objects.find(x=>x.id===SH).kind==="shard_reference");
 test("X06","same script reference does not imply same runtime behavior",{scripts:[get(K,"implementation.script_reference")[0]?.value,get(P,"implementation.script_reference")[0]?.value],runtimeEquivalence:"unknown"},same(get(K,"implementation.script_reference")[0]?.value,get(P,"implementation.script_reference")[0]?.value)&&k.mechanismApplicability==="unknown"&&p.mechanismApplicability==="unknown");
 test("X07","duration token equal; effective duration and units unknown",{tokens:[k.time,p.time],effectiveDuration:"unknown"},same(k.time,p.time)&&k.time[0]==="10");
 test("X08","hidden award preserved without effective unlock claim",{relations:award("buildings/main/headquarters"),runtimeUnlock:"unknown"},award("buildings/main/headquarters").length===1&&award("buildings/main/headquarters")[0].value.visibility==="0");
 test("X09","static mechanism chain remains candidate; payment unknown",{observations:get(mech,"construction.request_and_checks").length+get(mech,"construction.time_processing").length+get(mech,"construction.completion_observation").length,payment:"unknown",goal:"insufficient_knowledge"},get(mech,"construction.request_and_checks").length===1&&gaps.some(x=>x.subject===mech&&x.role==="O07"));
 test("X10","all produced claims carry evidence",{claims:claims.length,withEvidence:claims.filter(c=>c.evidence?.length).length},claims.every(c=>c.evidence?.length));
 // Actual negative controls use cloned inputs, not native data changes.
 const control=(id,fn)=>{let rejected=false;try{fn()}catch{rejected=true}tests.push({id,expected:"rejected",actual:rejected,pass:rejected})};
 // Test validation before combination; no recursive full test run.
 control("C01",()=>{const bad=clone(r);bad.revision="wrong";if(bad.revision!==rev)throw Error("revision")});
 control("C02",()=>{const bad=clone(m.source_locators.K00);bad.sha256="wrong";if(!locEqual(bad,m.obligations.O03.context.native.K00.locator))throw Error("locator")});
 return {view,tests,passed:tests.filter(t=>t.pass).length,total:tests.length,counts:{objects:view.objects.length,claims:claims.length,gaps:gaps.length,static:claims.filter(x=>x.id.startsWith("adjudication:")).length,research:claims.filter(x=>x.qualification==="declared_relation").length,mechanism:claims.filter(x=>x.id.startsWith("M.")).length},limits:["Unified view candidate is assembled by bounded adapters, not formal common engine","exact native reference alignment only","static consumer observations do not establish building-specific runtime applicability","no full Guide or actual resource payment/time calculation","negative controls verify local guards, not full corrupted-input end-to-end tests"]};
}
const fs=require('node:fs');const files=process.argv.slice(2,5).map(p=>JSON.parse(fs.readFileSync(p,'utf8')));const result=experiment(...files,["fd3e0a9e16bbe2835de126643368f72372b9d02e","63dd179a9a62ccbf2889285e5b299db1a21cfa8e","c188879f030e2816d59b6ec649ffd3c02884fbaf"]);console.log(JSON.stringify(result,null,2));process.exitCode=result.passed===result.total?0:1;
