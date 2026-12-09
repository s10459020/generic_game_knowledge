function query(c, s) {
 if(s.scope!==c.scope||s.snapshot!==c.sourceSnapshotRefs[0].id)throw Error("scope/snapshot mismatch");
 const data=c.changes.analyze["analyze.observation"].filter(r=>r.content.nativeKey==="reported_loot_parent_samples");
 const archives=[...new Set(data.map(r=>r.content.nativeToken.archive))],resources=[...new Set(data.map(r=>r.content.nativeToken.resource))].sort();
 if(!archives.includes(s.archive)||!Array.isArray(s.parents)||!s.parents.length||s.parents.some(x=>typeof x!=="string"||!x.trim())||new Set(s.parents).size!==s.parents.length||!s.research||typeof s.research!=="object"||Array.isArray(s.research))throw Error("invalid explicit inputs");
 if(Object.values(s.research).some(x=>x!==true&&x!==false&&x!=="unknown"))throw Error("invalid research state");
 const output=[];
 for(const resource of resources){const a=data.find(r=>r.content.nativeToken.resource===resource&&r.content.nativeToken.archive===s.archive);
  if(!a)throw Error("missing sample group");
  const hit=[];
  for(const parent of s.parents){
   const rows=a.content.nativeToken.samples.filter(x=>x.parent===parent);
   if(!rows.length){hit.push({parent,status:"no_matching_sample_not_absence"});continue}
   for(const row of rows){const state=Object.prototype.hasOwnProperty.call(s.research,row.conditionValue)?s.research[row.conditionValue]:"unknown";
    const status=row.condition==="has_research"&&row.conditionValue?(state===true?"declared_condition_matches":state===false?"declared_condition_not_matched":"declared_condition_unknown"):"condition_unresolved";
    hit.push({parent,status,line:row.itemLine,condition:row.condition,conditionValue:row.conditionValue,chanceToken:row.chanceToken,minToken:row.minToken,maxToken:row.maxToken,evidenceRef:{scope:a.scope,id:a.id,revision:a.context.knowledgeRevision}});
   }
  }
  output.push({resource,samples:hit});
 }
 return {archive:s.archive,resourceResults:output,qualification:"sampled candidate declaration match only; no effective availability"};
}
module.exports={query};
