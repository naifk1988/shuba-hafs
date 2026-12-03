import json, sys, urllib.request, os, av, numpy as np
from faster_whisper import WhisperModel
part, nparts, sha = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
m = WhisperModel("deepdml/faster-whisper-large-v3-turbo-ct2", device="cpu", compute_type="int8")
out = open(f'clips_{part}.jsonl', 'w')
for i in range(part, 593, nparts):
    url = f'https://raw.githubusercontent.com/naifk1988/shuba-hafs/{sha}/audio/c/{i}.m4a'
    fn = f'c{i}.m4a'; urllib.request.urlretrieve(url, fn)
    c = av.open(fn); rs = av.AudioResampler(format="s16", layout="mono", rate=16000); buf = []
    for fr in c.decode(audio=0):
        for f2 in rs.resample(fr): buf.append(f2.to_ndarray().reshape(-1))
    for f2 in rs.resample(None): buf.append(f2.to_ndarray().reshape(-1))
    c.close(); a = np.concatenate(buf).astype(np.float32) / 32768.0
    segs, info = m.transcribe(a, language="ar", beam_size=5, vad_filter=False, condition_on_previous_text=False,
                              word_timestamps=True, initial_prompt="الآية. حفص. شعبة.")
    w = [[round(x.start, 2), round(x.end, 2), x.word.strip()] for s in segs for x in (s.words or [])]
    out.write(json.dumps({'i': i, 'dur': round(info.duration, 2), 'clip': w}, ensure_ascii=False) + '\n'); out.flush()
    os.remove(fn); print(i, ' '.join(x[2] for x in w)[:80], flush=True)
