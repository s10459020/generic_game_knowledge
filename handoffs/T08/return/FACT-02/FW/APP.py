"""Application operations consume only the knowledge interface."""
from COMMON import DEFINITIONS, VERSION, decimal, fingerprint

class App:
    def __init__(self,knowledge): self.k=knowledge
    def _answer(self,operation,status,content):
        result={"kind":"application","contract":VERSION,"operation":operation,"status":status,"upstream":[self.k.id],"game":self.k.game,"revision":self.k.revision,"coverage":"partial","content":content}
        result["id"]=fingerprint(result)
        return result
    def _get(self,subject,definition,role,context,mode):
        if not all(isinstance(x,str) and x for x in (subject,definition,role,context,mode)): return {"status":"rejected","reason":"invalid request"}
        if definition not in DEFINITIONS or context!="default" or mode not in ("native","effective"): return {"status":"unsupported","reason":"unsupported request"}
        if mode=="effective": return {"status":"unknown","reason":"effective semantics unproved"}
        ref=self.k.resolve(subject)
        if ref["status"]!="ok": return ref
        r=self.k.retrieve(ref["subject"],definition,role,context)
        if r["status"]=="ok":
            r["trace"]=self.k.trace(ref["subject"],r["claims"][0]["id"])
        return r
    def query(self,subject,definition,role,context="default",mode="native"):
        r=self._get(subject,definition,role,context,mode)
        return self._answer("query",r["status"],r)
    def compare(self,left,right,definition,role,context="default",mode="native"):
        a=self._get(left,definition,role,context,mode); b=a if left==right else self._get(right,definition,role,context,mode)
        c={"left":a,"right":b}
        if a["status"]!="ok" or b["status"]!="ok":
            status=next((s for s in ("rejected","error","unsupported","ambiguous","unknown") if s in (a["status"],b["status"])),"unknown")
        else:
            x,y=a["claims"][0]["token"],b["claims"][0]["token"]
            if DEFINITIONS[definition]["comparison"]=="text":
                status="equal" if x==y else "different"
            else:
                dx,dy=decimal(x),decimal(y)
                status=("equal" if x==y else "different") if dx is None and dy is None else "unknown" if dx is None or dy is None else "greater" if dx>dy else "less" if dx<dy else "equal"
        return self._answer("compare",status,c)
    def verify(self,subject,definition,role,token,context="default",mode="native"):
        r=self._get(subject,definition,role,context,mode)
        status="rejected" if not isinstance(token,str) else r["status"] if r["status"]!="ok" else "supported" if token==r["claims"][0]["token"] else "contradicted"
        return self._answer("verify",status,{"expected":token,"evidence":r})
    def explain(self,subject,definition,role,context="default",mode="native"):
        r=self._get(subject,definition,role,context,mode)
        return self._answer("explain",r["status"],{"evidence":r,"qualification":"observed native token only; effective payment, condition semantics, time units and script effects remain unknown"})
