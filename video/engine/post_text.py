# Writes the ready-to-paste post text (title, description, credits, sources).
import json, sys
s = json.load(open(sys.argv[1])); p = s["post"]
print("TITLE (YouTube Shorts):\n" + p["title"] + "\n")
print("DESCRIPTION / CAPTION:\n" + p["description"] + "\n")
print("Sources:"); [print(f"- {x['name']}: {x['url']}") for x in s["sources"]]
if s.get("images"): print("\nImage credits:"); [print(f"- {x['credit']} ({x['license']}): {x['url']}") for x in s["images"]]
if s.get("clips"): print("\nVideo clips (free license, from " + " and ".join(sorted({x.get("source", "pexels").capitalize() for x in s["clips"]})) + "):"); [print(f"- {x['url']}" + (f" by {x['by']}" if x.get('by') else '')) for x in s["clips"]]
print("\n" + " ".join(p.get("hashtags", [])))
