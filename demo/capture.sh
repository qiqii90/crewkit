#!/usr/bin/env bash
# Capture a REAL terminal session for the demo video.
# Every command below is executed for real; its literal output lands in
# demo/transcript.txt. Run from the repo root.
set -u
cd "$(dirname "$0")/.."
OUT=demo/transcript.txt
: > "$OUT"

run() {
  echo "\$ $*" >> "$OUT"
  "$@" >> "$OUT" 2>&1
  echo "" >> "$OUT"
}

run python3 -m unittest discover -s tests
run python3 -m crewkit plan apps/reposentry
run python3 -m crewkit run apps/reposentry --target .
echo "\$ cat apps/reposentry/runs/latest/REPORT.md" >> "$OUT"
cat apps/reposentry/runs/latest/REPORT.md >> "$OUT"
echo "captured: $(wc -l < "$OUT") lines"
