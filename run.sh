#!/bin/sh
set -eu
cd "$(dirname "$0")"
export RUNWAY_SUITE="${1:-fast}"
.venv/bin/python server.py
