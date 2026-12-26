#!/bin/bash
# 做一条视频：make.sh 语言 栏目  → final/语言-栏目.mp4；栏目是 answer（對答案）或 day（那一天）
set -euo pipefail; cd "$(dirname "$0")"; export HYPERFRAMES_NO_TELEMETRY=1 DO_NOT_TRACK=1; mkdir -p final
time python voice.py "$(python -c "from words import CAST; print(CAST['$1']['$2'])")" "$2"
python film.py "$1" "$2"
time npx hyperframes render "build/$1-$2" --output "final/$1-$2.mp4" --workers 1 --no-browser-gpu --strict --quiet
time python check.py "$1" "$2"
