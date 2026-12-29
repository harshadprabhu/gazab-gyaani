"""Which hashtags stand in the titles of Shorts that boomed in the last 7 days? python3 -I tools/hot_tags.py  (search words lean to comedy, so shares are rough)"""
import re,json,subprocess,urllib.parse,collections
from concurrent.futures import ThreadPoolExecutor as T
def get(u): return subprocess.run(["curl","-sL","-m","20","-A","Mozilla/5.0","-b","SOCS=CAI","-H","Accept-Language: en",u],capture_output=True,text=True).stdout
def num(s):
    m=re.search(r"([\d.,]+)\s*(thousand|million|billion)? views",s); return float(m[1].replace(",",""))*{"thousand":1e3,"million":1e6,"billion":1e9}.get(m[2],1) if m else 0
def days(s):
    m=re.search(r"(\d+) (second|minute|hour|day|week|month|year)s? ago",s); return int(m[1])*{"second":0,"minute":0,"hour":1/24,"day":1,"week":7,"month":30,"year":365}[m[2]] if m else None
Q="funny shorts|comedy shorts|viral shorts|desi comedy shorts|3d animation funny shorts|funny animation hindi shorts|trending shorts india|pakistani funny shorts|pakistani viral shorts|cartoon comedy hindi shorts|funny video today|mummy comedy shorts|family comedy shorts|ai animation comedy shorts|school comedy shorts|#funny|#comedy|#viral|#trending|#shorts|#fyp|funny animals shorts|desi family funny animation|science funny shorts".split("|")
def q(a):
    s,sp=a; h=get(f"https://www.youtube.com/results?hl=en&gl=IN&search_query={urllib.parse.quote(s)}"+(f"&sp={sp}" if sp else "")); m=re.search(r"var ytInitialData = (\{.*?\});</script>",h,re.S); o={}
    def w(x):
        if isinstance(x,dict):
            if "shortsLockupViewModel" in x:
                t=x["shortsLockupViewModel"].get("accessibilityText",""); o[t.split(",")[0][:80]]=t
            for y in x.values(): w(y)
        elif isinstance(x,list):
            for y in x: w(y)
    if m: w(json.loads(m[1]))
    return o
V={}
for o in T(6).map(q,[(s,sp) for s in Q for sp in ("","EgIIAg%3D%3D","EgIIAw%3D%3D","CAMSBAgDEAk%3D")]): V.update(o)
R=[(num(t),days(t),t) for t in V.values()]; print("shorts",len(R),"dated",sum(r[1] is not None for r in R))
tg=lambda t:set(x.lower() for x in re.findall(r"#[\w]+",t))
for name,f in (("BOOMED: 7 days or newer, 1M+",lambda v,d:d is not None and d<=7 and v>=1e6),("7 days, 100K+",lambda v,d:d is not None and d<=7 and v>=1e5),("SMALL: 2-7 days, under 5K",lambda v,d:d is not None and 2<=d<=7 and v<5e3),("any age 50M+",lambda v,d:v>=5e7)):
    G=[r for r in R if f(r[0],r[1])]; c=collections.Counter(x for r in G for x in tg(r[2])); n=max(1,len(G))
    print("\n##",name,"n",len(G),"without any tag in title %d%%"%(100*sum(not tg(r[2]) for r in G)/n)); print([(k,"%d%%"%(100*v/n)) for k,v in c.most_common(16)])

