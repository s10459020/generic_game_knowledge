"""Bounded shared exchange vocabulary. No game-native syntax or resource list."""
from hashlib import sha256
import json
import re
from decimal import Decimal, InvalidOperation

VERSION = "GGK-FACT-02-FW-R1"
DEFINITIONS = {
 "quantity_component": {"role":"component", "comparison":"decimal", "unit":"unknown"},
 "duration_token": {"role":"duration", "comparison":"decimal", "unit":"unknown"},
 "reference_token": {"role":"reference", "comparison":"text", "unit":"unknown"},
}
def fingerprint(value):
    return sha256(json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",",":")).encode()).hexdigest()
def seal(kind, game, revision, content, upstream):
    r = {"kind":kind,"contract":VERSION,"game":game,"revision":revision,"content":content,"upstream":upstream,"coverage":"partial","status":"ok"}
    r["id"] = fingerprint(r)
    return r
def validate(r, kind):
    if not isinstance(r,dict) or r.get("kind") != kind or r.get("contract") != VERSION or r.get("status") != "ok":
        raise ValueError("incompatible artifact")
    if not r.get("game") or not isinstance(r.get("revision"),dict) or not all(r["revision"].get(k) for k in ("appid","buildid","sha256")):
        raise ValueError("unqualified revision")
    if r.get("id") != fingerprint({k:v for k,v in r.items() if k!="id"}):
        raise ValueError("artifact integrity mismatch")
def decimal(token):
    try:
        raw=token.strip()
        if len(raw)>=2 and raw[0]==raw[-1]=='"': raw=raw[1:-1]
        if not re.fullmatch(r"[+-]?(?:\d+(?:\.\d*)?|\.\d+)",raw): return None
        x=Decimal(raw)
        return x if x.is_finite() else None
    except (InvalidOperation,AttributeError):
        return None
