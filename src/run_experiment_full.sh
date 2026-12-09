#!/usr/bin/env bash
set -euo pipefail

cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.."
limit=${1-100}

# Keep translation logs visible while capturing the completed run's directory.
output_dir=$(
  bash src/translate/translate_all.sh "$@" |
    tee /dev/stderr |
    sed -n 's/^Translation complete\. Results are in //p'
)
if [[ -z "$output_dir" || ! -d "$output_dir" ]]; then
  printf 'Could not locate the completed translation run.\n' >&2
  exit 1
fi

for language in cn vi; do
  bash src/eval/eval_all.sh "$output_dir" "$language" rjokes "$limit"
done

python -m src.eval.summary "${EVAL_OUTPUT_DIR:-"$output_dir/eval"}"
