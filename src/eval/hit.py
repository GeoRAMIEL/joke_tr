"""Judge whether each translation contains valid target-language wordplay."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import re

from .common import parser_for, run
from .judge import add_judge_options, joke_pair, make_judge
from .prompts import HIT_SYSTEM, HIT_USER, for_language


def parse_hit(response):
    match = re.search(
        r"^\s*\*{0,2}Final Answer\*{0,2}[:：]\s*\*{0,2}\s*(Yes|No)\b",
        response, re.IGNORECASE | re.MULTILINE,
    )
    if not match:
        match = re.match(r"\s*\*{0,2}(Yes|No)\b", response, re.IGNORECASE)
    if not match:
        raise ValueError("Hit judge reply is missing a Yes/No verdict")
    return match[1].lower() == "yes"


def odd_positive(value):
    votes = int(value)
    if votes < 1 or votes % 2 == 0:
        raise argparse.ArgumentTypeError("must be a positive odd number")
    return votes


def prepare(args, rows):
    if not rows:
        return rows, None
    judge = make_judge(args)
    instructions = for_language(HIT_SYSTEM, args.language)

    def evaluate(row):
        prompt = HIT_USER.format(**joke_pair(row))

        def cast_vote(_):
            response = judge(instructions, prompt)
            try:
                return {"hit": parse_hit(response), "reason": response}
            except ValueError:
                retry = judge(
                    instructions + "\n\nReturn your verdict as a JSON object with a boolean "
                    "hit field and a short reason.",
                    prompt,
                    properties={"hit": {"type": "boolean"}, "reason": {"type": "string"}},
                )
                vote = json.loads(retry)
                if (not isinstance(vote, dict) or type(vote.get("hit")) is not bool
                        or not isinstance(vote.get("reason"), str)):
                    raise ValueError("Hit judge retry returned an invalid verdict")
                return vote

        with ThreadPoolExecutor(args.votes) as pool:
            votes = list(pool.map(cast_vote, range(args.votes)))
        hit = sum(vote["hit"] for vote in votes) > args.votes // 2
        reason = next(vote["reason"] for vote in votes if vote["hit"] == hit)
        return {"hit": hit, "reason": reason, "votes": votes}

    return rows, evaluate


def main():
    parser = parser_for(__doc__)
    parser.add_argument("--votes", type=odd_positive, default=3,
                        help="Judge calls per translation; the majority decides (default: 3)")
    add_judge_options(parser)
    return run(parser, prepare, "hit")


if __name__ == "__main__":
    raise SystemExit(main())
