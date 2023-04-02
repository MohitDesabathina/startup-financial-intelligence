#!/bin/sh
set -eu
cd "$(dirname "$0")"
export RUNWAY_SUITE="${1:-fast}"
"${PYTHON:-python3.14}" -IB setup.py "$@"
