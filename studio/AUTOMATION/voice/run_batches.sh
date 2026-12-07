#!/bin/bash
# run_batches.sh jobs.json [per_process]  — VoxCPM2 leaks memory across generate() calls on CPU, so restart every N jobs
J=$1; N=${2:-2}
n=$(python3 -c "import json;print(len(json.load(open('$J'))))")
for ((i=0;i<n;i+=N)); do
  python3 -c "import json;j=json.load(open('$J'));json.dump(j[$i:$i+$N],open('/tmp/_b.json','w'),ensure_ascii=False)"
  todo=$(python3 -c "import json,os;print(sum(not os.path.exists(x['out']) for x in json.load(open('/tmp/_b.json'))))")
  [ "$todo" = "0" ] && continue
  MALLOC_ARENA_MAX=2 /home/claude/tts-venv/bin/python vx_gen.py /tmp/_b.json 2>/dev/null | grep '^{' || echo "batch $i failed"
done
