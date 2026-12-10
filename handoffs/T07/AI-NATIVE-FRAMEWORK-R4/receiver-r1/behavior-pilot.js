// GGK R4 candidate: local-expression semantics only, not game execution.
const fixture={
  "pin": {
    "path": "handoffs/T04/G01-CONSTRUCTION/return/G01_R2_EVIDENCE.json",
    "ref": "d4986086c6d3df52ecdf8a6da7389c37d50dfba6",
    "blob": "c188879f030e2816d59b6ec649ffd3c02884fbaf"
  },
  "lines": [
    {
      "line": 333,
      "context": "local progress = currentDuration / state:GetDurationLimit()"
    },
    {
      "line": 344,
      "context": "if ( progress >= 1 or (buildingComponent ~= nil and reflection_helper(buildingComponent).mode == 2) ) then"
    }
  ],
  "qualification": "local source expression only; no actual game transition",
  "expression": {
    "op": "div",
    "args": [
      {
        "op": "var",
        "id": "currentDuration"
      },
      {
        "op": "var",
        "id": "durationLimit"
      }
    ]
  },
  "condition": {
    "op": "or",
    "args": [
      {
        "op": "ge",
        "args": [
          {
            "op": "var",
            "id": "progress"
          },
          {
            "op": "const",
            "value": 1,
            "dimension": "scalar"
          }
        ]
      },
      {
        "op": "and",
        "args": [
          {
            "op": "var",
            "id": "componentPresent"
          },
          {
            "op": "eq",
            "args": [
              {
                "op": "var",
                "id": "mode"
              },
              {
                "op": "const",
                "value": 2,
                "dimension": "enum:mode"
              }
            ]
          }
        ]
      }
    ]
  },
  "worldEffects": {
    "status": "unknown"
  }
};
function evaluate(n,env){
 const u=reason=>({status:"unknown",reason}), bad=reason=>({status:"invalid",reason}), ok=(value,dimension)=>({status:"known",value,dimension});
 if(n.op==="const")return ok(n.value,n.dimension);if(n.op==="var")return env[n.id]??u("missing:"+n.id);
 const a=(n.args??[]).map(x=>evaluate(x,env));
 if(a.some(x=>x.status==="invalid"))return bad("invalid operand");
 if(["and","or","not"].includes(n.op)){
 if(a.some(x=>x.status==="known"&&x.dimension!=="bool"))return bad("boolean type");
 if(n.op==="and"&&a.some(x=>x.status==="known"&&x.value===false))return ok(false,"bool");
 if(n.op==="or"&&a.some(x=>x.status==="known"&&x.value===true))return ok(true,"bool");
 if(a.some(x=>x.status!=="known"))return u("boolean unresolved");
 return ok(n.op==="and"?a.every(x=>x.value===true):n.op==="or"?a.some(x=>x.value===true):!a[0].value,"bool");
 }
 if(a.some(x=>x.status!=="known"))return u("operand unresolved");
 if(a.length!==2)return bad("arity");
 if(a[0].dimension!==a[1].dimension)return bad("incompatible dimension");
 if(n.op==="div"){if(typeof a[0].value!=="number"||typeof a[1].value!=="number"||a[1].value<=0)return bad("duration division");return ok(a[0].value/a[1].value,"scalar")}
 if(n.op==="ge"){if(typeof a[0].value!=="number"||typeof a[1].value!=="number")return bad("numeric type");return ok(a[0].value>=a[1].value,"bool")}
 if(n.op==="eq")return ok(a[0].value===a[1].value,"bool");return bad("unsupported operator");
}
function test(f,evaluate){
 const k=(value,dimension)=>({status:"known",value,dimension});
 const progress=(a,b)=>evaluate(f.expression,{currentDuration:k(a,"logic-duration"),durationLimit:k(b,"logic-duration")});
 const condition=(p,present,mode)=>evaluate(f.condition,{progress:k(p,"scalar"),componentPresent:k(present,"bool"),...(mode===undefined?{}:{mode:k(mode,"enum:mode")})});
 const proofGate=(condition,effects)=>condition.status==="known"&&condition.value===true&&effects.status==="supported_effective"?"eligible_for_transition_verification":"no_world_transition";
 return {half:progress(5,10).value===0.5,complete:progress(10,10).value===1,zeroDenominatorRejected:progress(5,0).status==="invalid",missingDurationUnknown:evaluate(f.expression,{currentDuration:k(5,"logic-duration")}).status==="unknown",dimensionRejected:evaluate(f.expression,{currentDuration:k(5,"energy"),durationLimit:k(10,"logic-duration")}).status==="invalid",progressBranch:condition(1,false).value===true,modeBranch:condition(.5,true,2).value===true,neitherBranch:condition(.5,true,1).value===false,unknownModeNotFalse:condition(.5,true).status==="unknown",falseGuard:condition(.5,false).value===false,noWorldCompletionFromLocalCondition:proofGate(condition(1,false),f.worldEffects)==="no_world_transition"};
}
const checks=test(fixture,evaluate);console.log(JSON.stringify({checks,fixture},null,2));if(!Object.values(checks).every(Boolean))process.exitCode=1;
