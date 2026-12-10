"""Score overlap for translations that passed Hit."""

import json
from pathlib import Path
import re

from .common import parser_for, read_jsonl, run
from .judge import add_judge_options, joke_pair, make_judge
from .prompts import for_language, step_1_system, step_1_user, step_2_system, step_2_user

COMPONENTS = {"ovl1": 0.25, "ovl2": 0.25, "ovl3": 0.50}


ANALYSIS_FIELDS = ("SM1", "SM2", "SPM", "TM1", "TM2", "TPM")
EXTRACTION_SCHEMA = {field: {"type": "string"} for field in ANALYSIS_FIELDS}
SCORES_SCHEMA = {
    field: {"type": "number", "minimum": 0, "maximum": 100} for field in COMPONENTS
}


def parse_section(response, section, properties):
    decoder = json.JSONDecoder()
    candidates = [response]
    if section == "Scores":
        candidates.append(response.replace("'", '"'))
    for text in candidates:
        # The final object may be bare or surrounded by headings, fences, or prose.
        for match in reversed(list(re.finditer(r"\{", text))):
            try:
                data, _ = decoder.raw_decode(text, match.start())
            except json.JSONDecodeError:
                continue
            if not isinstance(data, dict) or not properties.keys() <= data.keys():
                continue
            if section == "Extraction":
                valid = all(type(data[field]) is str for field in properties)
            else:
                valid = all(
                    type(data[field]) in (int, float) and 0 <= data[field] <= 100
                    for field in properties
                )
            if valid:
                return {field: data[field] for field in properties}
    raise ValueError(f"Judge output is missing a valid {section} JSON object")


def judge_section(judge, instructions, prompt, section, properties):
    reply = judge(instructions, prompt)
    try:
        return parse_section(reply, section, properties)
    except ValueError:
        # Keep the original rubric. Constrain only the retry's output format.
        reply = judge(
            instructions + "\n\nReturn only the required JSON object for this stage.",
            prompt,
            properties=properties,
        )
        return parse_section(reply, section, properties)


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
    if not rows:
        return rows, None
    judge = make_judge(args)
    extraction_prompt = for_language(step_1_system, args.language)
    scoring_prompt = for_language(step_2_system, args.language)

    def evaluate(row):
        pair = joke_pair(row)
        analysis = judge_section(
            judge, extraction_prompt, step_1_user.format(**pair), "Extraction", EXTRACTION_SCHEMA
        )
        scores = judge_section(
            judge, scoring_prompt, step_2_user.format(**pair, cvo=analysis), "Scores", SCORES_SCHEMA
        )
        score = sum(scores[field] * weight for field, weight in COMPONENTS.items())
        return {"analysis": analysis, **scores, "ovl": score}

    return rows, evaluate


def main():
    parser = parser_for(__doc__)
    parser.add_argument("--hit-input", type=Path, required=True, help="Results from the Hit command")
    add_judge_options(parser)
    return run(parser, prepare, "ovl", select=lambda args, rows: passing_rows(rows, args.hit_input))


if __name__ == "__main__":
    raise SystemExit(main())
