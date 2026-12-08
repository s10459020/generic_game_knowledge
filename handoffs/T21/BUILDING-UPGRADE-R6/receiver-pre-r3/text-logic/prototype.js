function parse(doc) {
 const blocks=doc.split("```ggk-facts\n");if(blocks.length!==2||!blocks[1].endsWith("\n```\n"))throw Error("expected single facts block");
 const arity={research:1,requires:2,award:2,count:3,building_gate:2,capacity_request:3,building:2,property:4,upgrade:3,unknown:2};
 const quals={research:["declared","historical_projection"],requires:["declared","historical_projection"],award:["declared"],count:["declared_token"],building_gate:["conditional_predicate"],capacity_request:["conditional_call"],building:["declared"],property:["declared_token"],upgrade:["declared"],unknown:["unknown"]};
 const aliases=new Set([...doc.matchAll(/^- ([a-z]+): .+ @ [^ ]+ blob [a-f0-9]{40}$/gm)].map(m=>m[1]));
 const seen=new Set();
 return blocks[1].slice(0,-5).split("\n").filter(Boolean).map((line,i)=>{
   const m=line.match(/^([a-z_]+)\((.*)\) @ ([a-z]+:[^\s]+) ! ([a-z_]+)$/);
   if(!m||!Object.hasOwn(arity,m[1]))throw Error("unknown syntax at row "+(i+1));
   const [,p,arg,e,q]=m;const a=JSON.parse("["+arg+"]");
   if(a.length!==arity[p]||a.some(x=>typeof x!=="string"||!x.length)||!quals[p].includes(q)||!aliases.has(e.split(":")[0]))throw Error("invalid assertion at row "+(i+1));
   const k=JSON.stringify([p,a,e,q]);if(seen.has(k))throw Error("duplicate assertion at row "+(i+1));seen.add(k);
   return {p,a,e,q};
 });
}

function serialize(rows){return rows.map(f=>`${f.p}(${f.a.map(x=>JSON.stringify(x)).join(",")}) @ ${f.e} ! ${f.q}`).join("\n")}

function query(rows,goals){
 const facts=p=>rows.filter(r=>r.p===p);
 const known=new Set(facts("research").map(r=>r.a[0]));
 const needs=new Set(goals);
 let changed=true,rounds=0;
 while(changed){changed=false;rounds++;for(const r of facts("requires"))if(needs.has(r.a[0])&&!needs.has(r.a[1])){needs.add(r.a[1]);changed=true}}
 const selected=[...needs].filter(x=>known.has(x)).sort(),unindexed=[...needs].filter(x=>!known.has(x)).sort();
 const count={},requests={},missingCountRows=selected.filter(x=>!facts("count").some(r=>r.a[0]===x));
 // Sum only unique exact projected node/role/resource tuples; conflicting values refuse.
 function sums(p){const v={},seen=new Map();for(const r of facts(p).filter(x=>needs.has(x.a[0]))){const [node,resource,value]=r.a,key=JSON.stringify([node,resource]);if(!/^[0-9]+$/.test(value))throw Error("not an integer token");if(seen.has(key)){if(seen.get(key)!==value)throw Error("conflicting values");continue}seen.set(key,value);v[resource]=(v[resource]||0)+Number(value)}return v}
 Object.assign(count,sums("count"));Object.assign(requests,sums("capacity_request"));
 return {goals,selected,unindexed,count,requests,missingCountRows,explicitUnknown:facts("unknown").map(r=>r.a),gates:facts("building_gate").filter(r=>needs.has(r.a[0])).map(r=>({node:r.a[0],blueprint:r.a[1],e:r.e})),rounds};
}

function impact(rows,changedNode){
 const affected=new Set([changedNode]);let changed=true;while(changed){changed=false;for(const r of rows.filter(x=>x.p==="requires"))if(affected.has(r.a[1])&&!affected.has(r.a[0])){affected.add(r.a[0]);changed=true}}return [...affected].sort();
}

function audit(rows){
 const known=new Set(rows.filter(r=>r.p==="research").map(r=>r.a[0]));
 const missing=[...new Set(rows.filter(r=>r.p==="requires"&&!known.has(r.a[1])).map(r=>r.a[1]))].sort();
 const counts=new Map(),conflicts=[];for(const r of rows.filter(r=>r.p==="count"||r.p==="capacity_request")){const k=JSON.stringify([r.p,r.a[0],r.a[1]]),prev=counts.get(k);if(prev!==undefined&&prev!==r.a[2])conflicts.push(k);counts.set(k,r.a[2])}
 return {unindexedReferences:missing,explicitUnknown:rows.filter(r=>r.p==="unknown").map(r=>r.a),selfReferences:rows.filter(r=>r.p==="requires"&&r.a[0]===r.a[1]).map(r=>r.a[0]),conflicts,unresolvedGateDefinitions:rows.filter(r=>r.p==="building_gate"&&!rows.some(b=>b.p==="building"&&b.a[0]===r.a[1])).map(r=>r.a)};
}

function wiki(rows,subject){return rows.filter(r=>r.a[0]===subject&&r.p!=="research")}

module.exports={parse,serialize,query,impact,audit,wiki};
