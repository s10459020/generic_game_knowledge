function solve(d,s){
 const uniq=a=>Array.isArray(a)&&a.every(x=>typeof x==="string"&&x.length)&&new Set(a).size===a.length;
 if(s.scope!==d.scope||s.variant!==d.variant||s.snapshot!==d.snapshot||s.assumeCommonAdditiveEnergyTokens!==true||!["core","completed","hqTokens","sites","inputs","placement"].every(k=>uniq(s[k]))||!s.core.length||!s.caps||!s.budget||!["carbonium","steel"].every(k=>Number.isSafeInteger(s.budget[k])&&s.budget[k]>=0))throw Error("invalid scenario");
 const gen=["wind_turbine","solar_panels","carbonium_powerplant","plant_biomass_powerplant"],all=new Map(d.actions.map(a=>[a.id,a]));
 if(s.core.some(x=>!all.has(x)||gen.includes(x))||s.placement.some(x=>!all.has(x))||Object.keys(s.caps).some(x=>!gen.includes(x))||!gen.every(x=>Number.isInteger(s.caps[x])&&s.caps[x]>=0&&s.caps[x]<=8))throw Error("invalid action or caps");
 const energy=(xs)=>xs?.filter(x=>x.resource==="energy").reduce((n,x)=>n+Number(x.value),0)??0;
 const reasons=a=>[...(!s.hqTokens.includes(a.require)?["hq_requirement_not_assumed"]:[]),...(!s.placement.includes(a.id)?["placement_not_assumed"]:[]),...(a.site&&!s.sites.includes(a.site)?["site_not_assumed"]:[]),...((a.input??[]).some(x=>x.resource!=="energy"&&!s.inputs.includes(x.resource))?["nonenergy_input_not_assumed"]:[]),...(!a.awards.some(w=>[w.research,...w.requires].every(x=>s.completed.includes(x)))?["selected_research_chain_not_assumed_complete"]:[])];
 const core=s.core.map(id=>all.get(id)),blocks=core.flatMap(a=>reasons(a).map(reason=>({id:a.id,reason})));
 const sum=(xs,k)=>xs.reduce((n,a)=>n+(a.knownCosts[k]??0),0),coreCost={carbonium:sum(core,"carbonium"),steel:sum(core,"steel")},demand=core.reduce((n,a)=>n+energy(a.input),0),coreOutput=core.reduce((n,a)=>n+energy(a.output),0);
 const eligibility=gen.map(id=>({id,reasons:reasons(all.get(id)),cap:s.caps[id]}));
 const base={coreCost,demand,coreOutput,coreOutputs:core.flatMap(a=>(a.output??[]).map(x=>({id:a.id,...x}))),storage:core.flatMap(a=>(a.storage??[]).map(x=>({id:a.id,...x}))),blocks,eligibility};
 if(blocks.length)return{...base,resultKind:"assumptions_not_satisfied",plans:[],enumerated:0};
 let rows=[],enumerated=0;const caps=eligibility.map(x=>x.reasons.length?0:x.cap);
 for(let a=0;a<=caps[0];a++)for(let b=0;b<=caps[1];b++)for(let c=0;c<=caps[2];c++)for(let e=0;e<=caps[3];e++){enumerated++;const counts=[a,b,c,e],as=gen.map(id=>all.get(id));const output=coreOutput+as.reduce((n,x,i)=>n+counts[i]*energy(x.output),0);const cost={carbonium:coreCost.carbonium+as.reduce((n,x,i)=>n+counts[i]*(x.knownCosts.carbonium??0),0),steel:coreCost.steel+as.reduce((n,x,i)=>n+counts[i]*(x.knownCosts.steel??0),0)};if(output<demand||cost.carbonium>s.budget.carbonium||cost.steel>s.budget.steel)continue;rows.push({counts:Object.fromEntries(gen.map((id,i)=>[id,counts[i]])),output,margin:output-demand,cost,missingCostFields:[...new Set([...core,...as.filter((_,i)=>counts[i])].flatMap(x=>x.unobservedCostFields.map(k=>x.id+":"+k)))]})}
 const plans=rows.filter(x=>!rows.some(y=>y.cost.carbonium<=x.cost.carbonium&&y.cost.steel<=x.cost.steel&&(y.cost.carbonium<x.cost.carbonium||y.cost.steel<x.cost.steel)));
 return {...base,resultKind:plans.length?"conditional_token_balance":"not_found_in_model",plans,enumerated};
}
module.exports={solve};
