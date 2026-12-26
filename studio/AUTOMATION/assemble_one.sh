#!/bin/bash
# Generic final assembly for a one-shot video: studio-out/<BRANCH> + stored mix -> Remotion (captions + logo) -> MP4 bt709
# usage: assemble_one.sh RVN-0007 RVN-0007-X07 [WORKDIR]    (composition RVN0007, public/rvn0007, mix in IN_PRODUCTION/RVN-0007/audio/mix.wav)
set -e
ID=$1; BR=$2; W=${3:-/home/claude/final_$ID}; C=${ID/-/}; L=$(echo $C | tr A-Z a-z); R=/home/claude/rivon-farm; RM=$R/studio/MOTION_LIBRARY/remotion; P=$RM/public
mkdir -p $W $P/$L $P/rvn0001 $P/rvn0013; cd $R; git fetch -q --depth 1 origin studio-out/$BR; git archive FETCH_HEAD | tar -x -C $W
[ -f $P/rvn0001/timing.json ] || echo '{"cuts":{"A":0,"B":1,"C":2,"D":3,"E":4,"F":5,"G":6},"voice_end":8,"captions":[]}' > $P/rvn0001/timing.json
[ -f $P/rvn0001/tags_F.json ] || echo '{"press":[[0,0]],"dip":[[0,0]]}' > $P/rvn0001/tags_F.json
[ -f $P/rvn0013/tags.json ] || cp $R/studio/IN_PRODUCTION/RVN-0013/tags.json $P/rvn0013/
cp $W/shot.mp4 $P/$L/shot.mp4; cp $R/studio/IN_PRODUCTION/$ID/audio/mix.wav $P/$L/mix.wav
cd $RM; [ -d node_modules ] || npm ci --no-audit --no-fund
npx remotion render $C $W/raw.mp4 --concurrency=1 --crf=17 --audio-bitrate=192k --codec=h264
ffmpeg -v error -y -i $W/raw.mp4 -c copy -bsf:v h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1:level=4.2 -movflags +faststart $W/$ID.mp4
ffprobe -v error -select_streams v -show_entries stream=width,height,nb_frames -of csv $W/$ID.mp4
ffmpeg -hide_banner -i $W/$ID.mp4 -af ebur128=peak=true -f null - 2>&1 | grep -E "^\s+I:|^\s+Peak:" | tail -2
