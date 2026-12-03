import json,re,sys,difflib
V=json.load(open(__import__('os').path.join(__import__('os').path.dirname(__file__),'vw.json')))
def sk(w):
    w=re.sub(r'[ً-ٰٟۖ-ۭـٰ]','',w)
    w=re.sub('[أإآٱء]','ا',w);w=w.replace('ى','ي').replace('ة','ه').replace('ؤ','و').replace('ئ','ي')
    return re.sub(r'[^ء-ي]','',w)
def sil(fn):
    s=open(fn).read();st=[float(x) for x in re.findall(r'silence_start: ([\d.]+)',s)];en=[float(x) for x in re.findall(r'silence_end: ([\d.]+)',s)]
    return list(zip(st,en))
def align(rw,s):
    R=json.load(open(f'rec/{rw}_{s:03d}.json'));W=R['w'];S=sil(f'rec/{rw}_{s:03d}_sil.txt')
    ref=[];own=[]
    a=1
    while f'{s}:{a}' in V:
        for w in V[f'{s}:{a}']: ref.append(sk(w));own.append(a)
        a+=1
    hyp=[sk(x[2]) for x in W]
    sm=difflib.SequenceMatcher(None,hyp,ref,autojunk=False)
    m={}
    for b in sm.get_matching_blocks():
        for k in range(b.size): m[b.b+k]=b.a+k
    res={}
    for ay in range(1,a):
        idx=[i for i,o in enumerate(own) if o==ay];hit=[m[i] for i in idx if i in m]
        if not hit: res[ay]=None;continue
        t0=W[min(hit)][0];t1=W[max(hit)][1]
        # snap to silences
        pre=[e for st,e in S if e<=t0+0.25 and e>t0-4];post=[st for st,e in S if st>=t1-0.25 and st<t1+4]
        s0=max(pre)-0.08 if pre else t0-0.3;s1=min(post)+0.25 if post else t1+0.4
        res[ay]={'t':[round(max(0,s0),2),round(s1,2)],'cov':round(len(hit)/len(idx),2),'first':min(idx)==idx[0] and idx[0] in m,'last':idx[-1] in m}
    return res,W
if __name__=='__main__':
    rw,s=sys.argv[1],int(sys.argv[2]);T=[a for ss,a in json.load(open('targets.json')) if ss==s]
    res,W=align(rw,s)
    for a in T:
        r=res[a];inside=' '.join(x[2] for x in W if r and x[0]>=r['t'][0] and x[1]<=r['t'][1])
        print(a,r,'|',inside[:150])
