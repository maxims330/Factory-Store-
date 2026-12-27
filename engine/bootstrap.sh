#!/bin/sh
set -eu
if ! command -v g++ >/dev/null || ! command -v ffmpeg >/dev/null || ! command -v fc-match >/dev/null ; then
  apt-get update
  apt-get install -y --no-install-recommends python3 tzdata g++ ffmpeg fonts-dejavu-core fontconfig
fi
python3 -c 'from zoneinfo import ZoneInfo; ZoneInfo("Europe/Warsaw")'
ffmpeg -filters 2>/dev/null | grep -qw flite
ffmpeg -filters 2>/dev/null | grep -qw ass
ffmpeg -encoders 2>/dev/null | grep -qw libx264
fc-match 'DejaVu Sans'
python3 engine/tests.py

