"""Judge whether each translation contains valid target-language wordplay."""

import re

from .common import parser_for, run
from .judge import add_judge_options, joke_pair, make_judge
from .prompts import HIT_SYSTEM, HIT_USER, for_language


def parse_hit(response):
    match = re.search(
        r"^\s*Final Answer:\s*(Yes|No)\b", response, re.IGNORECASE | re.MULTILINE
    )
    if not match:
        match = re.match(r"\s*(Yes|No)\b", response, re.IGNORECASE)
    if not match:
        raise ValueError("Hit judge reply is missing a Yes/No verdict")
    return match[1].lower() == "yes"


def prepare(args, rows):
    if not rows:
        return rows, None
    judge = make_judge(args)
    instructions = for_language(HIT_SYSTEM, args.language)

    def evaluate(row):
        response = judge(instructions, HIT_USER.format(**joke_pair(row)))
        return {"hit": parse_hit(response), "reason": response}

    return rows, evaluate


def main():
    parser = parser_for(__doc__)
    add_judge_options(parser)
    return run(parser, prepare, "hit")


if __name__ == "__main__":
    raise SystemExit(main())
