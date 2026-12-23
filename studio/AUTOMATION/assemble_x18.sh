#!/bin/bash
# RVN-0018 final assembly: farm shot -> Remotion (label + logo) + foley mix -> MP4 (H.264 CRF 17, AAC 192k, -14 LUFS)
set -e
W=${1:-/home/claude/x18final}; R=/home/claude/rivon-farm; RM=$R/studio/MOTION_LIBRARY/remotion
# round 3: frames 1-399 from X18v2 + re-rendered tail 400-495 (X18v3t: real lawn under the table)
mkdir -p $W/v2 $W/v3t && cd $R && git fetch -q --depth 1 origin studio-out/RVN-0018-X18v2 && git archive FETCH_HEAD | tar -x -C $W/v2
git fetch -q --depth 1 origin studio-out/RVN-0018-X18v3t && git archive FETCH_HEAD | tar -x -C $W/v3t
ffmpeg -v error -y -i $W/v2/shot.mp4 -i $W/v3t/shot.mp4 -filter_complex "[0:v]trim=end_frame=399,setpts=PTS-STARTPTS[a];[1:v]setpts=PTS-STARTPTS[b];[a][b]concat=n=2:v=1[v]" \
  -map "[v]" -r 30 -c:v libx264 -preset slow -crf 12 -pix_fmt yuv420p $W/shot.mp4
[ "$(ffprobe -v error -count_frames -select_streams v -show_entries stream=nb_read_frames -of csv=p=0 $W/shot.mp4)" = 495 ] || { echo "splice: wrong frame count"; exit 1; }
cd $R/studio/AUTOMATION/audio
# REWORK (QA r3 89): stem mix - the seat knock and S1 go in after the bed's loudness/limiter stage
python3 foley_x18.py --moodist /home/claude/moodist --sfx $R/videos/weekly/sfx --out $W/bed.wav --stems --hit-drive 4 --click-db 0
python3 mix_stems.py --bed $W/bed_bed.wav --hit $W/bed_hit.wav --signature ../../AUDIO_LIBRARY/signature/S1_stal_i_drewno.wav --sig-at 14.73 --dur 16.5 --tp -2.0 --hit-peak -2.4 --out $W/mix.wav
mkdir -p $RM/public/rvn0018 $RM/public/rvn0001 $RM/public/rvn0013
[ -f $RM/public/rvn0001/timing.json ] || echo '{"cuts":{"A":0,"B":1,"C":2,"D":3,"E":4,"F":5,"G":6},"voice_end":8,"captions":[]}' > $RM/public/rvn0001/timing.json
[ -f $RM/public/rvn0001/tags_F.json ] || echo '{"press":[[0,0]],"dip":[[0,0]]}' > $RM/public/rvn0001/tags_F.json
[ -f $RM/public/rvn0013/tags.json ] || cp $R/studio/IN_PRODUCTION/RVN-0013/tags.json $RM/public/rvn0013/
cp $W/shot.mp4 $W/mix.wav $RM/public/rvn0018/
cd $RM && npx remotion render RVN0018 $W/RVN-0018_raw.mp4 --concurrency=1 --crf=17 --audio-bitrate=192k --codec=h264
ffmpeg -v error -y -i $W/RVN-0018_raw.mp4 -c copy -bsf:v h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1 -movflags +faststart $W/RVN-0018.mp4
