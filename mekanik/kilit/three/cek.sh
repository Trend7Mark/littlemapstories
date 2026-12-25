#!/bin/bash
# cek.sh <served dir> <out.mp4> <width> <fps> <crf> <audio>   three segments in parallel, then concat + audio
H=$(dirname "$0"); T=$(mktemp -d); L=0
for s in "0 24.2" "24.2 48.4" "48.4 99"; do set -- "$@"; L=$((L+1)); node $H/film.mjs $1 $T/$L.mp4 $3 $4 $5 $s & done; wait
printf "file '%s'\n" $T/1.mp4 $T/2.mp4 $T/3.mp4 > $T/l.txt; ffmpeg -v error -y -f concat -safe 0 -i $T/l.txt -i "$6" -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -movflags +faststart "$2"; rm -r $T; ffprobe -v error -show_entries stream=codec_type,duration,nb_frames -of csv=p=0 "$2"
