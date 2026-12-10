// R4 candidate structural discovery pilot. Run node meta-schema-pilot.js UNITS_01.json ITEMS_UPGRADES_02.json
const pins=[
  {
    "id": "UNITS_01",
    "path": "handoffs/T20/CROSS-FAMILY-WIKI-R1/return/UNITS_01.json",
    "ref": "8e022e161cedb566fa3b1a1a910c34afb23093e0",
    "blob": "57c8d1fa086c0e314f2801bbd174a176fc3c09c9"
  },
  {
    "id": "ITEMS_UPGRADES_02",
    "path": "handoffs/T20/CROSS-FAMILY-WIKI-R1/return/ITEMS_UPGRADES_02.json",
    "ref": "8e022e161cedb566fa3b1a1a910c34afb23093e0",
    "blob": "6fabf6745bd8d6e3edcd0551b82ecf0cc0280cfb"
  }
];
const meta={
  "schema": "ggk.research.r4.meta-schema.r1",
  "authority": "candidate",
  "kinds": [
    "object",
    "property",
    "relationship",
    "mechanism",
    "state"
  ],
  "implementedProfile": "literal-group-property",
  "valueTypes": [
    "string",
    "number",
    "boolean",
    "null"
  ],
  "definitionFields": [
    "id",
    "revision",
    "kind",
    "scope",
    "meaning",
    "qualification",
    "semanticLevel",
    "applicability",
    "roles",
    "fields",
    "unknownPolicy",
    "provenance"
  ],
  "roleFields": [
    "id",
    "kind",
    "min",
    "max"
  ],
  "fieldFields": [
    "id",
    "path",
    "types",
    "presencePolicy",
    "quantityKind"
  ],
  "scope": "riftbreaker",
  "unknownPolicy": "open-world"
};
const mapping={
  "id": "native-blueprint-reference@1",
  "sourceFamily": "UNITS_01",
  "group": "spawner",
  "path": [
    "definition",
    "spawner",
    "blueprint"
  ],
  "targetPath": [
    "definition",
    "name"
  ],
  "scopePolicy": "same-projection-and-archive",
  "resultSemantic": "literal-name-match",
  "goalSemantic": "effective-spawn",
  "allowedOperation": "read-existing-projection",
  "qualification": "candidate"
};
function run(data,pins,meta,mapping){
 const canon=x=>JSON.stringify(x,(_,v)=>v&&typeof v==="object"&&!Array.isArray(v)?Object.fromEntries(Object.entries(v).sort(([a],[b])=>a.localeCompare(b))):v);
 const eq=(a,b)=>canon(a)===canon(b),own=(o,k)=>o!==null&&typeof o==="object"&&Object.hasOwn(o,k),get=(o,p)=>p.reduce((v,k)=>own(v,k)?v[k]:undefined,o),type=x=>x===null?"null":typeof x;
 const isGroup=x=>x!==null&&typeof x==="object"&&!Array.isArray(x)&&Object.values(x).every(v=>meta.valueTypes.includes(type(v)));
 const pinFor=id=>pins.find(p=>p.id===id);
 const memberLoc=(family,r)=>({asset:pinFor(family),archive:r.archive,member:r.member,occurrence:r.occurrence,digest:r.sha256,centralIndex:r.central_index});
 const locator=(family,r)=>({...memberLoc(family,r),declaration:{name:r.definition.name,sourceLine:r.definition.source_line}});
 const locKey=(family,r)=>canon(locator(family,r));
 const defId=(family,g)=>"r4:candidate:def:"+canon([meta.scope,family,g]);
 const revision=family=>"candidate-1:"+pinFor(family).blob;
 const refOf=d=>({scope:d.scope,id:d.id,revision:d.revision});
 const exactKeys=(o,keys)=>o&&typeof o==="object"&&Object.keys(o).length===keys.length&&keys.every(k=>own(o,k));
 function discover(family,rows){
   let groups=new Map();
   for(const row of rows)for(const [g,v] of Object.entries(row.definition??{}))if(isGroup(v)&&Object.keys(v).length){let s=groups.get(g)??{count:0,fields:new Map()};s.count++;for(const [f,x] of Object.entries(v)){let z=s.fields.get(f)??{count:0,types:new Set()};z.count++;z.types.add(type(x));s.fields.set(f,z)}groups.set(g,s)}
   return [...groups].sort(([a],[b])=>a.localeCompare(b)).map(([g,s])=>({id:defId(family,g),revision:revision(family),kind:"property",scope:meta.scope,meaning:"Observed literal grouped fields; effective meaning not adjudicated",qualification:"candidate",semanticLevel:"native-projection",applicability:{asset:pinFor(family),groupPath:["definition",g]},roles:[{id:"subject",kind:"object",min:1,max:1}],fields:[...s.fields].sort(([a],[b])=>a.localeCompare(b)).map(([f,z])=>({id:f,path:[f],types:[...z.types].sort(),presencePolicy:"unobserved-if-missing",quantityKind:"not-inferred"})),unknownPolicy:"open-world",provenance:{method:"structural-discovery@1",asset:pinFor(family),observedRows:s.count,fieldCoverage:[...s.fields].sort(([a],[b])=>a.localeCompare(b)).map(([f,z])=>({field:f,observed:z.count}))}}));
 }
 function validateDef(d){
  if(!exactKeys(d,meta.definitionFields)||d.kind!=="property"||d.scope!==meta.scope||d.qualification!=="candidate"||d.semanticLevel!=="native-projection"||d.unknownPolicy!==meta.unknownPolicy||typeof d.meaning!=="string"||!d.meaning)return false;
  if(!Array.isArray(d.roles)||d.roles.length!==1||!exactKeys(d.roles[0],meta.roleFields)||!eq(d.roles[0],{id:"subject",kind:"object",min:1,max:1}))return false;
  const p=d.applicability?.asset,g=d.applicability?.groupPath;
  if(!p||!pins.some(x=>eq(x,p))||!Array.isArray(g)||g.length!==2||g[0]!=="definition"||typeof g[1]!=="string"||!g[1]||d.id!==defId(p.id,g[1])||d.revision!==revision(p.id)||!eq(d.provenance?.asset,p))return false;
  if(!Array.isArray(d.fields)||!d.fields.length||new Set(d.fields.map(f=>f.id)).size!==d.fields.length)return false;
  return d.fields.every(f=>exactKeys(f,meta.fieldFields)&&typeof f.id==="string"&&!!f.id&&eq(f.path,[f.id])&&Array.isArray(f.types)&&f.types.length&&new Set(f.types).size===f.types.length&&f.types.every(t=>meta.valueTypes.includes(t))&&f.presencePolicy==="unobserved-if-missing"&&f.quantityKind==="not-inferred");
 }
 function project(family,row,def){
   if(!validateDef(def)||def.applicability.asset.id!==family)return {status:"rejected",reason:"definition"};
   let value=get(row,def.applicability.groupPath);
   if(value===undefined)return {status:"unknown",reason:"group-unobserved"};
   if(!isGroup(value))return {status:"definition-gap",reason:"group-shape"};
   if(Object.keys(value).some(k=>!def.fields.some(f=>f.id===k)))return {status:"definition-gap",reason:"new-field"};
   const fields=def.fields.map(f=>own(value,f.id)?{field:f.id,presence:"present",type:type(value[f.id]),token:value[f.id]}:{field:f.id,presence:"unobserved"});
   if(fields.some(f=>f.presence==="present"&&!def.fields.find(z=>z.id===f.field).types.includes(f.type)))return {status:"definition-gap",reason:"new-type"};
   const loc=locator(family,row),source={id:"source:"+canon([loc,def.applicability.groupPath]),kind:"source.projection",locator:loc,path:def.applicability.groupPath,coverage:"selected-projection-only"};
   const observation={id:"observation:"+source.id,kind:"analyze.observation",sourceRef:source.id,fields,qualification:"observed",semanticLevel:"native-projection"};
   const claim={id:"claim:"+observation.id,kind:"analyze.claim",observationRef:observation.id,definitionRef:refOf(def),assertion:{subjectSelector:{kind:"native-declaration",locator:loc},fields},qualification:"candidate"};
   const game={id:"game:"+claim.id,kind:"game.property",definitionRef:refOf(def),analysisClaimRef:claim.id,subjectSelector:claim.assertion.subjectSelector,qualification:"candidate",fields:claim.assertion.fields};
   return {status:"ok",source,observation,claim,game};
 }
 const defs=[],perFamily={},projected=[],indices={};
 for(const [family,doc] of Object.entries(data)){const rows=doc.rows,ds=discover(family,rows);defs.push(...ds);indices[family]=new Map(rows.map(r=>[locKey(family,r),r]));let ok=0,unobserved=0,errors=0;for(const def of ds)for(const row of rows){let p=project(family,row,def);if(p.status==="ok"){ok++;projected.push(p)}else if(p.status==="unknown")unobserved++;else errors++}const members=new Map();for(const r of rows){const k=canon(memberLoc(family,r));members.set(k,(members.get(k)??0)+1)}perFamily[family]={rows:rows.length,uniqueDeclarations:indices[family].size,multiDeclarationMembers:[...members.values()].filter(n=>n>1).length,definitions:ds.length,projected:ok,unobserved,errors,groups:ds.map(d=>({group:d.applicability.groupPath[1],count:d.provenance.observedRows,fields:d.fields.length}))}}
 function search(selector,rows){
   if(selector.operation!=="read-existing-projection"||selector.family!==mapping.sourceFamily||!eq(selector.path,mapping.targetPath)||!eq(selector.asset,pinFor(selector.family)))return {status:"rejected",hits:[],coverage:"none"};
   const hits=rows.filter(r=>r.archive===selector.archive&&get(r,selector.path)===selector.token).map(r=>locator(selector.family,r));
   return {status:hits.length===1?"unique-projection-hit":hits.length===0?"not-found-in-selected-projection":"ambiguous",hits,coverage:"only selected rows, not native universe"};
 }
 function expand(row,rows){
   const family=mapping.sourceFamily,token=get(row,mapping.path);
   if(typeof token!=="string"||!token)return null;
   const source=locator(family,row),demand={id:"demand:"+canon([mapping.id,source,token,mapping.goalSemantic]),kind:"app.demand",goal:mapping.goalSemantic,subjectSelector:{kind:"native-declaration",locator:source},targetSelector:{kind:"literal-token",token},status:"open"};
   const gap={id:"gap:"+demand.id,kind:"analyze.gap",demandRef:demand.id,reason:"literal target identity and effective behavior distinct"};
   const selector={operation:mapping.allowedOperation,family,asset:pinFor(family),archive:row.archive,path:mapping.targetPath,token};
   const searchResult=search(selector,rows);
   const result={kind:"app.result",declarationAnswer:token,identityStatus:searchResult.status,gameEffectStatus:"insufficient_evidence",qualification:"bounded-projection-only",unresolved:[demand.id],sourceHits:searchResult.hits};
   return {demand,gap,selector,searchResult,result};
 }
 const units=data.UNITS_01.rows,spawners=units.filter(r=>typeof get(r,mapping.path)==="string"),chains=spawners.map(r=>expand(r,units)),counts=chains.reduce((a,x)=>(a[x.searchResult.status]=(a[x.searchResult.status]??0)+1,a),{});
 const wing00=spawners.find(r=>r.archive==="packs/00_win_data.zip"&&r.definition.name==="units/ground/spawner_wingmite"),wing03=spawners.find(r=>r.archive==="packs/03_win_data.zip"&&r.definition.name==="units/ground/spawner_wingmite"),w00=expand(wing00,units),w03=expand(wing03,units);
 const clone=x=>JSON.parse(JSON.stringify(x)),first=defs.find(d=>d.applicability.groupPath[1]==="spawner"),sample=spawners[0];
 const duplicate=clone(first);duplicate.fields.push(clone(duplicate.fields[0]));const forged=clone(first);forged.qualification="supported";const wrongRole=clone(first);wrongRole.roles[0].max=0;const wrongPin=clone(first);wrongPin.applicability.asset.blob="other";
 const changed=clone(sample);changed.definition.spawner.new_field="7";const changedType=clone(sample);changedType.definition.spawner.amount_on_single_spawn={bad:true};const missing=clone(sample);delete missing.definition.spawner.max_spawn;
 const missingResult=project("UNITS_01",missing,first),hit=units.find(r=>r.archive===wing00.archive&&r.definition.name===w00.selector.token),ambiguous=expand(wing00,[...units,{...hit,occurrence:hit.occurrence+100}]),withdrawn=expand(wing00,units.filter(r=>locKey("UNITS_01",r)!==locKey("UNITS_01",hit)));
 const badSelector={...w00.selector,operation:"execute-game"},keys=new Set(projected.map(p=>p.game.id)),oldKeys=new Set(projected.map(p=>canon([{...p.source.locator,declaration:undefined},p.source.path])));
 const checks={
 definitionsValid:defs.every(validateDef),twoFamilyExtension:perFamily.UNITS_01.definitions===5&&perFamily.ITEMS_UPGRADES_02.definitions===2,
 allPresentGroupsRepresented:projected.length===1062&&Object.values(perFamily).every(x=>x.errors===0),
 noDuplicateRecord:keys.size===projected.length,allDeclarationsUnique:Object.values(perFamily).every(x=>x.rows===x.uniqueDeclarations),oldLocatorCollision:oldKeys.size<keys.size,
 exactValueRoundTrip:projected.every(p=>{const family=p.source.locator.asset.id,row=indices[family].get(canon(p.source.locator));return row&&eq(Object.fromEntries(p.game.fields.filter(x=>x.presence==="present").map(x=>[x.field,x.token])),get(row,p.source.path))}),
 traceChain:projected.every(p=>p.observation.sourceRef===p.source.id&&p.claim.observationRef===p.observation.id&&p.game.analysisClaimRef===p.claim.id&&eq(p.game.definitionRef,p.claim.definitionRef)),
 candidatesNotTruth:projected.every(p=>p.game.qualification==="candidate"&&p.claim.qualification==="candidate"),
 duplicatesRejected:!validateDef(duplicate),forgedAdmissionRejected:!validateDef(forged),wrongRoleRejected:!validateDef(wrongRole),wrongPinRejected:!validateDef(wrongPin),
 newFieldGap:project("UNITS_01",changed,first).status==="definition-gap",newTypeNotAdmitted:project("UNITS_01",changedType,first).status==="definition-gap",missingNotZero:missingResult.game.fields.find(x=>x.field==="max_spawn").presence==="unobserved"&&!own(missingResult.game.fields.find(x=>x.field==="max_spawn"),"token"),
 reverseSearch36:chains.length===36,unique32:counts["unique-projection-hit"]===32,missing4:counts["not-found-in-selected-projection"]===4,
 variantSeparated:w00.selector.token!==w03.selector.token&&w00.searchResult.hits.every(x=>x.archive===wing00.archive)&&w03.searchResult.hits.every(x=>x.archive===wing03.archive),
 ambiguityNoFirstHit:ambiguous.searchResult.status==="ambiguous",withdrawalOpen:withdrawn.searchResult.status==="not-found-in-selected-projection"&&withdrawn.result.gameEffectStatus==="insufficient_evidence",
 illegalOperationRejected:search(badSelector,units).status==="rejected",
 noEffectiveAdmission:chains.every(x=>x.result.gameEffectStatus==="insufficient_evidence"&&x.demand.status==="open"),
 deterministicDefinition:canon(discover("UNITS_01",units))===canon(discover("UNITS_01",[...units].reverse()))
 };
 return {counts:{definitions:defs.length,projections:projected.length,oldUnique:oldKeys.size,newUnique:keys.size,perFamily,search:counts},checks,definitions:defs,examples:{definition:first,record:project("UNITS_01",sample,first),wing00:w00,wing03:w03,withdrawal:withdrawn.searchResult,ambiguous:ambiguous.searchResult},limits:["Preexisting fixed projections, no new local acquisition.","Only scalar grouped property profile, not all five kinds.","Blueprint mapping and goal manually declared, not inferred semantics.","Trace IDs are research IR, not canonical R3 refs; no formal admission."]};
}
const fs=require('fs');const data=Object.fromEntries(pins.map((p,i)=>[p.id,JSON.parse(fs.readFileSync(process.argv[i+2],'utf8'))]));const result=run(data,pins,meta,mapping);console.log(JSON.stringify(result,null,2));if(!Object.values(result.checks).every(Boolean))process.exitCode=1;
