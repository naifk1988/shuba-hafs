import json, sys, subprocess, os, av, numpy as np, urllib.request
sys.path.insert(0, 'tools'); os.chdir('.')
from faster_whisper import WhisperModel
import align as AL
rw, part, nparts = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
T = json.load(open('tools/targets.json')); V = AL.V
sur = sorted({s for s, _ in T} - {3})
size = {s: sum(len(v) for k, v in V.items() if k.split(':')[0] == str(s)) for s in sur}
bins = [[0, []] for _ in range(nparts)]
for s in sorted(sur, key=lambda x: -size[x]):
    b = min(bins, key=lambda x: x[0]); b[0] += size[s]; b[1].append(s)
mine = sorted(bins[part][1]); print('surahs', mine, flush=True)
os.makedirs('rec/c', exist_ok=True)
m = WhisperModel("deepdml/faster-whisper-large-v3-turbo-ct2", device="cpu", compute_type="int8")
for s in mine:
    s3 = f'{s:03d}'; src = f'src_{s3}.mp3'
    req = urllib.request.Request(f'https://cdn.mp3quran.net/audio/ali-hudhaifi/{rw}/{s3}.mp3', headers={'User-Agent': 'Mozilla/5.0'})
    open(src, 'wb').write(urllib.request.urlopen(req).read())
    c = av.open(src); rs = av.AudioResampler(format="s16", layout="mono", rate=16000); buf = []
    for fr in c.decode(audio=0):
        for f2 in rs.resample(fr): buf.append(f2.to_ndarray().reshape(-1))
    for f2 in rs.resample(None): buf.append(f2.to_ndarray().reshape(-1))
    c.close(); a = np.concatenate(buf).astype(np.float32) / 32768.0
    segs, info = m.transcribe(a, language="ar", beam_size=5, vad_filter=False, condition_on_previous_text=False, word_timestamps=True)
    w = [[round(x.start, 2), round(x.end, 2), x.word.strip()] for sg in segs for x in (sg.words or [])]
    json.dump({'rw': rw, 's': s, 'dur': round(info.duration, 2), 'w': w}, open(f'rec/{rw}_{s3}.json', 'w'), ensure_ascii=False)
    sil = subprocess.run(['ffmpeg', '-i', src, '-af', 'silencedetect=n=-40dB:d=0.25', '-f', 'null', '-'], capture_output=True, text=True).stderr
    open(f'rec/{rw}_{s3}_sil.txt', 'w').write('\n'.join(l for l in sil.splitlines() if 'silence_' in l))
    res, _ = AL.align(rw, s)
    for ss, ay in T:
        if ss != s or not res.get(ay): continue
        t0, t1 = res[ay]['t']; d = t1 - t0
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-ss', str(t0), '-i', src, '-t', f'{d:.2f}', '-vn', '-ac', '1', '-ar', '44100', '-c:a', 'aac', '-b:a', '64k',
                        '-af', f'afade=t=in:d=0.03,afade=t=out:st={max(0, d-0.08):.2f}:d=0.08', '-movflags', '+faststart', f'rec/c/{rw}_{s}_{ay}.m4a'], check=True)
    json.dump(res, open(f'rec/{rw}_{s3}_align.json', 'w'))
    os.remove(src); print(rw, s3, len(w), flush=True)
