function records(x){if(Array.isArray(x))return x.flatMap(records);if(x&&typeof x==="object"){if(x.schema==="ggk.record.r3")return[x];return Object.values(x).flatMap(records)}return[]}

function key(r){return JSON.stringify([r.scope,r.id,r.context.knowledgeRevision])}

function refKey(r){return JSON.stringify([r.scope,r.id,r.revision])}

function stable(x){if(Array.isArray(x))return "["+x.map(stable).join(",")+"]";if(x&&typeof x==="object")return "{"+Object.keys(x).sort().map(k=>JSON.stringify(k)+":"+stable(x[k])).join(",")+"}";return JSON.stringify(x)}

function apply(store,contribution,manifest){if(contribution.scope!==manifest.scope||contribution.frameworkRevision!==manifest.frameworkRevision)throw Error("scope/framework mismatch");const m=new Map(store),rs=records(contribution.changes),snapshots=new Set(manifest.sourceSnapshots.map(refKey));let added=0,noops=0;for(const r of rs){if(r.scope!==manifest.scope||!snapshots.has(refKey(r.context.sourceSnapshot)))throw Error("record scope/snapshot mismatch");if(r.kind.startsWith("game."))throw Error("candidate overlay cannot write Game records");const k=key(r);if(m.has(k)){if(stable(m.get(k))!==stable(r))throw Error("same revision conflict "+r.id);noops++;}else{if([...m.values()].some(v=>v.id===r.id&&v.scope===r.scope))throw Error("different revision requires explicit revision adjudication");m.set(k,r);added++}}for(const r of rs)for(const x of r.inputs)if(!snapshots.has(refKey(x))&&!m.has(refKey(x)))throw Error("dangling input "+x.id);return{store:m,added,noops}}

function candidateView(store,withdrawn=new Set()){const memo=new Map();function valid(k,vis=new Set()){if(memo.has(k))return memo.get(k);if(withdrawn.has(k)||vis.has(k)||!store.has(k))return false;const r=store.get(k);const next=new Set(vis);next.add(k);const ok=r.inputs.every(x=>x.id.startsWith("steam:")||valid(refKey(x),next));memo.set(k,ok);return ok}return [...store].filter(([k,r])=>r.kind==="analyze.observation"&&valid(k)).map(([k,r])=>({ref:{scope:r.scope,id:r.id,revision:r.context.knowledgeRevision},archive:r.content.nativeLocator.archive,member:r.content.nativeLocator.member,key:r.content.nativeKey,token:r.content.nativeToken,qualification:"observed_candidate_projection_not_admitted_game",acquisitionRef:r.content.acquisitionRef}))}
module.exports={records,key,refKey,stable,apply,candidateView};
