"""Score overlap for translations that passed Hit."""

from pathlib import Path

from .common import parser_for, read_jsonl, run
from .judge import add_judge_options, joke_pair, make_judge
from .prompts import DATA_INSTRUCTIONS, EXTRACT, OVERLAP, TARGET_PROMPTS

COMPONENTS = {"ovl1": 0.25, "ovl2": 0.25, "ovl3": 0.50}


def passing_rows(rows, hit_path):
    hits = {}
    for line_number, result in read_jsonl(hit_path):
        draft_line = result.get("line_number")
        if (type(draft_line) is not int or draft_line < 1 or draft_line in hits
                or type(result.get("hit")) is not bool):
            raise ValueError(f"{hit_path}:{line_number}: invalid or duplicate Hit result")
        hits[draft_line] = result

    passing = []
    for row in rows:
        draft_line = row["line_number"]
        result = hits.get(draft_line, {})
        if any(result.get(field) != value for field, value in row.items()):
            raise ValueError(f"Missing or mismatched Hit result for draft line {draft_line}")
        if result["hit"]:
            passing.append(row)
    return passing


def prepare(args, rows):
    rows = passing_rows(rows, args.hit_input)
    if not rows:
        return rows, None
    judge = make_judge(args)
    context = "\n\n".join((DATA_INSTRUCTIONS, TARGET_PROMPTS[args.language]))

    def evaluate(row):
        pair = joke_pair(row)
        analysis = judge("overlap_analysis", f"{context}\n\n{EXTRACT}", pair, {
            field: {"type": "string"} for field in ("SM1", "SM2", "SPM", "TM1", "TM2", "TPM")
        })
        scores = judge("overlap_scores", f"{context}\n\n{OVERLAP}", {
            **pair, "analysis": analysis,
        }, {field: {"type": "number"} for field in COMPONENTS})
        score = sum(scores[field] * weight for field, weight in COMPONENTS.items())
        return {"analysis": analysis, **scores, "ovl": score}

    return rows, evaluate


def main():
    parser = parser_for(__doc__)
    parser.add_argument("--hit-input", type=Path, required=True, help="Results from the Hit command")
    add_judge_options(parser)
    return run(parser, prepare, "ovl")


if __name__ == "__main__":
    raise SystemExit(main())
