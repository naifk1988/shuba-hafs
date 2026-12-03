import json, sys, av, numpy as np
from faster_whisper import WhisperModel
part, nparts = int(sys.argv[1]), int(sys.argv[2])
R = json.load(open('tools/ci_rows.json'))
keys = sorted(R, key=int)[part::nparts]
c = av.open('a.m4a'); rs = av.AudioResampler(format="s16", layout="mono", rate=16000); buf = []
for fr in c.decode(audio=0):
    for f2 in rs.resample(fr): buf.append(f2.to_ndarray().reshape(-1))
a = np.concatenate(buf).astype(np.float32) / 32768.0
m = WhisperModel("deepdml/faster-whisper-large-v3-turbo-ct2", device="cpu", compute_type="int8")
def tr(s, e):
    segs, _ = m.transcribe(a[max(0,int(s*16000)):int(e*16000)], language="ar", beam_size=5, vad_filter=False,
                           condition_on_previous_text=False, word_timestamps=True, initial_prompt="الآية. حفص. شعبة.")
    return [[round(s + w.start, 2), round(s + w.end, 2), w.word.strip()] for x in segs for w in (x.words or [])]
out = open(f'out_{part}.jsonl', 'w')
for k in keys:
    s, e = R[k]
    clip = tr(s, e)
    head = tr(s - 2.5, s + 0.3)   # what comes right before the clip
    tail = tr(e - 0.3, e + 3.0)   # what comes right after the clip
    out.write(json.dumps({'i': int(k), 's': s, 'e': e, 'clip': clip, 'before': head, 'after': tail}, ensure_ascii=False) + '\n'); out.flush()
    print(k, ' '.join(w[2] for w in clip)[:80], flush=True)
