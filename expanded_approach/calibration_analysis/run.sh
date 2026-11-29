#!/bin/sh
# Reuse the parent's pinned runtime and thread limits without changing it.
set -eu
cd "$(dirname "$0")/../.."
CALIBRATION_SCRIPT=$1
shift
exec sh expanded_approach/run.sh "../calibration_analysis/scripts/$CALIBRATION_SCRIPT" "$@"
