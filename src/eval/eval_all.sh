#!/usr/bin/env bash
set -euo pipefail

if (( $# != 4 )); then
  printf 'Usage: %s INPUT_DIR LANGUAGE PREFIX POSTFIX\n' "$0" >&2
  exit 2
fi

# example usage: bash src/eval/eval_all.sh output/dec08 cn rjokes 100

INPUT_DIR=$1
LANGUAGE=$2
PREFIX=$3
POSTFIX=$4
EVAL_OUTPUT_DIR=${EVAL_OUTPUT_DIR:-"$INPUT_DIR/eval"}

case "$LANGUAGE" in
  cn|mandarin) judge_language=mandarin ;;
  vi|vn|vietnamese) judge_language=vietnamese ;;
  *)
    printf 'Unsupported language: %s (use cn, vi, or vn)\n' "$LANGUAGE" >&2
    exit 2
    ;;
esac

for strategy in vanilla pun2pun conex; do
  stem="${PREFIX}_${LANGUAGE}_${strategy}_${POSTFIX}"
  input="$INPUT_DIR/$stem.jsonl"
  hit_output="$EVAL_OUTPUT_DIR/$stem-hit.jsonl"

  printf 'Evaluating %s ...\n' "$strategy"
  python -m src.eval.cosine --resume --input "$input" --language "$judge_language" \
    --output "$EVAL_OUTPUT_DIR/$stem-cos.jsonl"
  python -m src.eval.hit --resume --input "$input" --language "$judge_language" \
    --output "$hit_output"
  python -m src.eval.ovl --resume --input "$input" --language "$judge_language" \
    --hit-input "$hit_output" --output "$EVAL_OUTPUT_DIR/$stem-ovl.jsonl"
done

echo "Evaluation finished."
