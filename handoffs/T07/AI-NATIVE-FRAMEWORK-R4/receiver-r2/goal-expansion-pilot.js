// R4 bounded obligation graph pilot. Usage: node goal-expansion-pilot.js manifest.json converter.json resource.json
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
  }
];
const templates={
  "schema": "ggk.research.r4.goal-expansion.r1",
  "profiles": {
    "literal-provider": {
      "any": [
        {
          "expand": "each-provider",
          "template": {
            "leaf": "literal-join",
            "args": [
              "$provider",
              "$consumer",
              "$resource"
            ]
          }
        }
      ]
    },
    "effective-supply": {
      "any": [
        {
          "expand": "each-provider",
          "template": {
            "all": [
              {
                "leaf": "literal-join",
                "args": [
                  "$provider",
                  "$consumer",
                  "$resource"
                ]
              },
              {
                "leaf": "effective-converter-operation",
                "args": [
                  "$provider"
                ]
              },
              {
                "leaf": "effective-converter-operation",
                "args": [
                  "$consumer"
                ]
              },
              {
                "leaf": "effective-transfer",
                "args": [
                  "$provider",
                  "$consumer",
                  "$resource"
                ]
              }
            ]
          }
        }
      ]
    },
    "quantified-supply": {
      "any": [
        {
          "expand": "each-provider",
          "template": {
            "all": [
              {
                "leaf": "literal-join",
                "args": [
                  "$provider",
                  "$consumer",
                  "$resource"
                ]
              },
              {
                "leaf": "effective-converter-operation",
                "args": [
                  "$provider"
                ]
              },
              {
                "leaf": "effective-converter-operation",
                "args": [
                  "$consumer"
                ]
              },
              {
                "leaf": "effective-transfer",
                "args": [
                  "$provider",
                  "$consumer",
                  "$resource"
                ]
              },
              {
                "leaf": "compatible-quantity-basis",
                "args": [
                  "$provider",
                  "$consumer",
                  "$resource"
                ]
              },
              {
                "leaf": "sufficient-effective-quantity",
                "args": [
                  "$provider",
                  "$consumer",
                  "$resource"
                ]
              }
            ]
          }
        }
      ]
    }
  },
  "policy": "bounded candidate providers, no completeness claim outside selected set; actual evidence literal only; goal profiles manually authored candidates"
};
function study(d,pins,templates){
 const stable=x=>JSON.stringify(x,(_,v)=>v&&typeof v==="object"&&!Array.isArray(v)?Object.fromEntries(Object.entries(v).sort(([a],[b])=>a.localeCompare(b))):v);
 const ref=r=>({scope:r.scope,id:r.id,revision:r.context.knowledgeRevision});
 const key=r=>stable([r.scope,r.id,r.revision]);
 function records(o){let a=[];function walk(v){if(!v||typeof v!=="object")return;if(v.schema==="ggk.record.r3"){a.push(v);return}Object.values(v).forEach(walk)}walk(o);return a}
 const accepted=pins.filter(p=>p.id!=="manifest"&&d.manifest.datasets.some(x=>x.domain==="game"&&x.status.startsWith("accepted")&&x.location.digest===p.blob&&x.location.revision===p.ref));
 const all=accepted.flatMap(p=>records(d[p.id])),idx=new Map(all.map(r=>[key(ref(r)),r]));
 const get=(r,reg=idx)=>reg.get(key(r));
 const same=(a,b)=>stable(a)===stable(b);
 const snapshot=r=>r.context.sourceSnapshot;
 const converterRef=all.find(r=>r.kind==="game.definition"&&r.id.endsWith(":converter-declaration"));
 const conv=all.filter(r=>r.kind==="game.relationship"&&same(r.content.definitionRef,ref(converterRef)));
 const consumer=conv.find(r=>r.id.endsWith(":K00")), resource=all.find(r=>r.kind==="game.object"&&r.content.semanticId==="energy");
 const cs=ref(consumer),rs=ref(resource),snap=snapshot(consumer);
 function archive(r,reg){let br=r.content.participants.find(p=>p.role==="building");return JSON.parse(get(br.ref,reg).content.semanticId)[2]}
 function literalSupported(r,reg){
  if(!r||r.qualification!=="supported"||!get(ref(r),reg)||!get(r.content.definitionRef,reg))return false;
  const c=get(r.content.analysisClaimRef,reg),{analysisClaimRef,...projection}=r.content;
  return !!c&&c.kind==="analyze.claim"&&c.qualification==="supported"&&same(snapshot(c),snapshot(r))&&same(c.content.definitionRef,r.content.definitionRef)&&c.content.assertion.kind===r.kind&&same(c.content.assertion.content,projection)&&r.content.participants.every(p=>get(p.ref,reg)?.qualification==="supported");
 }
 function joinProof(p,c,r,reg){
  const a=get(p,reg),b=get(c,reg),resource=get(r,reg);
  if(!a||!b||!resource||resource.qualification!=="supported"||!literalSupported(a,reg)||!literalSupported(b,reg)||!same(a.content.definitionRef,ref(converterRef))||!same(b.content.definitionRef,ref(converterRef))||!same(snapshot(a),snapshot(b))||!same(snapshot(a),snap)||archive(a,reg)!==archive(b,reg))return false;
  return a.content.participants.some(x=>x.role==="output"&&same(x.ref,r))&&b.content.participants.some(x=>x.role==="input"&&same(x.ref,r));
 }
 const providers=conv.filter(a=>joinProof(ref(a),cs,rs,idx)).map(ref);
 const leafId=(semantic,args)=>stable({scope:"riftbreaker",snapshot:snap,semantic,args});
 function instantiate(profile,options){
  const nodes=new Map();
  function build(t,b){
   if(t.leaf){let args=t.args.map(x=>b[x]);if(args.some(x=>!x))throw Error("unbound argument");let id=leafId(t.leaf,args);if(!nodes.has(id))nodes.set(id,{id,kind:"leaf",semantic:t.leaf,args});return id;}
   let mode=t.all?"all":"any",list=t[mode],children=[];
   for(const x of list){if(x.expand==="each-provider"){for(const p of options)children.push(build(x.template,{...b,"$provider":p}));}else children.push(build(x,b));}
   children=[...new Set(children)].sort();let id=stable({kind:mode,children});if(!nodes.has(id))nodes.set(id,{id,kind:mode,children});return id;
  }
  let root=build(templates.profiles[profile],{"$consumer":cs,"$resource":rs});return {root,nodes};
 }
 function evaluate(graph,proof){
  const cache=new Map(),active=new Set(),cycles=new Set();
  function visit(id){
   if(active.has(id)){cycles.add(id);return "open";}
   if(cache.has(id))return cache.get(id);
   const node=graph.nodes.get(id);if(!node)return "open";active.add(id);
   let status;
   if(node.kind==="leaf")status=proof(node);
   else {let a=node.children.map(visit);status=!a.length?"open":node.kind==="all"?(a.includes("refuted")?"refuted":a.includes("conflict")?"conflict":a.every(x=>x==="supported")?"supported":"open"):(a.includes("supported")?"supported":a.includes("conflict")?"conflict":a.every(x=>x==="refuted")?"refuted":"open");}
   active.delete(id);cache.set(id,status);return status;
  }
  const status=visit(graph.root);
  return {status,cycles:[...cycles],leaves:[...graph.nodes.values()].filter(x=>x.kind==="leaf").map(x=>({semantic:x.semantic,args:x.args,status:cache.get(x.id)??"open"}))};
 }
 const actualProof=(reg)=>n=>n.semantic==="literal-join"&&joinProof(...n.args,reg)?"supported":"open";
 const results=Object.keys(templates.profiles).map(profile=>{const graph=instantiate(profile,providers),r=evaluate(graph,actualProof(idx));return {profile,rootStatus:r.status,leafCount:r.leaves.length,supported:r.leaves.filter(x=>x.status==="supported").length,open:r.leaves.filter(x=>x.status==="open").length,semantics:[...new Set(r.leaves.map(x=>x.semantic))]}});
 const l=instantiate("literal-provider",providers),e=instantiate("effective-supply",providers),q=instantiate("quantified-supply",providers);
 const removed=new Map(idx);removed.delete(key(get(providers[0]).content.analysisClaimRef));
 const oneRemoved=evaluate(l,actualProof(removed));
 const allRemoved=new Map(idx);for(const p of providers)allRemoved.delete(key(get(p).content.analysisClaimRef));
 const allOut=evaluate(l,actualProof(allRemoved));
 const consumerRemoved=new Map(idx);consumerRemoved.delete(key(consumer.content.analysisClaimRef));
 const onlyFirst=n=>n.semantic==="literal-join"?actualProof(idx)(n):n.args.some(r=>same(r,providers[0]))||same(n.args[0],cs)?"supported":"open";
 const syntheticOne=evaluate(e,onlyFirst);
 const syntheticAllRefuted=evaluate(e,n=>n.semantic==="effective-transfer"?"refuted":actualProof(idx)(n));
 const syntheticConflict=evaluate(e,n=>n.semantic==="effective-transfer"?"conflict":actualProof(idx)(n));
 const cyclic={root:"cycle",nodes:new Map([["cycle",{kind:"all",children:["cycle"]}]])};
 const checks={
 acceptedInputs:accepted.length===2,threeProviderOptions:providers.length===3,literalGoalSupported:results[0].rootStatus==="supported",effectiveGoalOpen:results[1].rootStatus==="open",quantifiedGoalOpen:results[2].rootStatus==="open",goalSpecificQuantities:!results[1].semantics.includes("compatible-quantity-basis")&&results[2].semantics.includes("compatible-quantity-basis"),commonConsumerDedup:results[1].leafCount===10,removeOneClaimRetainsAlternative:oneRemoved.status==="supported"&&oneRemoved.leaves.filter(x=>x.status==="supported").length===2,removeAllClaimsOpen:allOut.status==="open",removeConsumerClaimOpen:evaluate(l,actualProof(consumerRemoved)).status==="open",noProvidersNotFalse:evaluate(instantiate("literal-provider",[]),actualProof(idx)).status==="open",syntheticOneAlternativeEnough:syntheticOne.status==="supported",syntheticAllRefutedBounded:syntheticAllRefuted.status==="refuted",syntheticConflictNotFalse:syntheticConflict.status==="conflict",cycleOpen:evaluate(cyclic,actualProof(idx)).status==="open"&&evaluate(cyclic,actualProof(idx)).cycles.length===1,duplicateProvidersStable:instantiate("effective-supply",[...providers,providers[0]]).nodes.size===e.nodes.size,repeatStable:stable(evaluate(q,actualProof(idx)))===stable(evaluate(q,actualProof(idx)))};
 return {providers,consumer:cs,resource:rs,results,checks,withdrawal:{oneRemoved:oneRemoved.status,remainingLiteralProofs:oneRemoved.leaves.filter(x=>x.status==="supported").length,allRemoved:allOut.status},limits:["Synthetic positive/negative/conflict proof callbacks only test AND/OR semantics; not actual evidence adjudication.","No current local raw source verification; literal proof uses existing accepted R3 claim projection equality and fixed manifests.","A candidate-provider list is not an exhaustive game universe. Refuted selected graph is not global infeasibility.","Profiles and target K00 chosen by researcher. No native acquisition or canonical admission."]};
}
const fs=require('fs');const d=Object.fromEntries(pins.map((p,i)=>[p.id,JSON.parse(fs.readFileSync(process.argv[i+2],'utf8'))]));const result=study(d,pins,templates);console.log(JSON.stringify(result,null,2));if(!Object.values(result.checks).every(Boolean))process.exitCode=1;
