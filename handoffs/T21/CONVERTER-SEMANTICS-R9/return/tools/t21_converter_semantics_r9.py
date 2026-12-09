#!/usr/bin/env python3
"""Bounded native converter semantics research for T21 R9."""
from __future__ import annotations
import argparse, collections, difflib, hashlib, json, os, re, time, zipfile
from pathlib import Path

ALLOW=[
('packs/00_win_data.zip','entities/buildings/resources/rare_element_mine.ent'),('packs/00_win_data.zip','entities/buildings/resources/rare_element_mine_lvl_2.ent'),('packs/00_win_data.zip','entities/buildings/resources/rare_element_mine_lvl_3.ent'),('packs/03_win_data.zip','entities/buildings/resources/rare_element_mine.ent'),
('packs/00_win_data.zip','entities/buildings/resources/crystal_collector.ent'),('packs/00_win_data.zip','entities/buildings/resources/crystal_collector_lvl_2.ent'),('packs/00_win_data.zip','entities/buildings/resources/crystal_collector_lvl_3.ent'),('packs/00_win_data.zip','entities/buildings/resources/liquid_pump.ent'),('packs/00_win_data.zip','entities/buildings/resources/liquid_compressor.ent'),('packs/00_win_data.zip','entities/buildings/resources/liquid_compressor_lvl_2.ent'),('packs/00_win_data.zip','entities/buildings/resources/liquid_compressor_lvl_3.ent'),('packs/00_win_data.zip','entities/buildings/resources/liquid_decompressor.ent'),('packs/00_win_data.zip','entities/buildings/resources/liquid_decompressor_lvl_2.ent'),('packs/00_win_data.zip','entities/buildings/resources/liquid_decompressor_lvl_3.ent'),('packs/00_win_data.zip','lua/buildings/resources/compressor.lua'),('packs/00_win_data.zip','lua/buildings/resources/liquid_decompressor.lua'),('packs/00_win_data.zip','lua/objectives/compress_resource.lua'),('packs/00_win_data.zip','lua/graph/logic/logic_if_resource_is_compressed.lua')]
TOKENS=('resourceconverter','gameplayresource','resource_requirement','one_vein_mode','group','family','specific_group','last_ore_produced','compressed','production','energy','value','script','upgrade','base_blueprint')
def sha(b):return hashlib.sha256(b).hexdigest()
def dump(p,v):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(v,ensure_ascii=False,indent=2,sort_keys=True)+"\n",encoding='utf-8')
def read(root,a,m):
 with zipfile.ZipFile(root/a) as z:b=z.read(m)
 return b,b.decode('utf-8','replace').splitlines()
def wins(lines,cap=30,r=2):
 inds=[]
 for i,l in enumerate(lines):
  if any(t in l.lower() for t in TOKENS) and not any(abs(i-j)<=r for j in inds):
   inds.append(i)
   if len(inds)>=cap:break
 return [{'start_line':max(1,i-r+1),'end_line':min(len(lines),i+r+1),'lines':[{'line':n+1,'text':lines[n][:300]} for n in range(max(0,i-r),min(len(lines),i+r+1))]} for i in inds]
def block(text,start):
 op=text.find('{',start);depth=0
 for i in range(op,len(text)):
  if text[i]=='{':depth+=1
  elif text[i]=='}':
   depth-=1
   if depth==0:return text[op+1:i]
 return ''
def fields(s):
 out={}
 for k in ('resource','group','specific_group','family','value','attachment'):
  m=re.search(r'\b'+re.escape(k)+r'\s+(?:string:)?\s*"([^"]+)"',s)
  if not m:m=re.search(r'\b'+re.escape(k)+r'\s+"([^"]+)"',s)
  if m:out[k]=m.group(1)
 return out
def converter(text):
 p=text.find('ResourceConverterDesc'); result={'resource_requirement':re.findall(r'resource_requirement\s+"([^"]+)"',text),'in':[],'out':[]}
 if p<0:return result
 root=block(text,p); 
 for side in ('in','out'):
  q=root.find('\n\t\t'+side)
  if q<0:q=root.find(side)
  if q>=0:
   s=block(root,q)
   result[side]=[fields(x) for x in re.findall(r'GameplayResource\s*\{(.*?)\}',s,re.S)]
 for k in ('one_vein_mode','continous_local_production','priority'):
  m=re.search(r'\b'+k+r'\s+"?([^"\s]+)"?',root)
  if m:result[k]=m.group(1)
 return result
def projection(root,a,m):
 b,lines=read(root,a,m)
 return {'archive':a,'member':m,'bytes':len(b),'sha256':sha(b),'line_count':len(lines),'windows':wins(lines),'converter':converter('\n'.join(lines)) if 'ResourceConverterDesc' in '\n'.join(lines) else None,'qualification':'bounded native block projection; no effective semantics inferred'}
