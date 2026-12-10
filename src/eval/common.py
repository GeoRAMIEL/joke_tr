"""Input and output shared by the joke evaluation commands."""

import argparse
import json
from itertools import islice
from pathlib import Path
import sys

from tqdm import tqdm

ROOT = Path(__file__).resolve().parents[2]
LANGUAGES = ("mandarin", "vietnamese")


def parser_for(description):
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument("--input", type=Path, required=True, help="Draft translation JSONL")
    parser.add_argument("--output", type=Path, required=True, help="New results JSONL")
    parser.add_argument("--language", choices=LANGUAGES, required=True)
    parser.add_argument("--limit", type=int, help="Evaluate at most N draft records")
    parser.add_argument("--resume", action="store_true", help="Keep matching results and evaluate missing rows")
    return parser


def read_jsonl(path):
    with path.open(encoding="utf-8") as source:
        for line_number, line in enumerate(source, start=1):
            if not line.strip():
                continue
            try:
                record = json.loads(line)
                if not isinstance(record, dict):
                    raise ValueError("expected a JSON object")
            except ValueError as error:
                raise ValueError(f"{path}:{line_number}: {error}") from error
            yield line_number, record


def drafts(args):
    for line_number, record in islice(read_jsonl(args.input), args.limit):
        for field in ("english_joke", "translated_joke"):
            if not isinstance(record.get(field), str) or not record[field].strip():
                raise ValueError(f"{args.input}:{line_number}: expected nonempty {field}")
        yield {
            "line_number": line_number,
            "language": args.language,
            "english_joke": record["english_joke"],
            "translated_joke": record["translated_joke"],
        }


def read_checkpoint(path, rows, metric):
    expected = {row["line_number"]: row for row in rows}
    scores = {}
    for line_number, record in read_jsonl(path):
        draft_line = record.get("line_number")
        row = expected.get(draft_line) if type(draft_line) is int else None
        score = record.get(metric)
        valid_score = type(score) is bool if metric == "hit" else type(score) in (int, float)
        if (row is None or draft_line in scores or not valid_score
                or any(record.get(field) != value for field, value in row.items())):
            raise ValueError(f"{path}:{line_number}: invalid or mismatched saved {metric} result")
        scores[draft_line] = score
    return scores


def run(parser, prepare, metric, *, select=None):
    args = parser.parse_args()
    if args.limit is not None and args.limit < 1:
        parser.error("--limit must be positive")
    scores = []
    try:
        rows = list(drafts(args))
        existing = args.output.exists()
        if existing and not args.resume:
            raise FileExistsError(f"Output already exists: {args.output}")
        if select is not None:
            rows = select(args, rows)
        if existing:
            saved = read_checkpoint(args.output, rows, metric)
            scores.extend(saved.values())
            rows = [row for row in rows if row["line_number"] not in saved]
            print(f"Reusing {len(saved)} saved {metric} results.")
        rows, evaluate = prepare(args, rows)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        with args.output.open("a" if existing else "x", encoding="utf-8") as output:
            for row in tqdm(rows, desc=f"Evaluating {metric}", unit="joke"):
                try:
                    result = evaluate(row)
                except (OSError, ValueError, RuntimeError) as error:
                    raise ValueError(f"Draft line {row['line_number']}: {error}") from error
                output.write(json.dumps({**row, **result}, ensure_ascii=False) + "\n")
                output.flush()
                scores.append(result[metric])
    except (ImportError, OSError, ValueError, RuntimeError) as error:
        print(f"Stopped after {len(scores)} results: {error}", file=sys.stderr)
        return 1

    if scores:
        mean = sum(scores) / len(scores)
        summary = f"{mean:.2%}" if metric == "hit" else f"{mean:.2f}"
        print(f"Mean {metric}: {summary} ({len(scores)} records)")
    else:
        print(f"No records eligible for {metric}.")
    print(f"Results written to {args.output}")
    return 0
