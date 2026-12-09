import argparse, hashlib, json, pathlib, re, time, zipfile

ARCHIVES = ["packs/00_win_data.zip", "packs/02_win_data.zip", "packs/03_win_data.zip"]
RESOURCES = ["ferdonite", "hazenite", "rhodonite", "tanzanite"]
ROOT = pathlib.Path(__file__).resolve().parents[1]

def sha(raw): return hashlib.sha256(raw).hexdigest()
def read(z, member):
    raw = z.read(member)
    return raw, raw.decode("utf-8", "replace").splitlines()
def windows(lines, terms, radius=2, cap=12):
    hit=[]
    for i,line in enumerate(lines):
        if any(t.casefold() in line.casefold() for t in terms):
            if hit and i-hit[-1] <= radius*2+1: continue
            hit.append(i)
            if len(hit) >= cap: break
    out=[]
    for i in hit:
        lo=max(0,i-radius); hi=min(len(lines),i+radius+1)
        out.append({"start_line":lo+1,"end_line":hi,"lines":[{"line":n+1,"text":lines[n][:360]} for n in range(lo,hi)]})
    return out
def member_projection(archive, member, raw, lines, terms):
    return {"archive":archive,"member":member,"sha256":sha(raw),"bytes":len(raw),"line_count":len(lines),"windows":windows(lines,terms),"qualification":"bounded native projection; full original withheld"}
def crafting_rows(lines, token):
    current=None; rows=[]
    for no,line in enumerate(lines,1):
        if line.startswith("\t") and not line.startswith("\t\t") and line.strip() and line.strip() not in ("{","}"):
            current=line.strip()
        if re.search(r'\bresource\s+"'+re.escape(token)+r'"',line,re.I) and current:
            count=None
            for back in range(max(0,no-4),no):
                m=re.search(r'\bcount\s+"?([^"\s]+)',lines[back],re.I)
                if m: count=m.group(1); break
            rows.append({"item":current,"resource":token,"resource_line":no,"count":count})
    return rows
def token_hits(z, token, exact_terms):
    grouped={}
    for member in z.namelist():
        if member.endswith("/") or not re.search(r'\.(ent|lua|dat|rt|logic|prefab|gdt|campaign)$',member,re.I): continue
        try: lines=z.read(member).decode("utf-8","replace").splitlines()
        except Exception: continue
        for no,line in enumerate(lines,1):
            if any(t.casefold() in line.casefold() for t in exact_terms):
                row=grouped.setdefault(member,{"member":member,"hit_count":0,"samples":[]})
                row["hit_count"] += 1
                if len(row["samples"]) < 3:
                    row["samples"].append({"line":no,"text":line[:360]})
    return sorted(grouped.values(),key=lambda x:(-x["hit_count"],x["member"]))[:40]
