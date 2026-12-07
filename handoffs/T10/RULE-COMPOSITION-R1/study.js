// node study.js unified-result.json progress-result.json G01_R2_EVIDENCE.json
function study(u,p,e,blobs){
 const rev=u.view.revision,variants=["00_creator","04_creator"],scope="construction.script_local";
 const clone=x=>JSON.parse(JSON.stringify(x)),eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 if(e.revision.manifest_sha256!==rev||u.view.inputs[2]!==blobs[2]||p.sources[0].blob!==blobs[2]||p.sources[1].blob!==blobs[0])throw Error("asset revision/reference mismatch");
 const definitions=[
 {id:"construction.progress.r1",line:333,source:"local progress = currentDuration / state:GetDurationLimit()",expression:"duration / limit",inputs:["duration","limit"],output:"progress",ast:{op:"divide",args:[{ref:"duration"},{ref:"limit"}]}},
 {id:"construction.branch.r1",line:344,source:"if ( progress >= 1 or (buildingComponent ~= nil and reflection_helper(buildingComponent).mode == 2) ) then",expression:"progress >= 1 OR (component exists AND mode == 2)",inputs:["progress","componentExists","mode"],output:"branchCondition",ast:{op:"or",args:[{op:"gte",args:[{ref:"progress"},{literal:1}]},{op:"and",args:[{ref:"componentExists"},{op:"eq",args:[{ref:"mode"},{literal:2}]}]}]}}
 ];
 const rules=definitions.map(d=>{
 const r=p.rules.find(x=>x.id===d.id);
 if(!r||r.revision!==rev||r.qualification!=="observed_expression"||r.expression!==d.expression||!eq(r.inputs,d.inputs)||r.output!==d.output)throw Error("rule mismatch");
 for(const variant of variants){const ev=r.evidence.find(x=>x.source===variant),src=e.source_locators[variant],rows=e.obligations.O06.context["creator_"+variant.slice(0,2)];if(!ev||ev.line!==d.line||!eq(ev.locator,src)||rows.find(x=>x.line===d.line)?.context!==d.source)throw Error("evidence mismatch")}
 return {...r,ast:d.ast,scope,variants,qualification:"observed_expression",effectAuthority:"none",sourceAsset:blobs[1]};
 });
 const view={...clone(u.view),schema:"ggk.unified.candidate.r2-rule-composition",ruleInputs:[...blobs],rules,slots:{duration:{kind:"input",type:"number",min:0},limit:{kind:"input",type:"number",exclusiveMin:0},componentExists:{kind:"input",type:"boolean"},mode:{kind:"input",type:"number"},progress:{kind:"derived",type:"number"},branchCondition:{kind:"derived",type:"boolean"},worldCompleted:{kind:"runtime",type:"boolean"},effectivePayment:{kind:"runtime",type:"number"}}};
 // Generic AST resolver: rules are indexed by output; no per-goal execution order.
 function session(k){
 const ruleIndex=new Map();
 for(const r of k.rules){if(!ruleIndex.has(r.output))ruleIndex.set(r.output,[]);ruleIndex.get(r.output).push(r)}
 function solve(goal,state,options={}){
 const trace=[],memo=new Map(),active=new Set(),missing=new Set(),used=new Set(),errors=[];
 const out=(value,status="known")=>({value,status});
 const unknown=()=>out(null,"unknown");
 const policy={scope:options.scope??scope,variant:options.variant??"00_creator",revision:options.revision??rev,qualification:options.qualification??"observed_expression"};
 if(policy.revision!==k.revision||policy.scope!==scope||!variants.includes(policy.variant)||policy.qualification!=="observed_expression")return {status:"rejected",reason:"incompatible context or qualification",trace,missing:[]};
 if(!state||typeof state!=="object"||Array.isArray(state))return {status:"rejected",reason:"state format",trace,missing:[]};
 for(const [key,value] of Object.entries(state)){
 const slot=k.slots[key];if(!slot||slot.kind!=="input")return {status:"rejected",reason:"unrecognized or derived input "+key,trace,missing:[]};
 if(value!==null&&(typeof value!==slot.type||(slot.type==="number"&&(!Number.isFinite(value)||(slot.min!==undefined&&value<slot.min)||(slot.exclusiveMin!==undefined&&value<=slot.exclusiveMin)))))return {status:"rejected",reason:"invalid input "+key,trace,missing:[]};
 }
 function resolve(key){
 if(memo.has(key))return memo.get(key);
 if(active.has(key)){errors.push({kind:"cycle",slot:key});return unknown()}
 const slot=k.slots[key];if(slot?.kind==="input"){const value=state[key];if(value===undefined||value===null){missing.add("state:"+key);return unknown()}return out(value)}
 const candidates=(ruleIndex.get(key)??[]).filter(r=>r.revision===policy.revision&&r.scope===policy.scope&&r.variants.includes(policy.variant)&&r.qualification===policy.qualification);
 if(!candidates.length){missing.add("rule:"+key);return unknown()}
 if(candidates.length!==1){errors.push({kind:"ambiguous_provider",slot:key,candidates:candidates.map(r=>r.id)});return unknown()}
 const r=candidates[0];active.add(key);const result=evalAst(r.ast);active.delete(key);used.add(r.id);memo.set(key,result);trace.push({rule:r.id,output:key,value:result.value,status:result.status,evidence:r.evidence.filter(x=>x.source===policy.variant)});return result;
 }
 function evalAst(a){
 if(Object.hasOwn(a,"literal"))return out(a.literal);
 if(a.ref)return resolve(a.ref);
 const [left,right]=a.args??[];const x=evalAst(left);
 // Three-valued logical projection, not Lua control-flow execution.
 if(a.op==="or"&&x.value===true)return out(true);
 if(a.op==="and"&&x.value===false)return out(false);
 const y=evalAst(right);
 if(a.op==="or")return x.value===true||y.value===true?out(true):x.value===false&&y.value===false?out(false):unknown();
 if(a.op==="and")return x.value===false||y.value===false?out(false):x.value===true&&y.value===true?out(true):unknown();
 if(x.status!=="known"||y.status!=="known")return unknown();
 if(a.op==="divide"){const n=x.value/y.value;if(!Number.isFinite(n)){errors.push({kind:"numeric_domain"});return unknown()}return out(n)}
 if(a.op==="gte")return out(x.value>=y.value);
 if(a.op==="eq")return out(x.value===y.value);
 errors.push({kind:"unsupported_operator",op:a.op});return unknown();
 }
 const r=resolve(goal);
 return {status:errors.length?"rejected":r.status==="known"?(missing.size?"partial":"supported"):"blocked",value:r.value,missing:[...missing],errors,used:[...used],trace,qualification:"conditional expression projection; runtime reachability and effects unproved",worldEffect:"unknown"};
 }
 return {solve}
 }
 const engine=session(view),cases=[
 ["R01","branchCondition",{duration:5,limit:10,componentExists:false},"supported",false,[]],
 ["R02","branchCondition",{duration:10,limit:10},"supported",true,[]],
 ["R03","branchCondition",{duration:2,limit:10,componentExists:true,mode:2},"supported",true,[]],
 ["R04","branchCondition",{duration:2,limit:10,componentExists:true},"blocked",null,["state:mode"]],
 ["R05","branchCondition",{limit:10,componentExists:true,mode:2},"partial",true,["state:duration"]],
 ["R06","progress",{duration:4,limit:8},"supported",.5,[]],
 ["R07","worldCompleted",{duration:10,limit:10},"blocked",null,["rule:worldCompleted"]],
 ["R08","effectivePayment",{},"blocked",null,["rule:effectivePayment"]],
 ["R09","branchCondition",{duration:2,limit:10,componentExists:false},"supported",false,[]],
 ["R10","branchCondition",{duration:5,limit:0},"rejected",undefined,[]],
 ["R11","branchCondition",{progress:1},"rejected",undefined,[]],
 ["R12","progress",{duration:4,limit:8},"supported",.5,[],{variant:"04_creator"}],
 ["R13","progress",{duration:4,limit:8},"rejected",undefined,[],{revision:"wrong"}],
 ["R14","progress",{duration:4,limit:8},"rejected",undefined,[],{qualification:"runtime_supported"}]
 ];
 const tests=cases.map(([id,goal,state,status,value,missing,options])=>{const actual=engine.solve(goal,state,options);return{id,goal,state,options,expected:{status,value,missing},actual,pass:actual.status===status&&actual.value===value&&eq(actual.missing,missing)}});
 // Test the same resolver with modified rule sets, not the actual game.
 for(const [id,modify,expected] of [
 ["C01",k=>k.rules.reverse(),"supported"],
 ["C02",k=>k.rules=k.rules.filter(r=>r.output!=="progress"),"blocked"],
 ["C03",k=>k.rules.push({...k.rules[0],id:"fixture.duplicate"}),"rejected"],
 ["C04",k=>k.rules[0].ast={ref:"branchCondition"},"rejected"],
 ["C05",k=>k.rules[0].variants=["04_creator"],"blocked"]
 ]){const k=clone(view);modify(k);const actual=session(k).solve("branchCondition",{duration:5,limit:10,componentExists:false});tests.push({id,synthetic:true,expected,actual,pass:actual.status===expected})}
 return {view,tests,passed:tests.filter(t=>t.pass).length,total:tests.length,limits:["AST mapping is manually authored against exact native expressions, not automatic Lua parsing","two source-backed rules; no world state transition","three-valued logic is conditional projection, not Lua execution or reachability proof","numeric inputs assume compatible duration units","single bounded resolver; no general planner, fixed rule context, no live source acquisition","synthetic graph modifications only test resolver behavior"]};
}
const fs=require('node:fs');const args=process.argv.slice(2,5).map(p=>JSON.parse(fs.readFileSync(p,'utf8')));const r=study(...args,["689fec3fcac19131c824cdc25a0016fecb342796","765294cd0f35bfe52c6bc5cced148896df3316a5","c188879f030e2816d59b6ec649ffd3c02884fbaf"]);console.log(JSON.stringify(r,null,2));process.exitCode=r.passed===r.total?0:1;
