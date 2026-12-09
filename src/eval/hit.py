"""Judge whether each translation contains valid target-language wordplay."""

import argparse
from concurrent.futures import ThreadPoolExecutor

from .common import parser_for, run
from .judge import add_judge_options, joke_pair, make_judge
from .prompts import DATA_INSTRUCTIONS, HIT, TARGET_PROMPTS


def odd_positive(value):
    votes = int(value)
    if votes < 1 or votes % 2 == 0:
        raise argparse.ArgumentTypeError("must be a positive odd number")
    return votes


def prepare(args, rows):
    if not rows:
        return rows, None
    judge = make_judge(args)
    instructions = "\n\n".join((DATA_INSTRUCTIONS, TARGET_PROMPTS[args.language], HIT))
    schema = {"hit": {"type": "boolean"}, "reason": {"type": "string"}}

    def evaluate(row):
        # The judge's decisions vary between calls, so take the majority of several.
        with ThreadPoolExecutor(args.votes) as pool:
            votes = list(pool.map(
                lambda _: judge("pun_hit", instructions, joke_pair(row), schema),
                range(args.votes),
            ))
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
