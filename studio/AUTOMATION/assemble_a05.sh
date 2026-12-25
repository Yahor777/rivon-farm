#!/bin/bash
# RVN-0005 assembly: 7 farm shots A05_1 A05_3 A05_4 A05_5 A05_6A A05_6 A05_7 (branches studio-out/RVN-0005-<shot><SUF>)
# -> one shot.mp4 (hard cuts) -> Remotion RVN0005 (captions, logo A) + mix (voice v3 placed, garden bed ducked, foley, S1 -4 dB)
# 8 farm shots since review r1 (S4 split into A05_4 + A05_4B); total 774 f = 25.8 s, logo f709
# usage: assemble_a05.sh WORKDIR [SUF]   SUF "p" = 540 preview runs, "" = final 1080 runs
set -e
W=${1:-/home/claude/a05final}; SUF=${2:-}; R=/home/claude/rivon-farm; RM=$R/studio/MOTION_LIBRARY/remotion; A=$R/studio/AUTOMATION/audio
P5=$R/studio/IN_PRODUCTION/RVN-0005
mkdir -p $W && cd $R
LIST=""
for s in A05_1 A05_3 A05_4 A05_4B A05_5 A05_6A A05_6 A05_7; do
  B=RVN-0005-${s}${SUF}
  if [ ! -f $W/$s.mp4 ]; then
    if git fetch -q --depth 1 origin studio-out/$B 2>/dev/null; then git show FETCH_HEAD:shot.mp4 > $W/$s.mp4
    else ID=$(gh api repos/Yahor777/rivon-farm/releases/tags/studio-$B --jq '.assets[] | select(.name=="shot.mp4") | .id'); gh api -H "Accept: application/octet-stream" repos/Yahor777/rivon-farm/releases/assets/$ID > $W/$s.mp4; fi
  fi
  echo "file '$W/$s.mp4'" >> $W/list.tmp
done
mv $W/list.tmp $W/list.txt
ffmpeg -v error -y -f concat -safe 0 -i $W/list.txt -vf "scale=1080:1920:flags=lanczos,fps=30,format=yuv420p" -c:v libx264 -preset veryfast -crf 14 -an $W/shot.mp4
ffprobe -v error -count_frames -select_streams v -show_entries stream=nb_read_frames -of csv=p=0 $W/shot.mp4
# sound (measurements only - not judged by ear)
python3 $P5/audio/place_voice.py > /dev/null
# voice: static gain to -16 LUFS (no dynamic loudnorm, rivon_voice.json) + a safety limiter without make-up gain (review r1 P2-5)
ffmpeg -v error -y -i $P5/audio/voice_v3_placed.wav -af "highpass=f=70" -ar 48000 $W/voice_hp.wav
G=$(python3 -c "
import soundfile as sf, pyloudnorm as pl
x,sr=sf.read('$W/voice_hp.wav'); print(round(-16.0 - pl.Meter(sr).integrated_loudness(x), 2))")
ffmpeg -v error -y -i $W/voice_hp.wav -af "volume=${G}dB,alimiter=limit=0.79:level=disabled" -ar 48000 $W/voice.wav
python3 $A/foley_a05.py --out $W/foley.wav --dur 25.8
python3 $A/ambience_bed.py --moodist /home/claude/moodist --dur 25.8 --out $W/amb.wav --seed 21 --birds-db -21 --wind-db -27
python3 $A/duck_bed.py $W/amb.wav $W/voice.wav $W/amb_d.wav 9
python3 -c "
import soundfile as sf, numpy as np
a,sr=sf.read('$W/amb_d.wav'); f,_=sf.read('$W/foley.wav'); n=min(len(a),len(f)); sf.write('$W/bed.wav',(a[:n]+f[:n]).astype(np.float32),sr)"
ffmpeg -v error -y -i $R/studio/AUDIO_LIBRARY/signature/S1_stal_i_drewno.wav -af volume=-4dB $W/s1_m4.wav
python3 $A/build_mix.py --voice $W/voice.wav --signature $W/s1_m4.wav --sig-at 23.81 --dur 25.8 --sfx $W/bed.wav --sfx-db -3 --tp -2.0 --out $W/mix.wav
mkdir -p $RM/public/rvn0005 $RM/public/rvn0001 $RM/public/rvn0013
[ -f $RM/public/rvn0001/timing.json ] || echo '{"cuts":{"A":0,"B":1,"C":2,"D":3,"E":4,"F":5,"G":6},"voice_end":8,"captions":[]}' > $RM/public/rvn0001/timing.json
[ -f $RM/public/rvn0001/tags_F.json ] || echo '{"press":[[0,0]],"dip":[[0,0]]}' > $RM/public/rvn0001/tags_F.json
[ -f $RM/public/rvn0013/tags.json ] || cp $R/studio/IN_PRODUCTION/RVN-0013/tags.json $RM/public/rvn0013/
cp $W/shot.mp4 $W/mix.wav $RM/public/rvn0005/
cd $RM; [ -d node_modules ] || npm ci --no-audit --no-fund
npx remotion render RVN0005 $W/raw.mp4 --concurrency=1 --crf=17 --audio-bitrate=192k --codec=h264
ffmpeg -v error -y -i $W/raw.mp4 -i $W/mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -t 25.8 \
  -bsf:v h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1:level=4.2 -movflags +faststart $W/RVN-0005.mp4
ffprobe -v error -select_streams v -show_entries stream=width,height,nb_frames,level -of csv $W/RVN-0005.mp4
ffmpeg -hide_banner -i $W/RVN-0005.mp4 -af ebur128=peak=true -f null - 2>&1 | grep -E "^\s+I:|^\s+Peak:" | tail -2
