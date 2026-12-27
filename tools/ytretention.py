"""Watch-time and retention for given videos, for a sealed (encrypted) run.
Writes JSON to the file given; prints no numbers, because this repo's logs are public.
No revenue metrics. usage: python3 -I tools/ytretention.py out.json VIDEO_ID [VIDEO_ID ...]"""
import datetime, json, os, sys, urllib.parse, urllib.request

def token():
    data = urllib.parse.urlencode({"client_id": os.environ["GG_YT_CLIENT_ID"], "client_secret": os.environ["GG_YT_CLIENT_SECRET"],
                                   "refresh_token": os.environ["GG_YT_REFRESH_TOKEN"], "grant_type": "refresh_token"}).encode()
    with urllib.request.urlopen("https://oauth2.googleapis.com/token", data, timeout=30) as r:
        return json.load(r)["access_token"]

TOK = token()
YA = "https://youtubeanalytics.googleapis.com/v2/reports"
def get(**q):
    req = urllib.request.Request(YA + "?" + urllib.parse.urlencode(q), headers={"Authorization": "Bearer " + TOK})
    try:
        with urllib.request.urlopen(req, timeout=60) as r: return json.load(r)
    except urllib.error.HTTPError as e:
        try: return {"error": json.load(e)}
        except Exception: return {"error": str(e.code)}

end = datetime.date.today().isoformat()
start = (datetime.date.today() - datetime.timedelta(days=14)).isoformat()
base = dict(ids="channel==MINE", startDate=start, endDate=end)
out = {"made_utc": datetime.datetime.utcnow().isoformat(timespec="minutes"), "range": [start, end], "videos": {}}
for vid in sys.argv[2:]:
    f = "video==" + vid
    out["videos"][vid] = {
        "summary": get(dimensions="video", filters=f,
                       metrics="views,engagedViews,averageViewDuration,averageViewPercentage,likes,shares,subscribersGained", **base),
        "retention": get(dimensions="elapsedVideoTimeRatio", filters=f,
                         metrics="audienceWatchRatio,relativeRetentionPerformance", **base),
        "traffic": get(dimensions="insightTrafficSourceType", filters=f, metrics="views", **base),
        "per_day": get(dimensions="day", filters=f, metrics="views,averageViewDuration", **base),
    }
json.dump(out, open(sys.argv[1], "w"), indent=1)
print("written (numbers not shown: logs are public)")
