#!/usr/bin/env bash
# Build and preview the Cyber Journey site locally.
set -euo pipefail
cd "$(dirname "$0")"

if [ ! -d .venv ]; then
  python3 -m venv .venv
fi

.venv/bin/python -m pip install -q --disable-pip-version-check -r site/requirements.txt
.venv/bin/python site/build.py

echo
echo "Cyber Journey: http://127.0.0.1:8899/"
echo "Press Ctrl+C to stop."
exec .venv/bin/python -m http.server 8899 --bind 127.0.0.1 --directory site/dist
