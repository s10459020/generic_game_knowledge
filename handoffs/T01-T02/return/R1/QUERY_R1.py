import glob, hashlib, json, os, sys, zipfile

def main(root):
    packs = os.path.join(root, "packs")
    candidates = []
    for z in glob.glob(os.path.join(packs, "*.zip")):
        with zipfile.ZipFile(z) as q:
            candidates.extend(
                os.path.basename(z) + "::" + n
                for n in q.namelist()
                if n.lower().endswith(".gui") and "hud" in n.lower()
            )
    chosen = sorted(candidates)[0]
    pack, path = chosen.split("::", 1)
    with zipfile.ZipFile(os.path.join(packs, pack)) as q:
        data = q.open(path).read()
    text = data.decode("utf-8")
    record = {
        "query": "extension=.gui AND path contains hud",
        "candidate_count": len(candidates),
        "chosen": chosen,
        "bytes": len(data),
        "sha256": hashlib.sha256(data).hexdigest(),
        "utf8": True,
        "lines": text.count("\n") + 1,
        "brace_open": text.count("{"),
        "brace_close": text.count("}"),
        "occurrence": sum(
            1
            for z in glob.glob(os.path.join(packs, "*.zip"))
            for n in zipfile.ZipFile(z).namelist()
            if n == path
        ),
    }
    print(json.dumps(record, sort_keys=True))

if __name__ == "__main__":
    main(sys.argv[1])
