import hashlib
import json
import re
from pathlib import Path


REV = "rb-r20-stock-flow-1"


def ref(rid):
    return {"scope": "riftbreaker", "id": rid, "revision": REV}


def group_key(location):
    archive, member = location.split("::", 1)
    if member.startswith("entities/buildings/"):
        kind = "entity"
    elif member.startswith("entities/"):
        kind = "resource"
    elif member.startswith("lua/"):
        kind = "script"
    else:
        kind = "research"
    return archive, kind


def record(rid, kind, content, evidence, inputs=None):
    return {"id": rid, "schema": "ggk.record.r3", "kind": kind, "scope": "riftbreaker", "context": {"sourceSnapshot": {"scope": "riftbreaker", "id": "steam:780310:22623738", "revision": "4c9a274f88a073dcc97942f946f7ee9c46004cbd855bad5801e15eedf4517a37"}, "knowledgeRevision": REV}, "status": "ok", "qualification": "observed", "content": content, "inputs": inputs or [{"scope": "riftbreaker", "id": "steam:780310:22623738", "revision": "4c9a274f88a073dcc97942f946f7ee9c46004cbd855bad5801e15eedf4517a37"}], "evidence": evidence, "coverage": {"state": "partial", "demandRefs": [], "limits": ["static", "no effective"]}}


def main():
    p = Path("t20_r20_return/CONTRIBUTION.json")
    c = json.loads(p.read_text(encoding="utf-8"))
    old_loc = c["changes"]["source"]["source.locator"]
    old_acq = c["changes"]["source"]["source.acquisition"]
    obs = c["changes"]["analyze"]["analyze.observation"]
    groups = {}
    for a in old_acq:
        loc = a["evidence"][0]["location"]
        g = group_key(loc)
        groups.setdefault(g, {"assets": [], "oldAcq": []})
        groups[g]["assets"].append(a["evidence"][0])
        groups[g]["oldAcq"].append(a)
    new_loc, new_acq, lookup = [], [], {}
    for (archive, kind), info in sorted(groups.items()):
        safe = re.sub(r"[^A-Za-z0-9]+", "-", archive + "-" + kind).strip("-")
        lid = "riftbreaker:r20:locator:group-" + safe
        aid = "riftbreaker:r20:acquisition:group-" + safe
        members = [{"location": x["location"].split("::", 1)[1], "member_sha256": x["digest"], "selector": x["selector"]} for x in info["assets"]]
        evidence = info["assets"]
        new_loc.append(record(lid, "source.locator", {"snapshotRef": {"scope": "riftbreaker", "id": "steam:780310:22623738", "revision": "4c9a274f88a073dcc97942f946f7ee9c46004cbd855bad5801e15eedf4517a37"}, "nativeAddress": {"archive": archive, "kind": kind, "members": members}, "identityEvidence": "compact group locator; observations retain exact claim windows", "ambiguity": "candidate only; exact windows are claim-specific observation fields"}, evidence))
        new_acq.append(record(aid, "source.acquisition", {"snapshotRef": {"scope": "riftbreaker", "id": "steam:780310:22623738", "revision": "4c9a274f88a073dcc97942f946f7ee9c46004cbd855bad5801e15eedf4517a37"}, "locatorRef": ref(lid), "operation": "read-only bounded extraction", "resultRef": {"group": safe, "member_count": len(members)}, "nativeContext": {"archive": archive, "kind": kind, "members": members}, "integrityEvidence": {"member_count": len(members)}, "diagnostics": "exact claim windows remain on observation records"}, evidence, inputs=[{"scope": "riftbreaker", "id": "steam:780310:22623738", "revision": "4c9a274f88a073dcc97942f946f7ee9c46004cbd855bad5801e15eedf4517a37"}, ref(lid)]))
        for a in info["oldAcq"]:
            lookup[a["id"]] = aid
    for o in obs:
        old = o["content"]["acquisitionRef"]["id"]
        o["content"]["acquisitionRef"] = ref(lookup[old])
        o["inputs"] = [{"scope": "riftbreaker", "id": "steam:780310:22623738", "revision": "4c9a274f88a073dcc97942f946f7ee9c46004cbd855bad5801e15eedf4517a37"}, ref(lookup[old])]
    c["changes"]["source"]["source.locator"] = new_loc
    c["changes"]["source"]["source.acquisition"] = new_acq
    p.write_text(json.dumps(c, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"old_locators": len(old_loc), "old_acquisitions": len(old_acq), "new_locators": len(new_loc), "new_acquisitions": len(new_acq), "observations": len(obs), "bytes": p.stat().st_size}))


if __name__ == "__main__":
    main()
