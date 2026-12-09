// Independent saved-candidate consumer, no local native access.
function consume(bundle, source) {
 const recs=bundle.records,rev=bundle.revision,errors=[],add=(x)=>errors.push(x);
 const key=x=>[x.scope,x.id,x.revision].join("|"),index=new Map();
 for(const r of recs){const k=key({scope:r.scope,id:r.id,revision:r.context.knowledgeRevision});if(index.has(k))add("duplicate:"+k);index.set(k,r);if(!["candidate","observed"].includes(r.qualification))add("promotion:"+r.id)}
 function resolve(ref,kind){const v=index.get(key(ref));if(!v||kind&&v.kind!==kind){add("bad_ref:"+JSON.stringify(ref)+":"+String(kind??"any"));return null}return v}
 let refCount=0;function walk(v){if(!v||typeof v!=="object")return;if(["scope","id","revision"].every(k=>typeof v[k]==="string")){refCount++;resolve(v)}for(const x of Object.values(v))walk(x)}
 recs.forEach(walk);walk(bundle.manifest);
 const objs=recs.filter(r=>r.kind==="game.object"),props=recs.filter(r=>r.kind==="game.property");
 const srci=new Map(source.selectedMembers.filter(m=>m.occurrenceCount===1&&m.occurrences.length===1).map(m=>[m.member,m.occurrences[0]]));
 const sorted=x=>JSON.stringify(x,Object.keys(x).sort());const equal=(x,y)=>{const norm=v=>Array.isArray(v)?v.map(norm):v&&typeof v==="object"?Object.fromEntries(Object.keys(v).sort().map(k=>[k,norm(v[k])])):v;return JSON.stringify(norm(x))===JSON.stringify(norm(y))};
 const rowsAudit=[],selectors=[];
 // Independent method: extract each balanced GameplayResource window, using the preceding explicit in/out section.
 function nativeConverter(block){
  const rows=[],flags={};let dir=null;
  for(let i=0;i<block.lines.length;i++){let t=block.lines[i].text.trim();
   if(t==="in"||t==="out"){dir=t;continue}
   if(t==="GameplayResource"){const start=block.lines[i].line,field={},fieldLines={};let end=null;for(let j=i+2;j<block.lines.length;j++){let ln=block.lines[j],s=ln.text.trim();if(s==="}"){end=ln.line;i=j;break}if(!s)continue;const a=s.match(/^(\w+)\s+"([^"]*)"\s*$/);if(!a){add("unparsed_native_row:"+ln.line);continue}if(Object.hasOwn(field,a[1]))add("duplicate_field:"+ln.line);field[a[1]]=a[2];fieldLines[a[1]]=ln.line}if(!end||!dir)add("unclosed_native_row:"+start);rows.push({direction:dir,startLine:start,endLine:end,fields:field,fieldLines});continue}
   const f=t.match(/^(priority|one_vein_mode|continous_local_production)\s+(?:"([^"]*)"|(\d+))$/);if(f)flags[f[1]]={value:f[2]??f[3],line:block.lines[i].line}
  }return {rows,flags}
 }
 function trace(prop) {const claim=resolve(prop.content.analysisClaimRef,"analyze.claim");if(!claim)return null;
  if(!equal(claim.content.assertion.content,prop.content)||claim.content.assertion.kind!=="game.property")add("claim_projection:"+prop.id);
  const map=resolve(claim.content.mappingRefs[0],"analyze.mapping");if(!map)return null;const obs=resolve(map.content.observationRefs[0],"analyze.observation");if(!obs)return null;
  const acq=resolve(obs.content.acquisitionRef,"source.acquisition"),loc=resolve(obs.content.nativeLocator,"source.locator");if(!acq||!loc)return null;
  const a=loc.content.nativeAddress,m=srci.get(a.member);if(!m||m.sha256!==loc.content.identityEvidence.memberSha256||a.archive!==source.archive)add("native_identity:"+prop.id);
  if(!equal(obs.content.nativeToken,prop.content.value)||!equal(map.content.bindings.observed,prop.content.value))add("mapped_value:"+prop.id);
  return {m,a};
 }
 for(const o of objs){const loc=resolve(o.content.nativeIdentityRefs[0],"source.locator");if(!loc)continue;const m=srci.get(loc.content.nativeAddress.member);const h=m?.projection.header.lines.find(l=>l.line===3)?.text.match(/name\s+"([^"]+)"/)?.[1];if(h!==o.content.name||h!==o.content.semanticId)add("object_name:"+o.id)}
 const table=[];
 for(const prop of props){const subject=resolve(prop.content.subjectRef,"game.object"),def=resolve(prop.content.definitionRef,"game.definition");const t=trace(prop);if(!subject||!def||!t?.m)continue;const p=t.m.projection,kind=def.content.definitionId.split(":").pop();let actual;
  if(kind==="converter-declaration"){actual=nativeConverter(p.converterDesc);if(t.a.startLine!==p.converterDesc.startLine||t.a.endLine!==p.converterDesc.endLine)add("window:"+prop.id);table.push({name:subject.content.name,rows:prop.content.value.rows.map(r=>({direction:r.direction,...r.fields})),flags:prop.content.value.flags});rowsAudit.push({id:prop.id,rows:actual.rows.length,exact:equal(actual,prop.content.value)})}
  else if(kind==="requirement-declaration"){const l=p.buildingDesc.lines.find(l=>l.line===t.a.startLine);actual=l?.text.match(/^\s*resource_requirement\s+"([^"]*)"/)?.[1];selectors.push({id:prop.id,line:t.a.startLine,exact:actual===prop.content.value})}
  else if(kind==="storage-declaration"){actual=p.storageDesc.lines.flatMap(l=>{let m=l.text.trim().match(/^(group|max|attachment)\s+"([^"]*)"/);return m?[{line:l.line,field:m[1],value:m[2]}]:[]});selectors.push({id:prop.id,line:t.a.startLine,exact:equal(actual,prop.content.value)})}
  if(!equal(actual,prop.content.value))add("literal_mismatch:"+prop.id)
 }
 const rare=table.filter(x=>x.name.includes("rare_element_mine"));
 const liquids=table.filter(x=>x.name.includes("liquid_"));
 const get=(x,dir,k,v)=>x.rows.find(r=>r.direction===dir&&r[k]===v)?.value??null;
 const questions={
 rareMineLevels:rare.map(x=>({name:x.name,energyInputToken:get(x,"in","resource","energy"),titaniumOutputToken:get(x,"out","resource","titanium"),oneVeinMode:x.flags.one_vein_mode?.value??null,qualification:"literal token; unknown effective rate"})),
 liquidStageComparison:liquids.map(x=>({name:x.name,energyInputToken:get(x,"in","resource","energy"),inputGroup:x.rows.find(r=>r.direction==="in"&&r.group)?.group??null,outputGroup:x.rows.find(r=>r.direction==="out"&&r.group)?.group??null,materialIdentity:"unknown",qualification:"literal group label only"})),
 actualProductionGuide:{resultKind:"insufficient_evidence",missing:recs.find(x=>x.kind==="app.demand")?.content.missing??[]}
 };
 return {errors,refCount,objectCount:objs.length,propertyCount:props.length,rowsAudit,selectors,questions};
}
if(typeof module!=="undefined")module.exports={consume};
