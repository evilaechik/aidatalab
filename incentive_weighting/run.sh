#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
INCENTIVE_PYTHON=${INCENTIVE_PYTHON:-/Users/shanelarkin/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python3}
export PYTHONPATH="$PWD/study_1/.training_runtime${PYTHONPATH:+:$PYTHONPATH}"
export PYTHONDONTWRITEBYTECODE=1
export DYLD_LIBRARY_PATH="$PWD/study_1/.training_runtime/sklearn/.dylibs${DYLD_LIBRARY_PATH:+:$DYLD_LIBRARY_PATH}"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
INCENTIVE_STAGE=${1:-}
if [ "$#" -gt 0 ]; then shift; fi
case "$INCENTIVE_STAGE" in
  diagnostics|build|verify) exec "$INCENTIVE_PYTHON" "incentive_weighting/scripts/application_$INCENTIVE_STAGE.py" "$@" ;;
  *) echo 'Usage: sh incentive_weighting/run.sh diagnostics|build|verify' >&2; exit 2 ;;
esac
