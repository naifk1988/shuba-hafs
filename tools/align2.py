import json,re,sys,difflib
from align import V,sk,sil
def align(rw,s,rec='rec'):
    W=json.load(open(f'{rec}/{rw}_{s:03d}.json'))['w'];S=sil(f'{rec}/{rw}_{s:03d}_sil.txt')
    ref=[];own=[];a=1
    while f'{s}:{a}' in V:
        for w in V[f'{s}:{a}']: ref.append(sk(w));own.append(a)
        a+=1
    N=a-1;hyp=[sk(x[2]) for x in W]
    m={}
    for b in difflib.SequenceMatcher(None,hyp,ref,autojunk=False).get_matching_blocks():
        for k in range(b.size): m[b.b+k]=b.a+k
    hits={ay:sorted(m[i] for i,o in enumerate(own) if o==ay and i in m) for ay in range(1,N+1)}
    rng={ay:[i for i,o in enumerate(own) if o==ay] for ay in range(1,N+1)}
    def bound(ay):  # boundary time between ay and ay+1
        A=hits[ay];B=hits.get(ay+1)
        if not A or not B: return None
        la,fb=A[-1],B[0]
        ma=sum(1 for i in rng[ay] if i>max(i2 for i2 in rng[ay] if i2 in m)) ; mb=sum(1 for i in rng[ay+1] if i<min(i2 for i2 in rng[ay+1] if i2 in m))
        g=list(range(la+1,fb));k=round(len(g)*ma/(ma+mb)) if ma+mb else len(g)
        lastA=g[k-1] if k>0 else la;firstB=g[k] if k<len(g) else fb
        t0=W[lastA][1];t1=W[firstB][0]
        cand=[(e-st,st,e) for st,e in S if st>=t0-0.15 and e<=t1+0.15]
        if cand: _,st,e=max(cand);return (st,e)
        mid=(t0+t1)/2;return (mid,mid)
    res={}
    for ay in range(1,N+1):
        if not hits[ay]: res[ay]=None;continue
        if ay==1:
            # after basmala: the silence before first matched word
            t=W[hits[1][0]][0];pre=[e for st,e in S if e<=t+0.1 and e>t-3];s0=max(pre)-0.08 if pre else t-0.3
        else:
            b=bound(ay-1);s0=b[1]-0.08 if b else W[hits[ay][0]][0]-0.3
        if ay==N:
            t=W[hits[ay][-1]][1];post=[st for st,e in S if st>=t-0.15];s1=min(post)+0.3 if post else t+0.5
        else:
            b=bound(ay);s1=b[0]+0.3 if b else W[hits[ay][-1]][1]+0.4
        res[ay]={'t':[round(max(0,s0),2),round(s1,2)],'cov':round(len(hits[ay])/len(rng[ay]),2)}
    return res,W
if __name__=='__main__':
    rw,s=sys.argv[1],int(sys.argv[2]);T=[a for ss,a in json.load(open('targets.json')) if ss==s]
    res,W=align(rw,s)
    for a in T:
        r=res[a];ins=[x[2] for x in W if r and x[0]>=r['t'][0]-0.05 and x[1]<=r['t'][1]+0.05]
        print(a,r['t'],r['cov'],'|',' '.join(ins[:4]),'…',' '.join(ins[-4:]))
