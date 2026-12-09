function buildIndex(t,i){
 const defs=i.rows.filter(x=>x.family==="items_upgrades");
 const s=t.tables.entity_mods[0], rows=s.rows;
 const groups=new Map(), entries=new Map();
 function decimal(x){if(typeof x!=="string"||!/^[-+]?\d+(?:\.\d+)?$/.test(x))throw Error("unsupported decimal token");let [a,b=""]=x.replace(/^[-+]/,"").split(".");a=a.replace(/^0+(?=\d)/,"");b=b.replace(/0+$/,"");return (x.startsWith("-")&&(a!=="0"||b)?"-":"")+a+(b?"."+b:"")}
 const p=r=>({costs:r.costs.map(c=>({resource:c.resource,count:decimal(c.count)})),is_unique:r.is_unique});
 for(const r of rows){
  if(entries.has(r.key))throw Error("duplicate modifier key");
  const matches=defs.filter(d=>d.definition.name===r.key);
  if(matches.length!==1)throw Error("ambiguous definition "+r.key);
  const d=matches[0], craft=t.tables.crafting.map(c=>{const hits=c.rows.filter(x=>x.key===r.key);if(hits.length!==1)throw Error("ambiguous crafting projection");const x=hits[0];return {archive:c.archive,member:c.member,sha256:c.sha256,line:x.source_line,costs:x.costs,is_unique:x.is_unique,comparison:p(x)}});
  const m={archive:s.archive,member:s.member,sha256:s.sha256,line:r.source_line,values:r.values,entity_mods:r.entity_mods,boost_values:r.boost_values,mod_flags:r.mod_flags,random_max_values:r.random_max_values};
  const name=d.definition.name.match(/^(.*)_(standard|advanced|superior|extreme)_item$/);
  const family=name?.[1]??null,rarity=name?.[2]??null;
  const e={key:r.key,family,rarity,definition:{archive:d.archive,member:d.member,sha256:d.sha256,line:d.definition.source_line,entityMod:d.definition.entity_mod},modifier:m,craft,craftComparisonGroups:[...new Set(craft.map(x=>JSON.stringify(x.comparison)))].length};
  entries.set(r.key,e);if(family){if(!groups.has(family))groups.set(family,[]);groups.get(family).push(e)}
 }
 return {entries,groups,decimal};
}

function query(idx,scope,key,archive){
 if(scope!=="riftbreaker:780310:22623738")return {status:"incompatible_scope"};
 const e=idx.entries.get(key);
 if(!e)return{status:"unindexed"};
 const c=e.craft.filter(x=>x.archive===archive);
 if(c.length!==1)return{status:"unindexed_archive"};
 return {status:"bounded_projection",key,craft:c[0],modifier:{...e.modifier,applicability:archive===e.modifier.archive?"same_archive_reference_only":"cross_archive_applicability_unknown"},definition:{...e.definition,applicability:archive===e.definition.archive?"same_archive_reference_only":"cross_archive_applicability_unknown"},effective:"unknown"};
}

module.exports={buildIndex,query};
