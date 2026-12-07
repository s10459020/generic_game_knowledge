// node study.js G01_R2_EVIDENCE.json unified-result.json
function experiment(e,v,blobs){
const rev=v.revision;if(e.revision.manifest_sha256!==rev||v.inputs[2]!==blobs[0])throw Error("revision or input identity mismatch");
const locs=["00_creator","04_creator"], lines=[333,344], literals=["local progress = currentDuration / state:GetDurationLimit()","if ( progress >= 1 or (buildingComponent ~= nil and reflection_helper(buildingComponent).mode == 2) ) then"];
const evidence=locs.map((source,i)=>{const rows=e.obligations.O06.context["creator_"+(i?"04":"00")], other=e.obligations.O08.context["creator_"+(i?"04":"00")],loc=e.source_locators[source];if(!loc||!/^([a-f0-9]{64})$/.test(loc.sha256))throw Error("locator");return {source,locator:loc,lines:lines.map((line,j)=>{const row=rows.find(x=>x.line===line);if(row?.context!==literals[j]||other.find(x=>x.line===line)?.context!==literals[j])throw Error("expression mismatch");return {line,expression:row.context}})}});
const old=v.claims.find(c=>c.id==="M.time");if(!old||!old.evidence.some(x=>x.source==="00_creator"&&x.line===333&&x.locator.sha256===evidence[0].locator.sha256))throw Error("unified trace mismatch");
const rules=[{id:"construction.progress.r1",kind:"derivation",qualification:"observed_expression",expression:"duration / limit",inputs:["duration","limit"],output:"progress",domain:"finite nonnegative duration and finite positive limit; compatible units assumed",evidence:evidence.map(x=>({source:x.source,locator:x.locator,line:333})),revision:rev},{id:"construction.branch.r1",kind:"condition",qualification:"observed_expression",expression:"progress >= 1 OR (component exists AND mode == 2)",inputs:["progress","componentExists","mode"],output:"branchCondition",evidence:evidence.map(x=>({source:x.source,locator:x.locator,line:344})),revision:rev}];
const OR=(a,b)=>a===true||b===true?true:a===false&&b===false?false:null;
const AND=(a,b)=>a===false||b===false?false:a===true&&b===true?true:null;
function evaluate(s){
const base={status:"supported",progress:null,branchCondition:null,worldEffect:"unknown",inputPreserved:true,qualification:"conditional expression evaluation; not runtime observation"};
if(!s||typeof s!=="object"||Array.isArray(s))return {...base,status:"rejected",reason:"input type"};
if(s.revision!==undefined&&s.revision!==rev)return {...base,status:"rejected",reason:"wrong revision"};
if(s.variant!==undefined&&!locs.includes(s.variant))return {...base,status:"rejected",reason:"unobserved variant"};
if(Object.keys(s).some(k=>!["duration","limit","componentExists","mode","revision","variant","unitCompatible"].includes(k)))return {...base,status:"rejected",reason:"unknown input"};
for(const k of ["duration","limit"])if(s[k]!=null&&(typeof s[k]!=="number"||!Number.isFinite(s[k])||s[k]<0||(k==="limit"&&s[k]===0)))return {...base,status:"rejected",reason:"unsupported numeric domain"};
if(s.componentExists!=null&&typeof s.componentExists!=="boolean")return {...base,status:"rejected",reason:"component type"};
if(s.mode!=null&&(typeof s.mode!=="number"||!Number.isFinite(s.mode)))return {...base,status:"rejected",reason:"mode type"};
if(s.unitCompatible===false)return {...base,status:"rejected",reason:"incompatible units"};
if(s.unitCompatible!==undefined&&s.unitCompatible!==true)return {...base,status:"rejected",reason:"unit qualification"};
if(s.duration!=null&&s.limit!=null){base.progress=s.duration/s.limit;if(!Number.isFinite(base.progress))return {...base,progress:null,status:"rejected",reason:"nonfinite ratio"}}
const threshold=base.progress===null?null:base.progress>=1;
const exists=s.componentExists??null,mode=s.mode==null?null:s.mode===2;
base.branchCondition=OR(threshold,AND(exists,mode));base.status=base.progress===null||base.branchCondition===null?"partial":"supported";
return base;
}
const cases=[
["V01",{duration:0,limit:10,componentExists:false},0,false,"supported"],
["V02",{duration:5,limit:10,componentExists:true,mode:1},.5,false,"supported"],
["V03",{duration:10,limit:10,componentExists:false},1,true,"supported"],
["V04",{duration:12,limit:10,componentExists:false},1.2,true,"supported"],
["V05",{duration:2,limit:10,componentExists:true,mode:2},.2,true,"supported"],
["V06",{duration:2,limit:10,componentExists:false,mode:2},.2,false,"supported"],
["V07",{duration:2,limit:10,componentExists:true},.2,null,"partial"],
["V08",{duration:10,limit:10},1,true,"supported"],
["V09",{limit:10,componentExists:true,mode:2},null,true,"partial"],
["V10",{duration:4,limit:8,componentExists:false,variant:"04_creator"},.5,false,"supported"],
["V11",{duration:1,limit:0,componentExists:true,mode:2},null,null,"rejected"],
["V12",{duration:-1,limit:10,componentExists:false},null,null,"rejected"],
["V13",{duration:5,limit:10,unitCompatible:false},null,null,"rejected"],
["V14",{duration:5,limit:10,revision:"wrong"},null,null,"rejected"],
["V15",{duration:"5",limit:10},null,null,"rejected"],
["V16",{duration:5,limit:10,variant:"unobserved"},null,null,"rejected"]];
const tests=cases.map(([id,input,progress,branchCondition,status])=>{const saved=JSON.stringify(input),actual=evaluate(input);return {id,input,expected:{progress,branchCondition,status},actual,pass:actual.progress===progress&&actual.branchCondition===branchCondition&&actual.status===status&&actual.worldEffect==="unknown"&&JSON.stringify(input)===saved}});
return {rules,tests,passed:tests.filter(x=>x.pass).length,total:tests.length,limitations:["inputs are hypothetical script-local state, not observed live game states","numeric domain restrictions are evaluator policy, not asserted game behavior","partial branch prediction with missing operands is logical deduction, not proof that Lua reaches branch","no duration units, rate, state-machine transition, payment or building completion effects proved","no raw ZIP reread or Lua execution"]};
}
const fs=require('node:fs');const r=experiment(JSON.parse(fs.readFileSync(process.argv[2],'utf8')),JSON.parse(fs.readFileSync(process.argv[3],'utf8')).view,["c188879f030e2816d59b6ec649ffd3c02884fbaf","689fec3fcac19131c824cdc25a0016fecb342796"]);console.log(JSON.stringify(r,null,2));process.exitCode=r.passed===r.total?0:1;
