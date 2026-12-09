#!/usr/bin/env bash
set -euo pipefail

limit=${1-100}
if (( $# > 1 )) || [[ ! "$limit" =~ ^[1-9][0-9]*$ ]]; then
  printf 'Usage: %s [LIMIT] (positive integer, default 100)\n' "$0" >&2
  exit 2
fi

cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../.."
input=data/rjokes-dataset-10k-50up-wordplay.json
mkdir -p output
timestamp=$(date -u +%Y%m%dT%H%M%SZ)
output_dir=$(mktemp -d "output/translate-${timestamp}-XXXXXX")
printf 'Writing translations to %s\n' "$output_dir"

for language in mandarin vietnamese; do
  case "$language" in
    mandarin) code=cn ;;
    vietnamese) code=vi ;;
  esac

  for method in vanilla pun2pun conex; do
    printf 'Translating into %s using %s ...\n' "$language" "$method"
    case "$method" in
      vanilla) script=translate_rjokes_source_only.py ;;
      pun2pun) script=translate_rjokes_pun2pun.py ;;
      conex) script=translate_rjokes_conex.py ;;
    esac

    python "src/translate/$script" --input "$input" --language "$language" \
      --limit "$limit" --output "$output_dir/rjokes_${code}_${method}_${limit}.jsonl"
  done
done

printf 'Translation complete. Results are in %s\n' "$output_dir"
