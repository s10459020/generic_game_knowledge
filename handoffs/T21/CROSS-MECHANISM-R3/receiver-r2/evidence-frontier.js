function evaluate(goal, facts, rules, assumptions={}){
  const memo=new Map();
  function visit(id,trail=[]){
    if(trail.includes(id))return {id,status:"unknown",missing:[id],assumptions:[],evidence:[]};
    if(memo.has(id))return memo.get(id);
    const f=facts[id];let result;
    if(f?.ok===true)result={id,status:"supported",missing:[],assumptions:[],evidence:[id],kind:f.kind};
    else if(Object.hasOwn(assumptions,id)&&assumptions[id]===true)result={id,status:"conditional",missing:[],assumptions:[id],evidence:[],kind:"hypothetical"};
    else{
      const rule=rules.find(x=>x.out===id);
      if(!rule)result={id,status:"unknown",missing:[id],assumptions:[],evidence:[],kind:f?.kind||"missing"};
      else{
        const parts=rule.requires.map(p=>visit(p,[...trail,id]));
        const collect=k=>[...new Set(parts.flatMap(p=>p[k]))];
        const missing=collect("missing"), used=collect("assumptions"), evidence=collect("evidence");
        result={id,status:missing.length?"unknown":used.length?"conditional":"supported",missing,assumptions:used,evidence,kind:rule.kind};
      }
    }
    memo.set(id,result);return result;
  }
  return visit(goal);
}
if(typeof module!=='undefined') module.exports={evaluate};
