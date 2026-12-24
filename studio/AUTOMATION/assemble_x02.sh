#!/bin/bash
# RVN-0002 final assembly: farm shot -> Remotion (logo only) + foley stems (ambience/friction/whooshes | impacts) + S1 -> MP4 (H.264 CRF 17, AAC 192k, -14 LUFS)
# usage: assemble_x06.sh WORKDIR [BRANCH]   (needs studio-out/<BRANCH> on origin, Moodist clone at /home/claude/moodist)
set -e
W=${1:-/home/claude/x02final}; BR=${2:-RVN-0002-X02}; R=/home/claude/rivon-farm; RM=$R/studio/MOTION_LIBRARY/remotion
mkdir -p $W && cd $R && git fetch -q --depth 1 origin studio-out/$BR && git archive FETCH_HEAD | tar -x -C $W
cd $R/studio/AUTOMATION/audio
python3 foley_x02.py --moodist /home/claude/moodist --sfx $R/videos/weekly/sfx --out $W/bed.wav --dur 15.0
# static-gain stem mix (RVN-0008/0018 lesson): bed normalised + limited alone, impacts and S1 added after at fixed peaks
python3 mix_stems.py --bed $W/bed_bed.wav --hit $W/bed_hit.wav --signature ../../AUDIO_LIBRARY/signature/S1_stal_i_drewno.wav --sig-at 13.24 --dur 15.0 --tp -2.0 --hit-peak -3.0 --sig-peak -4.5 --out $W/mix.wav
mkdir -p $RM/public/rvn0002 $RM/public/rvn0016 $RM/public/rvn0008 $RM/public/rvn0018 $RM/public/rvn0001 $RM/public/rvn0013
[ -f $RM/public/rvn0001/timing.json ] || echo '{"cuts":{"A":0,"B":1,"C":2,"D":3,"E":4,"F":5,"G":6},"voice_end":8,"captions":[]}' > $RM/public/rvn0001/timing.json
[ -f $RM/public/rvn0001/tags_F.json ] || echo '{"press":[[0,0]],"dip":[[0,0]]}' > $RM/public/rvn0001/tags_F.json
[ -f $RM/public/rvn0013/tags.json ] || cp $R/studio/IN_PRODUCTION/RVN-0013/tags.json $RM/public/rvn0013/
cp $W/shot.mp4 $W/mix.wav $RM/public/rvn0002/
cd $RM && npx remotion render RVN0002 $W/RVN-0002_raw.mp4 --concurrency=1 --crf=17 --audio-bitrate=192k --codec=h264
ffmpeg -v error -y -i $W/RVN-0002_raw.mp4 -c copy -bsf:v h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1 -movflags +faststart $W/RVN-0002.mp4
