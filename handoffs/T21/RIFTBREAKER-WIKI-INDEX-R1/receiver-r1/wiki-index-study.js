// Fixed-projection literal index; not canonical admission. Inputs in pins order.
const pins=[
  {
    "name": "BUILDINGS_01.json",
    "path": "handoffs/T20/CROSS-FAMILY-WIKI-R1/return/BUILDINGS_01.json",
    "ref": "8e022e161cedb566fa3b1a1a910c34afb23093e0",
    "blob": "a1b7f464f13c7ceab6daa96be24d8519d776213c"
  },
  {
    "name": "ITEMS_UPGRADES_01.json",
    "path": "handoffs/T20/CROSS-FAMILY-WIKI-R1/return/ITEMS_UPGRADES_01.json",
    "ref": "8e022e161cedb566fa3b1a1a910c34afb23093e0",
    "blob": "ec190e81adc628c02d9148adf07ece6b9b0ddd5d"
  },
  {
    "name": "ITEMS_UPGRADES_02.json",
    "path": "handoffs/T20/CROSS-FAMILY-WIKI-R1/return/ITEMS_UPGRADES_02.json",
    "ref": "8e022e161cedb566fa3b1a1a910c34afb23093e0",
    "blob": "6fabf6745bd8d6e3edcd0551b82ecf0cc0280cfb"
  },
  {
    "name": "UNITS_01.json",
    "path": "handoffs/T20/CROSS-FAMILY-WIKI-R1/return/UNITS_01.json",
    "ref": "8e022e161cedb566fa3b1a1a910c34afb23093e0",
    "blob": "57c8d1fa086c0e314f2801bbd174a176fc3c09c9"
  },
  {
    "name": "RESEARCH_01.json",
    "path": "handoffs/T20/CROSS-FAMILY-WIKI-R1/return/RESEARCH_01.json",
    "ref": "8e022e161cedb566fa3b1a1a910c34afb23093e0",
    "blob": "1d06d21b253e3611cc59751c892ae70a4c1a0353"
  },
  {
    "name": "RELATIONSHIPS_01.json",
    "path": "handoffs/T20/CROSS-FAMILY-WIKI-R1/return/RELATIONSHIPS_01.json",
    "ref": "8e022e161cedb566fa3b1a1a910c34afb23093e0",
    "blob": "4bb73ea5eba63689f3596c04e6bb89409a60d97d"
  },
  {
    "name": "RELATIONSHIPS_02.json",
    "path": "handoffs/T20/CROSS-FAMILY-WIKI-R1/return/RELATIONSHIPS_02.json",
    "ref": "8e022e161cedb566fa3b1a1a910c34afb23093e0",
    "blob": "0b788e660e647030714c929796536245b70403e3"
  },
  {
    "name": "RELATIONSHIPS_03.json",
    "path": "handoffs/T20/CROSS-FAMILY-WIKI-R1/return/RELATIONSHIPS_03.json",
    "ref": "8e022e161cedb566fa3b1a1a910c34afb23093e0",
    "blob": "4521abedbfdd9ac1d60d14238b35b377c3fdf3fc"
  },
  {
    "name": "TABLES.json",
    "path": "handoffs/T20/CROSS-FAMILY-WIKI-R1/return/TABLES.json",
    "ref": "8e022e161cedb566fa3b1a1a910c34afb23093e0",
    "blob": "81386e5d77dd729323b52e56712b0093fce832bd"
  }
];
function study(data,pins){
const key=(...v)=>JSON.stringify(v),add=(m,k,v)=>{if(!m.has(k))m.set(k,[]);m.get(k).push(v)},inc=(o,k,n=1)=>o[k]=(o[k]??0)+n;
const objects=pins.filter(p=>data[p.name].rows).flatMap(p=>data[p.name].rows.map((r,i)=>({id:`${p.name}:${i}`,pin:p.name,archive:r.archive,member:r.member,occurrence:r.occurrence,digest:r.sha256,name:r.definition.name,line:r.definition.source_line,family:r.family,d:r.definition})));
const byName=new Map(),global=new Map(),byId=new Map(),loc=new Set(),byMember=new Map(),groups={},fieldCoverage={};
for(const o of objects){add(byName,key(o.archive,o.name),o);add(global,o.name,o);add(byMember,key(o.archive,o.member),o);byId.set(o.id,o);loc.add(key(o.archive,o.member,o.occurrence,o.digest,o.name,o.line));inc(groups,o.family);for(const f of Object.keys(o.d))inc(fieldCoverage[o.family]??={},f)}
const research=data["RESEARCH_01.json"].nodes.map((r,i)=>({...r,id:`RESEARCH_01.json:${i}`}));
const rn=new Map(),rg=new Map();for(const r of research){add(rn,key(r.archive,r.research_name),r);add(rg,r.research_name,r)}
const links=[],counts={};
function link(source,type,token,targets,other,metadata={}){const status=targets.length===1?"unique":targets.length>1?"ambiguous":other.length?"other_archive_only":"not_in_projection";const x={source,type,token,status,targets:targets.map(x=>x.id),otherArchiveCount:other.length,...metadata};links.push(x);inc(counts[type]??={},status);return x}
function objLink(o,type,token,metadata={}){if(typeof token!=="string"||!token)return;return link(o.id,type,token,byName.get(key(o.archive,token))??[],(global.get(token)??[]).filter(t=>t.archive!==o.archive),metadata)}
for(const o of objects){objLink(o,"base_blueprint",o.d.base_blueprint);objLink(o,"upgrade",o.d.building?.upgrade);objLink(o,"inventory_item_bp",o.d.inventory?.item_bp);objLink(o,"spawn_target",o.d.spawner?.blueprint)}
for(const r of research){for(const [i,a] of r.awards.entries())objLink(r,"research_award",a.blueprint,{index:i});for(const [i,q] of r.requirements.entries())link(r.id,"research_prerequisite",q.research_name,rn.get(key(r.archive,q.research_name))??[],(rg.get(q.research_name)??[]).filter(t=>t.archive!==r.archive),{index:i})}
const crafting=data["TABLES.json"].tables.crafting.flatMap((t,ti)=>t.rows.map((r,i)=>({...r,id:`craft:${ti}:${i}`,archive:t.archive,member:t.member})));
for(const c of crafting)objLink(c,"crafting_item",c.key);
const resource=new Map();
function port(o,kind,r,value,index){if(typeof r!=="string"||!r)return;const k=key(o.archive,r);if(!resource.has(k))resource.set(k,{archive:o.archive,token:r,ports:{}});(resource.get(k).ports[kind]??=[]).push({source:o.id,value,index})}
for(const o of objects){for(const [i,p] of (o.d.converter?.inputs??[]).entries())port(o,"converter_input",p.resource,p.value,i);for(const [i,p] of (o.d.converter?.outputs??[]).entries())port(o,"converter_output",p.resource,p.value,i);for(const [i,p] of (o.d.storage??[]).entries())port(o,"storage_max",p.resource,p.max,i);const q=o.d.resource_component;if(q)port(o,"item_resource",q.type_produced,q.initial_amount,0);for(const [i,p] of (o.d.building_costs??[]).entries())for(const [k,v] of Object.entries(p))if(!["name","building_time"].includes(k))port(o,"building_cost_field",k,v,i)}
for(const c of crafting)for(const [i,p] of c.costs.entries())port(c,"craft_cost",p.resource,p.count,i);
for(const r of research)for(const [i,p] of r.costs.entries())port(r,"research_cost",p.resource,p.count,i);
const resources=[...resource.values()],resourceCounts={};for(const r of resources)for(const [k,v] of Object.entries(r.ports))inc(resourceCounts,k,v.length);
const joinCounts={};for(const r of resources){const p=r.ports;for(const a of ["converter_output","item_resource"])for(const b of ["converter_input","building_cost_field","craft_cost","research_cost","storage_max"])if(p[a]?.length&&p[b]?.length)inc(joinCounts,a+"→"+b,p[a].length*p[b].length)}
const orig=data["RELATIONSHIPS_01.json"].relationships.concat(data["RELATIONSHIPS_02.json"].relationships,data["RELATIONSHIPS_03.json"].relationships),rawKinds={};for(const r of orig)inc(rawKinds,r.kind);
const examples={};
for(const token of ["energy","carbonium","steel","biomass_plant","biomass_animal","consumables_manufacturing"]){const r=resource.get(key("packs/00_win_data.zip",token));if(r)examples[token]={counts:Object.fromEntries(Object.entries(r.ports).map(([k,v])=>[k,v.length])),producers:(r.ports.converter_output??[]).slice(0,9).map(p=>({name:byId.get(p.source).name,value:p.value})),items:(r.ports.item_resource??[]).slice(0,4).map(p=>({name:byId.get(p.source).name,value:p.value}))}}
const pathExamples=[];for(const name of ["buildings/energy/solar_panels","buildings/energy/energy_storage","buildings/resources/carbonium_factory","buildings/energy/plant_biomass_powerplant"]){const os=byName.get(key("packs/00_win_data.zip",name))??[];for(const o of os){pathExamples.push({name:o.name,ref:o.id,awards:links.filter(l=>l.type==="research_award"&&l.targets.includes(o.id)).map(l=>({research:research.find(r=>r.id===l.source).research_name,ref:l.source,archive:research.find(r=>r.id===l.source).archive,status:l.status})),cost:o.d.building_costs,converter:o.d.converter,upgrade:links.filter(l=>l.source===o.id&&l.type==="upgrade")})}}
const allIds=new Set([...objects,...research,...crafting].map(x=>x.id)),checks={object1590:objects.length===1590,locatorUnique:loc.size===objects.length,uniqueLocalIds:allIds.size===objects.length+research.length+crafting.length,research123:research.length===123,craft808:crafting.length===808,raw5384:orig.length===5384,linksResolved:links.every(l=>allIds.has(l.source)&&l.targets.every(id=>allIds.has(id))),resourceSourcesResolved:resources.every(r=>Object.values(r.ports).flat().every(p=>allIds.has(p.source))),uniqueStatus:links.every(l=>l.status!=="unique"||l.targets.length===1),noOtherArchiveAutoMatch:links.every(l=>l.status!=="other_archive_only"||!l.targets.length)};
const catalog=objects.map(({d,...o})=>({...o,fields:Object.keys(d)}));
return {schema:"ggk.research.riftbreaker.literal-index.r1",pins,counts:{objects:objects.length,uniqueNames:global.size,uniqueArchiveNames:byName.size,multiDeclarationMembers:[...byMember.values()].filter(v=>v.length>1).length,research:research.length,crafting:crafting.length,rawRelations:orig.length,links:links.length,resourceArchiveTokens:resources.length,uniqueResourceTokens:new Set(resources.map(r=>r.token)).size},groups,fieldCoverage,rawKinds,linkCounts:counts,resourceCounts,joinCounts,examples,pathExamples,checks,catalog,links,resources,limits:["All selected historic projections, not raw native reread, effective identity or engine load resolution.","IDs are compact fixed projection row addresses, not canonical Game IDs. Research/craft rows retain archive-specific source index; pins fixed.","Exact same-archive name joins are literal candidates, not semantic relationships. Other archive matches not automatically used. No source completeness asserted.","Building cost fields treated as raw candidate resource keys; no proof all keys mean resources. Token joins do not establish acquisition, transfer, rates, storage ownership, unlock or effective supply. Pair counts include multiplicity, not unique game facts."]}
}
const fs=require('fs'),crypto=require('crypto');const data=Object.fromEntries(pins.map((p,i)=>{const b=fs.readFileSync(process.argv[i+2]);if(crypto.createHash('sha1').update('blob '+b.length+'\0').update(b).digest('hex')!==p.blob)throw Error('pin '+p.name);return [p.name,JSON.parse(b.toString('utf8'))]}));const r=study(data,pins);console.log(JSON.stringify(r,null,2));if(!Object.values(r.checks).every(Boolean))process.exitCode=1;
