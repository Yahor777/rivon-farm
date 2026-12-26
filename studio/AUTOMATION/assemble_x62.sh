#!/bin/bash
# RVN-0062 final assembly: farm shot studio-out/RVN-0062-X62 with f337-372 replaced from studio-out/RVN-0062-X62fix
# (final QA r1 P0: shift_y jump), then the generic Remotion step of assemble_one.sh on the spliced shot.
set -e
W=${1:-/home/claude/final_RVN-0062}; R=/home/claude/rivon-farm; RM=$R/studio/MOTION_LIBRARY/remotion; P=$RM/public
mkdir -p $W/orig $W/fix; cd $R
git fetch -q --depth 1 origin studio-out/RVN-0062-X62 && git archive FETCH_HEAD | tar -x -C $W/orig
git fetch -q --depth 1 origin studio-out/RVN-0062-X62fix2 && git archive FETCH_HEAD | tar -x -C $W/fix
ffprobe -v error -select_streams v -show_entries stream=nb_frames -of csv $W/fix/shot.mp4
ffmpeg -v error -y -i $W/orig/shot.mp4 -i $W/fix/shot.mp4 -filter_complex \
 "[0:v]trim=start_frame=0:end_frame=336,setpts=PTS-STARTPTS[a];[1:v]setpts=PTS-STARTPTS[b];[0:v]trim=start_frame=372:end_frame=480,setpts=PTS-STARTPTS[c];[a][b][c]concat=n=3:v=1[v]" \
 -map "[v]" -c:v libx264 -crf 14 -preset medium -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 $W/shot.mp4
ffprobe -v error -select_streams v -show_entries stream=nb_frames -of csv $W/shot.mp4
mkdir -p $P/rvn0062 $P/rvn0001 $P/rvn0013
[ -f $P/rvn0001/timing.json ] || echo '{"cuts":{"A":0,"B":1,"C":2,"D":3,"E":4,"F":5,"G":6},"voice_end":8,"captions":[]}' > $P/rvn0001/timing.json
[ -f $P/rvn0001/tags_F.json ] || echo '{"press":[[0,0]],"dip":[[0,0]]}' > $P/rvn0001/tags_F.json
[ -f $P/rvn0013/tags.json ] || cp $R/studio/IN_PRODUCTION/RVN-0013/tags.json $P/rvn0013/
cp $W/shot.mp4 $P/rvn0062/shot.mp4; cp $R/studio/IN_PRODUCTION/RVN-0062/audio/mix.wav $P/rvn0062/mix.wav
cd $RM; [ -d node_modules ] || npm ci --no-audit --no-fund
npx remotion render RVN0062 $W/raw.mp4 --concurrency=1 --crf=17 --audio-bitrate=192k --codec=h264
ffmpeg -v error -y -i $W/raw.mp4 -c copy -bsf:v h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1:level=4.2 -movflags +faststart $W/RVN-0062.mp4
ffprobe -v error -select_streams v -show_entries stream=width,height,nb_frames -of csv $W/RVN-0062.mp4
ffmpeg -hide_banner -i $W/RVN-0062.mp4 -af ebur128=peak=true -f null - 2>&1 | grep -E "^\s+I:|^\s+Peak:" | tail -2
