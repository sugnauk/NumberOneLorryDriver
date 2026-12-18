#!/usr/bin/env python3
"""Run tools/annotate.gd and write par / max_classes into levels/chNN.json.
usage: python3 tools/annotate.py [level ids...]   (needs `godot` on PATH)"""
import json, os, subprocess, sys
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
out = subprocess.run(["godot", "--headless", "--path", root, "--script", "res://tools/annotate.gd", "--"] + sys.argv[1:],
                     capture_output=True, text=True).stdout
found = {}
exact = {}
for line in out.splitlines():
    if line.startswith("EXACT "):
        exact[line.split()[1]] = int(line.split()[2])
    if line.startswith("ANNOTATE "):
        print(line[9:])
        parts = line.split()
        if parts[2] != "-":
            found[parts[1]] = (int(parts[2]), int(parts[3]))
index = json.load(open(os.path.join(root, "levels", "campaign.json")))
for ch in index["chapters"]:
    path = os.path.join(root, "levels", ch["file"])
    data = json.load(open(path))
    for n, lv in enumerate(data["levels"], 1):
        key = "%d-%d" % (ch["number"], n)
        if key in exact:
            lv.setdefault("goals", {})["exact_turns"] = exact[key]
        if key in found:
            lv["par"], lv["max_classes"] = found[key]
    with open(path, "w") as fh:
        fh.write('{"levels": [\n' + ",\n".join(json.dumps(l, separators=(",", ":"), ensure_ascii=False) for l in data["levels"]) + "\n]}\n")
