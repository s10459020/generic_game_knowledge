import argparse, hashlib, json, os, zipfile

MEMBER = "entities/buildings/energy/plant_biomass_powerplant.ent"
RANGES = [(5, 31), (70, 72)]

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--game-root", required=True)
    args = p.parse_args()
    archive = os.path.join(args.game_root, "packs", "00_win_data.zip")
    with zipfile.ZipFile(archive) as z:
        entries = [(i, x) for i, x in enumerate(z.infolist()) if x.filename == MEMBER]
        if len(entries) != 1:
            raise SystemExit("unexpected occurrence count")
        index, entry = entries[0]
        data = z.read(MEMBER)
    lines = data.decode("utf-8").splitlines()
    selected = []
    for start, end in RANGES:
        selected.extend({"line": n, "text": lines[n - 1]} for n in range(start, end + 1))
    result = {
        "archive": "00_win_data.zip",
        "member": MEMBER,
        "occurrence": 1,
        "central_index": index,
        "bytes": len(data),
        "sha256": hashlib.sha256(data).hexdigest(),
        "encoding": "utf-8",
        "ranges": selected,
        "semantic_status": "unparsed",
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
