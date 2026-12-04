import json, sys, os, glob, av, numpy as np
from faster_whisper import WhisperModel
part, nparts = int(sys.argv[1]), int(sys.argv[2])
fs = sorted(glob.glob('tools/w/*.m4a'))[part::nparts]
m = WhisperModel("deepdml/faster-whisper-large-v3-turbo-ct2", device="cpu", compute_type="int8")
out = open(f'w_{part}.jsonl', 'w')
for fn in fs:
    c = av.open(fn); rs = av.AudioResampler(format="s16", layout="mono", rate=16000); buf = []
    for fr in c.decode(audio=0):
        for f2 in rs.resample(fr): buf.append(f2.to_ndarray().reshape(-1))
    for f2 in rs.resample(None): buf.append(f2.to_ndarray().reshape(-1))
    c.close(); a = np.concatenate(buf).astype(np.float32) / 32768.0
    a = np.concatenate([np.zeros(8000, np.float32), a, np.zeros(8000, np.float32)])
    segs, _ = m.transcribe(a, language="ar", beam_size=5, vad_filter=False, condition_on_previous_text=False, word_timestamps=True)
    w = [[round(x.start, 2), round(x.end, 2), x.word.strip()] for sg in segs for x in (sg.words or [])]
    out.write(json.dumps({'k': os.path.basename(fn)[:-4], 'w': w}, ensure_ascii=False) + '\n'); out.flush()
