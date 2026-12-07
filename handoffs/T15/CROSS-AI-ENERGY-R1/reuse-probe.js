// Node.js CLI; also exported for independent replay. No network or native source acquisition.
function probe(moduleExports,state,contract){
 const w=moduleExports.loadResearch(state.snapshot,state.expected,state.catalog);
 const r=w.command(contract.request);
 const reduced=r.reuse.map(({source,term,search,priorHits})=>({source,term,search,priorHits}));
 const result={revision:w.command({op:"assetStatus"}).revision,claims:w.command({op:"status"}).claims,counts:w.command({op:"assetStatus"}).counts,plan:{reuse:reduced,missing:r.missing},locators:contract.request.sources.map(id=>w.command({op:"assetLocate",id}).entry.locator)};
 const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 const checks={revision:result.revision===contract.revision,claims:result.claims===contract.knownClaims,counts:eq(result.counts,contract.counts),reuse:eq(result.plan.reuse,contract.expectedReuse),missing:eq(result.plan.missing,contract.missing),locators:eq(result.locators,contract.sourceLocators)};
 return {status:Object.values(checks).every(Boolean)?"pass":"fail",checks,result};
}
module.exports={probe};
if(require.main===module){const fs=require("node:fs"),path=require("node:path");const [modulePath,statePath,contractPath]=process.argv.slice(2);if(!modulePath||!statePath||!contractPath)throw Error("usage: node reuse-probe.js workspace.js workspace-state.json contract.json");const result=probe(require(path.resolve(modulePath)),JSON.parse(fs.readFileSync(statePath,"utf8")),JSON.parse(fs.readFileSync(contractPath,"utf8")));console.log(JSON.stringify(result,null,2));if(result.status!=="pass")process.exitCode=1;}
