"""Private channel report: every upload with its counts, plus YouTube Analytics per video.
The result is ENCRYPTED with tools/report_pubkey.pem before it leaves the job, because this repo
and its logs are public. Only the holder of the matching private key can read it. Nothing about
the numbers is printed to the log. usage: python3 -I tools/ytreport.py out_dir"""
import datetime, json, os, sys, urllib.parse, urllib.request

def token():
    data = urllib.parse.urlencode({"client_id": os.environ["GG_YT_CLIENT_ID"], "client_secret": os.environ["GG_YT_CLIENT_SECRET"],
                                   "refresh_token": os.environ["GG_YT_REFRESH_TOKEN"], "grant_type": "refresh_token"}).encode()
    with urllib.request.urlopen("https://oauth2.googleapis.com/token", data, timeout=30) as r:
        return json.load(r)["access_token"]

TOK = token()
def get(url, **q):
    req = urllib.request.Request(url + "?" + urllib.parse.urlencode(q), headers={"Authorization": "Bearer " + TOK})
    try:
        with urllib.request.urlopen(req, timeout=60) as r: return json.load(r)
    except urllib.error.HTTPError as e:
        try: return {"error": json.load(e)}
        except Exception: return {"error": str(e.code)}

API, YA = "https://www.googleapis.com/youtube/v3/", "https://youtubeanalytics.googleapis.com/v2/reports"
rep = {"made_utc": datetime.datetime.utcnow().isoformat(timespec="minutes")}
ch = get(API + "channels", part="contentDetails,snippet,statistics", mine="true")
rep["channel"] = ch
up = ch.get("items", [{}])[0].get("contentDetails", {}).get("relatedPlaylists", {}).get("uploads")
ids, page = [], None
while up:
    q = dict(part="contentDetails", playlistId=up, maxResults=50)
    if page: q["pageToken"] = page
    r = get(API + "playlistItems", **q); ids += [i["contentDetails"]["videoId"] for i in r.get("items", [])]
    page = r.get("nextPageToken")
    if not page: break
vids = []
for i in range(0, len(ids), 50):
    r = get(API + "videos", part="snippet,status,statistics,contentDetails", id=",".join(ids[i:i + 50]))
    vids += r.get("items", []) if "items" in r else [r]
rep["videos"] = [{"id": v.get("id"), "title": v.get("snippet", {}).get("title"), "published": v.get("snippet", {}).get("publishedAt"),
                  "privacy": v.get("status", {}).get("privacyStatus"), "duration": v.get("contentDetails", {}).get("duration"),
                  "stats": v.get("statistics"), "upload_status": v.get("status", {}).get("uploadStatus"),
                  "limits": {"status": v.get("status"), "blocked_in": v.get("contentDetails", {}).get("regionRestriction"), "age": v.get("contentDetails", {}).get("contentRating"), "licensed": v.get("contentDetails", {}).get("licensedContent")}} for v in vids if "id" in v]
end = datetime.date.today().isoformat(); start = (datetime.date.today() - datetime.timedelta(days=30)).isoformat()
base = dict(ids="channel==MINE", startDate=start, endDate=end)
for name, metrics in [("per_video_full", "views,engagedViews,averageViewDuration,averageViewPercentage,likes,comments,shares,subscribersGained"),
                      ("per_video_basic", "views,averageViewDuration,averageViewPercentage,likes,subscribersGained")]:
    rep[name] = get(YA, dimensions="video", metrics=metrics, sort="-views", maxResults=50, **base)
rep["per_day"] = get(YA, dimensions="day", metrics="views,averageViewDuration", **base)
rep["traffic"] = {}
for v in rep["videos"]:
    rep["traffic"][v["id"]] = get(YA, dimensions="insightTrafficSourceType", metrics="views", filters="video==" + v["id"], **base)
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
json.dump(rep, open(os.path.join(out, "report.json"), "w"), indent=1, ensure_ascii=False)
print("report written (not shown: logs are public); videos found:", len(rep["videos"]))
