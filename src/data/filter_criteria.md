# English source joke screening

The translation study uses a pun-heavy English source set with a smaller non-wordplay comparison group. Use the same source items across Mandarin and Vietnamese and across all humour-reasoning conditions.

## Local candidate selection

- Read the preprocessed rJokes CSV (plain or gzipped). Its `punchline` field is the original Reddit title. Its `body` field is the post text. Keep both fields verbatim and read the title first. A title can contain the entire joke.
- Skip malformed records, empty text, and candidates above the pilot ceiling of 120 whitespace-delimited words. Raise `--max-words` to include longer jokes.
- Collapse whitespace for exact repost detection, keeping case and punctuation. Keep the first copy and assign a stable content-based ID. Group near-duplicates and check overlap with any Pun2Pun examples during final selection.
- Sample reproducibly across length bands (1–15, 16–35, and 36+ words) and Reddit score bands (1 or less, 2–10, 11–100, and 101+). Score is metadata for sampling and is withheld from the classifier.

## Eligibility and tags

| Decision | Criterion |
| --- | --- |
| Keep | Complete, self-contained English humour with an identifiable mechanism. Wordplay needs a verbatim trigger and an explanation of both readings or sound forms. A non-wordplay joke needs a clear expectation and payoff. Translation difficulty is compatible with eligibility. |
| Reject | Non-English text, missing setup or payoff, material that is not a joke, or a post that depends on unavailable media, a link, or a thread. |
| Review | Uncertain mechanism or eligibility, missing or unverifiable model evidence, or explicit, derogatory, or graphic content requiring a decision for the rater pool. Tag culturally specific references for later review. |

The model tags the primary mechanism and any secondary mechanisms. The categories are sound puns, lexical ambiguity, phrase or idiom reinterpretation, other wordplay, and non-wordplay. Review a subset of both accepted and rejected cases before scaling. For the final set, sample across the wordplay mechanisms and include a smaller non-wordplay group. Keep screening explanations out of the baseline translation input. Verify explanations before using them in any reasoning condition.

## Running the filter

From the repository root with Python 3:

```bash
python3 src/data/filter_rjokes.py --dry-run --limit 10 --output data/rjokes-candidates.jsonl
python3 src/data/filter_rjokes.py --limit 3 --output data/rjokes-smoke.jsonl
python3 src/data/filter_rjokes.py --limit 200 --output data/rjokes-pilot.jsonl
```

The script uses the Python standard library. The default model is GPT-6 Luna, which is priced for high-volume work. Override it with `--model`. Live runs read `OPENAI_API_KEY` first and then the repository's `gpt-key.txt` or the file supplied via `--key-file`. Each request sends a single title and body to the Responses API, with a strict JSON schema and a 2,000-token output cap. The cap includes reasoning tokens, so a lower cap can leave a record as `review` with reason `incomplete_response`. [Model and pricing](https://developers.openai.com/api/docs/models/gpt-6-luna)

The JSONL output contains every screened candidate with its source fields, decision, explanation and tags when available, prompt version, model, and token usage. Dry-run output contains only candidate records. Use a new output path for each run. If an API request fails, completed records remain in the output and the script exits with an error.

## Combining jokes for translation

Run the combiner on the filter results:

```bash
.venv/bin/python src/data/combine_rjokes.py \
  --input data/rjoke_filter_results.jsonl \
  --output data/rjoke_combined.jsonl
```

GPT-6 Luna combines the title and body into a single `joke` string. The output replaces the separate `title` and `body` fields and preserves one record per input in the same order, including `keep`, `review`, and `reject` decisions. The `screening` object retains the mechanism, trigger, explanation, and flags when available. If the model refuses or returns an incomplete response, the script joins the text locally and sets `combination.used_fallback` to `true`. For a smoke test, add `--limit 3` and use a new output path.
