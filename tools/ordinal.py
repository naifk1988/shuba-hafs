import re
def n(s):
    s=re.sub(r'[ً-ْٰـ]','',s)
    s=re.sub('[أإآٱ]','ا',s).replace('ى','ي').replace('ة','ه')
    return s
UNITS={'اول':1,'اولي':1,'حادي':1,'حاديه':1,'ثاني':2,'ثانيه':2,'ثالث':3,'ثالثه':3,'رابع':4,'رابعه':4,'خامس':5,'خامسه':5,
 'سادس':6,'سادسه':6,'سابع':7,'سابعه':7,'ثامن':8,'ثامنه':8,'تاسع':9,'تاسعه':9,'عاشر':10,'عاشره':10}
TENS={'عشر':10,'عشره':10,'عشرون':20,'عشرين':20,'ثلاثون':30,'ثلاثين':30,'اربعون':40,'اربعين':40,'خمسون':50,'خمسين':50,
 'ستون':60,'ستين':60,'سبعون':70,'سبعين':70,'ثمانون':80,'ثمانين':80,'تسعون':90,'تسعين':90}
HUND={'مئه':100,'مائه':100,'ميه':100,'مئتين':200,'مئتان':200,'مائتين':200,'مايتين':200,'ميتين':200,'ثلاثمئه':300,'ثلاثمائه':300,'ثلاث':None}
def parse(words):
    """words: tokens after 'الآية'. returns int or None and #tokens consumed"""
    val=0;seen=False;used=0
    for i,w in enumerate(words):
        t=n(w).strip('،,.؛:')
        t=re.sub(r'^(وال|ال|و|بعد)','',t) if not t.startswith('بعد') else t
        if t in ('بعد',''): used=i+1; continue
        tt=t
        if tt not in UNITS and tt not in TENS and tt not in HUND and tt not in ('عشر','عشره'):
            import difflib
            keys=list(UNITS)+list(TENS)+[k for k in HUND if HUND[k]]
            b=max(keys,key=lambda k:difflib.SequenceMatcher(None,k,tt).ratio())
            if len(tt)>=4 and difflib.SequenceMatcher(None,b,tt).ratio()>=0.75: tt=b
        if tt in UNITS and seen and val%10: break
        if tt in UNITS and not (tt in('عاشر','عاشره') and val): val+=UNITS[tt];seen=True;used=i+1;continue
        if tt in ('عشر','عشره') and seen: val+=10;used=i+1;continue
        if tt in TENS: val+=TENS[tt];seen=True;used=i+1;continue
        if tt in HUND and HUND[tt]: val+=HUND[tt];seen=True;used=i+1;continue
        if tt=='ثلاث' and i+1<len(words) and n(words[i+1]).strip('،,.').endswith(('مئه','مائه')): val+=300;seen=True;used=i+2;continue
        if tt in('مئه','مائه') : used=i+1;continue
        break
    return (val if seen else None),used
if __name__=='__main__':
    for s in ['الحادية والخمسون','السابعة والستون','الثمانون','الرابعة والعشرون بعد المئة','الأربعون بعد المئة','الأولى','الحادية عشرة','الثالثة والثمانون بعد المئتين','العاشرة']:
        print(s,parse(s.split()))
