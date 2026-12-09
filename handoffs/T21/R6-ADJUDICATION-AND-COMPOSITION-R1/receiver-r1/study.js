// GGK R6 bounded research gate; pass the five pinned JSON objects to study().
// No original-game access, canonical mutations, or effective-world inference.
function study({s23,c23,s24,r8,r9}){
 const clone=x=>JSON.parse(JSON.stringify(x));
 const refsEqual=(a,b)=>!!a&&!!b&&["scope","id","revision"].every(k=>typeof a[k]==="string"&&a[k]===b[k]);
 const index=s=>new Map(s.selectedMembers.filter(m=>m.occurrenceCount===1&&m.occurrences.length===1).map(m=>[m.member,m.occurrences[0]]));
 const a=index(s23),b=index(s24),h=x=>x?.memberSha256??x?.sha256, bytes=x=>x?.fileSize??x?.bytes;
 function lines(x){let map=new Map(),conflicts=[];function walk(v){if(!v||typeof v!=="object")return;if(Number.isInteger(v.line)&&typeof v.text==="string"){if(map.has(v.line)&&map.get(v.line)!==v.text)conflicts.push(v.line);map.set(v.line,v.text);return;}for(const w of Object.values(v))walk(w)}walk(x);return {map,conflicts}}
 function fields(window,key){return (window??[]).map(x=>{let m=x.text.match(/^\s*([A-Za-z_]\w*)\s+(?:(\w+):)?"([^"]*)"/);return m&&m[1]===key?{line:x.line,value:m[3],nativeType:m[2]??null}:null}).filter(Boolean)}
 function unique(window,key){const f=fields(window,key);return f.length===1?f[0]:null}
 const sameArchive=s23.archive===s24.archive&&s23.archiveSha256===s24.archiveSha256;
 const overlap=[...a].filter(([m])=>b.has(m)).map(([member,x])=>{const y=b.get(member),l=lines(x.projection),r=lines(y.projection);const common=[...l.map].filter(([n])=>r.map.has(n));return {member,identityMatch:sameArchive&&h(x)===h(y)&&bytes(x)===bytes(y),commonLines:common.length,disagree:common.filter(([n,v])=>r.map.get(n)!==v).map(([n])=>n),internalConflicts:l.conflicts.concat(r.conflicts)}});
 const claims=c23.changes.analyze["analyze.claim"], defs=c23.changes.game["game.definition"], obj=claims.filter(c=>c.content.assertion.kind==="game.object");
 const objectIndex=new Map(obj.map(c=>[c.content.assertion.id,c]));
 function objectRef(ref){const c=objectIndex.get(ref?.id);return c&&refsEqual(ref,{scope:c.scope,id:c.content.assertion.id,revision:c.context.knowledgeRevision})?c:null}
 function nameAt(x){return unique(x?.projection?.header?.lines?.filter(l=>l.line<=4),"name")?.value}
 function token(c){let x=c?.content?.assertion?.content?.semanticId;return c?.content?.applicability?.role==="script"&&x?.startsWith("script:")?x.slice(7):x}
 function gate(c,idx=a){const ap=c.content.applicability,as=c.content.assertion.content,role=ap.role,member=ap.member,x=idx.get(member),head=role==="base_blueprint",key=role==="declared_drone_blueprint"?"drone_blueprint":role==="declared_script"?"script":head?"base_blueprint":null,attr=key==="drone_blueprint"?"targetBlueprint":key==="script"?"script":"baseBlueprint";
 const block=head?x?.projection?.header:x?.projection?.blocks?.find(z=>z.token==="LuaDesc");const f=key&&unique(block?.lines,key),sub=objectRef(as.participants?.[0]?.ref),tar=objectRef(as.participants?.[1]?.ref);const expectedRoles=head?["derived_drone","base_drone"]:key==="drone_blueprint"?["building","drone_blueprint"]:[member.includes("/buildings/")?"building":"drone","script"];
 const roleMatch=as.participants?.length===2&&expectedRoles.every((v,i)=>as.participants[i].role===v);
 const ctx=ap.nativeVariant===s23.archive&&c.context.nativeVariant===s23.archive&&refsEqual(ap.sourceSnapshot,c.context.sourceSnapshot)&&refsEqual(c.context.sourceSnapshot,c23.sourceSnapshotRefs[0])&&as.attributes.sourceVariant===s23.archive;
 const def=defs.find(d=>refsEqual(as.definitionRef,{scope:d.scope,id:d.id,revision:d.content.definitionRevision}));
 const sourceToken=nameAt(x),targetToken=token(tar);const targetMember=tar?.content?.applicability?.member;
 const targetIdentity=!!targetMember&&idx.has(targetMember)&&(key==="script"?targetMember===targetToken:nameAt(idx.get(targetMember))===targetToken);
 const selectorMatch=ap.selector===`member=${member}/${head?"header":"block=LuaDesc"}`;
 const groupSelectorMatch=typeof as.groupRef?.id==="string"&&as.groupRef.id.endsWith(head?":header":":LuaDesc");
 const literalMatch=!!f&&f.value===as.attributes[attr], endpoints=!!sub&&!!tar&&token(sub)===sourceToken&&targetToken===f?.value&&targetIdentity;
 const corroborated=!!x&&!!f&&literalMatch&&endpoints&&roleMatch&&ctx&&selectorMatch;
 return {id:c.id,role,member,selector:head?"header":"LuaDesc",line:f?.line??null,observed:f?.value??null,asserted:as.attributes[attr]??null,sourceToken,targetToken,literalMatch,endpoints,roleMatch,contextMatch:ctx,selectorMatch,groupSelectorMatch,candidateRefMatch:!!sub&&!!tar,definitionRefMatch:!!def&&refsEqual(as.definitionRef,c.content.definitionRef),definitionRoleSpecComplete:!!def?.content?.valueOrRoleSpec?.roles,localGroupRecordResolved:false,corroborated,canonicalAdmission:false};
 }
 const selected=claims.filter(c=>c.content.assertion.kind==="game.relationship"&&["declared_drone_blueprint","declared_script","base_blueprint"].includes(c.content.applicability.role));
 const audits=selected.map(c=>gate(c));
 const good=selected.find(c=>c.content.applicability.role==="declared_drone_blueprint"),bad=selected.find(c=>c.content.applicability.role==="base_blueprint");
 const modify=(c,f)=>{const d=clone(c);f(d);return d};
 const testCases={
 correct:gate(good).corroborated,
 existingWrongEndpoint:!gate(modify(good,d=>d.content.assertion.content.participants[1].ref=bad.content.assertion.content.participants[1].ref)).corroborated,
 wrongDeclaredToken:!gate(modify(good,d=>d.content.assertion.content.attributes.targetBlueprint="units/drones/drone_resource_collector")).corroborated,
 wrongRevision:!gate(modify(good,d=>d.content.assertion.content.participants[1].ref.revision="other")).corroborated,
 wrongRole:!gate(modify(good,d=>d.content.assertion.content.participants[1].role="script")).corroborated,
 wrongVariant:!gate(modify(good,d=>d.context.nativeVariant="other")).corroborated,
 wrongSnapshot:!gate(modify(good,d=>d.context.sourceSnapshot.revision="other")).corroborated,
 wrongSelector:!gate(modify(good,d=>d.content.applicability.selector="header")).corroborated,
 missingSource:!gate(good,new Map([...a].filter(([m])=>m!==good.content.applicability.member))).corroborated,
 actualBadBase:!gate(bad).corroborated,
 shapeNotAdmission:audits.every(x=>!x.canonicalAdmission),
 allOverlapConsistent:overlap.every(x=>x.identityMatch&&!x.disagree.length&&!x.internalConflicts.length)
 };
 const baseMember="entities/units/drones/drone_base.ent",droneMembers=["entities/units/drones/drone_crystal_collector.ent","entities/units/drones/drone_resource_collector.ent"];
 const base=b.get(baseMember),baseName=nameAt(base);
 const correctedBase=droneMembers.map(member=>{const x=a.get(member),f=unique(x.projection.header.lines,"base_blueprint");return {member,sourceName:nameAt(x),line:f.line,declaredTarget:f.value,targetMember:baseMember,targetHeaderLine:3,targetName:baseName,targetDigest:h(base),sameArchive,exactLiteralTarget:!!base&&sameArchive&&f.value===baseName,qualification:"bounded literal reference; no effective inheritance or registry admission"}});
 testCases.correctedTargets=correctedBase.every(x=>x.exactLiteralTarget);
 // Reuse same-member sparse lines only for the exact observed line, not enclosing-group completeness.
 const avail={};const put=(k,v)=>{avail[k]=!!v};
 for(const x of audits.filter(x=>x.corroborated)){
 const y=b.get(x.member),z=a.get(x.member),l=lines(z.projection).map.get(x.line);
 put("r23:"+x.id,true);put("r24:"+x.id,sameArchive&&h(y)===h(z)&&lines(y?.projection).map.get(x.line)===l);
 }
 const lookup=(member,line,token)=>{const o=b.get(member),v=lines(o?.projection).map.get(line);return typeof v==="string"&&v.includes(token)};
 const spawner="lua/buildings/drone_spawner_building.lua",harvester="lua/units/air/resource_harvester_drone.lua";
 put("r24:activation-body",lookup(spawner,89,"SpawnLandingSpots")&&lookup(spawner,90,"SpawnDrones"));
 put("r9:activation-body",r9.downstream.sha===h(b.get(spawner))&&r9.downstream.lines.some(x=>x.line===89&&x.text.includes("SpawnLandingSpots"))&&r9.downstream.lines.some(x=>x.line===90&&x.text.includes("SpawnDrones")));
 put("r8:transfer-body",r8.sourceIdentity.archiveSha256===s23.archiveSha256&&r8.sourceIdentity.memberSha256===h(b.get(harvester))&&r8.actualSourceFindings.unload.includes("No checked success"));
 put("r9:duration-expression",r9.facts.fallback.line===25&&r9.facts.durationSetup.line===58&&r9.demands.find(x=>x.id==="duration")?.status==="conditional_expression_supported");
 const sharedMissing=["effective_initial_stock","effective_build_permission","effective_payment_and_rollback","effective_completion_event_binding","effective_spawn_and_active_identity","effective_target_eligibility","effective_resource_credit"];
 sharedMissing.forEach(k=>put(k,false));
 // Obligation formula: leaf evidence or a required unresolved semantic obligation. AND/OR retain minimal missing sets.
 const AND=(...children)=>({op:"all",children}),OR=(...children)=>({op:"any",children});
 function minimal(sets){const a=[...new Map(sets.map(s=>{let v=[...new Set(s)].sort();return [JSON.stringify(v),v]})).values()].sort((x,y)=>x.length-y.length);return a.filter((s,i)=>!a.slice(0,i).some(t=>t.every(v=>s.includes(v))))}
 function need(expr,withdraw=[]){if(typeof expr==="string")return avail[expr]&&!withdraw.includes(expr)?[[]]:[[expr]];const sub=expr.children.map(x=>need(x,withdraw));if(expr.op==="any")return minimal(sub.flat());return minimal(sub.reduce((acc,cur)=>acc.flatMap(x=>cur.map(y=>x.concat(y))),[[]]))}
 const equations={};const build=audits.filter(x=>x.corroborated&&x.role==="declared_drone_blueprint"), scriptDrone=audits.find(x=>x.corroborated&&x.member.endsWith("drone_crystal_collector.ent")&&x.role==="declared_script");
 for(const x of build){
 const script=audits.find(y=>y.member===x.member&&y.role==="declared_script"&&y.corroborated);
 const edges=[x,script,scriptDrone].map(z=>z.id);
 const literal=AND(...edges.map(id=>OR("r23:"+id,"r24:"+id)));
 const grouped=AND(...edges.map(id=>"r23:"+id));
 const activation=OR("r24:activation-body","r9:activation-body");
 equations[x.member]={literal,grouped,sourceActivation:AND(grouped,activation),effectiveRoute:AND(grouped,activation,"r8:transfer-body",...sharedMissing),durationEstimate:AND("r9:duration-expression","effective_duration_binding")};
 }
 const evaluate=(withdraw=[])=>Object.fromEntries(Object.entries(equations).map(([k,v])=>[k,Object.fromEntries(Object.entries(v).map(([q,e])=>{let n=need(e,withdraw);return [q,{supported:n.some(x=>x.length===0),minimalMissing:n}]}))]));
 const baseline=evaluate(),first=build[0],local23="r23:"+first.id,local24="r24:"+first.id;
 const localOnly=evaluate([local23]),both=evaluate([local23,local24]),noActivation=evaluate(["r9:activation-body","r24:activation-body"]),noTransfer=evaluate(["r8:transfer-body"]);
 testCases.threeBaselineLiteral=Object.values(baseline).filter(x=>x.literal.supported).length===3;
 testCases.threeBaselineGrouped=Object.values(baseline).every(x=>x.grouped.supported);
 testCases.noEffective=Object.values(baseline).every(x=>!x.effectiveRoute.supported);
 testCases.localAlternateLiteral=localOnly[first.member].literal.supported&&avail[local24]===true;
 testCases.localGroupLost=!localOnly[first.member].grouped.supported;
 testCases.localBothLost=!both[first.member].literal.supported&&Object.entries(both).filter(([k])=>k!==first.member).every(([,v])=>v.literal.supported);
 testCases.activationWithdrawal=Object.values(noActivation).every(x=>x.grouped.supported&&!x.sourceActivation.supported);
 testCases.activationAlternative=Object.values(evaluate(["r9:activation-body"])).every(x=>x.sourceActivation.supported);
 testCases.transferWithdrawal=Object.values(noTransfer).every(x=>x.sourceActivation.supported&&x.effectiveRoute.minimalMissing.some(s=>s.includes("r8:transfer-body")));
 testCases.durationNotEffective=Object.values(baseline).every(x=>!x.durationEstimate.supported);
 testCases.minimalAlternatives=JSON.stringify(minimal([["a","b"],["a"],["c"],["a","c"]]))===JSON.stringify([["a"],["c"]]);
 return {schema:"ggk.research.r6.adjudication-composition.r1",authority:"candidate research; exact bounded literal evidence, no canonical admission or effective transition",counts:{selectedRelations:audits.length,corroborated:audits.filter(x=>x.corroborated).length,wrong:audits.filter(x=>!x.corroborated).length,overlapMembers:overlap.length,overlapLines:overlap.reduce((n,x)=>n+x.commonLines,0),correctedBase:correctedBase.filter(x=>x.exactLiteralTarget).length},overlap,audits,correctedBase,availability:avail,equations,baseline,withdrawal:{localOnly,both,noActivation,noTransfer},testCases,limitations:["Same archive and member identities: cross-projection overlap is corroboration of saved projections, not independent native acquisition. R23/R24 have different occurrence-index conventions; only unique occurrences were matched.","R24 sparse lines can substitute for exact literal line observations only, not R23 full parent window or role semantics. Refs resolved against assertion candidates only; no claim about entire external registry. No new definition admitted.","Construction-to-credit route is a selected research obligation, not proof of necessity for all possible routes. Source-visible calls and literal declarations are not effective game mechanisms. No timing, amount, actual player state, spawn or credit inferred. R8/R9 retained as prior bounded receiver evidence."]};
}
if(typeof module!=="undefined")module.exports={study};
