#!/usr/bin/env bash
# macOS/Linux convenience wrapper:  ./run.sh doctor  |  ./run.sh anim --concept clt
cd "$(dirname "$0")" && python3 pipeline.py "$@"
