// GGK R8 narrow R3 shape regression gate. NOT a full linter or admission decision.
// Run: node r3-minimal-shape-gate.js CONTRIBUTION.json
// Only exercised Game definition/object/property/relationship and Analyze claim shape.
// No reference resolution, role cardinality, semantic or proof validation. No canonical writes.
function auditRecord(record){
 const x=record??{},issues=[],c=x.content??{},has=(o,k)=>Object.prototype.hasOwnProperty.call(o??{},k),str=v=>typeof v==="string"&&v.length>0,ref=v=>!!v&&["scope","id","revision"].every(k=>str(v[k])),need=(o,keys,prefix)=>keys.forEach(k=>{if(!has(o,k))issues.push(prefix+"."+k+":missing")});
 need(x,["id","schema","kind","scope","context","status","qualification","content","inputs","evidence","coverage"],"record");
 if(x.schema!=="ggk.record.r3")issues.push("record.schema:invalid");
 if(!["observed","candidate","supported","unknown","conflict"].includes(x.qualification))issues.push("record.qualification:invalid");
 if(!["partial","sufficient_for_named_demand","unknown"].includes(x.coverage?.state))issues.push("record.coverage.state:invalid");
 const kinds=["object","property","relationship","mechanism","state"];
 const fields={
 "game.object":["definitionRef","semanticId","name","aliases","nativeIdentityRefs","variantRefs","identityQualification"],
 "game.property":["definitionRef","subjectRef","value","presence"],
 "game.relationship":["definitionRef","participants","attributes","presence"],
 "game.mechanism":["definitionRef","applicability","parameters","participants","conditions","behavior","effects","timing","constraints","evaluationSupport","analysisClaimRefs"],
 "game.state_definition":["definitionRef","variableId","ownerScope","valueSpec","initialization","allowedTransitions","invariants","analysisClaimRefs"]};
 // Scope limited to actually exercised object/property/relationship shapes. No assertion
 // of complete validation of mechanism or state records.
 function checkGame(kind,body,assertion){if(!["game.object","game.property","game.relationship"].includes(kind))return;need(body,fields[kind],"game.content");if(!ref(body?.definitionRef))issues.push("game.content.definitionRef:invalid");
 if(kind==="game.relationship"){if(!Array.isArray(body?.participants)||!body.participants.length)issues.push("game.content.participants:invalid");else body.participants.forEach((p,i)=>{if(!str(p?.role)||!ref(p?.ref))issues.push("game.content.participants["+i+"]:invalid_role_ref")});}
 if(kind==="game.property"&&!ref(body?.subjectRef))issues.push("game.content.subjectRef:invalid");
 if(!assertion&&["game.property","game.relationship"].includes(kind)&&!ref(body?.analysisClaimRef))issues.push("game.content.analysisClaimRef:invalid");
 }
 if(x.kind==="game.definition"){need(c,["definitionId","definitionRevision","knowledgeKind","meaning","applicability","valueOrRoleSpec","validation","uncertaintyPolicy","provenance"],"definition.content");if(!kinds.includes(c.knowledgeKind))issues.push("definition.content.knowledgeKind:invalid");}
 if(x.kind==="analyze.claim"){need(c,["definitionRef","assertion","applicability","qualificationBasis","conflictRefs"],"claim.content");if(!ref(c.definitionRef))issues.push("claim.content.definitionRef:invalid");if(c.assertion)checkGame(c.assertion.kind,c.assertion.content,true);}
 if(x.kind.startsWith("game.")&&x.kind!=="game.definition")checkGame(x.kind,c,false);
 return {id:x.id,issues,pass:issues.length===0};
}
if (typeof module !== "undefined") {
  module.exports = {auditRecord};
  if (require.main === module) {
    const fs = require("node:fs");
    const doc = JSON.parse(fs.readFileSync(process.argv[2], "utf8").replace(/^\uFEFF/, ""));
    const records = Object.values(doc.changes ?? {}).flatMap(d => Object.values(d).flat());
    const results = records.map(auditRecord);
    console.log(JSON.stringify({schema:"ggk.research.r3.minimal-shape-gate",count:results.length,failed:results.filter(x=>!x.pass),pass:results.every(x=>x.pass)},null,2));
    process.exitCode = results.every(x=>x.pass) ? 0 : 1;
  }
}
