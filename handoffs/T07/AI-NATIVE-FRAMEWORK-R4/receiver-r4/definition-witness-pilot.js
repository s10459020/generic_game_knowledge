// R4 focused structural witness alternatives and historical ID audit. node definition-witness-pilot.js UNITS_01.json BUILDINGS_01.json contribution.json
const pins=[
  {
    "id": "units",
    "path": "handoffs/T20/CROSS-FAMILY-WIKI-R1/return/UNITS_01.json",
    "ref": "8e022e161cedb566fa3b1a1a910c34afb23093e0",
    "blob": "57c8d1fa086c0e314f2801bbd174a176fc3c09c9"
  },
  {
    "id": "buildings",
    "path": "handoffs/T20/CROSS-FAMILY-WIKI-R1/return/BUILDINGS_01.json",
    "ref": "8e022e161cedb566fa3b1a1a910c34afb23093e0",
    "blob": "a1b7f464f13c7ceab6daa96be24d8519d776213c"
  },
  {
    "id": "registry",
    "path": "handoffs/T07/AI-NATIVE-FRAMEWORK-R3/native-converter-registry-r1/contribution.json",
    "ref": "60175050d373a55430917a3d69f5dac1260e9bb9",
    "blob": "1b2e9363e4bd3cd9d376b2a7914a43202f44e3e4"
  }
];
function proofStudy(data,pins){
 const stable=x=>JSON.stringify(x,(_,v)=>v&&typeof v==="object"&&!Array.isArray(v)?Object.fromEntries(Object.entries(v).sort(([a],[b])=>a.localeCompare(b))):v);
 const rows=data.units.rows.filter(r=>r.definition?.spawner);
 const loc=r=>stable([r.archive,r.member,r.occurrence,r.sha256,r.definition.name,r.definition.source_line]);
 const allObs=new Set(rows.map(loc));
 const groups=Object.groupBy(rows,r=>r.archive);
 const rules=["object","property","relationship","mechanism","state"];
 // A reusable rule and its structural witness are separate prerequisites.
 // Support must satisfy field profile and scope, not simply have any observation.
 const fields=["amount_on_single_spawn","blueprint","defend_radius","max_spawn","spawn_type","time_to_spawn"];
 const eligible=r=>fields.every(f=>typeof r.definition.spawner[f]==="string");
 function graph(mode,remove=[],changedRules=[]){
  const available=new Set([...allObs].filter(o=>!remove.includes(o))),out={};
  for(const [archive,rs] of Object.entries(groups)){
   const witnesses=rs.filter(eligible).map(loc);
   const def=Object.fromEntries(rules.map(k=>[k,!changedRules.includes(k)&&(mode==="first"?available.has(witnesses[0]):witnesses.some(o=>available.has(o)))]));
   const records=rs.map(r=>({id:loc(r),valid:available.has(loc(r))&&rules.every(k=>def[k])}));
   out[archive]={witnesses:witnesses.length,def,records};
  }return out;
 }
 const first=rows[0],obs=loc(first),archive=first.archive,base=graph("any"),old=graph("first",[obs]),fixed=graph("any",[obs]);
 const count=g=>Object.values(g).flatMap(x=>x.records).filter(x=>x.valid).length;
 const allInScope=groups[archive].map(loc),lost=graph("any",allInScope),changed=graph("any",[],["mechanism"]);
 // Independently audit only the seven R3 building occurrence identities against historical building projection.
 let objects=[];function walk(v){if(!v||typeof v!=="object")return;if(v.schema==="ggk.record.r3"&&v.kind==="game.object"){objects.push(v);return}Object.values(v).forEach(walk)}walk(data.registry);
 const audit=objects.map(o=>{const [snap,rev,archive,member,occ,digest]=JSON.parse(o.content.semanticId);let hits=data.buildings.rows.filter(r=>r.archive===archive||r.archive.endsWith("/"+archive)).filter(r=>r.member===member&&r.occurrence===occ&&r.sha256===digest);return {id:o.id,matches:hits.length,declarations:hits.map(x=>({name:x.definition.name,line:x.definition.source_line}))}});
 const checks={all36:count(base)===36,profilesEligible:rows.every(eligible),oldFanout:count(old)<35,alternateWitnessRetains35:count(fixed)===35,firstOwnCaseInvalid:!fixed[archive].records.find(r=>r.id===obs).valid,unrelatedArchiveRetained:Object.keys(groups).filter(k=>k!==archive).every(k=>stable(fixed[k])===stable(base[k])),allWitnessesWithdrawn:Object.values(lost[archive].def).every(x=>x===false),ruleRevisionInvalidatesMechanism:Object.values(changed).every(g=>g.def.mechanism===false&&g.def.property===true),sevenRegistryIdentities:audit.length===7,uniqueHistoricalMatch:audit.every(a=>a.matches===1)};
 return {groups:Object.entries(groups).map(([archive,rs])=>({archive,count:rs.length})),counts:{base:count(base),firstOnlyAfterWithdrawal:count(old),alternativeAfterWithdrawal:count(fixed),firstArchive:archive,allScopeWithdrawal:count(lost)},audit,checks,limits:["Scoped structural witnesses only; a witness is not effective semantic proof. Alternative proof graph is a separate focused pilot, not a patch to the unified exchange runtime.","A Definition rule change invalidates the selected profile use; record version migration and alternative independent evidence for semantic admission remain unimplemented.","R3 audit compares seven selected native occurrence IDs to fixed historical projection, not all accepted records or raw originals."]};
}
const fs=require('fs');const data=Object.fromEntries(pins.map((p,i)=>[p.id,JSON.parse(fs.readFileSync(process.argv[i+2],'utf8'))]));const result=proofStudy(data,pins);console.log(JSON.stringify(result,null,2));if(!Object.values(result.checks).every(Boolean))process.exitCode=1;
