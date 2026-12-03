import json, subprocess, os, urllib.request
T = json.load(open('tools/targets.json')); os.makedirs('ea', exist_ok=True); bad = []
for s, a in T:
    fn = f'{s:03d}{a:03d}.mp3'
    try:
        req = urllib.request.Request(f'https://everyayah.com/data/Hudhaify_128kbps/{fn}', headers={'User-Agent': 'Mozilla/5.0'})
        open('t.mp3', 'wb').write(urllib.request.urlopen(req, timeout=60).read())
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', 't.mp3', '-vn', '-ac', '1', '-ar', '44100', '-c:a', 'aac', '-b:a', '64k', '-movflags', '+faststart', f'ea/h_{s}_{a}.m4a'], check=True)
    except Exception as e: bad.append([s, a, str(e)])
json.dump(bad, open('ea/bad.json', 'w')); print(len(T), 'bad', len(bad))
