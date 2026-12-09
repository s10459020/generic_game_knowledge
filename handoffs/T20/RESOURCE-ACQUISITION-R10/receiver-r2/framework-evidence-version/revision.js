function key(r){return JSON.stringify([r.scope,r.snapshot,r.archive,r.id,r.revision])}

function slot(r){return JSON.stringify([r.scope,r.snapshot,r.archive,r.id])}

function load(records,active,scope,snapshot){const m=new Map(),a=new Map();for(const r of records){if(r.scope!==scope||r.snapshot!==snapshot||m.has(key(r)))throw Error("incompatible/duplicate record");m.set(key(r),r)}for(const r of active){if(!m.has(key(r))||a.has(slot(r)))throw Error("broken/ambiguous active reference");a.set(slot(r),key(r))}return{m,a}}

function assess(state,ref,vis=new Set()){const k=key(ref),r=state.m.get(k);if(!r)return{status:"missing"};if(state.a.get(slot(ref))!==k)return{status:"historical_or_withdrawn"};if(vis.has(k))return{status:"cyclic_unsupported"};if(r.qualification!=="supported")return{status:"candidate_only"};const next=new Set(vis);next.add(k);const deps=r.inputs.map(x=>assess(state,x,next));return deps.every(x=>x.status==="supported")?{status:"supported",value:r.value}:{status:"insufficient_evidence",dependencies:deps.map(x=>x.status)}}

function compare(before,after,queries){return queries.map(r=>({ref:r,before:assess(before,r),after:assess(after,r)}))}
module.exports={load,assess,compare};
