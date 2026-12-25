#!/bin/bash
# RVN-0012 final assembly: farm shot X12 -> Remotion (logo only) + foley stems (lake ambience/friction/whooshes | impacts) + S1 -> MP4 (H.264 CRF 17, AAC 192k, -14 LUFS)
# usage: assemble_x12.sh WORKDIR [BRANCH]   (needs studio-out/<BRANCH> on origin, Moodist clone at /home/claude/moodist with nature+animals)
set -e
W=${1:-/home/claude/x12final}; BR=${2:-RVN-0012-X12}; R=/home/claude/rivon-farm; RM=$R/studio/MOTION_LIBRARY/remotion
mkdir -p $W && cd $R
if [ ! -f $W/shot.mp4 ]; then          # shot.mp4 > 100 MB cannot be pushed to studio-out (25.12): take it from the release studio-<BR>
  if git fetch -q --depth 1 origin studio-out/$BR 2>/dev/null; then git archive FETCH_HEAD | tar -x -C $W
  else A=$(gh api repos/Yahor777/rivon-farm/releases/tags/studio-$BR --jq '.assets[] | select(.name=="shot.mp4") | .id'); gh api -H "Accept: application/octet-stream" repos/Yahor777/rivon-farm/releases/assets/$A > $W/shot.mp4; fi
fi
cd $R/studio/AUTOMATION/audio
python3 foley_x12.py --moodist /home/claude/moodist --sfx $R/videos/weekly/sfx --out $W/bed.wav --dur 15.0
# dense saturated impacts: the TP limit after the sum costs ~1 LU -> aim at -12.6 to land at -14.0 with TP -2.5 (AAC adds ~0.1) (check ebur128)
python3 mix_stems.py --bed $W/bed_bed.wav --hit $W/bed_hit.wav --signature ../../AUDIO_LIBRARY/signature/S1_stal_i_drewno.wav --sig-at 13.51 --dur 15.0 --tp -2.5 --hit-peak -4.0 --sig-peak -5.4 --lufs -12.6 --out $W/mix.wav
mkdir -p $RM/public/rvn0012 $RM/public/rvn0001 $RM/public/rvn0013
[ -f $RM/public/rvn0001/timing.json ] || echo '{"cuts":{"A":0,"B":1,"C":2,"D":3,"E":4,"F":5,"G":6},"voice_end":8,"captions":[]}' > $RM/public/rvn0001/timing.json
[ -f $RM/public/rvn0001/tags_F.json ] || echo '{"press":[[0,0]],"dip":[[0,0]]}' > $RM/public/rvn0001/tags_F.json
[ -f $RM/public/rvn0013/tags.json ] || cp $R/studio/IN_PRODUCTION/RVN-0013/tags.json $RM/public/rvn0013/
cp $W/shot.mp4 $W/mix.wav $RM/public/rvn0012/
cd $RM; [ -d node_modules ] || npm ci --no-audit --no-fund
npx remotion render RVN0012 $W/RVN-0012_raw.mp4 --concurrency=1 --crf=17 --audio-bitrate=192k --codec=h264
ffmpeg -v error -y -i $W/RVN-0012_raw.mp4 -c copy -bsf:v h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1 -movflags +faststart $W/RVN-0012.mp4
ffprobe -v error -select_streams v -show_entries stream=width,height,nb_frames -of csv $W/RVN-0012.mp4
ffmpeg -hide_banner -i $W/RVN-0012.mp4 -af ebur128=peak=true -f null - 2>&1 | grep -E "^\s+I:|^\s+Peak:" | tail -2
