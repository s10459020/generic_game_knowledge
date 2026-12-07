"""Knowledge provider: no native parser or archive access."""
from COMMON import validate, seal, DEFINITIONS
from copy import deepcopy

def build(results):
    if not results: raise ValueError("empty knowledge input")
    game, revision=results[0]["game"],results[0]["revision"]
    objects={}
    for a in results:
        validate(a,"analysis")
        if (a["game"],a["revision"])!=(game,revision): raise ValueError("mixed source scope")
        if len(a.get("upstream",[]))!=1 or not a["upstream"][0]: raise ValueError("missing acquisition reference")
        c=a["content"]; obj=c["object"]; oid=obj["local_id"]
        if oid in objects: raise ValueError("duplicate object")
        obs={o["id"]:o for o in c["observations"]}
        if len(obs)!=len(c["observations"]): raise ValueError("duplicate observation")
        claims={}
        for claim in c["claims"]:
            if claim["id"] in claims or claim["definition"] not in DEFINITIONS or claim["observation"] not in obs: raise ValueError("invalid claim reference")
            rule=c["rules"].get(claim["rule"])
            if not rule or rule["version"]!=claim["rule_version"] or rule["definition"]!=claim["definition"]: raise ValueError("invalid rule")
            if obs[claim["observation"]]["native"]["native_token"]!=claim["token"]: raise ValueError("claim token differs from observation")
            if claim["context"]!=c["context"] or claim["presence"]!="present" or claim["qualification"]!="observed": raise ValueError("invalid claim qualification")
            if obs[claim["observation"]]["locator"]!=c["locator"]: raise ValueError("observation source mismatch")
            claims[claim["id"]]=claim
        objects[oid]={"object":obj,"context":c["context"],"claims":claims,"observations":obs,"analysis_id":a["id"],"acquisition_id":a["upstream"][0],"rules":c["rules"],"unknowns":c["unknowns"],"locator":c["locator"]}
    return seal("knowledge",game,revision,{"objects":objects,"definitions":DEFINITIONS},[a["id"] for a in results])

class Knowledge:
    def __init__(self,view):
        validate(view,"knowledge")
        self._view=deepcopy(view)
    @property
    def game(self): return self._view["game"]
    @property
    def revision(self): return deepcopy(self._view["revision"])
    @property
    def id(self): return self._view["id"]
    def resolve(self,name):
        matches=[k for k,v in self._view["content"]["objects"].items() if k==name or v["object"]["name"]==name]
        if len(matches)!=1: return {"status":"ambiguous" if matches else "unknown","matches":matches}
        return {"status":"ok","subject":matches[0]}
    def retrieve(self,subject,definition,role,context="default"):
        if definition not in DEFINITIONS: return {"status":"unsupported"}
        obj=self._view["content"]["objects"].get(subject)
        if not obj or obj["context"]!=context: return {"status":"unknown"}
        matches=[c for c in obj["claims"].values() if c["definition"]==definition and c["role"]==role]
        return {"status":"ok" if len(matches)==1 else "ambiguous" if matches else "unknown","presence":"present" if matches else "unobserved","claims":deepcopy(matches)}
    def trace(self,subject,claim_id):
        o=self._view["content"]["objects"][subject]; c=o["claims"][claim_id]
        return deepcopy({"knowledge":self.id,"analysis":o["analysis_id"],"acquisition":o["acquisition_id"],"rule":o["rules"][c["rule"]],"claim":c,"observation":o["observations"][c["observation"]],"revision":self.revision})
