#!/bin/sh
# Use the existing pinned runtime and single-thread limits.
set -eu
cd "$(dirname "$0")/../.."
SECTOR_SCRIPT=$1
shift
exec sh expanded_approach/run.sh "../sector_validation/scripts/$SECTOR_SCRIPT" "$@"
