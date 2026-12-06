#!/usr/bin/env bash
set -euo pipefail
TASK_ROOT="${1:-benchmarks/click}"
OUT_ROOT="${2:-artifacts/harbor}"
mkdir -p "$OUT_ROOT"
for task in "$TASK_ROOT"/*; do
  [ -d "$task" ] || continue
  name="$(basename "$task")"
  echo "[ForgeBench] ${name}: baseline nop"
  harbor run -p "$task" -a nop -k 1 -o "$OUT_ROOT/nop/$name" --no-delete -y
  echo "[ForgeBench] ${name}: reference oracle"
  harbor run -p "$task" -a oracle -k 1 -o "$OUT_ROOT/oracle/$name" --no-delete -y
done
