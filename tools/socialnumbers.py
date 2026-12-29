"""Instagram and Facebook numbers per reel, for a sealed (encrypted) run. Only reads. Prints no numbers: this repo's logs are public.
usage: python3 -I tools/socialnumbers.py out.json      needs GG_IG_ACCESS_TOKEN, GG_IG_USER_ID"""
import json, os, sys, urllib.error, urllib.parse, urllib.request
G = "https://graph.facebook.com/" + os.environ.get("GG_IG_API_VERSION", "v21.0") + "/"; TOK = os.environ["GG_IG_ACCESS_TOKEN"].strip(); IG = os.environ["GG_IG_USER_ID"].strip()


def get(path, tok=TOK, **q):
    try:
        with urllib.request.urlopen(urllib.request.Request(G + path + "?" + urllib.parse.urlencode(q), headers={"Authorization": "Bearer " + tok}), timeout=60) as r: return json.load(r)
    except urllib.error.HTTPError as e:
        try: return {"error": json.load(e).get("error", {}).get("message")}
        except Exception: return {"error": str(e.code)}


def each(path, names, tok=TOK, **q):  # one by one when a metric is refused, so that one missing metric doesn't hide the rest
    a = get(path, tok, metric=",".join(names), **q)
    return a if "data" in a else {"all": a, **{n: get(path, tok, metric=n, **q) for n in names}}


out = {"ig": get(IG, fields="username,followers_count,follows_count,media_count"), "ig_media": [], "fb": []}
out["ig_account"] = each(IG + "/insights", ["reach", "follower_count"], period="day")
out["ig_online"] = get(IG + "/insights", metric="online_followers", period="lifetime")
for m in get(IG + "/media", fields="id,caption,media_type,media_product_type,permalink,timestamp,like_count,comments_count", limit=40).get("data", []):
    m["caption"] = (m.get("caption") or "")[:90]; m["insights"] = each(m["id"] + "/insights", ["views", "reach", "saved", "shares", "total_interactions", "ig_reels_avg_watch_time", "ig_reels_video_view_total_time"]); out["ig_media"].append(m)
for p in get("me/accounts", fields="id,name,access_token,followers_count").get("data", []):
    t = p.pop("access_token", TOK); r = get(p["id"] + "/video_reels", t, fields="id,description,created_time,permalink_url,length,views", limit=40); p["reels"] = r.get("data", r)
    for v in p["reels"] if isinstance(p["reels"], list) else []:
        v["description"] = (v.get("description") or "")[:90]; v["insights"] = get(v["id"] + "/video_insights", t)
    out["fb"].append(p)
json.dump(out, open(sys.argv[1], "w"), ensure_ascii=False); print("written (numbers not shown: logs are public)")
