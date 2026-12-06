#!/bin/bash
# usage: video.sh N   (needs build/video/spoken_mNN.py)
set -e
N=$1; NN=$(printf %02d $N)
B=/home/user/platform-engineering/DevEx-Course; D=$B/build/video
MOD=$(basename $(ls -d $B/Module$NN-*/)); LAB=$(basename $(ls -d $B/$MOD/*-lab | head -1))
W=/tmp/claude-0/s/328153418567/scratchpad/vid/mods/m$NN; mkdir -p $W/seg
cd $D; export PYTHONPATH=$D NODE_PATH=/opt/node-tools/node_modules
node shots.js $B/$MOD $W
python3 make_video.py $N $MOD $LAB $W > $W/log.txt 2>&1
python3 spoken_html.py $N $MOD $W
cp $W/v/Video.mp4 $B/$MOD/Module$NN-Video.mp4; cp $W/v/captions.srt $B/$MOD/Module$NN-Video.srt; cp $W/v/chapters.txt $B/$MOD/Module$NN-Video-chapters.txt; cp $W/v/Spoken-Transcript.html $B/$MOD/Spoken-Transcript.html
echo "DONE $N $(tail -1 $W/log.txt)"
