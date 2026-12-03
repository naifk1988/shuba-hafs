import json,re,sys,difflib
from ordinal import parse,n
part=sys.argv[1]; init=int(sys.argv[2]) if len(sys.argv)>2 else None
d=json.load(open(part))
TMAX=float(sys.argv[3]) if len(sys.argv)>3 else 1e9
W=[[a,b,t.strip()] for s in d for a,b,t in s['w'] if a<TMAX]
toks=[n(w[2]).strip('،,.؛:!؟?') for w in W]
def sk(s): return re.sub('[اويءئؤى]','',re.sub(r'[^ء-ي]','',n(s)))
SUR=open('sur.txt').read().split()
HAFS=('حفص','حفظ','حفس','وحفص')
marks=[]
for i,t in enumerate(toks):
    if re.match(r'^(ال)?اي(ه|تان|تين|ات)$',t):
        v,u=parse([w[2] for w in W[i+1:i+8]])
        if v is None: continue
        marks.append(['a',i,v])
    elif t=='سوره' and i+1<len(toks):
        nm=''.join(toks[i+1:i+3]); t1={'ياسين':'يس','صاد':'ص','قاف':'ق','الحق':'الحاقه','عمران':'عمران'}.get(toks[i+1],toks[i+1])
        best=max(range(114),key=lambda k:difflib.SequenceMatcher(None,n(SUR[k]),t1).ratio())
        if 'عمران' in nm: best=2
        if difflib.SequenceMatcher(None,n(SUR[best]),t1).ratio()>=0.6 or best==2: marks.append(['s',i,best+1])
rows=[l.split('|') for l in open('rows.txt').read().split('\n')]
rows=[(int(a),int(b),[int(x) for x in c.split(',')],[x for x in e.split(',') if x]) for a,b,c,e in rows]
bounds=[m[1] for m in marks]+[len(W)]
def blk(mi): return marks[mi][1],bounds[mi+1]
def verified(r,a,b):
    s=''.join(sk(w[2]) for w in W[a:b])
    return all(any(difflib.SequenceMatcher(None,x,s[k:k+len(x)]).ratio()>=0.75 for k in range(max(1,len(s)-len(x)+1))) for x in r[3]) if r[3] else False
# group ayah marks by surah
groups=[];cur=init;g=[]
for mi,m in enumerate(marks):
    if m[0]=='s':
        groups.append((cur,g));cur=m[2];g=[]
    else: g.append(mi)
groups.append((cur,g))
res={}
for s,ms in groups:
    if s is None or not ms: continue
    R=[r for r in rows if r[1]==s]
    nM,nR=len(ms),len(R)
    NEG=-1e9
    D=[[NEG]*(nR+1) for _ in range(nM+1)];P=[[None]*(nR+1) for _ in range(nM+1)]
    D[0][0]=0
    for i in range(nM+1):
        for j in range(nR+1):
            if D[i][j]==NEG: continue
            if i<nM and D[i][j]-1>D[i+1][j]: D[i+1][j]=D[i][j]-1;P[i+1][j]=(i,j,'m')
            if j<nR and D[i][j]-1>D[i][j+1]: D[i][j+1]=D[i][j]-1;P[i][j+1]=(i,j,'r')
            if i<nM and j<nR and marks[ms[i]][2] in R[j][2]:
                a,b=blk(ms[i]);sc=D[i][j]+3+(1 if verified(R[j],a,b) else 0)
                if sc>D[i+1][j+1]: D[i+1][j+1]=sc;P[i+1][j+1]=(i,j,'x')
    # best end: allow trailing unmatched (partial parts)
    i,j=nM,max(range(nR+1),key=lambda jj:D[nM][jj])
    pairs=[]
    while (i,j)!=(0,0) and P[i][j]:
        pi,pj,k=P[i][j]
        if k=='x': pairs.append((ms[pi],R[pj]))
        i,j=pi,pj
    pairs.reverse()
    matched={r[0] for _,r in pairs}
    for mi,r in pairs:
        a,b=blk(mi)
        res[r[0]]=[W[a][0],W[b-1][1],'v' if verified(r,a,b) else 'u',mi]
    # unmatched rows lying between matched ones: split the previous matched block at extra حفص anchors
    first=min((R.index(r) for _,r in pairs),default=None)
    for idx,r in enumerate(R):
        if r[0] in res: continue
        if first is None or idx<first: continue
        if not any(R[kk][0] in matched for kk in range(idx)): continue
        k=idx-1
        while k>=0 and R[k][0] not in matched: k-=1
        prev=R[k];mi=res[prev[0]][3];a,b=blk(mi)
        anc=[q for q in range(a,b) if toks[q] in HAFS]
        need=idx-k  # this row is the need-th extra in the block
        if len(anc)>need:
            q=anc[need];st=max(W[q-1][1] if q>0 else W[q][0],W[q][0]-1.2)
            # end at next anchor or block end
            q2=anc[need+1] if len(anc)>need+1 else None
            en=W[q2-1][1] if q2 else W[b-1][1]
            res[r[0]]=[st,en,'a' if verified(r,q,(q2 or b)) else 'au',mi]
            # shrink the previous row's end
            pr=res[R[idx-1][0]] if R[idx-1][0] in res else None
            if pr and pr[1]>st: pr[1]=W[q-1][1] if q>0 else st
        else:
            # a mark between the neighbours that matched no row (misheard number): take it if it is the only one
            nx=next((R[kk][0] for kk in range(idx+1,len(R)) if R[kk][0] in matched),None)
            lo=mi; hi=res[nx][3] if nx is not None else (ms[-1]+1)
            used={v[3] for v in res.values()}
            free=[x for x in ms if lo<x<hi and x not in used]
            if len(free)==1:
                a2,b2=blk(free[0]);res[r[0]]=[W[a2][0],W[b2-1][1],'m' if verified(r,a2,b2) else 'mu',free[0]]
            else: res[r[0]]=[0,0,'x',mi]
out=['%d:%d,%d%s'%(k,round(v[0]*10),round(v[1]*10),'' if v[2]=='v' else '/'+v[2]) for k,v in sorted(res.items())]
open(part+'.al2','w').write(' '.join(out))
print(len(res))
