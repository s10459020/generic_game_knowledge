// GGK R4 unified candidate exchange, Node.js: node unified-exchange-pilot.js UNITS_01.json G01_R2_EVIDENCE.json
const pins=[
  {
    "id": "units",
    "path": "handoffs/T20/CROSS-FAMILY-WIKI-R1/return/UNITS_01.json",
    "ref": "8e022e161cedb566fa3b1a1a910c34afb23093e0",
    "blob": "57c8d1fa086c0e314f2801bbd174a176fc3c09c9"
  },
  {
    "id": "build",
    "path": "handoffs/T04/G01-CONSTRUCTION/return/G01_R2_EVIDENCE.json",
    "ref": "d4986086c6d3df52ecdf8a6da7389c37d50dfba6",
    "blob": "c188879f030e2816d59b6ec649ffd3c02884fbaf"
  }
];
const grammar={
  "schema": "ggk.research.r4.exchange-meta.r1",
  "scope": "riftbreaker",
  "revision": "r4-research-4.1",
  "authority": "candidate-only",
  "profiles": {
    "game.object": {
      "required": {
        "identity": "object",
        "classification": "selector",
        "variants": "array"
      },
      "roles": []
    },
    "game.property": {
      "required": {
        "value": "value"
      },
      "roles": [
        {
          "id": "subject",
          "kind": "game.object",
          "min": 1,
          "max": 1
        }
      ]
    },
    "game.relationship": {
      "required": {
        "direction": "enum:directed,undirected",
        "group": "string",
        "conditions": "expr"
      },
      "roles": [
        {
          "id": "subject",
          "kind": "game.object",
          "min": 1,
          "max": 1
        },
        {
          "id": "target",
          "kind": "game.object",
          "min": 1,
          "max": 1,
          "unresolved": true
        }
      ]
    },
    "game.mechanism": {
      "required": {
        "trigger": "expr",
        "condition": "expr",
        "effects": "effects",
        "timing": "value",
        "localExpression": "expr"
      },
      "roles": [
        {
          "id": "actor",
          "kind": "game.object",
          "min": 1,
          "max": 1
        },
        {
          "id": "target",
          "kind": "game.object",
          "min": 0,
          "max": null,
          "unresolved": true
        }
      ]
    },
    "game.state_definition": {
      "required": {
        "variable": "string",
        "valueDomain": "value",
        "initialization": "value",
        "invariants": "expr",
        "transitions": "array"
      },
      "roles": [
        {
          "id": "owner",
          "kind": "game.object",
          "min": 1,
          "max": 1
        }
      ]
    }
  },
  "operators": {
    "unknown": 0,
    "literal": 0,
    "var": 0,
    "div": 2,
    "ge": 2,
    "eq": 2,
    "and": 2,
    "or": 2
  },
  "recordProfiles": {
    "source.locator": {
      "locator": "object",
      "pin": "object"
    },
    "source.search": {
      "selector": "selector",
      "hits": "refs",
      "status": "enum:unique,ambiguous,not_found"
    },
    "analyze.observation": {
      "sourceRef": "ref",
      "values": "object"
    },
    "analyze.claim": {
      "observationRef": "ref",
      "assertion": "object",
      "level": "enum:literal,hypothesis"
    },
    "game.definition": {
      "targetKind": "string",
      "meaning": "string",
      "semanticLevel": "enum:literal,hypothesis",
      "roleSpecs": "array",
      "fieldSpecs": "object",
      "origin": "ref",
      "applicability": "object"
    },
    "app.question": {
      "request": "string"
    },
    "app.goal": {
      "questionRef": "ref",
      "goal": "selector"
    },
    "app.demand": {
      "goalRef": "ref",
      "selector": "selector",
      "requires": "string",
      "basis": "refs"
    },
    "analyze.gap": {
      "demandRef": "ref",
      "selector": "selector"
    },
    "app.result": {
      "goalRef": "ref",
      "used": "refs",
      "unresolved": "refs",
      "status": "enum:bounded_literal,insufficient_evidence"
    }
  },
  "rules": [
    {
      "id": "spawn-property@1",
      "match": "spawner",
      "kind": "game.property",
      "semantic": "literal",
      "meaning": "Grouped spawn declaration tokens",
      "fields": {
        "value": {
          "$": "group"
        }
      },
      "roles": {
        "subject": {
          "$": "subject"
        }
      }
    },
    {
      "id": "spawn-relation@1",
      "match": "spawner",
      "kind": "game.relationship",
      "semantic": "hypothesis",
      "meaning": "Candidate target-reference relation, not effective spawn",
      "fields": {
        "direction": "directed",
        "group": {
          "$": "groupId"
        },
        "conditions": {
          "op": "unknown"
        }
      },
      "roles": {
        "subject": {
          "$": "subject"
        },
        "target": {
          "$": "target"
        }
      }
    },
    {
      "id": "spawn-state@1",
      "match": "spawner",
      "kind": "game.state_definition",
      "semantic": "hypothesis",
      "meaning": "Candidate state for number of active generated objects, semantics unknown",
      "fields": {
        "variable": "active_generated_count",
        "valueDomain": {
          "tag": "unknown"
        },
        "initialization": {
          "tag": "unknown"
        },
        "invariants": {
          "op": "unknown"
        },
        "transitions": []
      },
      "roles": {
        "owner": {
          "$": "subject"
        }
      }
    },
    {
      "id": "spawn-mechanism@1",
      "match": "spawner",
      "kind": "game.mechanism",
      "semantic": "hypothesis",
      "meaning": "Candidate generation behavior; no effective transition proven",
      "fields": {
        "trigger": {
          "op": "unknown"
        },
        "condition": {
          "op": "unknown"
        },
        "effects": [
          {
            "op": "unknown",
            "state": {
              "$": "state"
            }
          }
        ],
        "timing": {
          "tag": "unknown"
        },
        "localExpression": {
          "op": "unknown"
        }
      },
      "roles": {
        "actor": {
          "$": "subject"
        },
        "target": {
          "$": "target"
        }
      }
    },
    {
      "id": "build-local@1",
      "match": "build-expression",
      "kind": "game.mechanism",
      "semantic": "hypothesis",
      "meaning": "Local construction expression, no world completion proven",
      "fields": {
        "trigger": {
          "op": "unknown"
        },
        "condition": {
          "$": "condition"
        },
        "effects": [
          {
            "op": "unknown"
          }
        ],
        "timing": {
          "tag": "unknown"
        },
        "localExpression": {
          "$": "expression"
        }
      },
      "roles": {
        "actor": {
          "$": "subject"
        },
        "target": []
      }
    }
  ]
};
function study(data,pins,G){
 const stable=x=>JSON.stringify(x,(_,v)=>v&&typeof v==="object"&&!Array.isArray(v)?Object.fromEntries(Object.entries(v).sort(([a],[b])=>a.localeCompare(b))):v);
 const same=(a,b)=>stable(a)===stable(b),clone=x=>JSON.parse(JSON.stringify(x)),object=x=>x!==null&&typeof x==="object"&&!Array.isArray(x),str=x=>typeof x==="string"&&x.length>0;
 const exact=(x,keys)=>object(x)&&Object.keys(x).length===keys.length&&keys.every(k=>Object.hasOwn(x,k));
 const key=x=>exact(x,["scope","id","revision"])&&[x.scope,x.id,x.revision].every(str)?stable(x):null;
 const pin=id=>pins.find(x=>x.id===id);
 const ref=r=>({scope:r.scope,id:r.id,revision:r.revision});
 const ctx=(p,archive)=>({asset:p.id,blob:p.blob,archive});
 const rowLoc=r=>({archive:r.archive,member:r.member,occurrence:r.occurrence,digest:r.sha256,centralIndex:r.central_index,declaration:{name:r.definition.name,line:r.definition.source_line}});
 const selector=(kind,context,pattern)=>({tag:"selector",kind,scope:G.scope,context,pattern});
 const isSelector=x=>exact(x,["tag","kind","scope","context","pattern"])&&x.tag==="selector"&&str(x.kind)&&x.scope===G.scope&&object(x.context)&&object(x.pattern);
 const isExpr=(x,depth=0)=>{if(depth>32||!object(x)||!Object.hasOwn(G.operators,x.op))return false;let n=G.operators[x.op];if(x.op==="unknown")return exact(x,["op"]);if(x.op==="literal")return exact(x,["op","value"])&&["string","boolean","number"].includes(typeof x.value)&&(typeof x.value!=="number"||Number.isFinite(x.value));if(x.op==="var")return exact(x,["op","id"])&&str(x.id);return exact(x,["op","args"])&&Array.isArray(x.args)&&x.args.length===n&&x.args.every(a=>isExpr(a,depth+1))};
 const isValue=x=>object(x)&&(x.tag==="unknown"&&exact(x,["tag"])||x.tag==="literal-group"&&exact(x,["tag","fields"])&&object(x.fields)&&Object.values(x.fields).every(v=>typeof v==="string"||typeof v==="number"&&Number.isFinite(v)||typeof v==="boolean"||v===null));
 const isEffects=x=>Array.isArray(x)&&x.length>0&&x.every(e=>object(e)&&e.op==="unknown"&&(exact(e,["op"])||exact(e,["op","state"])&&!!key(e.state)));
 function valueType(x,t){if(t.startsWith("enum:"))return t.slice(5).split(",").includes(x);switch(t){case "object":return object(x);case "array":return Array.isArray(x);case "string":return str(x);case "ref":return !!key(x);case "refs":return Array.isArray(x)&&x.every(a=>!!key(a));case "selector":return isSelector(x);case "expr":return isExpr(x);case "value":return isValue(x);case "effects":return isEffects(x);default:return false}}
 const fieldsValid=(x,s)=>exact(x,Object.keys(s))&&Object.entries(s).every(([k,t])=>valueType(x[k],t));
 const reg=new Map();
 function add(kind,id,context,content,inputs=[],qualification="candidate"){
  const record={schema:"ggk.record.r4.candidate",scope:G.scope,id:kind+":"+stable(id),revision:G.revision+":"+context.blob,kind,context,qualification,content,inputs};
  const k=key(ref(record));if(reg.has(k)&&!same(reg.get(k),record))throw Error("immutable collision "+kind);reg.set(k,record);return ref(record);
 }
 const get=(r,map=reg)=>map.get(key(r));
 function deps(r){let d=[...r.inputs];function visit(x){if(key(x)){d.push(x);return}if(Array.isArray(x))x.forEach(visit);else if(object(x)&&x.tag!=="selector")Object.values(x).forEach(visit)}visit(r.content);return [...new Map(d.map(x=>[key(x),x])).values()]}
 function check(r,map=reg){
  let errors=[];if(!exact(r,["schema","scope","id","revision","kind","context","qualification","content","inputs"])||r.schema!=="ggk.record.r4.candidate"||!key(ref(r))||r.scope!==G.scope||!object(r.context)||!pins.some(p=>p.id===r.context.asset&&p.blob===r.context.blob)||!["candidate","observed"].includes(r.qualification)||!valueType(r.inputs,"refs"))return ["envelope"];
  const resolve=(x,k)=>{let a=get(x,map);return !!a&&(!k||a.kind===k)&&same(a.context,r.context)};
  if(deps(r).some(x=>!resolve(x)))errors.push("unresolved-or-context");
  const c=r.content,p=G.profiles[r.kind],s=G.recordProfiles[r.kind];
  if(s&&!fieldsValid(c,s))errors.push("record-shape");
  if(!p&&!s)errors.push("unsupported-kind");
  if(r.qualification==="observed"&&!["source.locator","source.search","analyze.observation"].includes(r.kind))errors.push("unsupported-qualification");
  if(r.kind==="game.definition"){
    let q=G.profiles[c.targetKind];
    if(!q||!same(c.roleSpecs,q.roles)||!same(c.fieldSpecs,q.required)||!resolve(c.origin,"analyze.observation")||!same(c.applicability,r.context))errors.push("definition-meta");
  }
  if(p){
   if(!exact(c,["definitionRef","claimRef","roles","fields"])||!resolve(c.definitionRef,"game.definition")||!resolve(c.claimRef,"analyze.claim"))return [...errors,"game-envelope"];
   const d=get(c.definitionRef,map).content,cl=get(c.claimRef,map).content;
   if(d.targetKind!==r.kind||!same(d.roleSpecs,p.roles)||!same(d.fieldSpecs,p.required))errors.push("definition-kind");
   if(!fieldsValid(c.fields,p.required))errors.push("fields");
   if(!exact(c.roles,p.roles.map(a=>a.id)))errors.push("role-keys");
   else for(const role of p.roles){let bindings=c.roles[role.id];if(!Array.isArray(bindings)||bindings.length<role.min||role.max!==null&&bindings.length>role.max){errors.push("cardinality:"+role.id);continue}for(const b of bindings){if(key(b)){if(!resolve(b,role.kind))errors.push("role-type:"+role.id)}else if(!role.unresolved||!isSelector(b)||b.kind!==role.kind||!same(b.context,r.context))errors.push("role-selector:"+role.id)}}
   if(!same(cl.assertion,{kind:r.kind,roles:c.roles,fields:c.fields})||cl.level!==d.semanticLevel)errors.push("claim-projection");
   if(r.kind==="game.mechanism"&&Array.isArray(c.fields.effects))for(const e of c.fields.effects)if(e.state&&!resolve(e.state,"game.state_definition"))errors.push("effect-state-type");
  }
  if(r.kind==="analyze.observation"&&!resolve(c.sourceRef,"source.locator"))errors.push("observation-source");
  if(r.kind==="analyze.claim"&&!resolve(c.observationRef,"analyze.observation"))errors.push("claim-observation");
  if(r.kind==="app.goal"&&!resolve(c.questionRef,"app.question"))errors.push("goal-question");
  if(r.kind==="app.demand"&&(!resolve(c.goalRef,"app.goal")||!c.basis.every(x=>resolve(x)&&get(x,map).kind.startsWith("game."))))errors.push("demand-basis");
  if(r.kind==="analyze.gap"&&!resolve(c.demandRef,"app.demand"))errors.push("gap-demand");
  if(r.kind==="app.result"&&(!resolve(c.goalRef,"app.goal")||!c.used.every(x=>resolve(x)&&get(x,map).kind.startsWith("game."))||!c.unresolved.every(x=>resolve(x,"app.demand"))))errors.push("result-links");
  return errors;
 }
 function observed(id,context,locator,values){
  let s=add("source.locator",id,context,{locator,pin:pin(context.asset)},[],"observed");
  return add("analyze.observation",id,context,{sourceRef:s,values},[s],"observed");
 }
 function make(kind,rule,context,identity,obs,roles,fields,level,meaning){
  const d=add("game.definition",[rule,context],context,{targetKind:kind,meaning,semanticLevel:level,roleSpecs:G.profiles[kind].roles,fieldSpecs:G.profiles[kind].required,origin:obs,applicability:context},[obs]);
  // Each definition proposal is anchored by the first observation for its rule/context.
  const a={kind,roles,fields};const c=add("analyze.claim",[rule,identity],context,{observationRef:obs,assertion:a,level},[obs]);
  return add(kind,[rule,identity],context,{definitionRef:d,claimRef:c,roles,fields},[d,c]);
 }
 const definitions=new Map();
 function emit(kind,rule,context,identity,obs,roles,fields,level,meaning){
  const k=stable([rule,context]);let d=definitions.get(k);
  if(!d){d=add("game.definition",[rule,context],context,{targetKind:kind,meaning,semanticLevel:level,roleSpecs:G.profiles[kind].roles,fieldSpecs:G.profiles[kind].required,origin:obs,applicability:context},[obs]);definitions.set(k,d)}
  const c=add("analyze.claim",[rule,identity],context,{observationRef:obs,assertion:{kind,roles,fields},level},[obs]);
  return add(kind,[rule,identity],context,{definitionRef:d,claimRef:c,roles,fields},[d,c]);
 }
 function objectFor(row,context,obs){const loc=rowLoc(row);return emit("game.object","native-declaration@1",context,loc,obs,{}, {identity:loc,classification:selector("game.definition",context,{nativeType:row.definition.type??null}),variants:[]},"literal","Candidate native declaration identity, not effective entity")}
 const subst=(v,b)=>Array.isArray(v)?v.map(x=>subst(x,b)):object(v)?exact(v,["$"])?b[v.$]:Object.fromEntries(Object.entries(v).map(([k,x])=>[k,subst(x,b)])):v;
 function applyRule(rule,b,context,identity,obs){const roles=Object.fromEntries(Object.entries(rule.roles).map(([k,v])=>{let x=subst(v,b);return [k,Array.isArray(x)?x:[x]]}));return emit(rule.kind,rule.id,context,identity,obs,roles,subst(rule.fields,b),rule.semantic,rule.meaning)}
 const rows=data.units.rows,spawners=rows.filter(r=>object(r.definition.spawner));
 let cases=[],targetObjects=new Map();
 for(const r of spawners){
  const context=ctx(pin("units"),r.archive),loc=rowLoc(r),obs=observed(loc,context,loc,{name:r.definition.name,spawner:r.definition.spawner});
  const subject=objectFor(r,context,obs),target=selector("game.object",context,{nativeName:r.definition.spawner.blueprint}),b={subject,target,group:{tag:"literal-group",fields:r.definition.spawner},groupId:stable(loc)};
  const made=[];for(const rule of G.rules.filter(x=>x.match==="spawner")){let v=applyRule(rule,b,context,loc,obs);made.push(v);if(rule.kind==="game.state_definition")b.state=v}
  const question=add("app.question",[loc,"spawn"],context,{request:"Can this declaration support a real generation mechanism?"});
  const goal=add("app.goal",[loc,"spawn"],context,{questionRef:question,goal:selector("game.mechanism",context,{subject:subject.id,semantic:"effective-spawn"})},[question]);
  const demand=add("app.demand",[loc,"target"],context,{goalRef:goal,selector:target,requires:"effective-target-identity-and-operation",basis:made},[goal,...made]);
  const gap=add("analyze.gap",[loc,"target"],context,{demandRef:demand,selector:target},[demand]);
  const hits=rows.filter(x=>x.archive===r.archive&&x.definition.name===target.pattern.nativeName);
  const hitRefs=hits.map(h=>{const hl=rowLoc(h);return add("source.locator",hl,context,{locator:hl,pin:pin("units")},[],"observed")});
  const search=add("source.search",[loc,"target"],context,{selector:target,hits:hitRefs,status:hits.length===1?"unique":hits.length?"ambiguous":"not_found"},[gap,...hitRefs],"observed");
  let newObjects=[];
  if(hits.length===1){const h=hits[0],hl=rowLoc(h);
   const existing=[...reg.values()].find(x=>x.kind==="analyze.observation"&&same(x.context,context)&&same(x.content.sourceRef,hitRefs[0]));
   const ho=existing?ref(existing):observed(hl,context,hl,{name:h.definition.name,...(h.definition.spawner?{spawner:h.definition.spawner}:{})});
   let o=objectFor(h,context,ho);newObjects.push(o);targetObjects.set(key(o),o);
  }
  const result=add("app.result",[loc,"spawn"],context,{goalRef:goal,used:[subject,...made,...newObjects],unresolved:[demand],status:"insufficient_evidence"},[goal,search,demand,...made,...newObjects]);
  cases.push({subject,obs,made,goal,demand,gap,search,result,status:hits.length===1?"unique":hits.length?"ambiguous":"not_found",target:target.pattern.nativeName});
 }
 const lines=data.build.obligations.O08.context.creator_00.filter(x=>[333,344].includes(x.line));
 if(lines.length!==2||!lines.some(x=>x.line===333&&x.context.includes("currentDuration / state:GetDurationLimit()"))||!lines.some(x=>x.line===344&&x.context.includes("progress >= 1")))throw Error("source expressions changed");
 const bc=ctx(pin("build"),"00 creator projection"),bl={member:"creator_00",lines:lines.map(x=>x.line)},bo=observed(bl,bc,bl,{lines});
 const bsub=emit("game.object","local-script-subject@1",bc,bl,bo,{}, {identity:bl,classification:selector("game.definition",bc,{kind:"local-script-context"}),variants:[]},"literal","Local source context candidate");
 const v=id=>({op:"var",id}),lit=value=>({op:"literal",value}),bin=(op,a,b)=>({op,args:[a,b]});
 const expression=bin("div",v("currentDuration"),v("durationLimit")),condition=bin("or",bin("ge",v("progress"),lit(1)),bin("and",v("componentPresent"),bin("eq",v("mode"),lit(2))));
 const local=applyRule(G.rules.find(x=>x.match==="build-expression"),{subject:bsub,expression,condition},bc,bl,bo);
 const exported=[...reg.values()],reloaded=new Map(JSON.parse(JSON.stringify(exported)).map(r=>[key(ref(r)),r]));
 const errors=exported.flatMap(r=>check(r,reloaded).map(error=>({kind:r.kind,id:r.id.slice(0,120),error})));
 const kinds=Object.fromEntries([...new Set(exported.map(r=>r.kind))].sort().map(k=>[k,exported.filter(r=>r.kind===k).length]));
 const first=cases[0],mech=get(first.made[3]),relation=get(first.made[1]),state=get(first.made[2]),property=get(first.made[0]);
 const mutate=(r,f)=>{let a=clone(r);f(a);return check(a,reloaded)};
 const withdrawn=new Set([key(first.obs)]);let changed=true;while(changed){changed=false;for(const r of exported)if(!withdrawn.has(key(ref(r)))&&deps(r).some(d=>withdrawn.has(key(d)))){withdrawn.add(key(ref(r)));changed=true}}
 const other=cases.find(x=>!same(get(x.subject).context,mech.context));
 const checks={
 allFiveKinds:Object.keys(G.profiles).every(k=>kinds[k]>0),allRecordsValidate:errors.length===0,allKeysUnique:reloaded.size===exported.length,exchangeRoundTrip:same(exported,[...reloaded.values()]),
 selected36:cases.length===36,unique32:cases.filter(c=>c.status==="unique").length===32,missing4:cases.filter(c=>c.status==="not_found").length===4,
 allCandidate:exported.filter(r=>r.kind.startsWith("game.")).every(r=>r.qualification==="candidate"),
 noEffectiveResult:cases.every(c=>get(c.result).content.status==="insufficient_evidence"),
 wrongRole:mutate(relation,r=>r.content.roles.subject=[first.made[0]]).includes("role-type:subject"),
 missingRole:mutate(relation,r=>r.content.roles.subject=[]).includes("cardinality:subject"),
 wrongRevision:mutate(property,r=>r.content.definitionRef.revision="bad").includes("unresolved-or-context"),
 wrongDefinition:mutate(property,r=>r.content.definitionRef=relation.content.definitionRef).includes("definition-kind"),
 fabricatedSupport:mutate(mech,r=>r.qualification="supported").includes("envelope"),
 fieldMismatch:mutate(property,r=>r.content.fields.value.fields.max_spawn="999").includes("claim-projection"),
 illegalExpr:mutate(mech,r=>r.content.fields.condition={op:"execute",args:[]}).includes("fields"),
 wrongState:mutate(mech,r=>r.content.fields.effects[0].state=first.made[0]).includes("effect-state-type"),
 contextIsolation:mutate(relation,r=>r.content.roles.target=[other.subject]).includes("unresolved-or-context"),
 unknownNotZero:state.content.fields.initialization.tag==="unknown"&&state.content.fields.valueDomain.tag==="unknown",
 unresolvedTargetRetained:isSelector(relation.content.roles.target[0]),
 localNoWorldEffect:get(local).content.fields.effects.every(e=>e.op==="unknown")&&isExpr(get(local).content.fields.condition),
 withdrawalTransitive:withdrawn.has(key(first.result))&&withdrawn.has(key(first.made[3])),
 unrelatedArchiveRetained:!withdrawn.has(key(other.result)),
 localIndependent:!withdrawn.has(key(local))
 };
 return {counts:{records:exported.length,kinds,domains:Object.fromEntries(["source","analyze","game","app"].map(k=>[k,exported.filter(r=>r.kind.startsWith(k+".")).length])),definitions:definitions.size,targets:targetObjects.size,withdrawn:withdrawn.size},checks,errors:errors.slice(0,8),examples:{relation:relation.content,state:state.content,mechanism:mech.content,local:get(local).content},limits:["Five structural profiles implemented, not universal semantic completeness. Candidate-only envelope; not official R3 or adopted R4.","Semantic rules manually authored from existing research; automatically instantiate candidate Definitions, roles, claims and gaps, not infer semantics without rules.","No new local acquisition; fixed projections only. Literal observation is not proof of effective spawn or build behavior.","Definition origins share first observation per rule/context; withdrawal conservative, alternative definition evidence not modeled. Input file hashes not independently recomputed by local CLI.","Only unknown world effects are implemented; expression validation, not full evaluation, and no effective admission. Source/search checks bounded; no full original evidence or complete R3 migration."]};
}
const fs=require('fs');const data=Object.fromEntries(pins.map((p,i)=>[p.id,JSON.parse(fs.readFileSync(process.argv[i+2],'utf8'))]));const result=study(data,pins,grammar);console.log(JSON.stringify(result,null,2));if(!Object.values(result.checks).every(Boolean))process.exitCode=1;
