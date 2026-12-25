#!/bin/bash
# RVN-0004 final assembly: farm shots X04 (after) + X04B (before) -> Remotion (wipe, captions, logo) + stored mix -> MP4
# usage: assemble_x04.sh WORKDIR   (needs studio-out/RVN-0004-X04 and studio-out/RVN-0004-X04B on origin)
set -e
W=${1:-/home/claude/x04final}; R=/home/claude/rivon-farm; RM=$R/studio/MOTION_LIBRARY/remotion; mkdir -p $W && cd $R
for n in X04 X04B; do git fetch -q --depth 1 origin studio-out/RVN-0004-${n}v2; mkdir -p $W/$n; git archive FETCH_HEAD | tar -x -C $W/$n; done
P=$RM/public; mkdir -p $P/rvn0004 $P/rvn0001 $P/rvn0013
[ -f $P/rvn0001/timing.json ] || echo '{"cuts":{"A":0,"B":1,"C":2,"D":3,"E":4,"F":5,"G":6},"voice_end":8,"captions":[]}' > $P/rvn0001/timing.json
[ -f $P/rvn0001/tags_F.json ] || echo '{"press":[[0,0]],"dip":[[0,0]]}' > $P/rvn0001/tags_F.json
[ -f $P/rvn0013/tags.json ] || cp $R/studio/IN_PRODUCTION/RVN-0013/tags.json $P/rvn0013/
cp $W/X04/shot.mp4 $P/rvn0004/shot.mp4; cp $W/X04B/shot.mp4 $P/rvn0004/before.mp4; cp $R/studio/IN_PRODUCTION/RVN-0004/audio/mix.wav $P/rvn0004/mix.wav
cd $RM && [ -d node_modules ] || npm ci --no-audit --no-fund
npx remotion render RVN0004 $W/raw.mp4 --concurrency=1 --crf=17 --audio-bitrate=192k --codec=h264
ffmpeg -v error -y -i $W/raw.mp4 -c copy -bsf:v h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1 -movflags +faststart $W/RVN-0004.mp4
ffmpeg -hide_banner -i $W/RVN-0004.mp4 -af ebur128=peak=true -f null - 2>&1 | grep -E "^\s+I:|^\s+Peak:" | tail -2
