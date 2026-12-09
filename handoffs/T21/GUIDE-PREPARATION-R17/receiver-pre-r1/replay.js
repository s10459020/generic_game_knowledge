const fs=require('node:fs'), crypto=require('node:crypto');
const {solve,oracle}=require('./guide.js');
const data=JSON.parse(fs.readFileSync('consumer-input.json','utf8'));
const all=data.actions.map(a=>a.id);
const base={scope:data.scope,snapshot:data.snapshot,hq:true,allowed:all,placementAssumed:all,terrain:'assumed_nonexcluded_terrain',target:'gas_filtering_plant',sites:['mud_vein'],seed:['energy','mud_vein'],budget:{carbonium:350,steel:350}};
const queries=[
 {id:'new_target',...base},
 {id:'missing_site',...base,sites:[]},
 {id:'already_sludge',...base,seed:['energy','sludge'],sites:[],budget:{carbonium:200,steel:200}},
 {id:'biomass_boot',...base,seed:['biomass_plant','mud_vein'],budget:{carbonium:450,steel:370}},
 {id:'one_unit_short',...base,seed:['biomass_plant','mud_vein'],budget:{carbonium:450,steel:369}},
 {id:'missing_permission',...base,placementAssumed:all.filter(x=>x!=='gas_filtering_plant')}
];
const cases=queries.map(s=>{const r=solve(data,s),o=oracle(data,s);return {id:s.id,scenario:s,result:r.resultKind,plans:r.plans.map(p=>({steps:p.steps,total:p.total})),oracle:o,agree:JSON.stringify([...new Set(r.plans.map(p=>[p.total.carbonium,p.total.steel].join(',')))].sort())===JSON.stringify(o)}});
const reject={};for(const [id,s] of [['wrong_snapshot',{...base,snapshot:'wrong'}],['missing_budget',{...base,budget:undefined}],['unknown_target',{...base,target:'not-a-building'}]]){try{solve(data,s);reject[id]=false}catch(e){reject[id]=e.message}}
const out={runtime:process.version,inputBlob:'9f77bc7860b155658c4a1808c8100c20bdd0ed66',programBlob:'0aa325114efb681dc45c050c43a1738ef86a427f',freshProcess:true,readsOnly:['consumer-input.json','guide.js'],cases,reject};
if(!cases.every(c=>c.agree)||cases.map(c=>c.result).join()!=='conditional,not_found,conditional,conditional,not_found,not_found'||Object.values(reject).some(v=>!v))process.exit(1);
fs.writeFileSync('replay-result.json',JSON.stringify(out,null,2)+'\n');
console.log(JSON.stringify({runtime:out.runtime,cases:cases.map(c=>({id:c.id,result:c.result,plans:c.plans,agree:c.agree})),reject}));
