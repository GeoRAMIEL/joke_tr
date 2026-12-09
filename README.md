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

**`filter_rjokes_wordplay.py`** filter out the non-wordplay jokes in the previous result.

```bash
python src/data/filter_rjokes_wordplay.py \
  --input data/rjokes-dataset-10k-50up.json \
  --output data/rjokes-dataset-10k-50up-wordplay.json
```

## Translate the jokes

All four commands read the exported dataset JSON array and write draft JSONL with the source identifiers. Use `--language mandarin` or `--language vietnamese`.

- **`translate_rjokes.py`** drafts translations using the joke and screening annotations. (for pipeline debugging)
- **`translate_rjokes_source_only.py`** translate from the English joke alone. **Vanilla** 
- **`translate_rjokes_conex.py`** translates both pun and non-pun jokes. It uses [context-driven wordplay expansion](src/pun_translation_approach.md) for puns and adapts other jokes around their original humour mechanism. **ConEx**
- **`translate_jokes_pun2pun.py`** sends an English translation of Pun2Pun’s Constant-Variable Optimization prompt in a free-text Chat Completions request. It extracts the text after `Final Answer:` into `translated_joke`, falling back to the full reply if the marker is absent. **Pun2Pun**

The **Vanilla**, **ConEx**, **Pun2Pun** results are used for our evaluations.

```bash
python src/translate/translate_rjokes.py --input data/rjokes-dataset-10k-50up-wordplay.json \
  --language mandarin --limit 100 --output output/tmp/rjokes-draft.jsonl
python src/translate/translate_rjokes_source_only.py --input data/rjokes-dataset-10k-50up-wordplay.json \
  --language mandarin --limit 100 --output output/tmp/rjokes_cn_vanilla.jsonl
python src/translate/translate_rjokes_conex.py --input data/rjokes-dataset-10k-50up-wordplay.json \
  --language mandarin --limit 100 --output output/tmp/rjokes_cn_conex.jsonl
python src/translate/translate_rjokes_pun2pun.py --input data/rjokes-dataset-10k-50up-wordplay.json \
  --language mandarin --limit 100 --output output/tmp/rjokes_cn_pun2pun.jsonl
```

## Evaluate a translation draft

Use the language of the draft for all three commands. Each writes per-joke JSONL and prints a mean.

- **`cosine.py`** embeds the full source and translation separately, without query instructions, and reports cosine similarity × 100. It defaults to local `Qwen/Qwen3-Embedding-0.6B`, which produces 1,024-dimensional embeddings. Use `--device cpu` to force CPU. To use Pun2Pun’s original embedding model, pass `--backend dashscope` and set `DASHSCOPE_API_KEY` and `DASHSCOPE_BASE_URL` for Alibaba Cloud Model Studio. Each result records the embedding model. Use the same model for every run you compare.
- **`hit.py`** uses a judge to check whether each translation contains valid standalone wordplay in the target language. Wordplay that depends on untranslated English does not count. Reads its `Final Answer: Yes/No` verdict. For Vietnamese, nói lái counts when the swap is exact, both phrases are real Vietnamese, and the context cues the hidden phrase. The judge's decisions vary between calls, so it asks three times per translation and keeps the majority decision. Each vote is saved under `votes`. Use `--votes` to change the count (odd numbers only).
- **`ovl.py`** uses both vendored CVO prompts, including the original theory, examples, and scoring rubrics. It scores only translations that passed Hit for the same draft and weights the components 25%, 25%, and 50%.

Mandarin uses the original prompts. Vietnamese adds target-language guidance and retains the Mandarin examples as illustrations of the method. Hit and Ovl use the project’s OpenAI judge by default and accept `--model`. The vendored scripts use Qwen Max, so judge scores can differ even with identical prompts. Regenerate Hit before running Ovl when comparing results from this implementation.

```bash
python -m src.eval.cosine --input output/tmp/rjokes_cn_conex.jsonl \
  --language mandarin --output output/tmp/eval/rjokes_cn_conex_cos.jsonl
python -m src.eval.hit --input output/tmp/rjokes_cn_conex.jsonl \
  --language mandarin --output output/tmp/eval/rjokes_cn_conex_hit.jsonl
python -m src.eval.ovl --input output/tmp/rjokes_cn_conex.jsonl \
  --language mandarin --hit-input output/tmp/eval/rjokes_cn_conex_hit.jsonl --output output/tmp/eval/rjokes_cn_conex_ovl.jsonl
```

## Run experiments in batches

- [`src/run_experiment_full.sh`](src/run_experiment_full.sh) runs translation and evaluation for both languages, then prints a combined summary. The optional `LIMIT` defaults to 100 jokes per method and language.
- [`src/translate/translate_all.sh`](src/translate/translate_all.sh) runs Vanilla, Pun2Pun, and ConEx for Mandarin and Vietnamese on `data/rjokes-dataset-10k-50up-wordplay.json`. It accepts the same optional `LIMIT` and writes six JSONL files to a new timestamped directory under `output/`.
- [`src/eval/eval_all.sh`](src/eval/eval_all.sh) runs Cos, Hit, and Ovl for all three methods in an existing translation directory. It takes `INPUT_DIR LANGUAGE PREFIX POSTFIX` and reads files named `<prefix>_<language>_<method>_<postfix>.jsonl`. Use `cn` for Mandarin or `vi` for Vietnamese with the batch translation outputs. Results go to `INPUT_DIR/eval` by default. Set `EVAL_OUTPUT_DIR` to override it.

```bash
bash src/run_experiment_full.sh 25
bash src/translate/translate_all.sh 25
bash src/eval/eval_all.sh path/to/translation-run cn rjokes 25
```

## Compare drafts

**`summary.py`** shows one table with the mean Cos, the Hit rate and its number of split votes, and the mean Ovl with its count for every draft in one or more results folders. It groups files named `<draft>-cos.jsonl`, `<draft>-hit.jsonl`, and `<draft>-ovl.jsonl`, so give each draft's three result files the same prefix. It runs locally without an API key.

```bash
python -m src.eval.summary /tmp/results
python -m src.eval.summary /tmp/results-mandarin /tmp/results-vietnamese
```
