# joke_tr

Computational Humour Course Project

Run the commands from the repository root and use fresh output filenames. The data scripts and the Hit and Ovl evaluators use `OPENAI_API_KEY` or the root `gpt-key.txt`. Pass `--key-file` to use a different key file. Install the Python dependencies with `python -m pip install -r requirements.txt`.

## Prepare the data

- **`filter_rjokes.py`** samples and screens English jokes from a preprocessed rJokes CSV. Use `--dry-run` to inspect sampled candidates without calling the API.
- **`combine_rjokes.py`** takes the screened JSONL and combines each title and body into a single source joke for translation.

```bash
python src/data/filter_rjokes.py --input /path/to/preprocessed.csv.gz \
  --output /tmp/rjokes-screened.jsonl --limit 20
python src/data/combine_rjokes.py --input /tmp/rjokes-screened.jsonl \
  --output /tmp/rjokes-combined.jsonl
```

### Export the source dataset

**`build_rjokes_dataset.py`** converts combined JSONL into a Pun2Pun-style JSON array with `index` (starting at 1), `sentence`, and `source_id`, plus the screening fields `primary_mechanism`, `secondary_mechanisms`, `trigger`, `explanation`, and `flags`. It keeps records marked `keep` with a Reddit score of at least `--min_score` (default 100). This runs locally without an API key.

```bash
python src/data/build_rjokes_dataset.py --input /tmp/rjokes-combined.jsonl \
  --output /tmp/rjokes-dataset.json --min_score 100
```

## Translate the jokes

All four commands read the exported dataset JSON array and write draft JSONL with the source identifiers. Use `--language mandarin` or `--language vietnamese`.

- **`translate_rjokes.py`** drafts translations using the joke and screening annotations.
- **`translate_rjokes_source_only.py`** drafts translations from the English joke alone.
- **`translate_rjokes_conex.py`** translates both pun and non-pun jokes. It uses [context-driven wordplay expansion](src/pun_translation_approach.md) for puns and adapts other jokes around their original humour mechanism.- **`translate_jokes_pun2pun.py`** drafts translations from the English joke using Pun2Pun’s Constant-Variable Optimization prompt.

```bash
python src/data/translate_rjokes.py --input /tmp/rjokes-dataset.json \
  --language mandarin --output /tmp/rjokes-draft.jsonl
python src/data/translate_rjokes_source_only.py --input /tmp/rjokes-dataset.json \
  --language mandarin --output /tmp/rjokes-source-only.jsonl
python src/data/translate_rjokes_conex.py --input /tmp/rjokes-dataset.json \
  --language mandarin --output /tmp/rjokes-conex.jsonl
python src/data/translate_jokes_pun2pun.py --input /tmp/rjokes-dataset.json \
  --language mandarin --output /tmp/rjokes-pun2pun.jsonl
```

## Evaluate a translation draft

Use the language of the draft for all three commands. Each writes per-joke JSONL and prints a mean.

- **`cosine.py`** uses local Qwen3-Embedding-0.6B to measure source-to-translation semantic similarity as cosine × 100. It selects CUDA when available. Use `--device cpu` to force CPU.
- **`hit.py`** uses a judge to check whether each translation contains valid standalone wordplay in the target language. Wordplay that depends on untranslated English does not count. For Vietnamese, nói lái counts when the swap is exact, both phrases are real Vietnamese, and the context cues the hidden phrase. The judge's decisions vary between calls, so it asks three times per translation and keeps the majority decision. Each vote is saved under `votes`. Use `--votes` to change the count (odd numbers only).
- **`ovl.py`** uses a judge to score preservation of meaning, contextual support, and punchline effect. It scores only translations that passed Hit for the same draft.

```bash
python -m src.eval.cosine --input /tmp/rjokes-draft.jsonl \
  --language mandarin --output /tmp/rjokes-cos.jsonl
python -m src.eval.hit --input /tmp/rjokes-draft.jsonl \
  --language mandarin --output /tmp/rjokes-hit.jsonl
python -m src.eval.ovl --input /tmp/rjokes-draft.jsonl \
  --language mandarin --hit-input /tmp/rjokes-hit.jsonl --output /tmp/rjokes-ovl.jsonl
```

## Compare drafts

**`summary.py`** shows one table with the mean Cos, the Hit rate and its number of split votes, and the mean Ovl with its count for every draft in one or more results folders. It groups files named `<draft>-cos.jsonl`, `<draft>-hit.jsonl`, and `<draft>-ovl.jsonl`, so give each draft's three result files the same prefix. It runs locally without an API key.

```bash
python -m src.eval.summary /tmp/results
python -m src.eval.summary /tmp/results-mandarin /tmp/results-vietnamese
```
