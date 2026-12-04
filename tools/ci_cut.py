import json, sys, subprocess, os, av, numpy as np, urllib.request
from faster_whisper import WhisperModel
part, nparts = int(sys.argv[1]), int(sys.argv[2])
B = json.load(open(sys.argv[3] if len(sys.argv) > 3 else 'tools/r3_bounds.json')); os.makedirs('cut/c', exist_ok=True)
sur = sorted({int(k.split('_')[0]) for k in B}); mine = sur[part::nparts]
m = WhisperModel("deepdml/faster-whisper-large-v3-turbo-ct2", device="cpu", compute_type="int8")
def load(fn):
    c = av.open(fn); rs = av.AudioResampler(format="s16", layout="mono", rate=16000); buf = []
    for fr in c.decode(audio=0):
        for f2 in rs.resample(fr): buf.append(f2.to_ndarray().reshape(-1))
    for f2 in rs.resample(None): buf.append(f2.to_ndarray().reshape(-1))
    c.close(); return np.concatenate(buf).astype(np.float32) / 32768.0
def tr(fn):
    segs, _ = m.transcribe(load(fn), language="ar", beam_size=5, vad_filter=False, condition_on_previous_text=False, word_timestamps=True)
    return [[round(x.start, 2), round(x.end, 2), x.word.strip()] for sg in segs for x in (sg.words or [])]
out = open(f'cut/v_{part}.jsonl', 'w')
for s in mine:
    s3 = f'{s:03d}'; src = f'src_{s3}.mp3'
    req = urllib.request.Request(f'https://cdn.mp3quran.net/audio/ali-hudhaifi/r3/{s3}.mp3', headers={'User-Agent': 'Mozilla/5.0'})
    open(src, 'wb').write(urllib.request.urlopen(req).read())
    for k, (t0, t1) in B.items():
        if int(k.split('_')[0]) != s: continue
        d = t1 - t0; fn = f'cut/c/s_{k}.m4a'
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-ss', str(t0), '-i', src, '-t', f'{d:.2f}', '-vn', '-ac', '1', '-ar', '44100', '-c:a', 'aac', '-b:a', '64k',
                        '-af', f'afade=t=in:d=0.03,afade=t=out:st={max(0, d-0.08):.2f}:d=0.08', '-movflags', '+faststart', fn], check=True)
        out.write(json.dumps({'k': 's_' + k, 'w': tr(fn)}, ensure_ascii=False) + '\n')
        hk = f'tools/ea/h_{k}.m4a'
        if len(sys.argv) < 4 and os.path.exists(hk): out.write(json.dumps({'k': 'h_' + k, 'w': tr(hk)}, ensure_ascii=False) + '\n')
        out.flush()
    os.remove(src); print(s, flush=True)
