#!/usr/bin/env bash
set -euo pipefail

if ! ldconfig -p | grep 'libglib-2.0.so.0' >/dev/null; then
    debian_source=/etc/apt/sources.list.d/debian.sources
    sudo apt-get -o "Dir::Etc::sourcelist=$debian_source" -o Dir::Etc::sourceparts=- update -qq
    sudo apt-get install -y --no-install-recommends libglib2.0-0
fi
python -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -c 'from ocr import LANGUAGES, get_reader; [get_reader(mode) for mode in LANGUAGES]'
