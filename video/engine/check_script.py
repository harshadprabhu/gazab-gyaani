# Fails early when a script is missing something the video needs.
import json, os, sys
s = json.load(open(sys.argv[1])); imgs = sys.argv[2]; err = []
for k in ["slug", "topic", "lines", "sources", "images", "post"]:
    if k not in s: err.append(f"missing '{k}'")
if len(s.get("sources", [])) < 1: err.append("need at least one reliable source")
for i, l in enumerate(s.get("lines", [])):
    if not l.get("hi"): err.append(f"line {i} has no Hindi text 'hi'")
    if not l.get("cap"): err.append(f"line {i} has no English caption 'cap'")
    cl = l.get("scene", {}).get("clip")
    if cl is not None and cl not in [x["id"] for x in s.get("clips", [])]: err.append(f"line {i} uses clip {cl} that is not listed in clips")
    im = l.get("scene", {}).get("img")
    if im and im not in [x["file"] for x in s.get("images", [])]: err.append(f"line {i} uses image {im} that is not listed in images")
for x in s.get("images", []):
    if not os.path.exists(os.path.join(imgs, x["file"])): err.append(f"image file not found: {x['file']}")
    for k in ["credit", "license", "url"]:
        if not x.get(k): err.append(f"image {x.get('file')} needs '{k}'")
n = sum(len(l.get("hi", "")) for l in s.get("lines", []))
lim = 4200 if s.get("format") == "landscape" else 900  # long video: up to about 5 minutes; Short: about 60 seconds
if n > lim: err.append(f"script is {n} characters; keep it under about {lim}")
if err: print("SCRIPT PROBLEMS:\n- " + "\n- ".join(err)); sys.exit(3)
print("script ok,", len(s["lines"]), "lines,", n, "characters")
