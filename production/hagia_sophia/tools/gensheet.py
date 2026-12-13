"""python3 tools/gensheet.py START END OUT.jpg : labelled 4x4 sheet of build/gen stills from stillreq.json."""
import json,subprocess,sys
a,b,out=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]
R=json.load(open('build/stillreq.json'))[a:b]; n=len(R); args=[]; fl=[]
for i,r in enumerate(R):
    args+=['-i',f"build/gen/{r['name']}.png"]
    fl.append(f"[{i}]scale=480:270,drawtext=text='{a+i} {r['name']}':x=6:y=6:fontsize=20:fontcolor=yellow:box=1:boxcolor=black@0.6[v{i}]")
fl.append(''.join(f'[v{i}]' for i in range(n))+f'xstack=inputs={n}:fill=black:layout='+'|'.join(f'{(i%4)*480}_{(i//4)*270}' for i in range(n)))
subprocess.run(['ffmpeg','-v','error','-y',*args,'-filter_complex',';'.join(fl),'-frames:v','1',out],check=True)
