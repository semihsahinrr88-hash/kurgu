set -e
cd ~/studio; E=v3/edit; export STUDIO_THEME=petrol
python3 kcap.py $E -o $E/kcap.mov --y 1490 --y-max 1490 --end 51.4 > /tmp/kcap2.log 2>&1
python3 v3/film.py render
ffmpeg -v error -y -i $E/stage1.mp4 -i $E/kcap.mov -i $E/base_t.mp4 -filter_complex "[1:v]setpts=PTS-STARTPTS,format=gbrap,split[k][s];[s]lutrgb=r=0:g=0:b=0,gblur=sigma=11,colorchannelmixer=aa=1.5[sh];[0:v][sh]overlay=0:0:eof_action=pass[x];[x][k]overlay=0:0:eof_action=pass,format=yuv420p[v];[2:a]apad=pad_dur=1.8[a]" -map "[v]" -map "[a]" -t 53.2 -c:v libx264 -preset medium -crf 17 -r 30 -c:a aac -b:a 256k $E/stage2.mp4
python3 v3/cues.py
python3 sfx.py mix $E/stage2.mp4 $E/sfx_cues.json $E/stage3.mp4 | tail -1
python3 -c "
import sys;sys.path.insert(0,'.');import render;from pathlib import Path
E=Path('$E');render.apply_loudnorm_two_pass(E/'stage3.mp4',E/'final_n.mp4')" 2>&1 | tail -2
ffmpeg -v error -y -i $E/final_n.mp4 -c:v copy -af "volume=1.2dB,alimiter=limit=0.66:level=false" -c:a aac -b:a 256k $E/final.mp4
ffmpeg -i $E/final.mp4 -af ebur128=peak=true -f null - 2>&1 | grep -E "I:|Peak:" | tail -2; echo FINDONE
