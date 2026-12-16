#!/bin/bash
# v4 baselines on the changed items only (unchanged outputs and scores are reused, see ../gen/eval_prep_v4.py).
#   run_v4.sh mixture GPU          score the original mixture on the 4 v4 sets
#   run_v4.sh wesep GPU            WeSep inference, then scoring
#   run_v4.sh ltr GPU0,GPU1,...    LTR-STSE (560 ms) inference, one shard per GPU, then scoring on the first GPU
export HF_HUB_OFFLINE=1  # models load from the local cache (the session proxy cannot reach huggingface.co)
V=/workspace/workspace/mingdong/data/amphiondata/tse-benchmark-v3-20261211
SETS="syn-zh syn-en real-zh real-en"
mode() { case $1 in syn-*) echo synthetic ;; *) echo real ;; esac; }
score() {  # system gpu
  source $V/tools/env/bin/activate
  for s in $SETS; do
    sysdir=$([ "$1" = mixture ] && echo mixture || echo $V/eval/sys/$1/$s-v4)
    CUDA_VISIBLE_DEVICES=$2 python $V/eval/evaluate_tse.py --manifest $V/release/$s-v4/manifest.jsonl --mode $(mode $s) \
      --system $sysdir --out-dir $V/eval/runs/$s-v4-$1 || exit 1
  done
}
case $1 in
  mixture) score mixture $2 ;;
  wesep)
    cd $V/baselines/wesep || exit 1
    for s in $SETS; do
      CUDA_VISIBLE_DEVICES=$2 .venv/bin/python run_wesep.py --tsv $V/eval/sys/lists/$s-v4.tsv \
        --out-dir $V/eval/sys/wesep/$s-v4 --shard 0/1 || exit 1
    done
    score wesep $2 ;;
  ltr)
    IFS=, read -ra G <<< "$2"
    n=${#G[@]}
    cd $V/baselines/ltr || exit 1
    for i in "${!G[@]}"; do
      ( for s in $SETS; do
          HF_HUB_OFFLINE=1 CUDA_VISIBLE_DEVICES=${G[$i]} .venv/bin/python run_ltr.py --tsv $V/eval/sys/lists/$s-v4.tsv \
            --out-dir $V/eval/sys/ltr560/$s-v4 --chunk-size 560 --shard $i/$n || exit 1
        done ) > $V/logs/v4-ltr-shard$i.log 2>&1 &
    done
    wait
    for s in $SETS; do  # every row must have an output before scoring
      miss=$(cut -f1 $V/eval/sys/lists/$s-v4.tsv | while read id; do [ -e $V/eval/sys/ltr560/$s-v4/$id.wav ] || echo $id; done | wc -l)
      [ "$miss" = 0 ] || { echo "ltr $s: $miss outputs missing"; exit 1; }
    done
    score ltr560 ${G[0]} ;;
esac
