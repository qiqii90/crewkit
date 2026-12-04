#!/usr/bin/env bash
# Capture a REAL terminal session for the demo video.
# Every command below is executed for real; its literal output lands in
# demo/transcript.txt. CREWKIT_FORCE_COLOR makes the CLI emit its
# ANSI colours into the capture exactly as a terminal would show
# them; demo/make_demo.py reads those codes when rendering.
# Run from the repo root.
set -u
cd "$(dirname "$0")/.."
OUT=demo/transcript.txt
: > "$OUT"
export CREWKIT_FORCE_COLOR=1

run() {
  echo "\$ $*" >> "$OUT"
  "$@" >> "$OUT" 2>&1
  echo "" >> "$OUT"
}

run python3 -m unittest discover -s tests
run python3 -m crewkit run apps/reposentry --target .
run python3 -m crewkit run apps/quizcrew --target README.md
echo "\$ head -14 apps/quizcrew/runs/latest/QUIZ.md" >> "$OUT"
head -14 apps/quizcrew/runs/latest/QUIZ.md >> "$OUT"
echo "" >> "$OUT"
# Show real questions and the answer key, not just the summary card:
# the first three multiple-choice questions, then the first answers.
echo "\$ sed -n '/### Multiple choice/,/### Fill in/p' apps/quizcrew/runs/latest/QUIZ.md | head -16" >> "$OUT"
sed -n '/### Multiple choice/,/### Fill in/p' apps/quizcrew/runs/latest/QUIZ.md | head -16 >> "$OUT"
echo "" >> "$OUT"
echo "\$ sed -n '/## Answer key/,\$p' apps/quizcrew/runs/latest/QUIZ.md | head -5" >> "$OUT"
sed -n '/## Answer key/,$p' apps/quizcrew/runs/latest/QUIZ.md | head -5 >> "$OUT"
echo "" >> "$OUT"

# The tamper moment: this command is EXPECTED to fail — the checker
# catching fabricated output is the point of the demo.
echo "\$ python3 -m crewkit run apps/quizcrew --target README.md --simulate-tamper" >> "$OUT"
python3 -m crewkit run apps/quizcrew --target README.md --simulate-tamper >> "$OUT" 2>&1
echo "(exit code: $?)" >> "$OUT"
echo "" >> "$OUT"

# Leave a passing run as the app's latest state after the demo's
# deliberate failure.
python3 -m crewkit run apps/quizcrew --target README.md > /dev/null 2>&1
echo "captured: $(wc -l < "$OUT") lines"
