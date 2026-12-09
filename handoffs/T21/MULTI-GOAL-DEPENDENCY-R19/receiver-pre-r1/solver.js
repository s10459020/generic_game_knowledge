function solve(d,s){
 const valid=x=>Array.isArray(x)&&x.every(v=>typeof v==="string"&&v.length)&&new Set(x).size===x.length;
 if(s.scope!==d.scope||s.snapshot!==d.snapshot||s.hq!==true||typeof s.terrain!=="string"||!s.terrain.trim()||!["goals","allowed","placementAssumed","seed","sites","withdrawn"].every(k=>valid(s[k]))||!s.goals.length||!["carbonium","steel"].every(k=>Number.isSafeInteger(s.budget?.[k])&&s.budget[k]>=0))throw Error("invalid scope or assumptions");
 const ids=new Set(d.actions.map(a=>a.id)),refs=new Set(d.actions.flatMap(a=>[...a.requiredEvidence,...a.contextEvidence]));
 if([...s.goals,...s.allowed,...s.placementAssumed].some(x=>!ids.has(x))||s.withdrawn.some(x=>!refs.has(x)))throw Error("unknown action or evidence reference");
 const blocked=d.actions.filter(a=>a.requiredEvidence.some(r=>s.withdrawn.includes(r))).map(a=>a.id);
 const contextual=d.actions.filter(a=>a.contextEvidence.some(r=>s.withdrawn.includes(r))).map(a=>a.id);
 const physical=a=>s.allowed.includes(a.id)&&s.placementAssumed.includes(a.id)&&a.require==="headquarters"&&(!a.site||s.sites.includes(a.site))&&!(a.terrain??[]).includes(s.terrain);
 function enumerate(excluded){
 const aa=d.actions.filter(a=>physical(a)&&!excluded.includes(a.id)),routes=[];
 for(let mask=0;mask<(1<<aa.length);mask++){
  const chosen=aa.filter((_,i)=>mask&(1<<i));if(!s.goals.every(id=>chosen.some(a=>a.id===id)))continue;
  const carbonium=chosen.reduce((n,a)=>n+a.cost.carbonium,0),steel=chosen.reduce((n,a)=>n+a.cost.steel,0);
  if(carbonium>s.budget.carbonium||steel>s.budget.steel)continue;
  const have=new Set(s.seed),done=new Set(),steps=[];let progress=true;
  while(progress){progress=false;for(const a of chosen){if(done.has(a.id)||!a.input.every(x=>have.has(x)))continue;done.add(a.id);steps.push(a.id);for(const v of a.output)have.add(v);progress=true}}
  if(done.size!==chosen.length)continue;
  routes.push({steps,carbonium,steel,dependencies:[...new Set(chosen.flatMap(a=>a.requiredEvidence))].sort()});
 }
 return routes;
 }
 const baseline=enumerate([]),remaining=enumerate(blocked),pareto=remaining.filter(a=>!remaining.some(b=>b.carbonium<=a.carbonium&&b.steel<=a.steel&&(b.carbonium<a.carbonium||b.steel<a.steel)));
 const invalidated=baseline.filter(a=>a.steps.some(x=>blocked.includes(x)));
 const resultKind=pareto.length?"conditional":invalidated.length?"insufficient_evidence":"not_found";
 return {resultKind,plans:pareto,counts:{baseline:baseline.length,retained:remaining.length,invalidated:invalidated.length},blocked,contextual,optimality:"Pareto only among retained feasible subsets in frozen declaration model; no actual global optimum",qualification:"conditional model or bounded non-result; withdrawal does not prove nonexistence"};
}

function oracle(d,s){
 const blocked=new Set(d.actions.filter(a=>a.requiredEvidence.some(r=>s.withdrawn.includes(r))).map(a=>a.id)),routes=new Map();
 function go(have,done,carbonium,steel){
  if(s.goals.every(x=>done.includes(x))){const k=done.slice().sort().join("|");routes.set(k,{carbonium,steel,actions:k});return}
  for(const a of d.actions){if(done.includes(a.id)||blocked.has(a.id)||!s.allowed.includes(a.id)||!s.placementAssumed.includes(a.id)||a.require!=="headquarters"||(a.site&&!s.sites.includes(a.site))||(a.terrain??[]).includes(s.terrain)||!a.input.every(x=>have.has(x)))continue;
   const cc=carbonium+a.cost.carbonium,ss=steel+a.cost.steel;if(cc>s.budget.carbonium||ss>s.budget.steel)continue;go(new Set([...have,...a.output]),[...done,a.id],cc,ss);}
 }
 go(new Set(s.seed),[],0,0);const r=[...routes.values()];return [...new Set(r.filter(a=>!r.some(b=>b.carbonium<=a.carbonium&&b.steel<=a.steel&&(b.carbonium<a.carbonium||b.steel<a.steel))).map(a=>[a.carbonium,a.steel,a.actions].join(":")))].sort();
}
module.exports={solve,oracle};
