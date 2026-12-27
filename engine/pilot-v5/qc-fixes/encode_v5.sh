#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
python pilot_gate.py
python - <<'PY'
import json,math
from pathlib import Path
from PIL import Image
n=math.ceil(json.load(open('scenariusz-v5-timed.json'))['duration']*18)
for i in range(1,n+1):
 p=Path('rendered')/f'frame-{i:04d}.jpg'
 if not p.is_file():raise RuntimeError('missing real frame '+str(i))
 with Image.open(p) as im:im.verify()
print('All',n,'frames verified.')
PY
ffmpeg -v error -y -framerate 18 -i rendered/frame-%04d.jpg -i mix-v5.wav -vf "ass=napisy-v5.ass" -af "loudnorm=I=-16:LRA=7:TP=-1.5,apad=pad_dur=0.1" -c:v libx264 -preset fast -crf 18 -pix_fmt yuv420p -c:a aac -b:a 128k -movflags +faststart -frames:v 816 -shortest Bilet-w-jedna-strone-V5.mp4
ffprobe -v error -show_entries stream=codec_type,width,height,r_frame_rate,nb_frames -show_entries format=duration,size -of json Bilet-w-jedna-strone-V5.mp4 >technical-qc.json
