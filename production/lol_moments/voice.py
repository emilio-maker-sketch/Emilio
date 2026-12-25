"""Voice every line with Kokoro (free, local) and find swear words to bleep. usage: voice.py CLIPS MODELS OUT"""
import json,os,sys,re,subprocess
import numpy as np,soundfile as sf
from concurrent.futures import ThreadPoolExecutor
clips,models,out=sys.argv[1:4]; H=os.path.dirname(os.path.abspath(__file__)); E=json.load(open(H+'/edit.json'))
def tts():
    from kokoro_onnx import Kokoro
    k=Kokoro(models+'/kokoro-v1.0.onnx',models+'/voices-v1.0.bin'); d={}
    L={'open':E['open']['text'],'close':E['close']['text']}
    for s in E['segments']: L[f"{s['n']}_in"]=s['intro']; L[f"{s['n']}_out"]=s['outro']
    for key,t in L.items():
        t=t.replace('Thebausffs','The Bouss').replace('Baus','Bouss').replace('Caedrel','Kay-drel').replace('Ahri','Ah-ree').replace('Sion','Sy-on').replace('Volibear','Vollie-bear')
        a,sr=k.create(t,voice=E['voice'],speed=E['speed'],lang='en-us'); nz=np.where(np.abs(a)>.01)[0]; a=a[max(0,nz[0]-500):nz[-1]+1500]
        sf.write(f'{out}/{key}.wav',a,sr); d[key]=round(len(a)/sr,2)
    return d
def swears():
    from faster_whisper import WhisperModel
    m=WhisperModel('small.en',device='cpu',compute_type='int8',cpu_threads=2); r={}
    for s in E['segments']:
        raw=subprocess.run(['ffmpeg','-v','error','-i',f"{clips}/{s['file']}",'-vn','-ac','1','-ar','16000','-f','f32le','-'],capture_output=True,check=True).stdout
        seg,_=m.transcribe(np.frombuffer(raw,np.float32),vad_filter=True,word_timestamps=True)
        r[s['file']]=[(round(float(w.start),2),round(float(w.end),2),w.word.strip()) for g in seg for w in g.words if re.search(r'fuck|shit|bitch|dick|cunt',w.word,re.I)]
    return r
with ThreadPoolExecutor(2) as ex:
    a,b=ex.submit(tts),ex.submit(swears); json.dump({'dur':a.result(),'bleep':b.result()},open(out+'/voice.json','w'),indent=1)
print(open(out+'/voice.json').read())