def main():
    ap=argparse.ArgumentParser(); ap.add_argument("--game-root",required=True); ap.add_argument("--out",required=True); a=ap.parse_args()
    start=time.perf_counter(); game=pathlib.Path(a.game_root); out=pathlib.Path(a.out); out.mkdir(parents=True,exist_ok=True)
    projections=[]; all_chains={}; search={}
    for archive in ARCHIVES:
        with zipfile.ZipFile(game/archive) as z:
            for resource in RESOURCES:
                shard=f"entities/items/loot/resources/shard_{resource}.ent"
                if shard in z.namelist():
                    raw,lines=read(z,shard); projections.append(member_projection(archive,shard,raw,lines,[resource,"ResourceComponent","initial_amount","resource_giver"]))
                craft_raw,craft_lines=read(z,"scripts/blueprint_tables/crafting_table.dat")
                rows=crafting_rows(craft_lines,resource)
                loot_hits=token_hits(z, f"shard_{resource}", [f"shard_{resource}_item",f"shard_{resource}"])
                search.setdefault(resource,{})[archive]={"craft_row_sample":rows[:5],"craft_row_count":len(rows),"distinct_crafting_items":len({x["item"] for x in rows}),"craft_member":{"sha256":sha(craft_raw),"bytes":len(craft_raw),"line_count":len(craft_lines)},"loot_or_other_hits":loot_hits}
                all_chains.setdefault(resource,[]).append({"archive":archive,"shard_member":shard if shard in z.namelist() else None,"craft_row_sample":rows[:5],"craft_row_count":len(rows),"distinct_crafting_items":len({x["item"] for x in rows}),"loot_or_other_hit_groups":loot_hits})
            giver="lua/items/misc/resource_giver.lua"
            if giver in z.namelist():
                raw,lines=read(z,giver); projections.append(member_projection(archive,giver,raw,lines,["AddResourceAmount","OnPickUp","OnPickedUpItemRequest","CanFitResourceGiver"]))
    for resource in RESOURCES:
        all_chains[resource]={"archive_results":all_chains[resource],"qualification":"crafting rows and token hits are source observations; no effective producer/availability claim"}
    sources={"schema":"ggk.t20.acquisition_continuation_r16.native_projections","members":projections,"scope":"three authorized data packs; selected shard/crafting/giver members only"}
    (out/"NATIVE_PROJECTIONS.json").write_text(json.dumps(sources,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    sr={"schema":"ggk.t20.acquisition_continuation_r16.search","resources":RESOURCES,"archives":ARCHIVES,"results":search,"selection":"exact shard_<resource> token in crafting table and text-like members; hits capped at 120 per archive/resource","not_global_absence":True}
    (out/"SEARCH_RESULTS.json").write_text(json.dumps(sr,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    chain={"schema":"ggk.t20.acquisition_continuation_r16.chain","question":"Can the four crafting shard resources be followed from native shard item declarations into crafting demand and source-visible loot/resource-giver links?","chains":all_chains,"common_source_action":{"member":"lua/items/misc/resource_giver.lua","role":"source-visible PlayerService credit call linkage; engine/player semantics unresolved"},"observed":["each selected resource is declared by shard item members where present","crafting_table.dat contains resource rows with item context in the selected archives","exact shard token hits identify source-visible references, but a hit is not a producer or spawn proof"],"unknowns":["actual producer/world placement and eligibility","effective loot chance, amount and collection","variant/loader selection across 00/02/03","whether crafting_table rows are unlock/research cost or effective runtime material under engine semantics"]}
    (out/"REFERENCE_CHAINS.json").write_text(json.dumps(chain,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    totals={r:{a:{"raw_resource_occurrences":search[r][a]["craft_row_count"],"distinct_crafting_items":search[r][a]["distinct_crafting_items"]} for a in ARCHIVES} for r in RESOURCES}
    result={"schema":"ggk.t20.acquisition_continuation_r16.result","status":"candidate_gap_reduction_not_canonical","scope":"riftbreaker","snapshot":"steam:780310:22623738","question":chain["question"],"row_counts":totals,"native_identity_count":len(projections),"new_increment":{"resource_set":RESOURCES,"three_archive_comparison":True,"source_chain":"shard item -> crafting_table row -> token-reference search -> resource_giver linkage","qualified_result":"The requested chain is source-visible through item declarations and crafting/resource-giver references, but no effective producer or acquisition route is proven."},"downstream_consumption":{"prior_frontier":"93 of 264 historical recipe rows were previously marked as needing one of four resource types not supplied by the 87-rule converter abstraction","new_use":"Guide can now name four resource-specific source entry points and exact variant-aware crafting demand coverage, while retaining acquisition/producer unknowns","not_claimed":["resource availability","world producer","drop chance","effective collection","runtime crafting semantics"]},"provenance":{"frontier":"handoffs/T20/AUTHORITY-RESUME-R15/receiver-r1/crafting-resource-frontier.json@1e5e289ec060ce6645742e9b4bc6e922147a2c1c","gap_leads":"handoffs/T20/AUTHORITY-RESUME-R15/receiver-r1/crafting-gap-source-leads.json@d64111a648e3aaf29c686c35b2aa4a8396d46f57","local_source":"authorized read-only AppID 780310 BuildID 22623738"},"limits":chain["unknowns"]}
    (out/"RESULT.json").write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({"status":"PASS","native_identity_count":len(projections),"row_counts":totals,"elapsed_core_seconds":round(time.perf_counter()-start,3)},ensure_ascii=False))
if __name__=="__main__": main()
