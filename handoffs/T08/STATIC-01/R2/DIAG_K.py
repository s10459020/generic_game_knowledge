"""Read-only, bounded K structure diagnostic. No source text dump."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import sys
import zipfile
from STATIC_WIKI import _scan_blocks, _children, _direct_fields, _manifest_info

MEMBER = "entities/buildings/resources/carbonium_factory.ent"
DIGEST = "d2125ea01892db962a52b8e4d6e50fa43fd189625bb32f5fd037e2c578328d0b"
MANIFEST = "4c9a274f88a073dcc97942f946f7ee9c46004cbd855bad5801e15eedf4517a37"

def diagnose(root):
    revision, failure = _manifest_info(root)
    if failure:
        return failure
    if revision != {"appid":"780310","buildid":"22623738","sha256":MANIFEST}:
        return {"status":"rejected","diagnostic":"source revision mismatch","source_revision":revision}
    with zipfile.ZipFile(root / "packs" / "00_win_data.zip") as z:
        matches = [(i,x) for i,x in enumerate(z.infolist()) if x.filename == MEMBER]
        if len(matches) != 1:
            return {"status":"error","diagnostic":"K member is not unique","count":len(matches)}
        index, info = matches[0]
        data = z.read(info)
    digest = hashlib.sha256(data).hexdigest()
    source = {"archive":"00_win_data.zip","member":MEMBER,"occurrence":1,
              "central_index_0":index,"bytes":len(data),"sha256":digest,"source_revision":revision}
    if digest != DIGEST:
        return {"status":"rejected","diagnostic":"K member fingerprint mismatch","source":source}
    lines = data.decode("utf-8").splitlines()
    try:
        blocks, unclosed = _scan_blocks(lines)
    except ValueError as e:
        return {"status":"error","diagnostic":str(e),"source":source}
    def label(b):
        # Only simple structural identifiers, no arbitrary native strings.
        return b.name if re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", b.name) else "<non-simple-header>"
    def entry(b):
        return {"name":label(b),"line_start":b.start,"line_end":b.end}
    def chain(b):
        result = []
        while b is not None:
            result.append(entry(b))
            b = b.parent
        return list(reversed(result))
    def fields(b, keys):
        result = {}
        for key in keys:
            items = _direct_fields(lines,b,key,blocks)
            # Only simple identifier/path tokens, never free text.
            result[key] = [{"line":x["line"],"native_token":x["native_token"] if re.fullmatch(r'"?[A-Za-z0-9_./-]+"?',x["native_token"]) else "<redacted>"} for x in items]
        return result
    roots = [b for b in blocks if b.parent is None]
    descs = [b for b in blocks if b.name == "BuildingDesc"]
    relevant = []
    for b in descs:
        costs = []
        for c in _children(blocks,b,"costs"):
            costs.append({"block":entry(c),"entries":[{"block":entry(x),"name":fields(x,["name"])["name"]} for x in _children(blocks,c,"BuildingCostInfo")]})
        relevant.append({"block":entry(b),"parent_chain":chain(b),"identity":fields(b,["name","bp"]),"costs":costs})
    return {"status":"diagnosed","source":source,"scanner":"fixed R2",
            "block_count":len(blocks),"unclosed":[entry(b) for b in unclosed],
            "entity_blueprint_root_count":sum(b.name=="EntityBlueprint" for b in roots),
            "building_desc_count":len(descs),
            "roots":[{"block":entry(b),"identity":fields(b,["name"]),"direct_children":[entry(x) for x in _children(blocks,b)]} for b in roots],
            "building_desc_candidates":relevant}

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--game-root",required=True,type=Path)
    args=ap.parse_args()
    try:
        out=diagnose(args.game_root)
    except (OSError, UnicodeError, zipfile.BadZipFile, KeyError, ValueError) as e:
        out={"status":"error","diagnostic_type":type(e).__name__}
    print(json.dumps(out,indent=2,ensure_ascii=False))
    return 0 if out.get("status")=="diagnosed" else 1

if __name__=="__main__":
    sys.exit(main())
