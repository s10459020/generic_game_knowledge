// GGK derived query over fixed qualified projections; no effective runtime claims.
function query(data,identifier,field,options={}){
 const id=identifier.startsWith("entities/")?identifier:identifier.startsWith("items/weapons/")?"entities/"+identifier:"entities/items/weapons/"+identifier;
 const selected=data.w.occurrences.filter(x=>x.path_identifier===id);
 if(!selected.length)return {status:"unknown_identifier_in_bounded_cohort",identifier:id,rows:[]};
 if(!options.includeDebug&&id.split("/").pop().startsWith("debug_"))return {status:"excluded_debug_prefix",identifier:id,rows:[]};
 const bp=id.replace(/^entities\//,""), key=bp+"_item";
 const binding=selected.flatMap(o=>o.definitions.filter(d=>d.name===key&&d.references.some(a=>a.key==="item_bp"&&a.value===bp)).map(d=>({archive:o.archive,member:o.member,occurrence:o.occurrence,definition_start_line:d.source_line,reference:d.references.find(a=>a.key==="item_bp"&&a.value===bp)})));
 if(!binding.length)return {status:"unresolved_native_join",identifier:id,rows:[]};
 const all=data.t.table_observations;
 const stats=all.weapon_stats.flatMap(s=>s.rows.filter(z=>z.key===key).map(z=>({archive:s.archive,member:s.member,sha256:s.sha256,key:z.key,source_line:z.source_line,description:z.description,values:z.stats.filter(a=>!field||a.stat_type===field)})));
 const costs=all.crafting_table.flatMap(s=>s.rows.filter(z=>z.key===key).map(z=>({archive:s.archive,member:s.member,sha256:s.sha256,key:z.key,source_line:z.source_line,costs:z.costs,is_unique:z.is_unique})));
 const charges=all.weapon_charge_factors.flatMap(s=>s.rows.filter(z=>z.key===bp).map(z=>({archive:s.archive,member:s.member,sha256:s.sha256,key:z.key,source_line:z.source_line,levels:z.levels})));
 const refs=data.r.references.filter(x=>x.blueprint===key||x.blueprint===bp).map(x=>({archive:x.archive,member:x.member,line:x.line,blueprint:x.blueprint,qualification:x.qualification}));
 const rows=stats.map(x=>({...x,field_status:x.values.length?"native_declaration":"not_found_in_projected_row"}));
 return {status:rows.some(x=>x.values.length)?"supported_native_declaration":"unknown_field_in_projected_rows",identifier:id,item_key:key,bindings:binding,rows,costs,charges,research_refs:refs,limits:"Archive-specific declarations only. Binding reference line is block-relative, not absolute. No effective pack, gameplay identity, unit or unlock inference."};
}
if (typeof module !== 'undefined') module.exports = {query};
