#!/usr/bin/env bash
# Runs the automated checks. Usage: tests/run.sh [name ...]   Needs `godot` 4.8 on the PATH.
cd "$(dirname "$0")/.." || exit 2
export GAME_TEST=1
names=("$@"); [ ${#names[@]} -eq 0 ] && names=(test_logic test_level test_pell test_play test_scenes)
tmp=$(mktemp -d); pids=()
for n in "${names[@]}"; do
  ( timeout "${LIMIT:-110}" godot --headless --path . --fixed-fps 60 "res://tests/$n.tscn" > "$tmp/$n" 2>&1; echo "exit $?" >> "$tmp/$n" ) &
done
wait; bad=0
for n in "${names[@]}"; do
  grep -E "^Results|^FAIL|SCRIPT ERROR|^ERROR: [^0-9P]" -A6 "$tmp/$n" | grep -vE "resource.cpp|^--|^WARNING" | head -"${LINES_MAX:-40}"
  if ! grep -q "^Results:" "$tmp/$n" || ! grep -q "^exit 0" "$tmp/$n" || grep -q "SCRIPT ERROR" "$tmp/$n"; then echo "FAILED $n"; bad=1; fi
done
exit $bad