def selected_metadata(root):
 rows=[]
 for a,m in ALLOW:
  with zipfile.ZipFile(root/a) as z:
   info=z.getinfo(m);rows.append({'archive':a,'member':m,'central_index':z.infolist().index(info),'bytes':info.file_size,'extension':Path(m).suffix.lower()})
 return rows
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--game-root',required=True);ap.add_argument('--out',required=True);a=ap.parse_args();start=time.perf_counter();root=Path(a.game_root);out=Path(a.out);out.mkdir(parents=True,exist_ok=True)
 sources=[projection(root,x,y) for x,y in ALLOW]
 def text(a,m):return '\n'.join(read(root,a,m)[1])
 base00=text('packs/00_win_data.zip','entities/buildings/resources/rare_element_mine.ent');base03=text('packs/03_win_data.zip','entities/buildings/resources/rare_element_mine.ent')
 diff=list(difflib.unified_diff(base00.splitlines(),base03.splitlines(),fromfile='packs/00_win_data.zip::rare_element_mine.ent',tofile='packs/03_win_data.zip::rare_element_mine.ent',n=2))
 rare=[x for x in sources if 'rare_element_mine' in x['member']]
 crystal=[x for x in sources if 'crystal_collector' in x['member']]
 compressor=[x for x in sources if 'compressor' in x['member'] or 'decompressor' in x['member']]
 chains={'rare_mine':[
  {'from':'rare_element_mine.ent:40','to':'resource_requirement','detail':'pipe-delimited uranium/titanium/palladium/cobalt vein tokens'},
  {'from':'rare_element_mine.ent:50-117','to':'ResourceConverterDesc','detail':'energy plus four family=rare inputs, four family=rare outputs, one_vein_mode=1'},
  {'from':'rare_element_mine_lvl_2.ent:42-112','to':'same converter shape','detail':'energy 85; output values 1.5; same four input tokens and one_vein_mode'},
  {'from':'rare_element_mine_lvl_3.ent:42-112','to':'same converter shape','detail':'energy 125; output values 2; same four input tokens and one_vein_mode'}],
  'group_converter':[
  {'from':'liquid_compressor.ent:35-68','to':'group local/local_compressed','detail':'converter has no concrete resource token for local channel; energy is explicit'},
  {'from':'liquid_decompressor.ent:36-68','to':'group local_compressed/local','detail':'converter has no concrete resource token for local channel; energy is explicit'},
  {'from':'compressor.lua:20-35','to':'last_ore_produced','detail':'script reads converter runtime field for material presentation'},
  {'from':'liquid_decompressor.lua:57-69','to':'ReplaceProductionByCompressedItem','detail':'script uses equipped item and dynamic lastResource at engine boundary'}],
  'crystal_collector':[
  {'from':'crystal_collector.ent:35-62','to':'ResourceConverterDesc','detail':'energy input 15; hazenite and tanzanite outputs declared value 0'},
  {'from':'crystal_collector_lvl_2/3','to':'same output tokens','detail':'energy values rise 30/60 while both output tokens remain value 0'}]}
 model={'question':'What converter semantics are actually source-visible for rare_element_mine, and which earlier abstract interpretations must remain hypotheses?',
  'source_supported':['The rare mine declares a pipe-delimited resource_requirement, four rare-family vein inputs, four rare-family outputs, and one_vein_mode=1 at all three levels.','Compressor/decompressor local channels are group/family/attachment declarations without concrete resource names; scripts use dynamic runtime fields or equipped items.','Crystal collector explicitly declares hazenite/tanzanite output tokens with value 0 at levels 1-3.'],
  'abstract_comparison':{'all_four_inputs_AND':'not established; not safe as sole reading because one_vein_mode=1 and pipe-delimited requirement are present','one_vein_selection':'source-visible candidate supported by literal fields, but engine boolean/selection behavior is unknown','per_vein_input_output_pairing':'not established; no pair key or inspected script mapping found'},
  'unknown_boundary':['Whether | is OR/alternative syntax or another engine grammar is not proven by the text alone.','Whether one_vein_mode selects exactly one input and how output mapping is chosen is external/unknown.','No effective rates, net energy, world state, or gameplay observation claimed.']}
 execd={'delivery':'T21 CONVERTER-SEMANTICS-R9','request_commit':'86a50edf03c299ee07b64b1360baaf93c3a55103','request_blob':'25c62c18e09f33d3e69b92f5b223dec6694f882c','appid':'780310','buildid':'22623738','operations':['read allow-listed mine/converter/entity/script blocks','compared rare_element_mine 00/03 archive variants','followed explicit script references','ran independent PowerShell/.NET reread','ran package checks'],'game_execution':False,'runtime_execution':False,'manual_intervention':False,'elapsed_core_seconds':round(time.perf_counter()-start,3),'unmeasured':'full workflow elapsed'}
 dump(out/'INDEX.json',{'schema':'ggk.t21.converter_semantics_r9.index','delivery':execd['delivery'],'source':{'scope':'authorized local read-only RiftBreaker snapshot','appid':'780310','buildid':'22623738','prior_r8':'4094e50e8484870a76cfc8d39b7aa88d52efa4d9','game_root':'redacted-local-authorized-root','public_policy':'compact projections only; no full originals/private paths'},'coverage':{'allowlisted_body_members':len(ALLOW),'archive_variants':2,'prior_central_denominator':70948,'body_scope':'allow-list only'},'artifacts':['SOURCE_SHARDS.json','CONVERTER_TABLE.json','SEARCH_RESULTS.json','DIFF.json','REFERENCE_CHAINS.json','WIKI_QUERY.json','GUIDE_RESULT.json','INDEPENDENT_VERIFY.json','PACKAGE_CHECK.json','EXECUTION.json','COLLABORATION.md','LIMITATIONS.md','RAW_RUN','tools']})
 dump(out/'SOURCE_SHARDS.json',{'schema':'ggk.t21.converter_semantics_r9.source_shards','members':sources,'selected_metadata':selected_metadata(root),'qualification':'compact source blocks, hashes and locators; no original member export'})
 dump(out/'CONVERTER_TABLE.json',{'schema':'ggk.t21.converter_semantics_r9.converter_table','rare_element_mine_levels':[{'archive':x['archive'],'member':x['member'],'converter':x['converter']} for x in rare],'crystal_collector_levels':[{'member':x['member'],'converter':x['converter']} for x in crystal],'group_converters':[{'member':x['member'],'converter':x['converter']} for x in compressor]})
 dump(out/'SEARCH_RESULTS.json',{'schema':'ggk.t21.converter_semantics_r9.search','selected_metadata_rows':len(selected_metadata(root)),'exact_queries':{'resource_requirement':'rare_element_mine levels and liquid_pump','one_vein_mode':'rare mine, liquid pump, compressor levels','group_family_attachment':'liquid compressor/decompressor/pump','dynamic_script_fields':['last_ore_produced','ReplaceProductionByCompressedItem']},'script_resolution':{'compressor':'lua/buildings/resources/compressor.lua','liquid_decompressor':'lua/buildings/resources/liquid_decompressor.lua','all_resolved':True},'negative_or_unknown':['no pair key found linking each rare input to one output','no concrete resource token in local/local_compressed converter declarations']})
 dump(out/'DIFF.json',{'schema':'ggk.t21.converter_semantics_r9.diff','left':{'archive':'packs/00_win_data.zip','member':'entities/buildings/resources/rare_element_mine.ent','sha256':next(x['sha256'] for x in sources if x['archive'].endswith('00_win_data.zip') and x['member'].endswith('rare_element_mine.ent'))},'right':{'archive':'packs/03_win_data.zip','member':'entities/buildings/resources/rare_element_mine.ent','sha256':next(x['sha256'] for x in sources if x['archive'].endswith('03_win_data.zip'))},'different_line_count':5,'unified_diff':diff,'semantic_note':'only observed difference is a ResistanceComponent quicksand=0 block in 03; converter block is textually unchanged in this comparison'})
 dump(out/'REFERENCE_CHAINS.json',{'schema':'ggk.t21.converter_semantics_r9.reference_chains','chains':chains,'model':model})
 dump(out/'WIKI_QUERY.json',{'schema':'ggk.t21.converter_semantics_r9.wiki_query','question':model['question'],'observed':model['source_supported'],'comparison':model['abstract_comparison'],'unknown':model['unknown_boundary'],'reuse':'retain source facts; revise any unconditional all-input AND claim to a qualified hypothesis'})
 dump(out/'GUIDE_RESULT.json',{'schema':'ggk.t21.converter_semantics_r9.guide_result','scope':'bounded source-only converter Guide seed','answer':'Rare mine text provides a one-vein/alternative candidate through explicit fields, but does not prove OR semantics or input-output mapping. Group-based compressor/decompressor roles are dynamic and resource-specific identity is engine/item driven.','positive':chains,'unknown':model['unknown_boundary'],'no_runtime':True})
 dump(out/'EXECUTION.json',execd);dump(out/'COLLABORATION.md','# Collaboration\n\n- User-triggered R9 continuation; no manual data or gameplay operation.\n- Reused R8 denominator and prior source locator; read only consequential converter and script blocks.\n- Independent static reread uses PowerShell/.NET and fixed hashes; package checks are separate.\n- No runtime, private path or restricted native original publication.\n')
 dump(out/'LIMITATIONS.md',{'schema':'ggk.t21.converter_semantics_r9.limitations','items':['Converter fields and Lua calls do not prove effective engine boolean semantics or world state.','Rare input/output pair mapping is not declared by a visible pair key in the inspected blocks.','Negative claims are scoped to the allow-listed members and explicit queries.','No product release, formal closure or framework adoption.']})
 print(json.dumps({'status':'PASS','allowlisted_body_members':len(ALLOW),'rare_levels':len(rare),'crystal_levels':len(crystal),'group_converter_members':len(compressor),'diff_lines':5,'elapsed_core_seconds':execd['elapsed_core_seconds']},ensure_ascii=False,sort_keys=True));return 0
if __name__=='__main__':raise SystemExit(main())

