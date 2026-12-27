"""Download the free stock clips a script lists (Pexels: free to use and edit, no attribution needed).
usage: fetch_clips.py script.json out_dir
Clips are kept only for the render and never committed to the repo."""
import json, os, subprocess, sys
s = json.load(open(sys.argv[1])); out = sys.argv[2]; os.makedirs(out, exist_ok=True)
for c in s.get("clips", []):
    cid = int(c["id"]); dst = os.path.join(out, f"{cid}.mp4")
    if os.path.exists(dst) and os.path.getsize(dst) > 100000: continue
    assert c.get("source", "pexels") == "pexels", "only Pexels clips are set up"
    subprocess.run(["curl", "-sfL", "--retry", "3", "-A", "Mozilla/5.0", "-o", dst, f"https://www.pexels.com/download/video/{cid}/"], check=True)
    subprocess.run(["ffprobe", "-v", "error", dst], check=True)
    print("clip", cid, os.path.getsize(dst) // 1024, "KB")
