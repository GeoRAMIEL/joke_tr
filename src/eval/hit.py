"""Judge whether each translation contains valid target-language wordplay."""

import re

from .common import parser_for, run
from .judge import add_judge_options, joke_pair, make_judge
from .prompts import HIT_SYSTEM, HIT_USER, for_language


def prepare(args, rows):
    if not rows:
        return rows, None
    judge = make_judge(args)
    instructions = for_language(HIT_SYSTEM, args.language)

    def evaluate(row):
        response = judge(instructions, HIT_USER.format(**joke_pair(row)))
        match = re.search(r"Final Answer:\s*(Yes|No)", response, re.IGNORECASE)
        return {"hit": bool(match and match[1].lower() == "yes"), "reason": response}

    return rows, evaluate


def main():
    parser = parser_for(__doc__)
    add_judge_options(parser)
    return run(parser, prepare, "hit")


if __name__ == "__main__":
    raise SystemExit(main())
