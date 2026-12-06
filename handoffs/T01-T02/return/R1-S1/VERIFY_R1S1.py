import collections,glob,hashlib,json,os,re,sys,zipfile
LOC="00_win_data.zip::gui/hud/action_menu.gui"
def parse(text):
 lines=text.splitlines(); depth=0; blocks=[]; props=[]
 for i,line in enumerate(lines):
  s=line.strip()
  if not s: continue
  if s=="{": depth+=1; continue
  if s=="}": depth=max(0,depth-1); continue
  nxt=next((x.strip() for x in lines[i+1:] if x.strip()),"")
  if nxt=="{": blocks.append({"token":s,"line":i+1,"depth":depth+1,"order":len(blocks)+1})
  elif re.match(r"^[A-Za-z_][A-Za-z0-9_.-]*\s+",s):
   k,v=s.split(None,1); props.append({"key":k,"value_len":len(v),"value_sha256":hashlib.sha256(v.encode()).hexdigest(),"line":i+1,"depth":depth,"order":len(props)+1})
 return lines,blocks,props
def summarise(data,method):
 text=data.decode("utf-8"); lines,blocks,props=parse(text)
 bc=collections.Counter(x["token"] for x in blocks); pc=collections.Counter(x["key"] for x in props)
 r={"locator":LOC,"occurrence":1,"method":method,"bytes":len(data),"sha256":hashlib.sha256(data).hexdigest(),"encoding":"utf-8","physical_lines":len(lines),"newline_plus_one":text.count("\n")+1,"balanced":text.count("{")==text.count("}"),"block_count":len(blocks),"property_count":len(props),"block_type_counts":dict(sorted(bc.items())),"property_key_counts":dict(sorted(pc.items())),"block_order_digest":hashlib.sha256(json.dumps(blocks,sort_keys=True,separators=(",",":")).encode()).hexdigest(),"property_order_digest":hashlib.sha256(json.dumps(props,sort_keys=True,separators=(",",":")).encode()).hexdigest(),"first_blocks":blocks[:24],"depth_histogram":dict(sorted(collections.Counter(x["depth"] for x in blocks).items()))}
 r["record_sha256"]=hashlib.sha256(json.dumps({k:v for k,v in r.items() if k!="method"},sort_keys=True,separators=(",",":")).encode()).hexdigest()
 return r
def main(root):
 zp=os.path.join(root,"packs","00_win_data.zip")
 with zipfile.ZipFile(zp) as z: streamed=z.open("gui/hud/action_menu.gui").read()
 with zipfile.ZipFile(zp) as z: direct=z.read("gui/hud/action_menu.gui")
 q=summarise(streamed,"ZipFile.open"); d=summarise(direct,"ZipFile.read")
 keys=["locator","occurrence","bytes","sha256","encoding","physical_lines","newline_plus_one","balanced","block_count","property_count","block_type_counts","property_key_counts","block_order_digest","property_order_digest","first_blocks","depth_histogram"]
 compare={k:q[k]==d[k] for k in keys}
 print(json.dumps({"query":q,"independent_direct":d,"compare":compare,"bytes_equal":streamed==direct,"all_checked":all(compare.values()) and streamed==direct},separators=(",",":")))
if __name__=="__main__": main(sys.argv[1])