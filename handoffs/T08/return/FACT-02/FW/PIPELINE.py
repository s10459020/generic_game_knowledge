"""Composition root: explicit acquisition, analysis and knowledge build."""
from RIFT_ADAPTER import acquire
from ANALYZE import analyze
from GAME import build, Knowledge
from APP import App
def construct(requests, provider=acquire):
    acquisitions=[]; analyses=[]
    for request in requests:
        a=provider(**request)
        if a.get("status")!="ok": raise ValueError(a)
        acquisitions.append(a)
        b=analyze(a)
        if b.get("status")!="ok": raise ValueError(b)
        analyses.append(b)
    view=build(analyses)
    return acquisitions, analyses, view, App(Knowledge(view))
