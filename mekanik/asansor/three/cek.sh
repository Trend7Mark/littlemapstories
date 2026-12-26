#!/bin/bash
# cek.sh <served dir> <out.mp4> <width> <fps> <crf> <audio>   film.html in three parallel segments, drawn with the lock film's helpers
H=$(cd $(dirname "$0"); pwd); K=$H/../../kilit/three; export FILM=$H/film.html; T=$(mktemp -d); L=0
for s in "0 22" "22 44" "44 999"; do L=$((L+1)); node $K/film.mjs $1 $T/$L.mp4 $3 $4 $5 $s & done; wait
printf "file '%s'\n" $T/1.mp4 $T/2.mp4 $T/3.mp4 > $T/l.txt; ffmpeg -v error -y -f concat -safe 0 -i $T/l.txt -i "$6" -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -movflags +faststart "$2"; rm -r $T; ffprobe -v error -show_entries stream=codec_type,duration,nb_frames -of csv=p=0 "$2"
