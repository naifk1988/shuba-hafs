cd /vercel
python3 -m pip install --quiet --user faster-whisper > pip.log 2>&1
B=https://raw.githubusercontent.com/naifk1988/shuba-hafs
curl -sL -o a.m4a $B/main/audio/shuba-hafs.m4a
curl -sL -o khilaf.json $B/fd37f0b052f3dc1fb04eee34aeabddff52fe39c8/data/khilaf.json
for f in verify.py ordinal.py rows.txt; do curl -sL -o $f $B/8fa664f042911ce8368315a8944875be65c2569d/tools/$f; done
python3 verify.py $1 $2 > vlog.txt 2>&1
