#!/bin/sh
# Reuse the workspace's pinned packages; an activated compatible venv also works.
set -eu
cd "$(dirname "$0")/.."
EXPANDED_PYTHON=${EXPANDED_PYTHON:-/Users/shanelarkin/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python3}
export PYTHONPATH="$PWD/study_1/.training_runtime${PYTHONPATH:+:$PYTHONPATH}"
export PYTHONDONTWRITEBYTECODE=1
# The inherited helper imports XGBoost; reuse the existing OpenMP library.
export DYLD_LIBRARY_PATH="$PWD/study_1/.training_runtime/sklearn/.dylibs${DYLD_LIBRARY_PATH:+:$DYLD_LIBRARY_PATH}"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
EXPANDED_SCRIPT=$1
shift
exec "$EXPANDED_PYTHON" "expanded_approach/scripts/$EXPANDED_SCRIPT.py" "$@"
