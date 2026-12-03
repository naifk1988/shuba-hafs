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
ANN = lambda t: bool(re.match(r'^(ال)?اي(ه|تان|تين|ات)$', t)) or t in ('عليات', 'سوره')
def tr(s, e):
    segs, _ = m.transcribe(a[int(s*16000):int(e*16000)], language="ar", beam_size=5, vad_filter=False,
                           condition_on_previous_text=False, word_timestamps=True, initial_prompt="الآية. حفص. شعبة.")
    W = [[s + w.start, s + w.end, w.word.strip()] for x in segs for w in (x.words or [])]
    return W
out = open(f'v2_{lo}_{hi}.txt', 'w')
for i in range(lo, hi):
    s, e = A[str(i)]
    _, sur, ays, sks = rows[i]; ays = [int(x) for x in ays.split(',')]; sks = [x for x in sks.split(',') if x]
    W = tr(s, e); toks = [n(w[2]).strip('،,.؛:!؟?') for w in W]
    anns = [j for j, t in enumerate(toks) if ANN(t)]
    ns, ne = s, e
    # own announcement: first one whose number is this row's ayah
    own = next((j for j in anns if toks[j] != 'سوره' and (parse([w[2] for w in W[j+1:j+8]])[0] in ays)), None)
    if own is not None and own > 0 and W[own][0] - s > 1.0:
        ns = max(s, W[own][0] - 0.25)   # clip began inside the previous row
    later = [j for j in anns if (own is None or j > own) and W[j][0] > ns + 1.5]
    if later:
        ne = min(e, W[later[0]][0] - 0.15)   # stop before the next announcement
    # second pass on the trimmed clip to confirm
    W2 = tr(ns, ne); t2 = [n(w[2]).strip('،,.؛:!؟?') for w in W2]
    a2 = [parse([w[2] for w in W2[j+1:j+8]])[0] for j, t in enumerate(t2) if ANN(t) and t != 'سوره']
    hafs = any(t in ('حفص', 'حفظ', 'حفس', 'وحفص') for t in t2); shu = any('شعب' in t for t in t2)
    joined = ''.join(sk(t) for t in t2)
    word_ok = all(any(difflib.SequenceMatcher(None, x, joined[k:k+len(x)]).ratio() >= 0.75 for k in range(max(1, len(joined)-len(x)+1))) for x in sks) if sks else True
    flags = []
    if not a2 or a2[0] not in ays: flags.append('start')
    if len(a2) > 1 or any(t == 'سوره' for t in t2[1:]): flags.append('spill')
    if not hafs: flags.append('nohafs')
    if not shu: flags.append('noshuba')
    if not word_ok: flags.append('word')
    lastw = W2[-1][2] if W2 else ''
    out.write(json.dumps({'i': i, 's': round(ns, 2), 'e': round(ne, 2), 'f': flags, 't': ' '.join(w[2] for w in W2)}, ensure_ascii=False) + '\n'); out.flush()
    print(i, round(ns, 1), round(ne, 1), flags, flush=True)
out.close(); print('DONE', flush=True)
