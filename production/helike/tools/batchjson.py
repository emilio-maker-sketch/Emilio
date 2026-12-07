import json,sys
r=json.load(open('build/stillreq.json')); a,b=int(sys.argv[1]),int(sys.argv[2])
print(json.dumps([{'index':i,'params':{'model':'soul_cinematic','aspect_ratio':'16:9','quality':'1.5k','prompt':r[i]['prompt']}} for i in range(a,min(b,len(r)))],ensure_ascii=False))
