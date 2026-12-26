#!/bin/bash
# 做一种语言的视频：make.sh 语言  → final/*.mp4
set -euo pipefail; cd "$(dirname "$0")"; export HYPERFRAMES_NO_TELEMETRY=1 DO_NOT_TRACK=1; mkdir -p final
for film in answer day; do
  v=$(python -c "from words import CAST; print(CAST['$1']['$film'])"); time python voice.py "$v" "$film"
done
python film.py "$1"
for film in answer day; do
  time npx hyperframes render "build/$1-$film" --output "final/$1-$film.mp4" --workers 1 --no-browser-gpu --strict --quiet
done
time python check.py "$1"
