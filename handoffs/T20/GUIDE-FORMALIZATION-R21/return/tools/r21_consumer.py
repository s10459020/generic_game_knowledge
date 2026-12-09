import argparse
import copy
import json
from pathlib import Path


def short(value):
    return value.rsplit("/", 1)[-1] if isinstance(value, str) else value


def refs_from(contribution):
    return {r["id"]: r for group in contribution.get("changes", {}).values() for records in group.values() for r in records}


def normalize_nodes(contribution):
    nodes = {}
    refs = {}
    observations = contribution.get("changes", {}).get("analyze", {}).get("analyze.observation", [])
    for obs in observations:
        token = obs.get("content", {}).get("nativeToken", {})
        candidates = token.get("nodes") or token.get("researchNodes") or []
        for raw in candidates:
            name = raw.get("short_name") or short(raw.get("research_name"))
            if not name:
                continue
            reqs = [short(x.get("research_name")) for x in raw.get("requirements", []) if x.get("research_name")]
            awards = [x.get("blueprint") for x in raw.get("awards", []) if x.get("blueprint")]
            row = {
                "name": name,
                "requirements": reqs,
                "costs": raw.get("costs") or raw.get("research_costs") or [],
                "awards": awards,
                "record": obs["id"],
                "lineScope": raw.get("lineScope")
            }
            if name not in nodes:
                nodes[name] = row
                refs[name] = [obs["id"]]
            elif row["requirements"] == nodes[name]["requirements"] and row["awards"] == nodes[name]["awards"]:
                if obs["id"] not in refs[name]:
                    refs[name].append(obs["id"])
            else:
                raise ValueError(f"conflicting same-name node {name}")
    return nodes, refs


def normalize_entities(contribution):
    out = {}
    for obs in contribution.get("changes", {}).get("analyze", {}).get("analyze.observation", []):
        token = obs.get("content", {}).get("nativeToken", {})
        if "building" not in token:
            continue
        name = short(token.get("blueprint")) or token.get("building", {}).get("name")
        if name:
            out[name] = {"record": obs["id"], "token": token}
    return out


def dependency_order(target, nodes, initial, visiting=None, emitted=None):
    visiting = set() if visiting is None else visiting
    emitted = [] if emitted is None else emitted
    if target in initial or target in emitted:
        return emitted
    if target in visiting:
        raise ValueError("cycle:" + target)
    visiting.add(target)
    node = nodes.get(target)
    if node:
        for req in node["requirements"]:
            dependency_order(req, nodes, initial, visiting, emitted)
        if target not in emitted:
            emitted.append(target)
    visiting.remove(target)
    return emitted


def consume(r21, r20, input_state):
    nodes21, refs21 = normalize_nodes(r21)
    nodes20, refs20 = normalize_nodes(r20)
    nodes = dict(nodes20)
    refs = dict(refs20)
    for name, row in nodes21.items():
        if name in nodes and (nodes[name]["requirements"] != row["requirements"] or nodes[name]["awards"] != row["awards"]):
            raise ValueError("conflict:" + name)
        nodes[name] = row
        refs[name] = sorted(set(refs.get(name, []) + refs21.get(name, [])))
    entities = normalize_entities(r21)
    target = input_state.get("target", "gas_extractor_lvl3")
    initial = set(input_state.get("initial", []))
    route = dependency_order(target, nodes, initial)
    missing = sorted(set(x for step in route for x in nodes.get(step, {}).get("requirements", [])) - initial - set(route))
    steps = []
    for name in route:
        row = nodes[name]
        steps.append({"node": name, "requires": row["requirements"], "literalCosts": row["costs"], "awards": row["awards"], "usedKnowledgeRefs": refs[name]})
    structural = target in route or target in initial
    effective = "unknown"
    r20_used = [
        obs["id"] for obs in r20.get("changes", {}).get("analyze", {}).get("analyze.observation", [])
        if obs.get("content", {}).get("nativeKey") in {
            "scripts/research/research_tree.rt",
            "entities/buildings/resources/gas_extractor.ent",
            "entities/buildings/main/communications_hub.ent",
        }
    ]
    return {
        "schema": "ggk.t20.guide_formalization_r21.consumption",
        "status": "candidate",
        "initial": input_state.get("initial", []),
        "target": target,
        "structural": {"closed": structural and not missing, "steps": steps, "missing": missing, "nodeCount": len(nodes)},
        "effective": {"status": effective, "reason": "static declarations do not expose research payment/completion/award activation or construction activation/flow"},
        "terminal": {"declaredAward": "buildings/resources/gas_extractor_lvl_3", "effectiveOperation": "unknown"},
        "usedKnowledgeRefs": sorted(set(refs.get(target, []) + [x for name in route for x in refs.get(name, [])] + r20_used + ["riftbreaker:contribution:r20-stock-flow-semantics"]))
    }


def wiki_result(r21, r20):
    nodes21, refs21 = normalize_nodes(r21)
    nodes20, refs20 = normalize_nodes(r20)
    new = [nodes21[x] for x in ["resource_handling_liquid_lvl1", "resource_handling_liquid_lvl2", "resource_handling_liquid_lvl3", "headquarters_lvl3", "headquarters_lvl4", "headquarters_lvl5"] if x in nodes21]
    r20_used = [obs["id"] for obs in r20.get("changes", {}).get("analyze", {}).get("analyze.observation", []) if obs.get("content", {}).get("nativeKey") == "scripts/research/research_tree.rt"]
    return {"schema": "ggk.t20.guide_formalization_r21.wiki_result", "status": "candidate", "question": "Which R33 structural frontier declarations are now source-grounded?", "answer": {"newNodes": [{"name": x["name"], "requires": x["requirements"], "awards": x["awards"], "literalCosts": x["costs"], "refs": refs21.get(x["name"], [])} for x in new], "effective": "unknown"}, "usedKnowledgeRefs": sorted(set([r for x in new for r in refs21.get(x["name"], [])] + r20_used + ["riftbreaker:contribution:r20-stock-flow-semantics"])), "limits": ["declaration-level and selected nodes only", "not actual research or construction outcome"]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--r21", required=True)
    ap.add_argument("--r20", required=True)
    ap.add_argument("--input", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--wiki-out")
    args = ap.parse_args()
    r21 = json.loads(Path(args.r21).read_text(encoding="utf-8"))
    r20 = json.loads(Path(args.r20).read_text(encoding="utf-8"))
    state = json.loads(Path(args.input).read_text(encoding="utf-8"))
    result = consume(r21, r20, state)
    Path(args.out).write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if args.wiki_out:
        Path(args.wiki_out).write_text(json.dumps(wiki_result(r21, r20), ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"structuralClosed": result["structural"]["closed"], "stepCount": len(result["structural"]["steps"]), "effective": result["effective"]["status"], "usedRefs": len(result["usedKnowledgeRefs"])}))


if __name__ == "__main__":
    main()
