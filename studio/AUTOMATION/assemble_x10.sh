#!/bin/bash
# RVN-0010 final assembly: farm shot -> Remotion (captions + logo) + stored mix (voice v3 + evening bed + S1) -> MP4 (H.264 CRF 17, AAC 192k)
# usage: assemble_x10.sh WORKDIR [BRANCH]   (needs studio-out/<BRANCH> on origin; mix.wav from IN_PRODUCTION/RVN-0010/audio, -14.0 LUFS)
set -e
W=${1:-/home/claude/x10final}; BR=${2:-RVN-0010-X10}; R=/home/claude/rivon-farm; RM=$R/studio/MOTION_LIBRARY/remotion
mkdir -p $W && cd $R && git fetch -q --depth 1 origin studio-out/$BR && git archive FETCH_HEAD | tar -x -C $W
cp $R/studio/IN_PRODUCTION/RVN-0010/audio/mix.wav $W/mix.wav
mkdir -p $RM/public/rvn0010 $RM/public/rvn0002 $RM/public/rvn0016 $RM/public/rvn0008 $RM/public/rvn0018 $RM/public/rvn0001 $RM/public/rvn0013 $RM/public/rvn0006
[ -f $RM/public/rvn0001/timing.json ] || echo '{"cuts":{"A":0,"B":1,"C":2,"D":3,"E":4,"F":5,"G":6},"voice_end":8,"captions":[]}' > $RM/public/rvn0001/timing.json
[ -f $RM/public/rvn0001/tags_F.json ] || echo '{"press":[[0,0]],"dip":[[0,0]]}' > $RM/public/rvn0001/tags_F.json
[ -f $RM/public/rvn0013/tags.json ] || cp $R/studio/IN_PRODUCTION/RVN-0013/tags.json $RM/public/rvn0013/
cp $W/shot.mp4 $W/mix.wav $RM/public/rvn0010/
cd $RM && [ -d node_modules ] || npm ci --no-audit --no-fund
npx remotion render RVN0010 $W/RVN-0010_raw.mp4 --concurrency=1 --crf=17 --audio-bitrate=192k --codec=h264
ffmpeg -v error -y -i $W/RVN-0010_raw.mp4 -c copy -bsf:v h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1 -movflags +faststart $W/RVN-0010.mp4
ffmpeg -hide_banner -i $W/RVN-0010.mp4 -af ebur128=peak=true -f null - 2>&1 | grep -E "^\s+I:|^\s+Peak:" | tail -2
