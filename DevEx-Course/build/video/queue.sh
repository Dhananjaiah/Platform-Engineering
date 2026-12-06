#!/bin/bash
# processes spoken_mNN.py files in order as they appear; marks done modules
D=/home/user/platform-engineering/DevEx-Course/build/video; L=/tmp/claude-0/s/328153418567/scratchpad/vid/mods
for n in 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16; do
  NN=$(printf %02d $n)
  while [ ! -f $D/spoken_m$NN.ready ] && [ $n -gt 2 ]; do sleep 10; done
  [ $n -eq 2 ] && while pgrep -f "[v]ideo.sh 2" >/dev/null; do sleep 5; done
  [ $n -gt 2 ] && (cd $D && ./video.sh $n > $L/v$n.out 2>&1; echo "finished $n" >> $L/queue.log)
done
