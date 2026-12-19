#!/usr/bin/env bash
# Renders the assembly animations (OpenSCAD preview frames + ffmpeg, 1920x1080 @ 30 fps).
# Usage: bash make_assembly_animation.sh      (needs openscad, ffmpeg; xvfb-run on headless Linux)
set -e
cd "$(dirname "$0")"
OUT=../../images/video; mkdir -p "$OUT" frames_overview frames_feed
RUN="openscad"; command -v xvfb-run >/dev/null && RUN="xvfb-run -a openscad"
render () {  # $1 = t, $2 = camera, $3 = output png
  $RUN -D t=$1 --camera=$2 --imgsize=1920,1080 --colorscheme=Tomorrow -o "$3" assembly_views.scad >/dev/null 2>&1
}
CAM_OVERVIEW=57,40,45,62,0,205,580
CAM_FEED=62,25,11,62,0,205,230
# overview: 1 s hold, t = 0 → 3 in 120 frames, 1.5 s hold
n=0
for i in $(seq 0 29); do render 0 $CAM_OVERVIEW frames_overview/f_$(printf %04d $n).png; n=$((n+1)); done
for i in $(seq 0 119); do t=$(python3 -c "print(3*$i/119)"); render $t $CAM_OVERVIEW frames_overview/f_$(printf %04d $n).png; n=$((n+1)); done
for i in $(seq 0 44); do render 3 $CAM_OVERVIEW frames_overview/f_$(printf %04d $n).png; n=$((n+1)); done
# close-up of the snap-in feed: t = 1 → 2
n=0
for i in $(seq 0 19); do render 1 $CAM_FEED frames_feed/f_$(printf %04d $n).png; n=$((n+1)); done
for i in $(seq 0 89); do t=$(python3 -c "print(1+$i/89)"); render $t $CAM_FEED frames_feed/f_$(printf %04d $n).png; n=$((n+1)); done
for i in $(seq 0 44); do render 2 $CAM_FEED frames_feed/f_$(printf %04d $n).png; n=$((n+1)); done
ffmpeg -y -loglevel error -framerate 30 -i frames_overview/f_%04d.png -c:v libx264 -preset veryfast -crf 18 -pix_fmt yuv420p "$OUT/assembly_overview.mp4"
ffmpeg -y -loglevel error -framerate 30 -i frames_feed/f_%04d.png -c:v libx264 -preset veryfast -crf 18 -pix_fmt yuv420p "$OUT/feed_snap_in.mp4"
cp frames_overview/f_0000.png ../../images/exploded_view.png
rm -r frames_overview frames_feed
echo done
