#!/usr/bin/env bash
# One-time setup: Python packages + Natural Earth 10m countries (not kept in git, ~26 MB).
set -e
cd "$(dirname "$0")"
pip install -q -r requirements.txt
mkdir -p data
if [ ! -s data/countries10.geojson ]; then
  curl -sSL -o data/countries10.geojson \
    https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_10m_admin_0_countries.geojson
fi
command -v ffmpeg >/dev/null || echo "UYARI: ffmpeg yok (apt-get install -y ffmpeg)"
echo "hazir: $(du -sh data/countries10.geojson | cut -f1) harita verisi"
