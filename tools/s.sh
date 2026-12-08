#!/bin/bash
# tools/s.sh sys out [preset] [region] [view]
cd "$(dirname "$0")/.."; rm -f "$2"
venv-py/bin/python tools/shot.py "$@" 2>&1 | grep -v "GPU stall" | sed 's/GL Driver.*//' | tail -2
ls "$2" >/dev/null || echo "NO SHOT"
