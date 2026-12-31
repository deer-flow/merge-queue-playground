#!/usr/bin/env bash
set -euo pipefail
cd "$GITHUB_WORKSPACE/history/backend"
export PYTHONPATH=. PYTHONIOENCODING=utf-8 PYTHONUTF8=1
args=()
case "$1" in
  focused) mapfile -t args < "$GITHUB_WORKSPACE/replay/focused.txt";;
  full) [[ "$2" =~ ^[1-4]$ ]]; args=(-m 'not live and not bundled_extension and not benchmark' --ignore=tests/blocking_io --splits 4 --group "$2" --splitting-algorithm least_duration --durations-path=.test_durations tests/);;
  *) exit 2;;
esac
start=$(date +%s)
set +e
uv run --no-sync python -m pytest -q --tb=short -o junit_logging=no --junitxml="$GITHUB_WORKSPACE/evidence/junit.xml" "${args[@]}"
result=$?
set -e
elapsed=$(($(date +%s)-start))
printf 'exit=%s\nelapsed_seconds=%s\n' "$result" "$elapsed" | tee "$GITHUB_WORKSPACE/evidence/result.txt"
exit "$result"
