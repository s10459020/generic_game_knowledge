// R4 research pilot. Usage: node definition-profile-pilot.js manifest.json converter.json resource.json wiki.json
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
  }
];
const grammar={
  "schema": "ggk.research.r4.definition-profile.r1",
  "status": "candidate",
  "definitions": [
    {
      "type": "building",
      "suffix": "building-native-ref",
      "kind": "game.object",
      "semantic": "native-building-occurrence"
    },
    {
      "type": "resource",
      "suffix": "resource-native-ref",
      "kind": "game.object",
      "semantic": "literal-resource-token"
    },
    {
      "type": "research",
      "suffix": "research-token-ref",
      "kind": "game.object",
      "semantic": "literal-research-or-award-token"
    },
    {
      "type": "converter",
      "suffix": "converter-declaration",
      "kind": "game.relationship",
      "roles": [
        {
          "id": "building",
          "type": "building",
          "min": 1,
          "max": 1
        },
        {
          "id": "input",
          "type": "resource",
          "min": 1,
          "max": null
        },
        {
          "id": "output",
          "type": "resource",
          "min": 1,
          "max": null
        }
      ],
      "orderedRows": true
    },
    {
      "type": "build",
      "suffix": "default-build-entry-projection",
      "kind": "game.property",
      "subjectType": "building"
    },
    {
      "type": "storage",
      "suffix": "storage-max-declaration-projection",
      "kind": "game.property",
      "subjectType": "building"
    },
    {
      "type": "prerequisite",
      "suffix": "research-prerequisite-declaration",
      "kind": "game.relationship",
      "roles": [
        {
          "id": "research",
          "type": "research",
          "namespace": "research_name",
          "min": 1,
          "max": 1
        },
        {
          "id": "declared_prerequisite",
          "type": "research",
          "namespace": "research_name",
          "min": 1,
          "max": 1
        }
      ]
    },
    {
      "type": "award",
      "suffix": "research-award-declaration",
      "kind": "game.relationship",
      "roles": [
        {
          "id": "research",
          "type": "research",
          "namespace": "research_name",
          "min": 1,
          "max": 1
        },
        {
          "id": "award_blueprint",
          "type": "research",
          "namespace": "award_blueprint",
          "min": 1,
          "max": 1
        }
      ]
    }
  ],
  "signatures": [
    {
      "id": "literal-converter-link@1",
      "left": {
        "type": "converter",
        "role": "output"
      },
      "right": {
        "type": "converter",
        "role": "input"
      },
      "context": "same-snapshot-and-archive",
      "result": "literal-shared-resource",
      "goal": "effective-supply",
      "emit": "candidate-demand"
    },
    {
      "id": "literal-research-chain@1",
      "left": {
        "type": "prerequisite",
        "role": "declared_prerequisite"
      },
      "right": {
        "type": "award",
        "role": "research"
      },
      "context": "same-snapshot",
      "result": "literal-prerequisite-award-chain",
      "goal": "effective-unlock",
      "emit": "candidate-demand"
    }
  ],
  "limits": [
    "Profile is a version-bound, manually authored R3 compatibility mapping, not inferred type semantics.",
    "Full Source provenance and independent admission are outside this pilot.",
    "A literal shared resource or research reference is not an effective relation."
  ]
};
function pilot(d,pins,grammar){
 const stable=x=>JSON.stringify(x,(_,v)=>v&&typeof v==="object"&&!Array.isArray(v)?Object.fromEntries(Object.entries(v).sort(([a],[b])=>a.localeCompare(b))):v);
 const key=r=>r&&typeof r==="object"&&typeof r.scope==="string"&&typeof r.id==="string"&&typeof r.revision==="string"?stable([r.scope,r.id,r.revision]):null;
 const ref=r=>({scope:r.scope,id:r.id,revision:r.context.knowledgeRevision});
 const collect=o=>{let a=[];function walk(v){if(!v||typeof v!=="object")return;if(v.schema==="ggk.record.r3"&&v.kind){a.push(v);return}Object.values(v).forEach(walk)}walk(o);return a};
 const acceptedPins=pins.filter(p=>p.id!=="manifest"&&d.manifest.datasets.some(x=>x.domain==="game"&&x.status.startsWith("accepted")&&x.location.digest===p.blob&&x.location.revision===p.ref));
 const records=acceptedPins.flatMap(p=>collect(d[p.id]));
 const game=records.filter(r=>r.kind.startsWith("game."));
 const idx=new Map(records.map(r=>[key(ref(r)),r]));
 const definitions=game.filter(r=>r.kind==="game.definition");
 const acceptedDefs=Object.values(d.manifest.definitions).filter(x=>x.status.startsWith("accepted")).flatMap(x=>x.refs??[]).map(key);
 const profiles=new Map(grammar.definitions.map(p=>{let matches=definitions.filter(r=>r.id==="riftbreaker:definition:"+p.suffix&&acceptedDefs.includes(key(ref(r))));if(matches.length!==1)throw Error("definition binding: "+p.type);return [key(ref(matches[0])),{...p,definitionRef:ref(matches[0])}]}));
 const lookup=r=>idx.get(key(r));
 const type=r=>profiles.get(key(r?.content?.definitionRef));
 const snap=r=>key(r.context.sourceSnapshot);
 function validate(r,registry=idx){
  const get=x=>registry.get(key(x));const p=type(r);const c=r.content,issues=[];
  if(!p||p.kind!==r.kind||!get(c.definitionRef))return ["definition"];
  if(r.qualification!=="supported")issues.push("qualification");
  if(r.kind==="game.object"){if(typeof c.semanticId!=="string"||!c.semanticId)issues.push("identity");return issues;}
  if(r.kind==="game.property"){let s=get(c.subjectRef);if(!s||type(s)?.type!==p.subjectType||snap(s)!==snap(r))issues.push("subject");if(!Object.hasOwn(c,"value")||!c.presence)issues.push("value");}
  if(r.kind==="game.relationship"){
   if(!Array.isArray(c.participants))return ["participants"];
   for(const role of p.roles){let a=c.participants.filter(x=>x.role===role.id);if(a.length<role.min||(role.max!==null&&a.length>role.max))issues.push("cardinality:"+role.id);
    for(const b of a){let t=get(b.ref);if(!t||type(t)?.type!==role.type||snap(t)!==snap(r)||t.qualification!=="supported")issues.push("role-type:"+role.id);else if(role.namespace&&!t.content.semanticId.startsWith(role.namespace+":"))issues.push("namespace:"+role.id);}
   }
   if(c.participants.some(b=>!p.roles.some(x=>x.id===b.role)))issues.push("unknown-role");
   if(!key(c.groupRef))issues.push("group-ref-shape");
   if(p.orderedRows){let rows=c.attributes?.rows??[],ports=c.participants.filter(x=>x.role!=="building");if(rows.length!==ports.length||rows.some((x,i)=>x.sequence!==i||ports[i]?.role!==(x.direction==="in"?"input":x.direction==="out"?"output":"invalid")||key(x.quantity?.resourceRef)!==key(ports[i]?.ref)||x.quantity?.quantityKind!=="declared_token"||x.quantity?.dimension!=="unknown"||x.quantity?.unit!=="unknown"||x.quantity?.basis!=="unknown"))issues.push("ordered-rows");}
  }
  const cl=get(c.analysisClaimRef);
  const {analysisClaimRef,...assertionProjection}=c;
  if(!cl||cl.kind!=="analyze.claim"||cl.qualification!=="supported"||snap(cl)!==snap(r)||key(cl.content.definitionRef)!==key(c.definitionRef)||cl.content.assertion?.kind!==r.kind||stable(cl.content.assertion?.content)!==stable(assertionProjection))issues.push("claim-binding");
  return issues;
 }
 const checksByRecord=game.filter(r=>r.kind!=="game.definition").map(r=>({ref:ref(r),issues:validate(r)}));
 const valid=game.filter(r=>r.kind!=="game.definition"&&!validate(r).length);
 function archive(r){let b=r.content.participants.find(x=>x.role==="building");try{return JSON.parse(lookup(b.ref).content.semanticId)[2]}catch{return null}}
 function compose(pool,signatures=grammar.signatures){
  let out=[];for(const s of signatures){const left=pool.filter(r=>type(r)?.type===s.left.type),right=pool.filter(r=>type(r)?.type===s.right.type);
   for(const a of left)for(const b of right){if(key(ref(a))===key(ref(b))||snap(a)!==snap(b))continue;if(s.context==="same-snapshot-and-archive"&&(!archive(a)||archive(a)!==archive(b)))continue;if(!["same-snapshot","same-snapshot-and-archive"].includes(s.context))continue;
    for(const x of a.content.participants.filter(x=>x.role===s.left.role))for(const y of b.content.participants.filter(x=>x.role===s.right.role)){if(key(x.ref)!==key(y.ref)||!lookup(x.ref))continue;let selector={kind:"relationship-pattern",signature:s.id,scope:a.scope,snapshot:a.context.sourceSnapshot,left:ref(a),right:ref(b),shared:x.ref,requiredSemantic:s.goal};out.push({id:stable(selector),selector,qualification:"candidate",status:"open",basis:[ref(a),ref(b)],literalResult:s.result});}
   }
  }return [...new Map(out.map(o=>[o.id,o])).values()].sort((a,b)=>a.id.localeCompare(b.id));
 }
 const demands=compose(valid), resource=demands.filter(x=>x.selector.signature===grammar.signatures[0].id), research=demands.filter(x=>x.selector.signature===grammar.signatures[1].id);
 const k=valid.find(r=>r.id==="riftbreaker:relationship:K00"), p=valid.find(x=>type(x)?.type==="prerequisite");
 const counts={game:game.length,definitions:profiles.size,typed:checksByRecord.length,passed:checksByRecord.filter(x=>!x.issues.length).length,resource:resource.length,research:research.length};
 if(!k||!p)return {counts,checks:{allSelectedTyped:false},failures:checksByRecord.filter(x=>x.issues.length).slice(0,15)};
 const clone=x=>JSON.parse(JSON.stringify(x));
 const mutate=(fn)=>{let x=clone(k);fn(x);return validate(x)};
 let wrongNamespace=clone(p);wrongNamespace.content.participants[1].ref=ref(valid.find(x=>type(x)?.type==="research"&&x.content.semanticId.startsWith("award_blueprint:")));
 const affected=resource.filter(x=>[x.selector.left.id,x.selector.right.id].includes(k.id)).length;
 const withdrawn=compose(valid.filter(r=>r.id!==k.id));
 const candidateProof=clone(k);candidateProof.qualification="candidate";
 const registryWithoutClaim=new Map(idx);registryWithoutClaim.delete(key(k.content.analysisClaimRef));
 const checks={acceptedPins3:acceptedPins.length===3,game101:game.length===101,defs8:profiles.size===8,uniqueRefs:idx.size===records.length,allSelectedTyped:checksByRecord.every(x=>!x.issues.length),nineLiteralResourceJoins:resource.length===9,researchNonempty:research.length>0,noEffectivePromotion:demands.every(x=>x.status==="open"&&x.qualification==="candidate"),wrongRevision:mutate(x=>x.content.participants[1].ref.revision="wrong").includes("role-type:input"),wrongRole:mutate(x=>x.content.participants[1].role="unknown").includes("unknown-role"),cardinality:mutate(x=>x.content.participants=x.content.participants.filter(p=>p.role!=="output")).includes("cardinality:output"),order:mutate(x=>x.content.attributes.rows.reverse()).includes("ordered-rows"),quantity:mutate(x=>x.content.attributes.rows[0].quantity.unit="per-second").includes("ordered-rows"),wrongNamespace:validate(wrongNamespace).includes("namespace:declared_prerequisite"),candidateNotProof:validate(candidateProof).includes("qualification"),withdrawClaim:validate(k,registryWithoutClaim).includes("claim-binding"),localWithdrawal:withdrawn.length===demands.length-affected,unrelatedResearchRetained:withdrawn.filter(x=>x.selector.signature===grammar.signatures[1].id).length===research.length,repeatStable:stable(compose(valid))===stable(demands)};
 return {counts:{...counts,affected},checks,failures:checksByRecord.filter(x=>x.issues.length).slice(0,12),examples:[resource[0],research[0]],profiles:[...profiles.values()]};
}
const fs=require('fs');const d=Object.fromEntries(pins.map((p,i)=>[p.id,JSON.parse(fs.readFileSync(process.argv[i+2],'utf8'))]));const result=pilot(d,pins,grammar);console.log(JSON.stringify(result,null,2));if(!Object.values(result.checks).every(Boolean))process.exitCode=1;
