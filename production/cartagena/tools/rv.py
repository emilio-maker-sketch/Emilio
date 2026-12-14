"""python3 tools/rv.py V name [note] | R name note  -> review.json"""
import json,sys
p='review.json'; d=json.load(open(p)); s,n=sys.argv[1],sys.argv[2]; note=' '.join(sys.argv[3:])
kind='photo' if n.startswith('p_') else 'clip' if n.startswith('c_') else 'graphic' if n.startswith(('m_','g_m')) else 'reconstruction'
d[n]={'status':'VERIFIED' if s=='V' else 'REJECTED','kind':kind}; 
if note: d[n]['note']=note
json.dump(d,open(p,'w'),indent=1)
