// R4 bounded four-domain cycle research. node domain-cycle-pilot.js UNITS_01.json
const pin={
  "path": "handoffs/T20/CROSS-FAMILY-WIKI-R1/return/UNITS_01.json",
  "ref": "8e022e161cedb566fa3b1a1a910c34afb23093e0",
  "blob": "57c8d1fa086c0e314f2801bbd174a176fc3c09c9"
};
const config={
  "scope": "riftbreaker",
  "operation": "search-fixed-projection",
  "rules": [
    {
      "id": "spawner-target@1",
      "input": "group.spawner",
      "extract": [
        "blueprint"
      ],
      "target": "native-declaration-name",
      "goal": "effective-spawn",
      "follow": "egg-target@1"
    },
    {
      "id": "egg-target@1",
      "input": "native-declaration-name",
      "guard": {
        "field": "references",
        "key": "script",
        "value": "lua/units/ground/egg.lua"
      },
      "select": {
        "field": "references",
        "key": "blueprint",
        "prefix": "units/"
      },
      "target": "native-declaration-name",
      "goal": "effective-hatch"
    }
  ],
  "limits": [
    "Rules are researcher-authored semantic hypotheses, no runtime effects."
  ],
  "maxDepth": 2
};
function cycle(doc,pin,config){
 const stable=x=>JSON.stringify(x,(_,v)=>v&&typeof v==="object"&&!Array.isArray(v)?Object.fromEntries(Object.entries(v).sort(([a],[b])=>a.localeCompare(b))):v);
 const same=(a,b)=>stable(a)===stable(b);
 const loc=r=>({asset:pin,archive:r.archive,member:r.member,occurrence:r.occurrence,digest:r.sha256,index:r.central_index,declaration:{name:r.definition.name,line:r.definition.source_line}});
 const id=(kind,key)=>kind+":"+stable(key);
 const maps=()=>({source:new Map(),analyze:new Map(),game:new Map(),app:new Map()});
 function put(m,r){if(m.has(r.id)&&!same(m.get(r.id),r))throw Error("identity collision");m.set(r.id,r);return r}
 function build(m,r,kind,fields){
   let locator=loc(r),s=put(m.source,{id:id("source",[locator,kind]),kind:"source.projection",locator,fieldScope:kind,coverage:"fixed-projection"});
   let a=put(m.analyze,{id:id("observation",s.id),kind:"analyze.observation",sourceRef:s.id,fields,qualification:"observed"});
   let c=put(m.analyze,{id:id("claim",a.id),kind:"analyze.claim",observationRef:a.id,assertion:fields,qualification:"candidate"});
   return put(m.game,{id:id("game",c.id),kind,subject:{kind:"declaration-selector",locator},claimRef:c.id,fields,qualification:"candidate"});
 }
 const rule=config.rules[0],follow=config.rules[1],spawners=doc.rows.filter(r=>r.definition?.spawner&&typeof r.definition.spawner.blueprint==="string");
 function setup(){const m=maps();const seeds=spawners.map(r=>build(m,r,rule.input,r.definition.spawner));return {m,seeds}}
 function sourceSearch(sel,rows){
   if(sel.operation!==config.operation||!same(sel.asset,pin)||sel.scope!==config.scope||sel.target!=="native-declaration-name"||typeof sel.token!=="string")return {status:"rejected",rows:[]};
   let hits=rows.filter(r=>r.archive===sel.archive&&r.definition.name===sel.token);
   return {status:hits.length===1?"unique":hits.length?"ambiguous":"not_found",rows:hits};
 }
 // App consumes only Game records and a versioned rule. It cannot read raw rows.
 function demand(g,rule,depth){
  if(g.kind!==rule.input||depth>config.maxDepth)return null;
  let values;
  if(rule.extract)values=[rule.extract.reduce((v,k)=>v?.[k],g.fields)];
  else{
   const a=g.fields[rule.guard.field]??[];
   if(!a.some(x=>x.key===rule.guard.key&&x.value===rule.guard.value))return null;
   values=(g.fields[rule.select.field]??[]).filter(x=>x.key===rule.select.key&&typeof x.value==="string"&&x.value.startsWith(rule.select.prefix)).map(x=>x.value);
  }
  values=[...new Set(values.filter(x=>typeof x==="string"&&x))];
  if(values.length!==1)return null;
  const selector={scope:config.scope,operation:config.operation,asset:pin,archive:g.subject.locator.archive,target:rule.target,token:values[0]};
  return {id:id("demand",[g.id,rule.id,selector]),kind:"app.demand",sourceGameRef:g.id,rule:rule.id,selector,goal:rule.goal,depth};
 }
 function apply(m,d,rows){
   put(m.app,d);
   const gap=put(m.analyze,{id:id("gap",d.id),kind:"analyze.gap",demandRef:d.id,selector:d.selector,reason:"target identity and effective semantics not proven"});
   const sr=sourceSearch(gap.selector,rows);
   const search=put(m.source,{id:id("search",gap.selector),kind:"source.search",selector:gap.selector,status:sr.status,hits:sr.rows.map(loc),coverage:"selected-projection-only"});
   let targets=[];
   if(sr.status==="unique"){const r=sr.rows[0];targets=[build(m,r,"native-declaration-name",{name:r.definition.name,references:r.definition.references??[]})]}
   let result=put(m.app,{id:id("result",d.id),kind:"app.result",demandRef:d.id,sourceSearchRef:search.id,identityStatus:sr.status==="unique"?"bounded-literal-match":sr.status,usedGameRefs:[d.sourceGameRef,...targets.map(t=>t.id)],effectiveStatus:"insufficient_evidence",unresolved:[d.id]});
   return {result,targets};
 }
 function execute(rows){
   const {m,seeds}=setup(),pairs=[];for(const g of seeds){let d=demand(g,rule,1);if(!d)continue;const a=apply(m,d,rows);pairs.push({seed:g,demand:d,result:a.result});for(const target of a.targets){let next=demand(target,follow,2);if(next){let b=apply(m,next,rows);pairs.push({seed:target,demand:next,result:b.result})}}}
   return {m,pairs};
 }
 const x=execute(doc.rows),first=x.pairs.filter(p=>p.demand.depth===1),second=x.pairs.filter(p=>p.demand.depth===2);
 const tally=ps=>ps.reduce((a,p)=>(a[p.result.identityStatus]=(a[p.result.identityStatus]??0)+1,a),{});
 const w0=first.find(p=>p.seed.subject.locator.archive==="packs/00_win_data.zip"&&p.seed.subject.locator.declaration.name==="units/ground/spawner_wingmite");
 const w3=first.find(p=>p.seed.subject.locator.archive==="packs/03_win_data.zip"&&p.seed.subject.locator.declaration.name==="units/ground/spawner_wingmite");
 const egg3=second.find(p=>p.seed.subject.locator.archive==="packs/03_win_data.zip"&&p.seed.subject.locator.declaration.name==="units/ground/egg_wingmite");
 const hit=doc.rows.find(r=>r.archive===w0.demand.selector.archive&&r.definition.name===w0.demand.selector.token);
 const changed=execute(doc.rows.filter(r=>!same(loc(r),loc(hit))));
 const c0=changed.pairs.find(p=>p.demand.id===w0.demand.id),c3=changed.pairs.find(p=>p.demand.id===w3.demand.id);
 const duplicate=execute([...doc.rows,{...hit,occurrence:hit.occurrence+100}]).pairs.find(p=>p.demand.id===w0.demand.id);
 const before=Object.fromEntries(Object.entries(x.m).map(([k,v])=>[k,v.size]));apply(x.m,w0.demand,doc.rows);const after=Object.fromEntries(Object.entries(x.m).map(([k,v])=>[k,v.size]));
 const checks={first36:first.length===36,first32:tally(first)["bounded-literal-match"]===32,first4:tally(first).not_found===4,secondExists:second.length>0,distinctVariants:w0.demand.selector.token!==w3.demand.selector.token,egg03Missing:egg3?.result.identityStatus==="not_found",noCrossArchive:changed.pairs.every(p=>p.result.usedGameRefs.every(r=>changed.m.game.get(r)?.subject.locator.archive===p.demand.selector.archive)),withdrawal:c0.result.identityStatus==="not_found",otherVariantUnaffected:same(c3.result,w3.result),ambiguousNotPicked:duplicate.result.identityStatus==="ambiguous"&&duplicate.result.usedGameRefs.length===1,repeatNoop:same(before,after),allAppInputsResolved:x.pairs.every(p=>p.result.usedGameRefs.every(r=>x.m.game.has(r))),allGameClaimsResolved:[...x.m.game.values()].every(g=>x.m.analyze.has(g.claimRef)),allClaimsObservationsResolved:[...x.m.analyze.values()].filter(a=>a.kind==="analyze.claim").every(a=>x.m.analyze.has(a.observationRef)),allObservationsSourceResolved:[...x.m.analyze.values()].filter(a=>a.kind==="analyze.observation").every(a=>x.m.source.has(a.sourceRef)),noEffectiveProof:x.pairs.every(p=>p.result.effectiveStatus==="insufficient_evidence"),candidateOnly:[...x.m.game.values()].every(g=>g.qualification==="candidate"),wrongOperationRejected:sourceSearch({...w0.demand.selector,operation:"execute"},doc.rows).status==="rejected"};
 return {counts:{first:tally(first),second:tally(second),records:before,demands:x.pairs.length},checks,examples:{wing00:{token:w0.demand.selector.token,status:w0.result.identityStatus},wing03:{token:w3.demand.selector.token,status:w3.result.identityStatus},egg03:{token:egg3.demand.selector.token,status:egg3.result.identityStatus}},limits:["App reads Game candidate records, reverse request reads only fixed projection, target discovery builds Source→Analyze→Game candidate records then App reevaluates. No native acquisition or effective proof; research IR IDs not R3 canonical refs.","Source search matching uses exact native name and archive, not effective identity; mappings authored in config, not learned autonomously.","Second-hop guard and blueprint selection are bounded by selected script/reference projection; not proof of hatching.","Duplicate/withdrawal tests use altered in-memory projection fixtures only, do not modify remote data."]};
}
const doc=JSON.parse(require('fs').readFileSync(process.argv[2],'utf8'));const result=cycle(doc,pin,config);console.log(JSON.stringify(result,null,2));if(!Object.values(result.checks).every(Boolean))process.exitCode=1;
