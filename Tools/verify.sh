#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")/.."
python3 -c 'import sys; print(sys.version); assert sys.version_info >= (3,10)'
python3 Tools/check_levels.py
python3 Tools/test_invalid.py
python3 Tools/check_duel.py
python3 Tools/check_routes.py
