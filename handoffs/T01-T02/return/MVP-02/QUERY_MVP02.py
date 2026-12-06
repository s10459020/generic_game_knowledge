"""Small, selectable native-member query for MVP-02.

The program reads only the requested member from a local game ZIP and emits
mechanically selected matching lines. It does not publish or rewrite the
source member.
"""

import argparse
import hashlib
import json
import os
import re
import zipfile


DEFAULT_PATTERNS = [
    r"\bBuildingDesc\b",
    r"\bBuildingCostInfo\b",
    r"\bname\b",
    r"\bcategory\b",
    r"\brequire\b",
    r"\bbuilding_time\b",
    r"\bcarbonium\b",
    r"\bsteel\b",
    r"\bresource_requirement\b",
    r"\bscript\b",
]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--game-root", required=True)
    parser.add_argument("--archive", required=True)
    parser.add_argument("--member", required=True)
    parser.add_argument("--occurrence", type=int, default=1)
    parser.add_argument("--pattern", action="append", dest="patterns")
    args = parser.parse_args()
    if args.occurrence < 1:
        raise SystemExit("occurrence is 1-based")

    archive = os.path.join(args.game_root, "packs", args.archive)
    patterns = args.patterns or DEFAULT_PATTERNS
    compiled = [re.compile(pattern) for pattern in patterns]

    with zipfile.ZipFile(archive) as source:
        matches = [
            (index, info)
            for index, info in enumerate(source.infolist())
            if info.filename == args.member
        ]
        if not matches:
            raise SystemExit("no matching member")
        if args.occurrence > len(matches):
            raise SystemExit("requested occurrence is not present")
        index, info = matches[args.occurrence - 1]
        data = source.read(info)

    text = data.decode("utf-8")
    lines = text.splitlines()
    selected = [
        {"line": line_no, "text": line}
        for line_no, line in enumerate(lines, 1)
        if any(pattern.search(line) for pattern in compiled)
    ]
    result = {
        "archive": args.archive,
        "member": args.member,
        "occurrence": args.occurrence,
        "matching_occurrences": len(matches),
        "central_index_0": index,
        "bytes": len(data),
        "sha256": hashlib.sha256(data).hexdigest(),
        "encoding": "utf-8",
        "patterns": patterns,
        "matches": selected,
        "semantic_status": "unparsed",
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

