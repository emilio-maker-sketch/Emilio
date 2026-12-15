"""Search Commons per query (argv: queries.json cands.json), keep candidates (jpg/png/tif, >=1000 px, free licence)."""
import json,sys,time,urllib.request,urllib.parse
UA={'User-Agent':'AWFdoc/1.0 (documentary research)'}
def get(p):
    u='https://commons.wikimedia.org/w/api.php?'+urllib.parse.urlencode(p)
    for k in range(6):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=40))
        except urllib.error.HTTPError as e: time.sleep(int(e.headers.get('Retry-After') or 20)+1)
        except Exception: time.sleep(10)
    return {}
Q=json.load(open(''+(sys.argv[1] if len(sys.argv)>1 else 'build/photo_queries.json')+'')); out={}
for k,q in Q.items():
    d=get({'action':'query','generator':'search','gsrnamespace':6,'gsrlimit':12,'gsrsearch':q,'prop':'imageinfo','iiprop':'size|extmetadata','format':'json'})
    c=[]
    for p in sorted(d.get('query',{}).get('pages',{}).values(),key=lambda p:p.get('index',0)):
        t=p['title']; ii=p.get('imageinfo',[{}])[0]; lic=ii.get('extmetadata',{}).get('LicenseShortName',{}).get('value','')
        if not t.lower().endswith(('.jpg','.jpeg','.png','.tif','.tiff')): continue
        if max(ii.get('width',0),ii.get('height',0))<(int(sys.argv[3]) if len(sys.argv)>3 else 1000) or not lic or 'fair' in lic.lower(): continue
        c.append({'title':t,'w':ii['width'],'h':ii['height'],'lic':lic})
    out[k]=c[:6]; print(k,len(c),c[0]['title'][:70] if c else '-',flush=True); time.sleep(15)
    json.dump(out,open(''+(sys.argv[2] if len(sys.argv)>2 else 'build/photo_cands.json')+'','w'),indent=1)
