import json, sys, re, av, numpy as np, difflib
from faster_whisper import WhisperModel
from ordinal import parse, n
lo, hi = int(sys.argv[1]), int(sys.argv[2])
K = json.load(open('khilaf.json')); A = K['audio']
rows = {int(l.split('|')[0]): l.split('|') for l in open('rows.txt').read().split('\n')}
c = av.open('a.m4a'); rs = av.AudioResampler(format="s16", layout="mono", rate=16000); buf = []
for fr in c.decode(audio=0):
    for f2 in rs.resample(fr): buf.append(f2.to_ndarray().reshape(-1))
a = np.concatenate(buf).astype(np.float32) / 32768.0
m = WhisperModel("deepdml/faster-whisper-large-v3-turbo-ct2", device="cpu", compute_type="int8", cpu_threads=4)
def sk(s): return re.sub('[اويءئؤى]', '', re.sub(r'[^ء-ي]', '', n(s)))
out = open(f'ver_{lo}_{hi}.txt', 'w')
for i in range(lo, hi):
    s, e = A[str(i)]
    clip = a[int(s*16000):int(e*16000)]
    segs, _ = m.transcribe(clip, language="ar", beam_size=5, vad_filter=False, condition_on_previous_text=False,
                           initial_prompt="الآية. حفص. شعبة.")
    txt = ' '.join(x.text.strip() for x in segs)
    toks = [n(t).strip('،,.؛:!؟?') for t in txt.split()]
    _, sur, ays, sks = rows[i]; ays = [int(x) for x in ays.split(',')]; sks = [x for x in sks.split(',') if x]
    # announcements found inside the clip
    ann = []
    for j, t in enumerate(toks):
        if re.match(r'^(ال)?اي(ه|تان|تين|ات)$', t) or t in ('عليات',):
            v, _ = parse(txt.split()[j+1:j+8])
            ann.append(v)
    hafs = sum(1 for t in toks if t in ('حفص', 'حفظ', 'حفس', 'وحفص'))
    shu = sum(1 for t in toks if 'شعب' in t)
    joined = ''.join(sk(t) for t in toks)
    word_ok = all(any(difflib.SequenceMatcher(None, x, joined[k:k+len(x)]).ratio() >= 0.75 for k in range(max(1, len(joined)-len(x)+1))) for x in sks) if sks else True
    first_ok = bool(ann) and ann[0] in ays
    extra = [v for v in ann[1:] if v not in ays]
    flags = []
    if not first_ok: flags.append('start')
    if extra: flags.append('spill')
    if hafs < 1: flags.append('nohafs')
    if shu < 1: flags.append('noshuba')
    if not word_ok: flags.append('word')
    out.write(json.dumps({'i': i, 'f': flags, 'ann': ann, 't': txt}, ensure_ascii=False) + '\n'); out.flush()
    print(i, flags, flush=True)
out.close(); print('DONE', flush=True)
