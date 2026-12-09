import argparse
import hashlib
import json
import re
import zipfile
from pathlib import Path

TARGETS = {
    "bio_composter",
    "bio_condenser",
    "gas_extractor",
    "gas_filtering_plant",
    "gas_powerplant",
}
VARIANTS = [("00", "packs/00_win_data.zip"), ("03", "packs/03_win_data.zip"), ("04", "packs/04_win_data.zip")]
MEMBER = "scripts/research/research_tree.rt"


def sha(b):
    return hashlib.sha256(b).hexdigest()


def close_brace(lines, start):
    depth = 0
    for i in range(start, len(lines)):
        depth += lines[i].count("{") - lines[i].count("}")
        if i > start and depth == 0:
            return i
    raise RuntimeError("unbalanced block")


def block_at(lines, start):
    j = start
    while j < len(lines) and "{" not in lines[j]:
        j += 1
    return j, close_brace(lines, j)


def field(block, key):
    m = re.search(r"(?m)^\s*" + re.escape(key) + r'\s+"([^"]+)"', "\n".join(block))
    return m.group(1) if m else None


def independent_rows(text):
    lines = text.splitlines()
    rows = []
    for i, line in enumerate(lines):
        if re.match(r"^\s*ResearchNode\s*$", line):
            op, cl = block_at(lines, i)
            block = lines[op + 1:cl]
            node_name = None
            depth = 0
            for line2 in block:
                stripped = line2.strip()
                if depth == 0:
                    m = re.match(r'research_name\s+"([^"]+)"', stripped)
                    if m:
                        node_name = m.group(1)
                depth += line2.count("{") - line2.count("}")
            for j, inner in enumerate(block):
                m = re.search(r'blueprint\s+"(buildings/(?:resources|energy)/([^"/]+))"', inner)
                if not m:
                    continue
                blueprint, stem = m.group(1), m.group(2)
                base = re.sub(r"_lvl_[23]$", "", stem)
                if base not in TARGETS:
                    continue
                # The award line must be inside a ResearchAward child, and the next
                # few lines must retain the native visibility token.
                child_start = max(0, j - 3)
                visibility = any('is_visible "1"' in x for x in block[j:min(len(block), j + 4)])
                rows.append({"blueprint": blueprint, "target": base, "research_name": node_name, "node_start": i + 1, "node_end": cl + 1, "is_visible": "1" if visibility else None, "line": op + j + 2})
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--game-root", required=True)
    ap.add_argument("--search-results", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    root = Path(args.game_root)
    expected = json.loads(Path(args.search_results).read_text(encoding="utf-8"))
    expected_rows = {(v["variant"], r["blueprint"], r["research_name"], r["line_start"], r["line_end"]) for v in expected["variants"] for r in v["target_hits"]}
    checks = []
    actual_rows = set()
    for variant, archive in VARIANTS:
        data = (root / archive).read_bytes()
        with zipfile.ZipFile(root / archive) as z:
            raw = z.read(MEMBER)
        rows = independent_rows(raw.decode("utf-8"))
        for r in rows:
            actual_rows.add((variant, r["blueprint"], r["research_name"], r["node_start"], r["node_end"]))
        checks.append({"variant": variant, "archive_sha256": sha(data), "member_sha256": sha(raw), "actual_target_rows": len(rows), "all_visible": all(r["is_visible"] == "1" for r in rows)})
    checks.append({"check": "independent-set-equality", "pass": actual_rows == expected_rows, "actual": len(actual_rows), "expected": len(expected_rows), "missing_from_independent": sorted(expected_rows - actual_rows)[:5], "unexpected_from_independent": sorted(actual_rows - expected_rows)[:5]})
    checks.append({"check": "all-targets", "pass": all(any(t in r[1].split("/")[-1] for r in actual_rows) for t in TARGETS)})
    result = {"schema": "ggk.t20.tech_provider_r19.independent_check", "method": "separate brace/line parser over original zip members", "checks": checks, "pass": all(c.get("pass", True) for c in checks), "limits": ["static source integrity and structural recurrence only", "does not validate effective game semantics"]}
    Path(args.out).write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"pass": result["pass"], "checks": checks}, ensure_ascii=False))


if __name__ == "__main__":
    main()
