#!/bin/bash
# deliver.sh ID "Title" FINALDIR  -> studio/READY/ID (light files) + orphan branch ready/ID (all files incl. mp4)
set -e
ID=$1; T=$2; FD=$3; R=/home/claude/rivon-farm; P=$R/studio/IN_PRODUCTION/$ID; RD=$R/studio/READY/$ID
mkdir -p $RD
cp $P/package_draft/post.md $P/package_draft/sources.md $P/package_draft/captions.srt $P/package_draft/package.json $RD/
cp $P/qa_report.md $RD/qa_report.md
cp $FD/cover.jpg $RD/cover.jpg
W=/home/claude/ready_$ID; rm -rf $W; mkdir -p $W; cd $W; git init -q; git checkout -q --orphan ready/$ID
cp $RD/* .; cp "$FD/$ID.mp4" "$ID $T.mp4"
git add -A; git -c user.name="Claude" -c user.email="noreply@anthropic.com" commit -q -m "$ID READY: $T"
git remote add origin $(git -C $R remote get-url origin)
timeout 300 git push -q -f origin ready/$ID
ls -la $W
