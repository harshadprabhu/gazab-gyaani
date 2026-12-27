# Writes the ready-to-paste post text (title, description, credits, sources).
import json, sys
s = json.load(open(sys.argv[1])); p = s["post"]
print("TITLE (YouTube Shorts):\n" + p["title"] + "\n")
print("DESCRIPTION / CAPTION:\n" + p["description"] + "\n")
print("Sources:"); [print(f"- {x['name']}: {x['url']}") for x in s["sources"]]
print("\nImage credits:"); [print(f"- {x['credit']} ({x['license']}): {x['url']}") for x in s["images"]]
if s.get("clips"): print("\nVideo clips (Pexels, free license):"); [print(f"- {x['url']}") for x in s["clips"]]
print("\n" + " ".join(p.get("hashtags", [])))
