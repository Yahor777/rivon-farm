#!/bin/bash
# RVN-0013 final assembly: farm shot -> Remotion (labels, names, logo) + mix -> MP4 (H.264 CRF 17, AAC 192k, -14 LUFS)
# usage: assemble_x13.sh WORKDIR   (needs studio-out/RVN-0013-X13v3 on origin, Moodist clone at /home/claude/moodist)
set -e
W=${1:-/home/claude/x13final}; R=/home/claude/rivon-farm; RM=$R/studio/MOTION_LIBRARY/remotion
mkdir -p $W && cd $R && git fetch -q --depth 1 origin studio-out/RVN-0013-X13v3 && git archive FETCH_HEAD | tar -x -C $W
ffprobe -v error -show_entries stream=width,height,nb_frames -of csv=p=0 $W/shot.mp4
cd $R/studio/AUTOMATION/audio
python3 ambience_bed.py --moodist /home/claude/moodist --dur 20.67 --out $W/bed.wav --whoosh 0.0:2.0 --whoosh 5.4:8.0 --whoosh 14.9:17.8
ffmpeg -v error -y -f lavfi -i anullsrc=r=48000:cl=stereo -t 20.67 $W/silence.wav
python3 build_mix.py --voice $W/silence.wav --sfx $W/bed.wav --sfx-db 0 --signature ../../AUDIO_LIBRARY/signature/S1_stal_i_drewno.wav --sig-at 19.07 --dur 20.67 --tp -2.0 --out $W/mix.wav
mkdir -p $RM/public/rvn0013 $RM/public/rvn0001
[ -f $RM/public/rvn0001/timing.json ] || echo '{"cuts":{"A":0,"B":1,"C":2,"D":3,"E":4,"F":5,"G":6},"voice_end":8,"captions":[]}' > $RM/public/rvn0001/timing.json
[ -f $RM/public/rvn0001/tags_F.json ] || echo '{"press":[[0,0]],"dip":[[0,0]]}' > $RM/public/rvn0001/tags_F.json
mkdir -p $RM/public/rvn0018 && [ -f $RM/public/rvn0018/shot.mp4 ] || { touch $RM/public/rvn0018/shot.mp4 $RM/public/rvn0018/mix.wav; }
cp $W/shot.mp4 $W/mix.wav $R/studio/IN_PRODUCTION/RVN-0013/tags.json $RM/public/rvn0013/
cd $RM && npx remotion render RVN0013 $W/RVN-0013_raw.mp4 --concurrency=1 --crf=17 --audio-bitrate=192k --codec=h264
ffmpeg -v error -y -i $W/RVN-0013_raw.mp4 -c copy -bsf:v h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1 -movflags +faststart $W/RVN-0013.mp4   # bt709 tags
ffmpeg -v error -y -i $W/RVN-0013.mp4 -af ebur128=peak=true -f null - 2>&1 | tail -12
