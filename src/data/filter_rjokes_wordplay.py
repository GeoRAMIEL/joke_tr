"""Keep wordplay entries from an exported rJokes dataset JSON array."""

import argparse
import json
from pathlib import Path
import sys


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True, help="Exported rJokes dataset JSON")
    parser.add_argument("--output", type=Path, required=True, help="New wordplay-only dataset JSON")
    args = parser.parse_args()

    try:
        with args.input.open(encoding="utf-8") as source:
            dataset = json.load(source)
        if not isinstance(dataset, list):
            raise ValueError("expected a JSON array")

        wordplay = []
        for position, record in enumerate(dataset, start=1):
            mechanism = record.get("primary_mechanism") if isinstance(record, dict) else None
            if not isinstance(mechanism, str) or not mechanism.strip():
                raise ValueError(f"entry {position}: expected a nonempty primary_mechanism")
            if mechanism != "non_wordplay":
                wordplay.append(record)

        with args.output.open("x", encoding="utf-8") as output:
            json.dump(wordplay, output, ensure_ascii=False, indent=4)
            output.write("\n")
    except (OSError, ValueError) as error:
        print(f"Wordplay filter stopped: {error}", file=sys.stderr)
        return 1

    print(f"Kept {len(wordplay)} of {len(dataset)} jokes and wrote them to {args.output}.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
