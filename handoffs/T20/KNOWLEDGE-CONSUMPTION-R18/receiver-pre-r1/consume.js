function consume(n,c,e,s){
 if(s.scope!==e.scope||s.snapshot!==n.snapshot||!n.models[s.model]||!Array.isArray(s.seed))throw Error("invalid context");
 if(s.seed.some(x=>typeof x!=="string"||!x.startsWith("res:")))throw Error("invalid seed");
 const table=c.tables.find(t=>t.archive===s.archive);if(!table||s.archive!=="packs/00_win_data.zip")throw Error("only 00 source combination allowed");
 const rules=new Map(n.rules.map(r=>[r.id,r])),ev=new Map(n.evidence.map(x=>[x.id,x])),proof=new Map(s.seed.map(t=>[t,{atom:t,kind:"assumption"}]));
 function evidence(expr){if(typeof expr==="string")return proof.has(expr)?[expr]:null;const keys=Object.keys(expr);if(keys.length!==1||!["all","any"].includes(keys[0])||!Array.isArray(expr[keys[0]])||!expr[keys[0]].length)throw Error("invalid expression");const list=expr[keys[0]].map(evidence);return keys[0]==="all"?(list.every(x=>x!==null)?[...new Set(list.flat())]:null):list.find(x=>x!==null)??null}
 let changed=true;while(changed){changed=false;for(const id of n.models[s.model]){const r=rules.get(id);if(!r||!ev.has(r.evidenceRef)||r.qualification!=="model_assumption")throw Error("unqualified rule");const pre=evidence(r.when);if(pre===null)continue;for(const atom of r.then)if(!proof.has(atom)){proof.set(atom,{atom,kind:"conditional_rule",rule:r.id,evidenceRef:r.evidenceRef,inputs:pre});changed=true}}}
 function trace(atoms){const out=[],seen=new Set();function walk(t){if(seen.has(t))return;seen.add(t);const p=proof.get(t);if(!p)throw Error("missing witness");for(const x of p.inputs??[])walk(x);out.push(p)}atoms.forEach(walk);return out}
 const rows=table.rows.map(r=>{const requires=[...new Set(r.costs.map(x=>"res:"+x.resource))];const missing=requires.filter(x=>!proof.has(x));return {key:r.key,i:r.i,line:r.line,requires,missing,status:!requires.length?"unobserved_cost":missing.length?"insufficient_evidence":"conditional_types_ready"}});
 const target=rows.find(r=>r.key===s.target);if(!target)throw Error("unknown target");
 const related=rows.filter(r=>r.key.startsWith("items/skills/")||r.key.startsWith("items/upgrades/"));
 const needed=target.requires.filter(x=>proof.has(x));
 return {scope:s.scope,snapshot:s.snapshot,model:s.model,seed:s.seed,archive:s.archive,target,trace:trace(needed),resourceTypes:[...proof.keys()].sort(),summary:{total:rows.length,ready:rows.filter(r=>r.status==="conditional_types_ready").length,relatedReady:related.filter(r=>r.status==="conditional_types_ready").length,unknownCost:rows.filter(r=>r.status==="unobserved_cost").length},rows,qualification:"Type reachability in bounded candidate model, not actual production or craft availability."};
}

function independent(n,c,s){const rules=n.rules.filter(r=>n.models[s.model].includes(r.id));let reached=new Set(s.seed);function test(q){if(typeof q==="string")return reached.has(q);if(q.all)return q.all.every(test);if(q.any)return q.any.some(test);throw Error("expression")}for(;;){const added=rules.filter(r=>test(r.when)).flatMap(r=>r.then);const next=new Set([...reached,...added]);if(next.size===reached.size)break;reached=next}const table=c.tables.find(t=>t.archive===s.archive);return {atoms:[...reached].sort(),ready:table.rows.filter(r=>r.costs.length&&r.costs.every(x=>reached.has("res:"+x.resource))).map(r=>r.key).sort()}}

module.exports={consume,independent};
