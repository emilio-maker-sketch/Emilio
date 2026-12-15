"""python3 tools/upget.py name "File:Title.jpg" lic ...  -> build/photos/name.jpg via upload.wikimedia.org thumb (no API)"""
import sys,hashlib,urllib.parse,subprocess,json,os
os.makedirs('build/photos',exist_ok=True)
meta=json.load(open('build/commons_meta.json')) if os.path.exists('build/commons_meta.json') else {}
a=sys.argv[1:]
for i in range(0,len(a),3):
    name,title,lic=a[i],a[i+1],a[i+2]
    fn=title.replace('File:','').replace(' ','_'); h=hashlib.md5(fn.encode()).hexdigest()
    q=urllib.parse.quote(fn)
    ext='.png' if fn.lower().endswith('.png') else ''
    u=f"https://upload.wikimedia.org/wikipedia/commons/thumb/{h[0]}/{h[:2]}/{q}/1280px-{q}"+('.jpg' if fn.lower().endswith(('.tif','.tiff')) else '')
    out=f'build/photos/{name}.jpg'; import time; time.sleep(2)
    r=subprocess.run(['curl','-s','-m','60','-A','AWFdoc/1.0 (documentary research)','-o',out,'-w','%{http_code}',u],capture_output=True,text=True).stdout
    if r!='200':
        u2=f"https://upload.wikimedia.org/wikipedia/commons/{h[0]}/{h[:2]}/{q}"
        r=subprocess.run(['curl','-s','-m','90','-A','AWFdoc/1.0 (documentary research)','-o',out,'-w','%{http_code}',u2],capture_output=True,text=True).stdout
        if ext and r=='200': subprocess.run(['convert',out,out])
    print(name,r,os.path.getsize(out) if os.path.exists(out) else 0)
    if r=='200': meta[name]={'title':title,'license':lic}
json.dump(meta,open('build/commons_meta.json','w'),indent=1)
