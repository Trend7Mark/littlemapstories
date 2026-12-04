#!/bin/bash
# Render a long composition in chunks, each in a fresh browser, then join them and add the audio.
# A single long software-GL render sometimes shows a sticker or sprite of an earlier frame (same frames, every run);
# a short render of the same frames is clean.
#   bash parca_render.sh KabloCanli kablo out/kablo_canli.mp4 [150] [extra render flags]
set -e
COMP=$1; NAME=$2; OUT=$3; N=${4:-150}; EXTRA=${@:5}
CHROME=${REMOTION_CHROME:-/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell}
TOTAL=$(node -e "const d=require('./public/$NAME/data.json');console.log(Math.floor(d.total*d.fps))")
D=out/parca_${NAME}_$N; rm -rf $D; mkdir -p $D; : > $D/list.txt
for ((a=0; a<TOTAL; a+=N)); do
  b=$((a+N-1)); [ $b -ge $TOTAL ] && b=$((TOTAL-1))
  p=$(printf "%s/p_%05d.mp4" $D $a)
  npx remotion render $COMP $p --frames=$a-$b --muted --gl=swangle --browser-executable=$CHROME $EXTRA > $D/log.txt 2>&1 || { cat $D/log.txt; exit 1; }
  echo "file '$(basename $p)'" >> $D/list.txt; echo "$a-$b"
done
ffmpeg -v error -y -f concat -safe 0 -i $D/list.txt -i public/$NAME/audio.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k \
  -movflags +faststart $OUT
echo $OUT
