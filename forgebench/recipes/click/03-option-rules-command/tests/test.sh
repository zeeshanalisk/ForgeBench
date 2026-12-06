#!/usr/bin/env bash
set +e
cd /app/click || exit 2
export PYTHONPATH=/app/click/src
python -m pytest -q /tests/test_feature.py
feature_status=$?
python -m pytest -q /app/click/tests/test_basic.py /app/click/tests/test_commands.py /app/click/tests/test_types.py
regression_status=$?
mkdir -p /logs/verifier
if [ "$regression_status" -ne 0 ]; then
  reward="0.0"
elif [ "$feature_status" -eq 0 ]; then
  reward="1.0"
else
  reward="0.0"
fi
printf '%s\n' "$reward" > /logs/verifier/reward.txt
if [ "$feature_status" -ne 0 ] || [ "$regression_status" -ne 0 ]; then exit 1; fi
exit 0
