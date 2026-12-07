from __future__ import annotations

import argparse
import difflib
import hashlib
import json
import zipfile
from pathlib import Path


def read(root: Path, archive: str, member: str) -> tuple[dict, list[str]]:
    with zipfile.ZipFile(root / "packs" / archive) as z:
        matches = [(i, x) for i, x in enumerate(z.infolist()) if x.filename == member]
        if len(matches) != 1:
            raise RuntimeError(f"expected one member: {archive}:{member}")
        i, info = matches[0]
        raw = z.read(info)
    return {"archive": archive, "member": member, "occurrence": 1, "central_index_0": i, "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}, raw.decode("utf-8").splitlines()


def main() -> None:
    p = argparse.ArgumentParser(); p.add_argument("--game-root", required=True); p.add_argument("--output", default="G01_DIFF.json"); a = p.parse_args()
    root = Path(a.game_root); member = "entities/buildings/resources/carbonium_factory.ent"
    k00, a_lines = read(root, "00_win_data.zip", member); k03, b_lines = read(root, "03_win_data.zip", member)
    opcodes = [x for x in difflib.SequenceMatcher(None, a_lines, b_lines, autojunk=False).get_opcodes() if x[0] != "equal"]
    semantic = []
    for tag, i1, i2, j1, j2 in opcodes:
        inserted = b_lines[j1:j2]
        if any("ResistanceComponent" in x for x in inserted):
            semantic.append({"kind": "added_block", "target": "ResistanceComponent", "k00_line_range": [i1 + 1, i2], "k03_line_range": [j1 + 1, j2], "projected_field": "quicksand", "projected_value": "0" if any("quicksand" in x and '"0"' in x for x in inserted) else "present"})
        else:
            semantic.append({"kind": tag, "k00_line_range": [i1 + 1, i2], "k03_line_range": [j1 + 1, j2]})
    result = {"status": "pass" if len(opcodes) == 1 and len(semantic) == 1 and semantic[0].get("target") == "ResistanceComponent" else "fail", "method": "Python stdlib SequenceMatcher over exact native member lines", "members": {"K00": k00, "K03": k03}, "line_counts": {"K00": len(a_lines), "K03": len(b_lines)}, "non_equal_opcodes": len(opcodes), "semantic_differences": semantic, "scope_note": "The projected semantic difference is bounded to the inserted ResistanceComponent block; no full native bytes are emitted."}
    Path(a.output).write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": result["status"], "line_counts": result["line_counts"], "non_equal_opcodes": result["non_equal_opcodes"], "semantic_differences": result["semantic_differences"]}, ensure_ascii=False, separators=(",", ":")))
    raise SystemExit(0 if result["status"] == "pass" else 1)


if __name__ == "__main__":
    main()

