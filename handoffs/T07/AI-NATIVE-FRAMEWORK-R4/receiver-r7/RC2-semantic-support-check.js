// Bounded historical RC2 semantic bridge and support graph, no new admission.
const pins=[
  {
    "id": "manifest",
    "path": "handoffs/T07/AI-NATIVE-FRAMEWORK-R3/source-discovery-integration-r1/manifest-reconciled.json",
    "ref": "3807eda37e1fb39e5203f88a45c597ffd3b1c5f3",
    "blob": "d66a4ffc64d52ffb2c74879f64042dec8cdea530"
  },
  {
    "id": "converter",
    "path": "handoffs/T07/AI-NATIVE-FRAMEWORK-R3/native-converter-registry-r1/contribution.json",
    "ref": "60175050d373a55430917a3d69f5dac1260e9bb9",
    "blob": "1b2e9363e4bd3cd9d376b2a7914a43202f44e3e4"
  },
  {
    "id": "resource",
    "path": "handoffs/T07/AI-NATIVE-FRAMEWORK-R3/energy-pilot-3/contribution.json",
    "ref": "68ad837ca905328b776df5e93409a3de3dc9c865",
    "blob": "8c924dabae97727e0aab7dcc7f2ba4bf1986cdca"
  },
  {
    "id": "wiki",
    "path": "handoffs/T07/AI-NATIVE-FRAMEWORK-R3/wiki-adoption-receiving-r1/contribution.json",
    "ref": "b9ad83ad607fd7bdf8c6a98529d3afe851fa45b2",
    "blob": "b8b268481bea58693d5046c20eb586ccae563608"
  },
  {
    "id": "candidate",
    "path": "handoffs/T07/AI-NATIVE-FRAMEWORK-R3/riftbreaker-energy-pilot-1.json",
    "ref": "6df2237716a0bf10db592fc7cd728049e2bfd9f6",
    "blob": "418c08c2a7ba8db280d4453db089bee22afbcbd2"
  },
  {
    "id": "research",
    "path": "handoffs/T07/AI-NATIVE-FRAMEWORK-R3/research-path-pilot-1/contribution.json",
    "ref": "b243cfe1fe47d299f99b18347e5bd2d84707bf9b",
    "blob": "e3c76b850b1dc4e08b66f4233393a36d1116c932"
  },
  {
    "id": "variant",
    "path": "handoffs/T07/AI-NATIVE-FRAMEWORK-R3/variant-comparison-r1/contribution.json",
    "ref": "0286a62663e6ad707b74a958ac12e2f8ca958ac3",
    "blob": "332e5d7f8646cf81169728dd33abc7c6c680bee6"
  }
];
function audit(data,pins){
 const canon=x=>JSON.stringify(x,(_,v)=>v&&typeof v==="object"&&!Array.isArray(v)?Object.fromEntries(Object.entries(v).sort(([a],[b])=>a.localeCompare(b))):v),eq=(a,b)=>canon(a)===canon(b),clone=x=>JSON.parse(JSON.stringify(x));
 const key=r=>r&&typeof r.scope==="string"&&typeof r.id==="string"&&typeof r.revision==="string"?canon([r.scope,r.id,r.revision]):null;
 const ref=r=>({scope:r.scope,id:r.id,revision:r.context.knowledgeRevision});
 function collect(o){const a=[];function w(x){if(!x||typeof x!=="object")return;if(x.schema==="ggk.record.r3"){a.push(x);return}Object.values(x).forEach(w)}w(o);return a}
 const acceptedPins=pins.filter(p=>["converter","resource","wiki"].includes(p.id)&&data.manifest.datasets.some(d=>d.domain==="game"&&d.status.startsWith("accepted")&&d.location.digest===p.blob&&d.location.revision===p.ref));
 const rows=pins.filter(p=>p.id!=="manifest").flatMap(p=>collect(data[p.id]));
 const registry=new Map(),collisions=[];for(const r of rows){let k=key(ref(r));if(registry.has(k)&&!eq(registry.get(k),r))collisions.push(k);registry.set(k,r)}
 const admitted=acceptedPins.flatMap(p=>collect(data[p.id])).filter(r=>r.qualification==="supported");
 const admittedKeys=new Set(admitted.map(r=>key(ref(r))));
 const game=admitted.filter(r=>r.kind.startsWith("game."));
 const get=(r,idx=registry)=>idx.get(key(r));
 const ctx=r=>r.context.sourceSnapshot;
 const profile=r=>get(r.content.definitionRef)?.id.split(":").at(-1);
 const claimRef=r=>r.content.analysisClaimRef??r.content.extensions?.analysisClaimRef;
 const typ=(r,t)=>r?.kind===t;
 const sameContext=(a,b)=>!!a&&!!b&&eq(ctx(a),ctx(b));
 function semantic(r,idx=registry){
  const c=r.content,issues=[],gaps=[],lookup=(p,t)=>{let x=get(p,idx);return x&&(!t||x.kind===t)&&sameContext(x,r)?x:null};
  const d=lookup(c.definitionRef,"game.definition");
  if(r.kind==="game.definition")return {issues,gaps:["semantic_definition_admission_not_recreated"]};
  if(!d||!admittedKeys.has(key(c.definitionRef)))issues.push("definition");
  else if(d.content.knowledgeKind!==r.kind.split(".").at(-1))issues.push("definition-kind");
  const p=d?.id.split(":").at(-1);
  const target=(p,t)=>{let a=lookup(p,"game.object");return a&&profile(a)===t&&admittedKeys.has(key(p))?a:null};
  if(r.kind==="game.object"){
   if(typeof c.semanticId!=="string"||!c.semanticId)issues.push("identity");
   if(p==="research-token-ref"&&!/^(research_name|award_blueprint):/.test(c.semanticId))issues.push("namespace");
   for(const n of c.nativeIdentityRefs??[]){let x=lookup(n);if(!x||!["source.locator","analyze.observation"].includes(x.kind))issues.push("native-identity-ref")}
   for(const n of c.variantRefs??[]){let x=lookup(n);if(!x||!["source.locator","game.object"].includes(x.kind))issues.push("variant-ref")}
  }
  if(r.kind==="game.property"){
   if(!target(c.subjectRef,"building-native-ref"))issues.push("subject");
   if(!Object.hasOwn(c,"value")||!["present","unobserved","absent","not_applicable"].includes(c.presence))issues.push("presence");
  }
  if(r.kind==="game.relationship"){
   let specs=p==="converter-declaration"?[["building","building-native-ref",1,1],["input","resource-native-ref",1,Infinity],["output","resource-native-ref",1,Infinity]]:p==="research-prerequisite-declaration"?[["research","research-token-ref",1,1,"research_name"],["declared_prerequisite","research-token-ref",1,1,"research_name"]]:p==="research-award-declaration"?[["research","research-token-ref",1,1,"research_name"],["award_blueprint","research-token-ref",1,1,"award_blueprint"]]:[];
   if(!specs.length)issues.push("profile");
   for(const [role,t,min,max,ns] of specs){let a=c.participants.filter(x=>x.role===role);if(a.length<min||a.length>max)issues.push("cardinality:"+role);for(const b of a){let x=target(b.ref,t);if(!x)issues.push("role-type:"+role);else if(ns&&!x.content.semanticId.startsWith(ns+":"))issues.push("role-namespace:"+role)}}
   if(c.participants.some(x=>!specs.some(s=>s[0]===x.role)))issues.push("unknown-role");
   if(!lookup(c.groupRef,"analyze.observation"))issues.push("group-ref");
   if(p==="converter-declaration"){
    const a=c.attributes.rows,b=c.participants.filter(x=>x.role!=="building"),o=lookup(c.groupRef,"analyze.observation");
    if(a.length!==b.length||a.some((x,i)=>x.sequence!==i||b[i].role!==(x.direction==="in"?"input":x.direction==="out"?"output":"invalid")||!eq(x.quantity.resourceRef,b[i].ref)||x.quantity.quantityKind!=="declared_token"||[x.quantity.dimension,x.quantity.unit,x.quantity.basis].some(v=>v!=="unknown")))issues.push("ordered-quantity");
    if(!o||!eq(a.map(({sequence,quantity,...native})=>native),o.content.nativeToken))issues.push("native-row-projection");
   }
  }
  let cr=claimRef(r);
  if(!cr)gaps.push("explicit_claim_binding_missing");
  else{
   let cl=lookup(cr,"analyze.claim"),projection=clone(c);delete projection.analysisClaimRef;if(projection.extensions?.analysisClaimRef){delete projection.extensions.analysisClaimRef;if(!Object.keys(projection.extensions).length)delete projection.extensions}
   if(!cl||!admittedKeys.has(key(cr))||cl.qualification!=="supported"||!eq(cl.content.definitionRef,c.definitionRef)||cl.content.assertion.kind!==r.kind||!eq(cl.content.assertion.content,projection))issues.push("claim-projection");
   else for(const mref of cl.content.mappingRefs??[]){let m=lookup(mref,"analyze.mapping");if(!m||!admittedKeys.has(key(mref))||!eq(m.content.targetDefinitionRef,c.definitionRef)||!lookup(m.content.ruleRef,"analyze.rule")||!admittedKeys.has(key(m.content.ruleRef)))issues.push("mapping-rule");else if(m.content.observationRefs.some(o=>!lookup(o,"analyze.observation")))issues.push("observation");}
  }
  return {issues:[...new Set(issues)],gaps};
 }
 const report=game.map(r=>({ref:ref(r),kind:r.kind,...semantic(r)}));
 const relations=game.filter(r=>r.kind==="game.relationship"&&profile(r)==="converter-declaration");
 // Explicit local read-only support profile. Prior historical admission is a root qualification, not R4 admission.
 // Source observation availability plus observed exact row token establishes only a literal occurrence witness.
 const nodes=new Map();const leaf=k=>({tag:"leaf",key:k}),all=children=>({tag:"all",children}),any=children=>({tag:"any",children});
 const add=(id,expr)=>nodes.set(id,expr);
 const rr=r=>key(ref(r)); const obs=rows.filter(r=>r.kind==="analyze.observation"&&r.context.knowledgeRevision==="rb-r3-energy-pilot-1");
 const avail=new Set([...admittedKeys]);
 for(const r of rows.filter(r=>r.kind.startsWith("source.")||r.kind==="analyze.observation"))if(["observed","supported"].includes(r.qualification))avail.add(rr(r));
 // A separate observation node checks its acquired source chain (fixed projections, no re-admission).
 for(const r of obs){const a=get(r.content.acquisitionRef),l=a&&get(a.content.locatorRef),s=l&&get(l.content.snapshotRef),d=s&&get(s.content.sourceDefinitionRef);add("obs:"+rr(r),all([r,a,l,s,d].map(x=>leaf(x?rr(x):"missing"))))}
 const resources=game.filter(r=>r.kind==="game.object"&&profile(r)==="resource-native-ref");
 const witnesses={};
 for(const r of resources){const token=r.content.semanticId,ws=obs.filter(o=>o.content.nativeToken.some(x=>x.resource===token));witnesses[token]=ws.length;add("token:"+rr(r),all([leaf(rr(r)),leaf(key(r.content.definitionRef)),leaf(key(claimRef(r))),any(ws.map(o=>leaf("obs:"+rr(o))))]))}
 for(const r of relations){const c=r.content,o=get(c.groupRef),b=get(c.participants.find(x=>x.role==="building").ref),cl=get(claimRef(r)),mappings=cl.content.mappingRefs.map(x=>get(x));const own=[leaf(rr(r)),leaf(key(c.definitionRef)),leaf(rr(cl)),leaf(rr(b)),leaf(key(b.content.definitionRef)),leaf(key(claimRef(b))),leaf("obs:"+rr(o)),...mappings.flatMap(m=>[leaf(rr(m)),leaf(key(m.content.ruleRef))]),...c.participants.filter(x=>x.role!=="building").map(x=>leaf("token:"+key(x.ref)))];add("relation:"+rr(r),all(own))}
 const evaluate=(root,available,active=new Set())=>{
  if(root.tag==="leaf"){if(active.has(root.key))return false;if(nodes.has(root.key))return evaluate(nodes.get(root.key),available,new Set([...active,root.key]));return available.has(root.key)}
  if(!root.children.length)return false;
  return root.tag==="all"?root.children.every(x=>evaluate(x,available,active)):root.children.some(x=>evaluate(x,available,active))
 };
 const status=available=>relations.map(r=>({id:r.id,usableLiteral:evaluate(leaf("relation:"+rr(r)),available)}));
 const first=relations.find(r=>r.id.endsWith(":K00")),baseline=status(avail);
 const removedObs=new Set(avail);removedObs.delete(key(first.content.groupRef));const local=status(removedObs);
 const removedDef=new Set(avail);removedDef.delete(key(first.content.definitionRef));const definition=status(removedDef);
 const removedTrace=new Set(avail);const history=registry.get(key(first.priorRef));if(history)removedTrace.delete(rr(history));const trace=status(removedTrace);
 const energy=resources.find(r=>r.content.semanticId==="energy");
 const withoutTokenWitnesses=new Set(avail);for(const o of obs.filter(o=>o.content.nativeToken.some(x=>x.resource==="energy")))withoutTokenWitnesses.delete(rr(o));
 const tokenRoot=leaf("token:"+rr(energy));
 // Cycle safety with an independent witness alternative, not source semantics.
 add("cycle-a",any([leaf("cycle-b"),leaf("ground")]));add("cycle-b",all([leaf("cycle-a")]));
 const mutate=(r,f)=>{const a=clone(r);f(a);return semantic(a).issues};
 const checks={acceptedPins:acceptedPins.length===3,game101:game.length===101,noIndexCollision:collisions.length===0,sevenConverters:relations.length===7,
 roleTypeReject:mutate(first,r=>r.content.participants[1].ref=r.content.participants[0].ref).includes("role-type:input"),
 groupRefReject:mutate(first,r=>r.content.groupRef=r.content.definitionRef).includes("group-ref"),
 orderReject:mutate(first,r=>r.content.attributes.rows.reverse()).includes("ordered-quantity"),
 unknownQuantityReject:mutate(first,r=>r.content.attributes.rows[0].quantity.unit="per_second").includes("ordered-quantity"),
 projectionReject:mutate(first,r=>r.content.attributes.rows[0].value_token='"999"').includes("claim-projection"),
 wrongRevisionReject:mutate(first,r=>r.content.definitionRef.revision="wrong").includes("definition"),
 claimGapExplicit:report.filter(r=>r.gaps.includes("explicit_claim_binding_missing")).length===33,
 baselineSeven:baseline.every(x=>x.usableLiteral),singleObservationLocal:local.filter(x=>x.usableLiteral).length===6,
 sharedDefinitionWithdrawal:definition.every(x=>!x.usableLiteral),traceNotProof:eq(trace,baseline),
 alternativeTokenWitnessRetained:evaluate(tokenRoot,removedObs),allTokenWitnessesWithdrawn:!evaluate(tokenRoot,withoutTokenWitnesses),
 cycleNoRoot:!evaluate(leaf("cycle-a"),new Set()),cycleGroundedAlternative:evaluate(leaf("cycle-b"),new Set(["ground"]))};
 const directMissing=game.flatMap(r=>(r.inputs??[]).filter(x=>x.scope&&!get(x)).map(x=>({record:r.id,ref:x})));
 return {counts:{records:rows.length,unique:registry.size,game:game.length,checkedInstances:report.filter(r=>r.kind!=="game.definition").length,instancesNoIssues:report.filter(r=>r.kind!=="game.definition"&&!r.issues.length).length,explicitClaimGaps:report.filter(r=>r.gaps.includes("explicit_claim_binding_missing")).length,definitionAdmissionNotRecreated:8,directMissing:directMissing.length,proofNodes:nodes.size},issues:report.filter(r=>r.issues.length),directMissing:directMissing.slice(0,12),checks,witnesses,proof:{baseline,local,definition,trace},pins,limits:["R3 read-only compatibility profiles manually authored; no RC2 full schema migration or new admission. Trace resolution selected fields, not all nested references. Prior accepted manifest admission used as qualification boundary; no independent raw evidence re-adjudication.","Resource token alternative witness profile is a bounded literal existence model, not proof that original multi-observation R3 claims remain admitted after evidence withdrawal. Historical claims unchanged.","No fresh AI execution, no effective proof, no actual canonical writes. Synthetic cycle checks not game facts."]};
}
const fs=require('fs'),crypto=require('crypto');const data=Object.fromEntries(pins.map((p,i)=>{const b=fs.readFileSync(process.argv[i+2]);if(crypto.createHash('sha1').update('blob '+b.length+'\0').update(b).digest('hex')!==p.blob)throw Error('input pin '+p.id);return [p.id,JSON.parse(b.toString('utf8'))]}));const result=audit(data,pins);console.log(JSON.stringify(result,null,2));if(!Object.values(result.checks).every(Boolean))process.exitCode=1;
