"""Replay omitted application artifacts from accepted real knowledge, without source access."""
import json
from pathlib import Path
from unittest.mock import patch
from GAME import Knowledge
from APP import App
from COMMON import fingerprint
def run():
    root=Path(__file__).parent
    view=json.loads((root/"return/DOMAIN/GAME.json").read_text(encoding="utf-8-sig"))["artifact"]
    expected=json.loads((root/"return/RAW/FW_INDEPENDENT.raw.json").read_text(encoding="utf-8-sig"))["cases"]
    app=App(Knowledge(view))
    outputs={}; checks={}
    with patch("zipfile.ZipFile",side_effect=AssertionError("source access forbidden")),patch("ANALYZE.analyze",side_effect=AssertionError("analysis forbidden")):
        for subject,case in expected.items():
            for entry in case["resources"]:
                role=entry["native_key"]; token=entry["native_token"]
                for label,out,status in [
                    ("supported",app.verify(subject,"quantity_component",role,token),"supported"),
                    ("contradicted",app.verify(subject,"quantity_component",role,"INVALID_TOKEN"),"contradicted"),
                    ("explain",app.explain(subject,"quantity_component",role),"ok")]:
                    key=subject+":"+role+":"+label; outputs[key]=out
                    checks[key]=out["status"]==status and out["upstream"]==[view["id"]] and out["id"]==fingerprint({k:v for k,v in out.items() if k!="id"})
        for label,out in [("missing",app.verify("carbonium_factory","quantity_component","steel",'"0"')),("effective",app.verify("plant_biomass_powerplant","quantity_component","carbonium",'"100"',mode="effective"))]:
            outputs[label]=out; checks[label]=out["status"]=="unknown"
    return {"status":"pass" if all(checks.values()) else "fail","method":"new replay of accepted real Knowledge View; not original Codex stdout or new raw-source read","knowledge_id":view["id"],"checks":checks,"applications":outputs}
if __name__=="__main__":
    r=run(); print(json.dumps(r,ensure_ascii=False,indent=2)); raise SystemExit(0 if r["status"]=="pass" else 1)
