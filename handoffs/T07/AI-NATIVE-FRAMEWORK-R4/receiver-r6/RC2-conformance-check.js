// RC2 bounded structural/legacy/proof controls. node RC2-conformance-check.js R4-record-schema-RC2.json R4-exchange-contract-RC2.json converter-contribution.json
const pins=[
  {
    "id": "schema",
    "path": "handoffs/T07/AI-NATIVE-FRAMEWORK-R4/receiver-r6/R4-record-schema-RC2.json",
    "ref": "ca167a833db2e9095d199e2c2df5d657fe151b4c",
    "blob": "62104b83e600556e81f4f0ae332b532b2e406a03"
  },
  {
    "id": "contract",
    "path": "handoffs/T07/AI-NATIVE-FRAMEWORK-R4/receiver-r6/R4-exchange-contract-RC2.json",
    "ref": "0c393b49fe3142daa75f29095e7ac32d5d4cfa2b",
    "blob": "59bc3a21e36099e12a285fa6a71a7bc20d988484"
  },
  {
    "id": "converter",
    "path": "handoffs/T07/AI-NATIVE-FRAMEWORK-R3/native-converter-registry-r1/contribution.json",
    "ref": "60175050d373a55430917a3d69f5dac1260e9bb9",
    "blob": "1b2e9363e4bd3cd9d376b2a7914a43202f44e3e4"
  }
];
function audit(data,pins){
 const S=data.schema,C=data.contract,D=S.$defs;
 const stable=x=>JSON.stringify(x,(_,v)=>v&&typeof v==="object"&&!Array.isArray(v)?Object.fromEntries(Object.entries(v).sort(([a],[b])=>a.localeCompare(b))):v);
 const eq=(a,b)=>stable(a)===stable(b),clone=x=>JSON.parse(JSON.stringify(x)),obj=x=>x!==null&&typeof x==="object"&&!Array.isArray(x);
 // A generic implementation of the JSON Schema vocabulary actually emitted by RC2. No semantic admission.
 const keywords=new Set(["$ref","oneOf","type","enum","minLength","pattern","minimum","minItems","maxItems","properties","required","additionalProperties","items"]);
 function valid(x,s,depth=0){
  if(depth>120)return false;
  if(Object.keys(s).some(k=>!keywords.has(k)))throw Error("unsupported schema keyword: "+Object.keys(s).filter(k=>!keywords.has(k)));
  if(s.$ref)return valid(x,D[s.$ref.split("/").at(-1)],depth+1);
  if(s.oneOf)return s.oneOf.filter(a=>valid(x,a,depth+1)).length===1;
  if(s.enum&&!s.enum.some(v=>eq(v,x)))return false;
  if(s.type){const pass={object:obj(x),array:Array.isArray(x),string:typeof x==="string",boolean:typeof x==="boolean",integer:Number.isSafeInteger(x),null:x===null};if(!pass[s.type])return false;}
  if(s.minLength!==undefined&&x.length<s.minLength)return false;
  if(s.pattern&&!new RegExp(s.pattern).test(x))return false;
  if(s.minimum!==undefined&&x<s.minimum)return false;
  if(s.minItems!==undefined&&x.length<s.minItems||s.maxItems!==undefined&&x.length>s.maxItems)return false;
  if(s.required&&!s.required.every(k=>Object.hasOwn(x,k)))return false;
  if(s.additionalProperties===false&&Object.keys(x).some(k=>!Object.hasOwn(s.properties,k)))return false;
  if(s.properties&&!Object.entries(s.properties).every(([k,t])=>!Object.hasOwn(x,k)||valid(x[k],t,depth+1)))return false;
  if(s.items&&!x.every(v=>valid(v,s.items,depth+1)))return false;
  return true;
 }
 const root=x=>valid(x,{oneOf:S.oneOf});
 function sample(s,depth=0){if(depth>80)throw Error("sample recursion");if(s.$ref)return sample(D[s.$ref.split("/").at(-1)],depth+1);if(s.oneOf)return sample(s.oneOf[0],depth+1);if(s.enum)return s.enum[0];if(s.type==="object")return Object.fromEntries((s.required??[]).map(k=>[k,sample(s.properties[k],depth+1)]));if(s.type==="array")return Array.from({length:s.minItems??0},()=>sample(s.items,depth+1));if(s.type==="string")return s.pattern?"1":"fixture";if(s.type==="boolean")return false;if(s.type==="integer")return s.minimum??1;if(s.type==="null")return null;return "fixture";}
 const templates=D.record.oneOf,fixtures=templates.map(s=>sample(s));
 let missingTests=0,missingPass=0;
 for(const f of fixtures){for(const k of Object.keys(f)){const m=clone(f);delete m[k];missingTests++;if(!root(m))missingPass++}for(const k of Object.keys(f.content)){const m=clone(f);delete m.content[k];missingTests++;if(!root(m))missingPass++}}
 const envFixtures=[sample(D.manifest),sample(D.contribution),...D.request.oneOf.map(s=>sample(s)),sample(D.response)];
 const context={snapshot:{tag:"common",reason:"synthetic conformance fixture"},applicability:{}};
 const ref=id=>({scope:"fixture",id,revision:"r1"});
 const u={tag:"unknown",reason:"unknown"};
 const e={tag:"unknown",version:"r4-core-1",reason:"unknown"};
 const t={tag:"scalar",type:"boolean",constraints:{}};
 const leaf=(id,semanticLevel="native_declaration")=>({tag:"leaf",ref:ref(id),assertion:{name:id},semanticLevel,qualification:"supported",context,coverageNeed:{scope:"fixture"}});
 const all=(...children)=>({tag:"all",children}),any=(children,completeness=u)=>({tag:"any",children,completeness});
 const demand=clone(fixtures.find(f=>f.kind==="app.demand"));demand.content.origin={tag:"autonomous",ruleRef:ref("rule"),basisRefs:[ref("observation")]};
 const result=clone(fixtures.find(f=>f.kind==="app.result"));
 const wrongResult=clone(result);wrongResult.content.resultMode="guide";wrongResult.content.resultKind="supported";
 const expr=(tag,args)=>({tag,version:"r4-core-1",args,resultType:t});
 const checks={
 all23RecordShapes:fixtures.length===23&&fixtures.every(root),
 allRequiredMissingRejected:missingTests===missingPass,
 allExchangeEnvelopes:envFixtures.every(root),
 autonomousDemand:root(demand),autonomousMissingBasisRejected:!root({...demand,content:{...demand.content,origin:{...demand.content.origin,basisRefs:[]}}}),
 unknownProofValid:valid(u,D.proofExpr),emptyAllRejected:!valid(all(),D.proofExpr),emptyAnyRejected:!valid(any([]),D.proofExpr),
 literalTypeMismatch:!valid({tag:"literal",type:"boolean",value:"false"},D.value),decimalExact:valid({tag:"literal",type:"exact_decimal",value:"0.00000000000000001"},D.value),decimalNumberRejected:!valid({tag:"literal",type:"exact_decimal",value:0.1},D.value),
 unknownWithValueRejected:!valid({...u,value:0},D.value),
 binaryArity:valid(expr("eq",[e,e]),D.expression)&&!valid(expr("eq",[e]),D.expression),
 unversionedOperatorRejected:!valid({tag:"unknown",reason:"missing version"},D.expression),
 opaqueOperatorRequiresRef:!valid(expr("call",[]),D.expression),
 resultModeGuard:!root(wrongResult),unknownResultRejected:!root({...result,content:{...result.content,resultKind:"probably"}}),
 selectorNotRef:!valid(sample(D.selector),D.ref),
 wrongArtifactShape:!valid({tag:"asset",ref:ref("x")},D.artifactRef),
 extraFieldRejected:!root({...fixtures[0],extra:true})
 };
 // Actual R3 converter projection exchange, with legacy refs and no new admission.
 let originals=[];function walk(x){if(!x||typeof x!=="object")return;if(x.schema==="ggk.record.r3"){originals.push(x);return}Object.values(x).forEach(walk)}walk(data.converter);
 const old=originals.filter(x=>x.kind==="game.relationship");
 const oldKey=r=>stable([r.scope,r.id,r.context.knowledgeRevision]);
 const oldIndex=new Map(originals.map(x=>[oldKey(x),x]));
 const oldRefKey=r=>stable([r.scope,r.id,r.revision]);
 function encode(v){if(v===null)return {tag:"literal",type:"null",value:null};if(Array.isArray(v))return {tag:"list",items:v.map(encode)};if(obj(v))return {tag:"group",fields:Object.entries(v).map(([id,value])=>({id,value:encode(value)}))};if(typeof v==="number"&&!Number.isSafeInteger(v))throw Error("nonexact numeric");return {tag:"literal",type:typeof v==="number"?"integer":typeof v,value:v}}
 function decode(v){if(v.tag==="literal")return v.value;if(v.tag==="list")return v.items.map(decode);if(v.tag==="group")return Object.fromEntries(v.fields.map(f=>[f.id,decode(f.value)]));throw Error("unsupported native projection")}
 function link(x){return x.scope?{tag:"record",ref:x,purpose:"provenance"}:{tag:"asset",asset:{location:x.location,revision:x.revision,digest:x.digest??null,selector:x.selector??null},purpose:"provenance"}}
 const migrated=old.map(r=>({schema:"ggk.record.r4",scope:r.scope,id:r.id,revision:"rc2-candidate:"+r.context.knowledgeRevision,kind:r.kind,context:{snapshot:{tag:"ref",ref:r.context.sourceSnapshot},applicability:{legacyContext:r.context}},status:"ok",qualification:"candidate",semanticLevel:"native_declaration",content:{definitionRef:r.content.definitionRef,participants:r.content.participants.map(p=>({roleRef:{definitionRef:r.content.definitionRef,roleId:p.role},binding:{tag:"ref",ref:p.ref}})),group:{tag:"ref",ref:r.content.groupRef},attributes:encode(r.content.attributes),presence:r.content.presence,analysisClaimRef:r.content.analysisClaimRef},inputs:r.inputs.map(link),evidence:r.evidence.map(link),coverage:r.coverage,support:{tag:"unknown",reason:"Legacy projection requires RC2 Definition and proof mapping; no new admission"},extensions:{"ggk.legacy":{originalRef:{scope:r.scope,id:r.id,revision:r.context.knowledgeRevision},originalQualification:r.qualification,originalSchema:r.schema}}}));
 const preserved=migrated.every((r,i)=>eq(decode(r.content.attributes),old[i].content.attributes)&&eq(r.content.participants.map(p=>({role:p.roleRef.roleId,ref:p.binding.ref})),old[i].content.participants)&&eq(r.content.group.ref,old[i].content.groupRef)&&eq(r.evidence.map(x=>x.asset),old[i].evidence));
 const claims=old.every(r=>{const cl=oldIndex.get(oldRefKey(r.content.analysisClaimRef));const {analysisClaimRef,...projection}=r.content;return cl?.qualification==="supported"&&eq(cl.content.assertion.content,projection)});
 Object.assign(checks,{actualSeven:old.length===7,actualSevenStructural:migrated.every(root),actualRoundtrip:preserved,actualClaimProjection:claims,actualUnknownQuantityPreserved:migrated.every(r=>decode(r.content.attributes).rows.every(x=>x.quantity.dimension==="unknown"&&x.quantity.unit==="unknown"&&x.quantity.basis==="unknown")),actualNotAdmitted:migrated.every(r=>r.qualification==="candidate"&&r.support.tag==="unknown")});
 // Proof control fixture. External adjudication ledger is synthetic, not a source of game truth.
 const make=(id,verdict="supported",extra={})=>({ref:ref(id),assertion:{name:id},semanticLevel:"native_declaration",qualification:"supported",context,coverage:{scope:"fixture"},admission:"accepted",verdict,...extra});
 const ledger=new Map(["a","b","complete","rule"].map(id=>[stable(ref(id)),make(id)]));ledger.set(stable(ref("no")),make("no","refuted"));ledger.set(stable(ref("conflict")),make("conflict","conflict"));ledger.set(stable(ref("candidate")),make("candidate","supported",{admission:"candidate"}));ledger.set(stable(ref("cycle")),make("cycle","derived",{support:leaf("cycle")}));
 function evaluate(p,ledger,active=new Set()){
  if(!valid(p,D.proofExpr))return "invalid";if(p.tag==="unknown")return "open";
  if(p.tag==="leaf"){const k=stable(p.ref),r=ledger.get(k);if(active.has(k)||!r||r.admission!=="accepted"||r.qualification!==p.qualification||r.semanticLevel!==p.semanticLevel||!eq(r.assertion,p.assertion)||!eq(r.context,p.context)||!eq(r.coverage,p.coverageNeed))return "open";if(r.verdict==="derived")return evaluate(r.support,ledger,new Set([...active,k]));return r.verdict}
  const a=p.children.map(c=>evaluate(c,ledger,active));if(a.includes("invalid"))return "invalid";
  if(p.tag==="all")return a.includes("conflict")?"conflict":a.includes("refuted")?"refuted":a.every(x=>x==="supported")?"supported":"open";
  if(a.includes("supported"))return "supported";if(a.includes("conflict"))return "conflict";
  return a.every(x=>x==="refuted")&&p.completeness.tag==="proved"&&evaluate(p.completeness.proof,ledger,active)==="supported"?"refuted":"open";
 }
 const l2=new Map(ledger);l2.delete(stable(ref("a")));const l3=new Map(l2);l3.delete(stable(ref("b")));
 const proofChecks={supportedLeaf:evaluate(leaf("a"),ledger)==="supported",candidateCannotClose:evaluate(leaf("candidate"),ledger)==="open",literalNotEffective:evaluate(leaf("a","effective"),ledger)==="open",wrongRevision:evaluate({...leaf("a"),ref:{...ref("a"),revision:"r2"}},ledger)==="open",wrongAssertion:evaluate({...leaf("a"),assertion:{name:"other"}},ledger)==="open",wrongContext:evaluate({...leaf("a"),context:{...context,applicability:{other:true}}},ledger)==="open",allNeedsAll:evaluate(all(leaf("a"),u),ledger)==="open",alternativeRetained:evaluate(any([leaf("a"),leaf("b")]),l2)==="supported",allWithdrawnOpen:evaluate(any([leaf("a"),leaf("b")]),l3)==="open",incompleteNegativeOpen:evaluate(any([leaf("no")]),ledger)==="open",completeNegativeRefuted:evaluate(any([leaf("no")],{tag:"proved",proof:leaf("complete")}),ledger)==="refuted",conflictNotFalse:evaluate(any([leaf("conflict")]),ledger)==="conflict",cycleNotSelfSupporting:evaluate(leaf("cycle"),ledger)==="open",unknownNotRefuted:evaluate(u,ledger)==="open",emptyProofInvalid:evaluate(all(),ledger)==="invalid"};
 return {checks,proofChecks,counts:{recordKinds:fixtures.length,exchangeEnvelopes:envFixtures.length,missingTests,missingPass,actualMigrated:migrated.length},limits:["Schema-generated fixtures are synthetic, not independent AI. Custom generic checker covers emitted keyword subset, not standard library validation or strict input parser.","7 historical relationships mapped structurally as candidates, legacy Definition/claim and external refs not migrated or all resolved; no semantic admission. No full R3 migration.","Proof outcomes use synthetic external adjudication ledger, exact matching only; no counterevidence discovery, context subsumption, native evidence review or completeness proof implementation.","Opaque structured fields, full Role/Type constraints, manifest pin checks, contribution merge and all cross-record semantics remain outside this checker."]};
}
const fs=require('fs');const data=Object.fromEntries(pins.map((p,i)=>[p.id,JSON.parse(fs.readFileSync(process.argv[i+2],'utf8'))]));const r=audit(data,pins);console.log(JSON.stringify(r,null,2));if(!Object.values(r.checks).every(Boolean)||!Object.values(r.proofChecks).every(Boolean))process.exitCode=1;
