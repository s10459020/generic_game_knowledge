// RC2 selected historical candidate exchange cross-reference check. Inputs in pins order.
const pins=[
  {
    "id": "schema",
    "path": "handoffs/T07/AI-NATIVE-FRAMEWORK-R4/receiver-r6/R4-record-schema-RC2.json",
    "ref": "ca167a833db2e9095d199e2c2df5d657fe151b4c",
    "blob": "62104b83e600556e81f4f0ae332b532b2e406a03"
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
    "id": "source",
    "path": "handoffs/T07/AI-NATIVE-FRAMEWORK-R3/riftbreaker-energy-pilot-1.json",
    "ref": "6df2237716a0bf10db592fc7cd728049e2bfd9f6",
    "blob": "418c08c2a7ba8db280d4453db089bee22afbcbd2"
  }
];
function integrateProof(arr,D,valid,unval,canonical,eq,clone){
 const records=clone(arr),ref=r=>({scope:r.scope,id:r.id,revision:r.revision}),key=x=>canonical([x.scope,x.id,x.revision]),idx=new Map(records.map(r=>[key(ref(r)),r]));
 const requirement=r=>({tag:"leaf",ref:ref(r),assertion:{projection:"complete_content"},semanticLevel:r.semanticLevel,qualification:r.semanticLevel==="native_observation"?"observed":"supported",context:r.context,coverageNeed:{profile:"selected-complete-projection"}});
 const all=children=>({tag:"all",children}),any=children=>({tag:"any",children,completeness:{tag:"unknown",reason:"Existence query, no exhaustive negative coverage established"}});
 // An explicit conservative proof proposal for exact record content, not an implicit rule over all trace/evidence links.
 for(const r of records){const needs=[...new Map(r.inputs.filter(x=>x.tag==="record"&&x.purpose==="derivation").map(x=>[key(x.ref),x.ref])).values()];if(needs.length)r.support=all(needs.map(x=>requirement(idx.get(key(x)))));}
 const relations=records.filter(r=>r.kind==="game.relationship"),observations=records.filter(r=>r.kind==="analyze.observation");
 // Literal existential projection: an observation containing an exact token is sufficient for this named query,
 // NOT for the full multi-witness identity record or its prior admission.
 function tokenQuery(token){
  return any(observations.flatMap(o=>{const rows=unval(o.content.nativeToken),indices=rows.flatMap((r,i)=>r.resource===token?[i]:[]);if(!indices.length)return [];return [{...requirement(o),assertion:{projection:"native_resource_token_exists",token,indices},coverageNeed:{profile:"named-literal-existence"}}]}))
 }
 function projectionMatches(p,r){
  if(eq(p.assertion,{projection:"complete_content"}))return eq(p.coverageNeed,{profile:"selected-complete-projection"});
  if(p.assertion.projection!=="native_resource_token_exists"||r.kind!=="analyze.observation"||!eq(p.coverageNeed,{profile:"named-literal-existence"}))return false;
  const rows=unval(r.content.nativeToken),inds=rows.flatMap((x,i)=>x.resource===p.assertion.token?[i]:[]);
  return inds.length>0&&eq(inds,p.assertion.indices);
 }
 function evaluate(p,ledger,active=new Set()){
  if(!valid(p,D.proofExpr))return "invalid";
  if(p.tag==="unknown")return "open";
  if(p.tag==="leaf"){
   const k=key(p.ref),r=idx.get(k),ad=ledger.get(k);
   if(!r||!ad||ad.admission!=="accepted"||ad.qualification!==p.qualification||p.semanticLevel!==r.semanticLevel||!eq(p.context,r.context)||!projectionMatches(p,r)||active.has(k))return "open";
   if(ad.defeater)return "conflict";
   if(r.support.tag==="unknown")return ad.independentRootReview===true?"supported":"open";
   return evaluate(r.support,ledger,new Set([...active,k]));
  }
  const s=p.children.map(x=>evaluate(x,ledger,active));
  if(s.includes("invalid"))return "invalid";
  if(p.tag==="all")return s.includes("conflict")?"conflict":s.includes("refuted")?"refuted":s.every(x=>x==="supported")?"supported":"open";
  if(s.includes("supported"))return "supported";if(s.includes("conflict"))return "conflict";
  return s.every(x=>x==="refuted")&&p.completeness.tag==="proved"&&evaluate(p.completeness.proof,ledger,active)==="supported"?"refuted":"open";
 }
 const actual=new Map(); // No receiver-admitted RC2 records exist in this candidate exchange.
 const synthetic=new Map(records.map(r=>[key(ref(r)),{admission:"accepted",qualification:requirement(r).qualification,independentRootReview:true}]));
 const status=ledger=>relations.map(r=>evaluate(requirement(r),ledger)),base=status(synthetic),actualStatus=status(actual);
 const k00=relations.find(r=>r.id.endsWith(":K00")),obs=idx.get(key(k00.content.group.ref));
 const one=new Map(synthetic);one.delete(key(ref(obs)));
 const allEnergy=new Map(synthetic);for(const o of observations.filter(o=>unval(o.content.nativeToken).some(x=>x.resource==="energy")))allEnergy.delete(key(ref(o)));
 const def=new Map(synthetic);def.delete(key(k00.content.definitionRef));
 const claim=new Map(synthetic);claim.set(key(k00.content.analysisClaimRef),{...claim.get(key(k00.content.analysisClaimRef)),defeater:true});
 const unreviewed=new Map(synthetic);for(const [k,v] of unreviewed)unreviewed.set(k,{...v,independentRootReview:false});
 const tq=tokenQuery("energy"),wrong=clone(tq.children[0]);wrong.assertion.indices=[999];
 const trace=clone(k00);trace.inputs.push({tag:"record",ref:{scope:"fixture",id:"withdrawn-trace",revision:"r1"},purpose:"trace"});
 const checks={
 embeddedSupportSchema:records.every(r=>valid(r,D.record)),
 candidatesUnadmitted:records.every(r=>r.qualification==="candidate")&&actualStatus.every(s=>s==="open"),
 syntheticGroundedSeven:base.every(s=>s==="supported"),
 rootReviewRequired:status(unreviewed).every(s=>s==="open"),
 fullProjectionWithdrawal:status(one).includes("open"),
 namedTokenAlternative:evaluate(tq,one)==="supported",
 allTokenWitnessesOpen:evaluate(tq,allEnergy)==="open",
 actualTokenOpen:evaluate(tq,actual)==="open",
 sharedDefinitionOpen:status(def).every(s=>s==="open"),
 defeaterBlocksSpecific:status(claim)[relations.indexOf(k00)]==="conflict",
 wrongProjectionOpen:evaluate(wrong,synthetic)==="open",
 traceNotInProof:eq(trace.support,k00.support),
 wrongSemanticLevelOpen:evaluate({...requirement(obs),semanticLevel:"effective"},synthetic)==="open",
 exactRevisionRequired:evaluate({...requirement(obs),ref:{...ref(obs),revision:"wrong"}},synthetic)==="open",
 candidateSupportRoundtrip:eq(JSON.parse(JSON.stringify(records)),records)};
 return {counts:{records:records.length,explicitProofProposals:records.filter(r=>r.support.tag!=="unknown").length,unknownRootProofs:records.filter(r=>r.support.tag==="unknown").length,actualSupported:actualStatus.filter(s=>s==="supported").length,syntheticSupported:base.filter(s=>s==="supported").length,syntheticAfterOneWithdrawal:status(one).filter(s=>s==="supported").length,namedTokenWitnesses:tq.children.length},checks,limits:["Integrated support expressions on selected RC2 candidates. No actual RC2 admission ledger; actual proofs open.","Synthetic ledger tests evaluator, not game truth or independent adjudication. Conservative complete-content proof proposal uses all explicit core derivation dependencies; does not assert minimal necessary evidence.","Named literal existence query uses OR across exact observation row matches; does not re-admit an entire multi-witness identity/claim record after withdrawal.","Applicable defeater flag is synthetic external input, no automated contradiction discovery or full rule applicability. Trace test verifies proof expression unchanged, not real repository mutation."]};
}
function check(data,pins){
 const D=data.schema.$defs,canonical=x=>JSON.stringify(x,(_,v)=>v&&typeof v==="object"&&!Array.isArray(v)?Object.fromEntries(Object.entries(v).sort(([a],[b])=>a.localeCompare(b))):v),eq=(a,b)=>canonical(a)===canonical(b),obj=x=>x!==null&&typeof x==="object"&&!Array.isArray(x),clone=x=>JSON.parse(JSON.stringify(x));
 function valid(x,s,d=0){if(d>120)return false;if(s.$ref)return valid(x,D[s.$ref.split("/").at(-1)],d+1);if(s.oneOf)return s.oneOf.filter(a=>valid(x,a,d+1)).length===1;if(s.enum&&!s.enum.some(a=>eq(a,x)))return false;if(s.type&&!({object:obj(x),array:Array.isArray(x),string:typeof x==="string",integer:Number.isSafeInteger(x),boolean:typeof x==="boolean",null:x===null})[s.type])return false;if(s.minLength!==undefined&&x.length<s.minLength||s.minItems!==undefined&&x.length<s.minItems||s.maxItems!==undefined&&x.length>s.maxItems||s.minimum!==undefined&&x<s.minimum||s.pattern&&!new RegExp(s.pattern).test(x))return false;if(s.required&&!s.required.every(k=>Object.hasOwn(x,k)))return false;if(s.additionalProperties===false&&Object.keys(x).some(k=>!Object.hasOwn(s.properties,k)))return false;if(s.properties&&!Object.entries(s.properties).every(([k,t])=>!Object.hasOwn(x,k)||valid(x[k],t,d+1)))return false;if(s.items&&!x.every(v=>valid(v,s.items,d+1)))return false;return true}
 function collect(o){let a=[];function w(x){if(!x||typeof x!=="object")return;if(x.schema==="ggk.record.r3"){a.push(x);return}Object.values(x).forEach(w)}w(o);return a}
 const key=r=>canonical([r.scope,r.id,r.revision]),oldRef=r=>({scope:r.scope,id:r.id,revision:r.context.knowledgeRevision});
 const selected=Object.entries(data).filter(([id])=>id!=="schema").flatMap(([id,doc])=>collect(doc).filter(r=>id==="source"?(r.kind.startsWith("source.")&&r.kind!=="source.search"||r.kind==="analyze.observation"):(r.kind.startsWith("game.")||["analyze.rule","analyze.mapping","analyze.claim"].includes(r.kind))).map(r=>({r,id})));
 const oldIndex=new Map(selected.map(x=>[key(oldRef(x.r)),x])),newRef=r=>({...r,revision:"rc2-candidate:"+r.revision}),resolveOld=r=>{if(!oldIndex.has(key(r)))throw Error("unmapped core reference "+key(r));return newRef(r)};
 const snapshot=oldRef(selected.find(x=>x.r.kind==="source.snapshot").r);
 const context=r=>({snapshot:r.context.sourceSnapshot==="common"?{tag:"common",reason:"source operation definition"}:{tag:"ref",ref:resolveOld(r.context.sourceSnapshot)},applicability:{legacyContext:r.context}});
 const unknown=reason=>({tag:"unknown",reason}),ue=reason=>({tag:"unknown",version:"r4-core-1",reason}),binding=r=>({tag:"ref",ref:resolveOld(r)});
 const structured=x=>({legacyValue:x});
 function val(x){if(x===null)return {tag:"literal",type:"null",value:null};if(Array.isArray(x))return {tag:"list",items:x.map(val)};if(obj(x))return {tag:"group",fields:Object.entries(x).map(([id,v])=>({id,value:val(v)}))};if(typeof x==="number"&&!Number.isSafeInteger(x))throw Error("inexact number");return {tag:"literal",type:typeof x==="number"?"integer":typeof x,value:x}}
 function unval(x){if(x.tag==="literal")return x.value;if(x.tag==="list")return x.items.map(unval);if(x.tag==="group")return Object.fromEntries(x.fields.map(f=>[f.id,unval(f.value)]));throw Error("not literal projection")}
 const profile=r=>r.id.split(":").at(-1),defRefByName=n=>resolveOld(oldRef(selected.find(x=>x.r.kind==="game.definition"&&profile(x.r)===n).r));
 const asset=x=>({location:x.location,revision:x.revision,digest:x.digest??null,selector:x.selector??null});
 const oldAsset=(id,original)=>{let p=pins.find(p=>p.id===id);return {location:"github:s10459020/generic_game_knowledge/"+p.path,revision:p.ref,digest:p.blob,selector:canonical(oldRef(original))}};
 const claimOf=r=>r.content.analysisClaimRef??r.content.extensions?.analysisClaimRef;
 const roles=[["building","building-native-ref",1,1],["input","resource-native-ref",1,null],["output","resource-native-ref",1,null]].map(([id,definition,min,max])=>({id,type:{tag:"ref",kind:"game.object",scopePolicy:"same-source-snapshot",definitionRef:defRefByName(definition)},min,max,ordered:true,groupPolicy:"preserve converter group and role order",applicability:{tag:"literal",version:"r4-core-1",value:{tag:"literal",type:"boolean",value:true}}}));
 const claimsToGame=new Map(selected.filter(x=>x.r.kind.startsWith("game.")&&x.r.kind!=="game.definition").map(x=>[key(claimOf(x.r)),x.r]));
 const records=new Map(),originals=new Map();
 function create(r,id,content,coreRefs){
  const rr=newRef(oldRef(r));const record={schema:"ggk.record.r4",...rr,kind:r.kind,context:context(r),status:"ok",qualification:"candidate",semanticLevel:r.kind.startsWith("source.")||r.kind==="analyze.observation"?"native_observation":"native_declaration",content,inputs:coreRefs.map(ref=>({tag:"record",ref,purpose:"derivation"})),evidence:[{tag:"asset",asset:oldAsset(id,r),purpose:"provenance"},...(r.evidence??[]).filter(e=>e.location).map(e=>({tag:"asset",asset:asset(e),purpose:"provenance"}))],coverage:{state:"partial",demandRefs:[],limits:[...(r.coverage?.limits??[]),"RC2 candidate compatibility mapping, not new admission"]},support:unknown("Independent RC2 semantic admission not performed"),extensions:{"ggk.legacy":{originalRef:oldRef(r),originalQualification:r.qualification}}};records.set(key(rr),record);originals.set(key(rr),r);return record;
 }
 for(const {r,id} of selected){const c=r.content;let v,refs=[];
  switch(r.kind){
   case "source.definition":v={sourceType:c.sourceType,allowedOperations:c.allowedOperations,qualificationBasis:structured(c.qualificationBasis),locatorScheme:structured(c.locatorScheme),accessBoundary:structured(c.accessBoundary)};break;
   case "source.snapshot":v={sourceDefinitionRef:resolveOld(c.sourceDefinitionRef),gameVersion:val(c.gameVersion),sourceRevision:val(c.sourceRevision),identityEvidence:structured(c.identityEvidence),accessStatus:c.accessStatus};refs=[v.sourceDefinitionRef];break;
   case "source.locator":v={snapshotRef:resolveOld(c.snapshotRef),nativeAddress:c.nativeAddress,identityEvidence:structured(c.identityEvidence),ambiguity:structured(c.ambiguity)};refs=[v.snapshotRef];break;
   case "source.acquisition":v={snapshotRef:resolveOld(c.snapshotRef),locatorRef:resolveOld(c.locatorRef),operation:c.operation,result:structured(c.resultRef),nativeContext:c.nativeContext,integrityEvidence:structured(c.integrityEvidence),diagnostics:structured(c.diagnostics)};refs=[v.snapshotRef,v.locatorRef];break;
   case "analyze.observation":v={acquisitionRef:resolveOld(c.acquisitionRef),nativeLocator:{ref:resolveOld(c.nativeLocator),nativeKey:c.nativeKey},nativeToken:val(c.nativeToken),sequenceOrOccurrence:structured(c.sequenceOrOccurrence),parentContext:c.parentContext,observationLimits:Array.isArray(c.observationLimits)?c.observationLimits:[c.observationLimits]};refs=[v.acquisitionRef,v.nativeLocator.ref];break;
   case "game.definition":v={definitionId:r.id,definitionRevision:newRef(oldRef(r)).revision,knowledgeKind:c.knowledgeKind,meaning:c.meaning,applicability:structured(c.applicability),typeSpec:{tag:"scalar",type:"string",constraints:{legacySpec:c.valueOrRoleSpec}},roleSpecs:profile(r)==="converter-declaration"?roles:[],fieldSpecs:[],validation:structured(c.validation),signatureRefs:[],generationRuleRefs:[],uncertaintyPolicy:structured(c.uncertaintyPolicy),proofPolicy:{admission:"candidate_only",reason:"Legacy semantic definition not re-adjudicated"},provenance:structured(c.provenance)};break;
   case "analyze.rule":v={ruleId:c.ruleId??r.id,ruleRevision:newRef(oldRef(r)).revision,ruleKind:typeof c.ruleKind==="string"?c.ruleKind:"semantic_mapping",applicability:structured(c.applicability??r.context),inputSpecs:[structured(c.inputSpecs??c.inputs??[])],procedure:{tag:"opaque",description:"Historical rule retained via exact original record; no new execution",version:r.context.knowledgeRevision,asset:oldAsset(id,r)},targetDefinition:val(c.targetDefinition??c.targetDefinitionRef??null),validation:structured(c.validation??[]),failurePolicy:structured(c.failurePolicy??"not re-adjudicated")};break;
   case "analyze.mapping":v={observationRefs:c.observationRefs.map(resolveOld),ruleRef:resolveOld(c.ruleRef),targetDefinitionRef:resolveOld(c.targetDefinitionRef),bindings:structured(c.bindings),outcome:structured(c.outcome),limits:Array.isArray(c.limits)?c.limits:[String(c.limits??"legacy mapping")]};refs=[...v.observationRefs,v.ruleRef,v.targetDefinitionRef];break;
   case "game.object":v={definitionRef:resolveOld(c.definitionRef),semanticId:c.semanticId,names:[c.name,...(c.aliases??[])],nativeIdentityRefs:c.nativeIdentityRefs.map(resolveOld),variantRefs:c.variantRefs.map(resolveOld),identityQualification:c.identityQualification,classification:[unknown("No new classification adjudication")],analysisClaimRefs:[resolveOld(claimOf(r))]};refs=[v.definitionRef,...v.nativeIdentityRefs,...v.variantRefs,...v.analysisClaimRefs];break;
   case "game.relationship":v={definitionRef:resolveOld(c.definitionRef),participants:c.participants.map(p=>({roleRef:{definitionRef:resolveOld(c.definitionRef),roleId:p.role},binding:binding(p.ref)})),group:binding(c.groupRef),attributes:val(c.attributes),presence:c.presence,analysisClaimRef:resolveOld(claimOf(r))};refs=[v.definitionRef,...v.participants.map(p=>p.binding.ref),v.group.ref,v.analysisClaimRef];break;
   case "analyze.claim":continue;
   default:throw Error(r.kind);
  }create(r,id,v,refs);
 }
 // Project original admitted assertions only after checking exact original claim; never simply fabricate a claim from new game record.
 for(const {r,id} of selected.filter(x=>x.r.kind==="analyze.claim")){
  const g=claimsToGame.get(key(oldRef(r)));if(!g)throw Error("claim without selected game subject");
  const old=clone(g.content);delete old.analysisClaimRef;if(old.extensions?.analysisClaimRef){delete old.extensions.analysisClaimRef;if(!Object.keys(old.extensions).length)delete old.extensions}
  if(!eq(old,r.content.assertion.content)||r.content.assertion.kind!==g.kind)throw Error("legacy projection mismatch");
  const projected=clone(records.get(key(newRef(oldRef(g)))).content);delete projected.analysisClaimRef;delete projected.analysisClaimRefs;
  const c=r.content,v={definitionRef:resolveOld(c.definitionRef),mappingOrMethod:{mappingRefs:c.mappingRefs.map(resolveOld)},assertion:{kind:g.kind,content:projected},applicability:structured(c.applicability),qualificationBasis:structured(c.qualificationBasis),conflictRefs:c.conflictRefs.map(resolveOld)};
  create(r,id,v,[v.definitionRef,...v.mappingOrMethod.mappingRefs,...v.conflictRefs]);
 }
 const get=x=>records.get(key(x)),snap=x=>x.context.snapshot;
 const sameSnap=(a,b)=>!!a&&!!b&&eq(snap(a),snap(b));
 function verify(r){
  const e=[],c=r.content,find=(p,k)=>{const a=get(p);if(!a||k&&a.kind!==k)e.push("ref:"+k);return a};
  for(const i of r.inputs)find(i.ref);if(r.context.snapshot.tag==="ref")find(r.context.snapshot.ref,"source.snapshot");
  if(r.kind==="source.snapshot")find(c.sourceDefinitionRef,"source.definition");
  if(r.kind==="source.locator")find(c.snapshotRef,"source.snapshot");
  if(r.kind==="source.acquisition"){const a=find(c.locatorRef,"source.locator");if(a&&!eq(a.content.snapshotRef,c.snapshotRef))e.push("acquisition-context");find(c.snapshotRef,"source.snapshot")}
  if(r.kind==="analyze.observation"){const a=find(c.acquisitionRef,"source.acquisition");if(a&&!eq(a.content.locatorRef,c.nativeLocator.ref))e.push("observation-locator")}
  if(r.kind==="analyze.mapping"){const d=find(c.targetDefinitionRef,"game.definition");find(c.ruleRef,"analyze.rule");for(const o of c.observationRefs)if(!sameSnap(r,find(o,"analyze.observation")))e.push("mapping-context");if(!sameSnap(r,d))e.push("definition-context")}
  if(r.kind==="analyze.claim"){find(c.definitionRef,"game.definition");for(const m of c.mappingOrMethod.mappingRefs){const a=find(m,"analyze.mapping");if(a&&!eq(a.content.targetDefinitionRef,c.definitionRef))e.push("claim-mapping")}}
  if(r.kind==="game.object"||r.kind==="game.relationship"){
    const d=find(c.definitionRef,"game.definition");if(d?.content.knowledgeKind!==r.kind.split(".").at(-1)||!sameSnap(r,d))e.push("definition-kind-context");
    const cr=r.kind==="game.object"?c.analysisClaimRefs[0]:c.analysisClaimRef,cl=find(cr,"analyze.claim"),projection=clone(c);delete projection.analysisClaimRef;delete projection.analysisClaimRefs;if(!cl||!eq(cl.content.assertion,{kind:r.kind,content:projection})||!eq(cl.content.definitionRef,c.definitionRef))e.push("claim-projection");
    if(r.kind==="game.object"){for(const p of [...c.nativeIdentityRefs,...c.variantRefs]){const a=find(p);if(!a||!["source.locator","analyze.observation","game.object"].includes(a.kind)||!sameSnap(r,a))e.push("identity-reference")}}
    else{
     const p=c.participants,rs=d?.content.roleSpecs??[],rows=unval(c.attributes).rows,original=originals.get(key({scope:r.scope,id:r.id,revision:r.revision})),o=find(c.group.ref,"analyze.observation");
     for(const s of rs){const b=p.filter(x=>x.roleRef.roleId===s.id);if(b.length<s.min||s.max!==null&&b.length>s.max)e.push("role-cardinality");for(const x of b){const a=find(x.binding.ref,"game.object");if(!eq(x.roleRef.definitionRef,c.definitionRef)||!sameSnap(r,a)||!eq(a?.content.definitionRef,s.type.definitionRef))e.push("role-type")}}
     if(p.some(x=>!rs.some(s=>s.id===x.roleRef.roleId)))e.push("unknown-role");
     const ports=p.filter(x=>x.roleRef.roleId!=="building");
     if(rows.length!==ports.length||rows.some((x,i)=>x.sequence!==i||!eq(resolveOld(x.quantity.resourceRef),ports[i].binding.ref)||ports[i].roleRef.roleId!==(x.direction==="in"?"input":"output")||[x.quantity.dimension,x.quantity.unit,x.quantity.basis].some(y=>y!=="unknown")))e.push("group-order-quantity");
     if(!eq(rows.map(({sequence,quantity,...rest})=>rest),unval(o.content.nativeToken)))e.push("native-projection");
     if(!eq(rows,original.content.attributes.rows))e.push("legacy-value");
    }
  }
  return [...new Set(e)];
 }
 const arr=[...records.values()],errors=arr.flatMap(r=>verify(r).map(e=>({id:r.id,error:e}))),shape=arr.filter(r=>valid(r,D.record)).length;
 const relations=arr.filter(r=>r.kind==="game.relationship"),r=relations[0],mutate=f=>{const v=clone(r);f(v);return verify(v)};
 const checks={selectedAll:arr.length===selected.length,allSchema:shape===arr.length,allCrossRefs:errors.length===0,allCandidate:arr.every(r=>r.qualification==="candidate"&&r.support.tag==="unknown"),sevenRelations:relations.length===7,roundtrip:eq(JSON.parse(JSON.stringify(arr)),arr),wrongRole:mutate(v=>v.content.participants[1].binding.ref=v.content.participants[0].binding.ref).includes("role-type"),wrongRevision:mutate(v=>v.content.definitionRef.revision="bad").some(x=>x.startsWith("ref:")),claimProjection:mutate(v=>v.content.presence="unobserved").includes("claim-projection"),wrongRoleDefinition:mutate(v=>v.content.participants[1].roleRef.definitionRef=v.content.participants[0].binding.ref).includes("role-type")};
 const integrated=integrateProof(arr,D,valid,unval,canonical,eq,clone);Object.assign(checks,integrated.checks);return {integrated,counts:{records:arr.length,shape,byKind:arr.reduce((a,r)=>(a[r.kind]=(a[r.kind]??0)+1,a),{})},checks,errors:errors.slice(0,15),limits:["Selected historical candidate registry only, not all 23 kinds or full R3 migration. Fixed R3 records mapped explicitly and retained by pin. Opaque rule and grouped native token representations not a full semantic Definition.","All records are candidate with unknown support; source record access is reuse of prior legal projections, not new native acquisition. No actual R4 admission or effective game proof.","Cross-record checks cover selected converter/resource profiles, not general type expression or proof semantics. Schema checker covers emitted subset, not independent standard validator." ]};
}
const fs=require('fs'),crypto=require('crypto');const data=Object.fromEntries(pins.map((p,i)=>{const b=fs.readFileSync(process.argv[i+2]);if(crypto.createHash('sha1').update('blob '+b.length+'\0').update(b).digest('hex')!==p.blob)throw Error('pin '+p.id);return [p.id,JSON.parse(b.toString('utf8'))]}));const r=check(data,pins);console.log(JSON.stringify(r,null,2));if(!Object.values(r.checks).every(Boolean))process.exitCode=1;
