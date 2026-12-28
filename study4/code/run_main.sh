#!/bin/bash
# Study 4 confirmatory runs, part $1 (da2s, dpt_hybrid or unet): 15 networks, then all test sets. The 15 U-Nets of the paper were
# trained with the same train.py calls on the GPU server (--device cuda) and tested on the Mac. Resumable: start it again after an
# interruption. Computes no b, c or verdict (section 13); analyze_study4.py is run separately.
cd "$(dirname "$0")"
ARCH=${1:?arch}
PY=${PYTHON:-python}; N=../nets/$ARCH; R=${OUT:-../rerun}; L=../logs
export HF_HUB_OFFLINE=1 KMP_DUPLICATE_LIB_OK=TRUE PYTHONDONTWRITEBYTECODE=1
mkdir -p $N $R $L
log() { echo "$(date '+%Y-%m-%d %H:%M') $*" >> $L/run_main_$ARCH.log; }
mkdir $L/lock_$ARCH 2>/dev/null || { [ -n "$(pgrep -f "run_main.sh $ARCH" | grep -v $$)" ] && { log "already running"; exit 1; }; }
log "--- start (train.py $(shasum -a 256 train.py | cut -c1-12), test_net.py $(shasum -a 256 test_net.py | cut -c1-12)) ---"
bad=0
for s in 0 1 2 3 4; do for c in top bottom all; do
  $PY train.py --arch $ARCH --cond $c --seed $s --tiles ../data/tiles_train.npz --out $N >> $L/train_${ARCH}_${c}_s$s.log 2>&1
  e=$?; log "train $c s$s exit $e"; [ $e -ne 0 ] && bad=1
done; done
[ $bad -ne 0 ] && { log "STOP: a training run failed; nothing was tested"; rmdir $L/lock_$ARCH; exit 1; }
for t in val render_mars2 image_mars2 render_moon image_moon render_earth image_earth photos; do
  X=""; [ $t = photos ] && X="--photos ../data/bsds500/test"
  for w in released $(for c in top bottom all; do for s in 0 1 2 3 4; do echo ${c}_s$s; done; done); do
    if [ $w = released ]; then [ $ARCH = unet ] && continue; W="--released"; else W="--weights $N/${ARCH}_$w.pt"; fi
    [ $t = photos ] && [ $ARCH = unet ] && continue          # no released U-Net to compare with
    [ $t = photos ] && [ -f $R/photos/${ARCH}_$w.csv ] && continue
    $PY test_net.py --arch $ARCH $W --set $t --out $R $X >> $L/test_${ARCH}_$t.log 2>&1
    e=$?; [ $e -ne 0 ] && bad=1; log "test $t $w exit $e"
  done
done
rmdir $L/lock_$ARCH; log "ALL DONE bad=$bad"
