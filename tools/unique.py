"""Has YouTube got this idea already? python3 tools/unique.py "idea in Hinglish" "the same in Hindi letters" "in English"
Shows the first results of a YouTube search. A person or the writing agent reads them: the same idea there = drop it."""
import re,json,sys,urllib.parse,subprocess
from concurrent.futures import ThreadPoolExecutor as T
def q(s):
    u="https://www.youtube.com/results?hl=en&gl=IN&search_query="+urllib.parse.quote(s)
    h=subprocess.run(["curl","-sL","-m","25","-H","Accept-Language: en","-A","Mozilla/5.0","-b","SOCS=CAI",u],capture_output=True,text=True).stdout
    m=re.search(r"var ytInitialData = (\{.*?\});</script>",h,re.S)
    if not m: return s,f"no data ({len(h)} bytes)",[]
    out=[]
    def w(o):
        if isinstance(o,dict):
            if 'videoRenderer' in o:
                v=o['videoRenderer']; out.append((''.join(r['text'] for r in v['title']['runs']),v.get('viewCountText',{}).get('simpleText',''),v.get('lengthText',{}).get('simpleText','')))
            if 'shortsLockupViewModel' in o: out.append((o['shortsLockupViewModel'].get('accessibilityText',''),'','short'))
            for x in o.values(): w(x)
        elif isinstance(o,list):
            for x in o: w(x)
    w(json.loads(m[1])); return s,'ok',out
for s,st,o in T(4).map(q,sys.argv[1:]):
    print('\n##',s,st,len(o)); [print('  ',a[:105],'|',b,'|',c) for a,b,c in o[:12]]
