import json,re,sys,difflib
from ordinal import parse,n
part=sys.argv[1]; d=json.load(open(part))
W=[[a,b,t.strip()] for s in d for a,b,t in s['w']]
toks=[n(w[2]).strip('،,.؛:!؟?') for w in W]
def sk(s): return re.sub('[اويءئؤى]','',re.sub(r'[^ء-ي]','',n(s)))
SUR=open('sur.txt').read().split()
marks=[]
for i,t in enumerate(toks):
    if re.match(r'^(ال)?اي(ه|تان|تين|ات)$',t):
        v,u=parse([w[2] for w in W[i+1:i+8]])
        if v is None: continue
        vals=[v];j=i+1+u
        if j<len(toks) and toks[j].startswith('و'):
            v2,u2=parse([W[j][2][1:]]+[w[2] for w in W[j+1:j+7]])
            if v2: vals.append(v2)
        marks.append(['a',i,vals])
    elif t=='سوره' and i+1<len(toks):
        nm=''.join(toks[i+1:i+3]); best=max(range(114),key=lambda k:difflib.SequenceMatcher(None,n(SUR[k]),toks[i+1]).ratio())
        if 'عمران' in nm: best=2
        if difflib.SequenceMatcher(None,n(SUR[best]),toks[i+1]).ratio()>0.7 or best==2: marks.append(['s',i,best+1])
rows=[l.split('|') for l in open('rows.txt').read().split('\n')]
rows=[(int(a),int(b),[int(x) for x in c.split(',')],[x for x in e.split(',') if x]) for a,b,c,e in rows]
# walk marks; track current surah from surah marks
out=[];cur=int(sys.argv[2]) if len(sys.argv)>2 else None;ri=None
allb=[m[1] for m in marks]+[len(W)]
for mi,m in enumerate(marks):
    if m[0]=='s': cur=m[2]; continue
    if cur is None: continue
    end=allb[mi+1]
    blk=''.join(sk(w[2]) for w in W[m[1]:end])
    cands=[r for r in rows if r[1]==cur and r[2][0]==m[2][0]]
    # choose candidate whose skeleton appears in block, prefer unused
    best=None
    for r in cands:
        ok=all(any(difflib.SequenceMatcher(None,s,blk[k:k+len(s)]).ratio()>=0.75 for k in range(max(1,len(blk)-len(s)+1))) for s in r[3]) if r[3] else False
        used=r[0] in [o[0] for o in out]
        sc=(ok,not used)
        if best is None or sc>best[0]: best=(sc,r)
    hx=[W[k][0] for k in range(m[1],end) if toks[k] in ('حفص','حفظ','حفس','وحفص')]
    ex=';'.join('%d'%round(x*10) for x in hx[1:])
    if best: out.append((best[1][0],W[m[1]][0],W[end-1][1] if end>m[1] else W[m[1]][1],int(best[0][0]),int(best[0][1]),ex))
    else: out.append((-1,W[m[1]][0],W[end-1][1],0,0,ex+'|'+'.'.join(map(str,m[2]))))
open(part+'.al','w').write('\n'.join('%d %.1f %.1f %d %d %s'%o for o in out))
print(len(marks),len(out),sum(1 for o in out if o[3]==0))
