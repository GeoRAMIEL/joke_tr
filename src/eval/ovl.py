"""Score overlap for translations that passed Hit."""

import json
from pathlib import Path
import re

from .common import parser_for, read_jsonl, run
from .judge import add_judge_options, joke_pair, make_judge
from .prompts import for_language, step_1_system, step_1_user, step_2_system, step_2_user

COMPONENTS = {"ovl1": 0.25, "ovl2": 0.25, "ovl3": 0.50}


ANALYSIS_FIELDS = ("SM1", "SM2", "SPM", "TM1", "TM2", "TPM")


def parse_section(response, section):
    match = re.search(rf"{section}:\s*(\{{.*\}})\s*$", response, re.DOTALL)
    if not match:
        raise ValueError(f"Judge output is missing the {section} JSON object")
    payload = match[1].replace("'", '"') if section == "Scores" else match[1]
    return json.loads(payload)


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
    extraction_prompt = for_language(step_1_system, args.language)
    scoring_prompt = for_language(step_2_system, args.language)

    def evaluate(row):
        pair = joke_pair(row)
        extraction = judge(extraction_prompt, step_1_user.format(**pair))
        analysis = parse_section(extraction, "Extraction")
        if any(not isinstance(analysis.get(field), str) for field in ANALYSIS_FIELDS):
            raise ValueError("Invalid CVO extraction")

        scoring = judge(scoring_prompt, step_2_user.format(**pair, cvo=analysis))
        scores = parse_section(scoring, "Scores")
        for field in COMPONENTS:
            value = scores.get(field)
            if type(value) not in (int, float) or not 0 <= value <= 100:
                raise ValueError(f"Invalid overlap score: {field}")
        score = sum(scores[field] * weight for field, weight in COMPONENTS.items())
        return {"analysis": analysis, **{field: scores[field] for field in COMPONENTS}, "ovl": score}

    return rows, evaluate


def main():
    parser = parser_for(__doc__)
    parser.add_argument("--hit-input", type=Path, required=True, help="Results from the Hit command")
    add_judge_options(parser)
    return run(parser, prepare, "ovl")


if __name__ == "__main__":
    raise SystemExit(main())
