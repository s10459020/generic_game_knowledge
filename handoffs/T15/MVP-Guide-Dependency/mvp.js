// Node.js: node mvp.js native-result.json G01_R2_EVIDENCE.json
function run(initial,e,problem){
 const rev=initial.view.revision.sha256, scope="riftbreaker",ctx="bounded_native_research_tree",qual="declared_dependency";
 const prefix="gui/menu/research/name/";
 const K="buildings/resources/carbonium_factory",P="buildings/energy/plant_biomass_powerplant",S="buildings/resources/steel_factory";
 const H=prefix+"buildings_handling", B=prefix+"basic_structures", E=prefix+"basic_energy_production";
 const trace=[],emit=(domain,action,info={})=>trace.push({domain,action,...info});
 const sameRev=x=>x?.appid===initial.view.revision.appid&&x?.buildid===initial.view.revision.buildid&&x?.manifest_sha256===rev;
 // Independent of the produced graph: expected dependency sequences fixed from source projections.
 const expectations=[
 {id:"V01",target:K,owned:[],status:"blocked",order:[],acquires:1},
 {id:"V02",target:K,owned:[],status:"supported",order:[H,B],acquires:1},
 {id:"V03",target:P,owned:[],status:"supported",order:[H,E],acquires:0},
 {id:"V04",target:S,owned:[H],status:"supported",order:[B],acquires:0},
 {id:"V05",target:K,owned:[H,B],status:"supported",order:[],acquires:0},
 {id:"V06",target:K,owned:[B],status:"input_conflict",order:[],acquires:0},
 {id:"V07",target:K,owned:[],qualification:"runtime_unlock",status:"unsupported",order:[],acquires:0},
 {id:"V08",target:K,owned:[],revision:"wrong",status:"rejected",order:[],acquires:0},
 {id:"V09",target:"unobserved:target",owned:[],status:"blocked",order:[],acquires:0}
 ];
 class Source{
  constructor(){this.available=false;this.epoch=0;this.calls=0}
  reveal(){this.available=true;this.epoch++;emit("Source","reveal_existing_projection")}
  acquire(q){
   if(q.scope!==scope||q.revision!==rev||q.kind!=="research_tree_projection")return {status:"rejected"};
   this.calls++;emit("Source","acquire",{request:q});
   if(!this.available)return {status:"blocked",reason:"controlled withholding"};
   if(!sameRev(e.revision))return {status:"rejected",reason:"revision mismatch"};
   return {status:"supported",projection:e.obligations.O03.context.research,locators:e.source_locators,revision:e.revision};
  }
 }
 class Analyze{
  constructor(source){this.source=source;this.result=null}
  analyze(q){
   emit("Analyze","request",{request:q});
   if(q.qualification!==qual)return {status:"unsupported"};
   if(this.result)return this.result;
   const got=this.source.acquire({scope:q.scope,revision:q.revision,kind:"research_tree_projection",purpose:"find declared prerequisites and award references"});
   if(got.status!=="supported")return got;
   const copies=[];
   for(const [name,tree] of Object.entries(got.projection)){
    const loc=got.locators[name];
    if(!loc||["archive","member","occurrence","central_index_0","bytes","sha256"].some(k=>loc[k]!==tree.locator[k])||!(/^[a-f0-9]{64}$/.test(loc.sha256)))return {status:"rejected",reason:"locator mismatch"};
    const nodes=new Map();
    for(const node of tree.nodes){
     if(nodes.has(node.research_name)||!node.research_name)return {status:"rejected",reason:"duplicate/invalid node"};
     const validLine=x=>Number.isInteger(x)&&x>=node.line_start&&x<=node.line_end;
     if(!node.requirements.every(r=>validLine(r.line)&&r.research_name)||!node.awards.every(a=>validLine(a.line)&&a.blueprint))return {status:"rejected",reason:"invalid line reference"};
     nodes.set(node.research_name,{requirements:node.requirements.map(r=>r.research_name).sort(),awards:node.awards.map(a=>[a.blueprint,a.is_visible]).sort((a,b)=>JSON.stringify(a).localeCompare(JSON.stringify(b))),evidence:{source:name,locator:loc,block:[node.line_start,node.line_end],requirements:node.requirements.map(r=>({target:r.research_name,line:r.line})),awards:node.awards.map(a=>({target:a.blueprint,line:a.line,visible:a.is_visible}))}});
    }
    copies.push(nodes);
   }
   if(copies.length!==3)return {status:"blocked",reason:"three projected copies required for this experiment"};
   const signature=m=>JSON.stringify([...m.entries()].sort(([a],[b])=>a.localeCompare(b)).map(([name,n])=>[name,n.requirements,n.awards]));
   if(!copies.every(m=>signature(m)===signature(copies[0])))return {status:"conflict",reason:"projected copies differ"};
   const knowledge=[...copies[0].entries()].map(([id,node])=>({id,requires:node.requirements,awards:node.awards.map(([target,visible])=>({target,visible})),qualification:qual,context:ctx,evidence:copies.map(m=>m.get(id).evidence)}));
   this.result={status:"supported",knowledge,revision:rev,qualification:qual,context:ctx,coverage:"three selected nodes in three bounded source projections; not full tree or effective unlock"};
   emit("Analyze","construct",{nodes:knowledge.length});return this.result;
  }
 }
 class Game{
  constructor(analyze){this.analyze=analyze;this.nodes=new Map();this.pending=new Map();this.initial=initial.view.id}
  get(q){
   emit("Game","request",{request:q});
   if(q.scope!==scope||q.revision!==rev||q.context!==ctx)return {status:"rejected"};
   if(q.qualification!==qual)return {status:"unsupported",reason:"runtime qualification unproved"};
   const find=()=>q.kind==="award"?[...this.nodes.values()].filter(n=>n.awards.some(a=>a.target===q.target&&a.visible==="1")):this.nodes.has(q.target)?[this.nodes.get(q.target)]:[];
   let found=find();if(found.length)return {status:"supported",nodes:found};
   const k=JSON.stringify(q),epoch=this.analyze.source.epoch;
   if(this.pending.get(k)===epoch||this.nodes.size)return {status:"blocked",reason:"not observed within bounded projection"};
   this.pending.set(k,epoch);
   const r=this.analyze.analyze({scope:q.scope,revision:q.revision,qualification:q.qualification,context:q.context,need:"declared research relationships"});
   if(r.status!=="supported")return r;
   if(r.revision!==rev||r.qualification!==qual||r.context!==ctx)return {status:"rejected"};
   for(const node of r.knowledge)this.nodes.set(node.id,node);
   emit("Game","update",{nodes:this.nodes.size});
   found=find();return found.length?{status:"supported",nodes:found}:{status:"blocked",reason:"not observed within bounded projection"};
  }
 }
 class App{
  constructor(game){this.game=game;this.pending=new Map()}
  plan(p){
   emit("App","goal",{target:p.target,owned:p.owned});
   const common={scope,context:ctx,revision:p.revision??rev,qualification:p.qualification??qual};
   const award=this.game.get({...common,kind:"award",target:p.target});
   if(award.status!=="supported"){this.pending.set(p.target,award.status);return {status:award.status,order:[],reason:award.reason??null}}
   if(award.nodes.length!==1)return {status:"ambiguous",order:[]};
   const owned=new Set(p.owned),visiting=new Set(),seen=new Set(),order=[],used=[],errs=[];
   const visit=id=>{
    if(visiting.has(id)){errs.push("cycle");return}
    if(seen.has(id))return;
    const r=this.game.get({...common,kind:"node",target:id});
    if(r.status!=="supported"){errs.push(r.status);return}
    const node=r.nodes[0];visiting.add(id);used.push(node.id);
    if(owned.has(id)&&node.requires.some(x=>!owned.has(x)))errs.push("input_conflict");
    for(const dep of node.requires)visit(dep);
    visiting.delete(id);seen.add(id);if(!owned.has(id))order.push(id)
   };
   visit(award.nodes[0].id);
   if(errs.length)return {status:errs[0],order:[],used};
   const resumed=this.pending.has(p.target);this.pending.delete(p.target);
   return {status:"supported",order,used,resumed,scope:ctx,qualification:qual,notProven:["effective mode","research action legality","cost","duration","runtime unlock"]};
  }
 }
 const source=new Source(),analyze=new Analyze(source),game=new Game(analyze),app=new App(game);
 if(problem){
  const before=app.plan(problem);
  if(before.status!=="blocked")return {before,after:before,trace,acquires:source.calls};
  source.reveal();
  const after=app.plan(problem);
  return {before,after,trace,acquires:source.calls,knowledgeCount:game.nodes.size};
 }
 const tests=[];
 for(const q of expectations){
  if(q.id==="V02")source.reveal();
  const start=trace.length,calls=source.calls,r=app.plan(q),delta=source.calls-calls;
  const pass=r.status===q.status&&JSON.stringify(r.order)===JSON.stringify(q.order)&&delta===q.acquires&&(q.id!=="V02"||r.resumed===true);
  tests.push({id:q.id,expected:q,actual:r,acquires:delta,trace:trace.slice(start),pass})
 }
 // Fault controls operate on isolated copies of real derived records; not game truth.
 const original=game.nodes.get(H), old=original.requires;
 original.requires=[B];let r=app.plan({target:K,owned:[]});tests.push({id:"C01",expected:"cycle",actual:r.status,pass:r.status==="cycle"});original.requires=old;
 const lost=game.nodes.get(H);game.nodes.delete(H);r=app.plan({target:K,owned:[]});tests.push({id:"C02",expected:"blocked",actual:r.status,pass:r.status==="blocked"});game.nodes.set(H,lost);
 const before=source.calls;r=app.plan({target:K,owned:[]});tests.push({id:"C03",expected:"supported, no reacquire",actual:r.status,pass:r.status==="supported"&&source.calls===before});
 return {revision:rev,initialView:game.initial,knowledge:[...game.nodes.values()],tests,passed:tests.filter(x=>x.pass).length,total:tests.length,limitations:["Existing local evidence projection exposed on demand; no new native search","Independent expectation derived manually from returned projections, not independent reread of original game files","MVP supports bounded declared research dependencies, not runtime action legality or full Guide","Source/Analyze/Game/App share one process; no cross-agent orchestration","Conservative input_conflict is inconsistency against projected graph, not proof of impossible game state"]};
}
const fs=require('node:fs');const result=run(JSON.parse(fs.readFileSync(process.argv[2],'utf8')),JSON.parse(fs.readFileSync(process.argv[3],'utf8')),process.argv[4]?JSON.parse(process.argv[4]):undefined);console.log(JSON.stringify(result,null,2));process.exitCode=result.after ? (result.after.status==='supported'?0:2) : (result.passed===result.total?0:1);
