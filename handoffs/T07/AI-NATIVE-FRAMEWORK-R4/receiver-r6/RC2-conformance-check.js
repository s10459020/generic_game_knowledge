// RC2 bounded conformance controls. node RC2-conformance-check.js schema.json contract.json converter.json manifest.json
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
  },
  {
    "id": "manifest",
    "path": "handoffs/T07/AI-NATIVE-FRAMEWORK-R3/source-discovery-integration-r1/manifest-reconciled.json",
    "ref": "3807eda37e1fb39e5203f88a45c597ffd3b1c5f3",
    "blob": "d66a4ffc64d52ffb2c74879f64042dec8cdea530"
  }
];
function exchangeChecks(data,pins,migrated,old,root,stable,eq,clone){
 const converter=pins.find(p=>p.id==="converter"),manifest=pins.find(p=>p.id==="manifest");
 const asset=p=>({location:"github:s10459020/generic_game_knowledge/"+p.path,revision:p.ref,digest:p.blob,selector:null});
 const oldRef=r=>({scope:r.scope,id:r.id,revision:r.context.knowledgeRevision});
 const recordRef=r=>({scope:r.scope,id:r.id,revision:r.revision});
 // Execution/verification references here are deliberate structural fixtures; this contribution is never submitted/admitted.
 const syntheticArtifact={tag:"asset",asset:{location:"fixture:execution-result-not-published",revision:"fixture-1",digest:null,selector:null}};
 const batch={schema:"ggk.contribution.r4",id:"rc2-converter-exchange-test",scope:"riftbreaker",baseManifestRef:asset(manifest),frameworkRevision:"AI-Native-R4-RC2",sourceSnapshotRefs:[old[0].context.sourceSnapshot],definitionRevisionRefs:[...new Map(old.map(r=>[stable(r.content.definitionRef),r.content.definitionRef])).values()],changes:migrated.map((r,i)=>({tag:"revision",domain:"game",kind:r.kind,record:r,priorRef:oldRef(old[i]),reason:"Candidate structural migration test; legacy semantic admission unchanged"})),unresolvedRefs:[],verificationRefs:[syntheticArtifact],executionRecordRef:syntheticArtifact};
 const accepted=data.manifest.datasets.some(d=>d.domain==="game"&&d.status.startsWith("accepted")&&d.location.digest===converter.blob&&d.location.revision===converter.ref);
 const legacy=new Map(old.map(r=>[stable(oldRef(r)),r]));
 function receive(batch,existing){
  if(!root(batch)||!eq(batch.baseManifestRef,asset(manifest))||!accepted)return {status:"rejected",index:existing};
  const next=new Map(existing);
  for(const c of batch.changes){
   if(c.kind!==c.record.kind||c.domain!==c.kind.split(".")[0]||c.record.scope!==batch.scope||c.record.qualification!=="candidate")return {status:"rejected",index:existing};
   if(c.tag==="revision"&&(!legacy.has(stable(c.priorRef))||c.priorRef.scope!==c.record.scope||c.priorRef.id!==c.record.id||c.priorRef.revision===c.record.revision))return {status:"rejected",index:existing};
   const k=stable(recordRef(c.record));if(next.has(k)&&!eq(next.get(k),c.record))return {status:"conflict",index:existing};next.set(k,c.record);
  }return {status:"candidate_only",index:next};
 }
 const empty=new Map(),first=receive(batch,empty),repeat=receive(batch,first.index);
 const corrupt=clone(batch);corrupt.changes.at(-1).record.content.presence="unobserved";
 const conflict=receive(corrupt,first.index);
 const wrong=clone(batch);wrong.changes.at(-1).domain="app";
 const bad=receive(wrong,empty);
 const prior=clone(batch);prior.changes[0].priorRef.revision="wrong";
 const base=clone(batch);base.baseManifestRef.digest="wrong";
 return {manifestPinAccepted:accepted,actualContributionShape:root(batch),actualContributionRoundtrip:eq(JSON.parse(JSON.stringify(batch)),batch),candidateReceiveSeven:first.status==="candidate_only"&&first.index.size===7,repeatNoop:repeat.status==="candidate_only"&&repeat.index.size===7&&[...repeat.index].every(([k,v])=>eq(v,first.index.get(k))),immutableConflict:conflict.status==="conflict"&&conflict.index===first.index,atomicRejectBadDomain:bad.status==="rejected"&&bad.index.size===0,wrongPriorRejected:receive(prior,empty).status==="rejected",wrongBaseRejected:receive(base,empty).status==="rejected"};
}
function parseStrict(input){
 let i=0;const ws=()=>{while(/[ \t\r\n]/.test(input[i]??"X"))i++};
 function string(){const start=i++;while(i<input.length){const c=input[i++];if(c==="\\"){i++;continue}if(c==='"'){const v=JSON.parse(input.slice(start,i));for(let j=0;j<v.length;j++){const n=v.charCodeAt(j);if(n>=0xD800&&n<=0xDBFF){const m=v.charCodeAt(++j);if(!(m>=0xDC00&&m<=0xDFFF))throw Error("unpaired surrogate")}else if(n>=0xDC00&&n<=0xDFFF)throw Error("unpaired surrogate")}return v}}throw Error("unterminated string")}
 function value(depth=0){if(depth>100)throw Error("depth limit");ws();const c=input[i];if(c==='"')return string();if(c==="{"){i++;ws();const entries=[],keys=new Set();if(input[i]==="}"){i++;return {}}while(true){ws();if(input[i]!=='"')throw Error("key");const k=string();if(keys.has(k))throw Error("duplicate key");keys.add(k);ws();if(input[i++]!==":")throw Error("colon");entries.push([k,value(depth+1)]);ws();const sep=input[i++];if(sep==="}")return Object.fromEntries(entries);if(sep!==",")throw Error("separator")}}if(c==="["){i++;ws();const a=[];if(input[i]==="]"){i++;return a}while(true){a.push(value(depth+1));ws();const sep=input[i++];if(sep==="]")return a;if(sep!==",")throw Error("separator")}}const m=input.slice(i).match(/^(?:true|false|null|-?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?(?:[eE][+-]?[0-9]+)?)/);if(!m)throw Error("token");i+=m[0].length;const v=JSON.parse(m[0]);if(typeof v==="number"&&(!Number.isSafeInteger(v)||/[.eE]/.test(m[0])))throw Error("RC2 core numeric policy: use exact decimal strings");return v}
 const v=value();ws();if(i!==input.length)throw Error("trailing");return v;
}
function parserChecks(parseStrict){const reject=s=>{try{parseStrict(s);return false}catch{return true}};return {validExact:parseStrict('{"a":[1,"0.10000000000000001",null,true]}').a[1]==="0.10000000000000001",duplicateRejected:reject('{"a":1,"a":2}'),nestedDuplicateRejected:reject('{"x":{"a":1,"\\u0061":2}}'),nonfiniteRejected:reject('{"a":1e999}'),roundedDecimalRejected:reject('{"a":1.00000000000000001}'),exponentRejected:reject('{"a":1e0}'),unsafeIntegerRejected:reject('{"a":9007199254740993}'),unpairedSurrogateRejected:reject('"\\ud800"'),trailingRejected:reject('{"a":1}{}'),validSurrogate:parseStrict('"\\ud83d\\ude00"').length===2};}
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
 const exchange=exchangeChecks(data,pins,migrated,old,root,stable,eq,clone);const parser=parserChecks(parseStrict);Object.assign(checks,exchange,parser);return {checks,proofChecks,counts:{recordKinds:fixtures.length,exchangeEnvelopes:envFixtures.length,missingTests,missingPass,actualMigrated:migrated.length},limits:["Schema-generated fixtures are synthetic, not independent AI. Custom generic checker covers emitted keyword subset, not standard library validation or strict input parser.","7 historical relationships mapped structurally as candidates, legacy Definition/claim and external refs not migrated or all resolved; no semantic admission. No full R3 migration.","Proof outcomes use synthetic external adjudication ledger, exact matching only; no counterevidence discovery, context subsumption, native evidence review or completeness proof implementation.","Opaque structured fields, full Role/Type constraints, manifest pin checks, contribution merge and all cross-record semantics remain outside this checker."]};
}
const fs=require('fs'),crypto=require('crypto');const data=Object.fromEntries(pins.map((p,i)=>{const bytes=fs.readFileSync(process.argv[i+2]);const h=crypto.createHash('sha1').update('blob '+bytes.length+'\0').update(bytes).digest('hex');if(h!==p.blob)throw Error('input blob mismatch: '+p.id);return [p.id,JSON.parse(bytes.toString('utf8'))]}));const r=audit(data,pins);console.log(JSON.stringify(r,null,2));if(!Object.values(r.checks).every(Boolean)||!Object.values(r.proofChecks).every(Boolean))process.exitCode=1;
