"""Convert kept jokes from combined rJokes JSONL to a Pun2Pun-style JSON array."""

import argparse
import json
from pathlib import Path
import sys

from tqdm import tqdm

ANNOTATION_FIELDS = (
    "primary_mechanism",
    "secondary_mechanisms",
    "trigger",
    "explanation",
    "flags",
)


def build_dataset(path, min_score):
    dataset = []
    with path.open(encoding="utf-8") as source:
        records = ((number, line) for number, line in enumerate(source, 1) if line.strip())
        for line_number, line in tqdm(records, desc="Filtering dataset", unit="joke"):
            try:
                record = json.loads(line)
                if not isinstance(record, dict) or type(record.get("score")) is not int:
                    raise ValueError("expected a JSON object with an integer score")
                if record["score"] < min_score:
                    continue

                screening = record.get("screening")
                if not isinstance(screening, dict) or not isinstance(screening.get("decision"), str):
                    raise ValueError("expected a screening decision")
                if screening["decision"] != "keep":
                    continue

                for field in ("source_id", "joke"):
                    value = record.get(field)
                    if not isinstance(value, str) or not value.strip():
                        raise ValueError(f"expected a nonempty {field}")

                missing = [field for field in ANNOTATION_FIELDS if field not in screening]
                if missing:
                    raise ValueError(f"missing screening fields: {', '.join(missing)}")

                dataset.append({
                    "index": len(dataset) + 1,
                    "sentence": record["joke"],
                    "source_id": record["source_id"],
                    **{field: screening[field] for field in ANNOTATION_FIELDS},
                })
            except ValueError as error:
                raise ValueError(f"{path}:{line_number}: {error}") from error
    return dataset


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True, help="Combined rJokes JSONL")
    parser.add_argument("--output", type=Path, required=True, help="New dataset JSON file")
    parser.add_argument("--min_score", "--min-score", type=int, default=100,
                        help="Minimum Reddit score to include (default: %(default)s)")
    args = parser.parse_args()

    try:
        dataset = build_dataset(args.input, args.min_score)
        with args.output.open("x", encoding="utf-8") as output:
            json.dump(dataset, output, ensure_ascii=False, indent=4)
            output.write("\n")
    except (OSError, ValueError) as error:
        print(f"Dataset build stopped: {error}", file=sys.stderr)
        return 1

    print(f"Wrote {len(dataset)} jokes to {args.output}.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
