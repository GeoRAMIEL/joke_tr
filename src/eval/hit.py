"""Judge whether each translation contains valid target-language wordplay."""

from .common import parser_for, run
from .judge import add_judge_options, joke_pair, make_judge
from .prompts import DATA_INSTRUCTIONS, HIT, TARGET_PROMPTS


def prepare(args, rows):
    if not rows:
        return rows, None
    judge = make_judge(args)
    instructions = "\n\n".join((DATA_INSTRUCTIONS, TARGET_PROMPTS[args.language], HIT))

    def evaluate(row):
        return judge("pun_hit", instructions, joke_pair(row), {
            "hit": {"type": "boolean"},
            "reason": {"type": "string"},
        })

    return rows, evaluate


def main():
    parser = parser_for(__doc__)
    add_judge_options(parser)
    return run(parser, prepare, "hit")


if __name__ == "__main__":
    raise SystemExit(main())
