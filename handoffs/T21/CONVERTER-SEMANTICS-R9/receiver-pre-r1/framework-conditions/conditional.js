function atoms(expr){if(typeof expr==="string"&&expr.length)return [expr];if(!expr||typeof expr!=="object"||Array.isArray(expr)||Object.keys(expr).length!==1)throw Error("invalid expression");const [op,x]=Object.entries(expr)[0];if(!["all","any"].includes(op)||!Array.isArray(x)||!x.length)throw Error("invalid or empty condition");return [...new Set(x.flatMap(atoms))]}

function evaluate(expr,values){if(typeof expr==="string")return values.has(expr)?values.get(expr):null;const [op,x]=Object.entries(expr)[0],v=x.map(t=>evaluate(t,values));return op==="all"?(v.includes(false)?false:v.every(t=>t===true)?true:null):(v.includes(true)?true:v.every(t=>t===false)?false:null)}

function run(rules,context,questions){const values=new Map(Object.entries(context)),proof=new Map(),ids=new Set();for(const [k,v] of values){if(!k||![true,false,null].includes(v))throw Error("invalid context");if(v!==null)proof.set(k,{kind:"assumption",value:v})}
for(const r of rules){if(!r.id||ids.has(r.id)||!Array.isArray(r.then)||!r.then.length||r.then.some(x=>typeof x!=="string"||!x)||!r.evidence||!["model_assumption","source_conditioned"].includes(r.qualification))throw Error("invalid or duplicate rule");ids.add(r.id);atoms(r.when)}
for(const q of questions)atoms(q);
let changed=true;while(changed){changed=false;for(const r of rules){if(evaluate(r.when,values)!==true)continue;for(const a of r.then){if(values.get(a)===false)throw Error("contradiction:"+a);if(values.get(a)===true)continue;values.set(a,true);proof.set(a,{kind:"derived",rule:r.id,qualification:r.qualification,evidence:r.evidence,inputs:atoms(r.when).filter(x=>values.get(x)===true&&x!==a)});changed=true}}}
return {answers:questions.map(q=>({query:q,value:evaluate(q,values)})),facts:[...values].filter(([k,v])=>v===true).map(([k])=>k).sort(),proof:Object.fromEntries(proof)}}

function compare(worlds,questions){if(!worlds.length||new Set(worlds.map(w=>w.id)).size!==worlds.length)throw Error("invalid worlds");const runs=worlds.map(w=>({id:w.id,...run(w.rules,w.context,questions)}));return {worlds:runs.map(w=>({id:w.id,answers:w.answers,proof:w.proof})),summary:questions.map((q,i)=>{const values=runs.map(w=>({world:w.id,value:w.answers[i].value}));return {query:q,values,classification:values.every(x=>x.value===true)?"all_selected_models_true":values.every(x=>x.value===false)?"all_selected_models_false":values.every(x=>x.value===null)?"all_unresolved":"model_sensitive"}})}}

function impact(worlds,changed){const affected=new Set(changed),ruleIds=new Set();let update=true;while(update){update=false;for(const w of worlds)for(const r of w.rules)if(atoms(r.when).some(a=>affected.has(a))){ruleIds.add(w.id+"::"+r.id);for(const a of r.then)if(!affected.has(a)){affected.add(a);update=true}}}return{atoms:[...affected].sort(),rules:[...ruleIds].sort(),qualification:"conservative forward dependency candidates across selected rule sets; not actual invalidation"}}

module.exports={atoms,evaluate,run,compare,impact};
