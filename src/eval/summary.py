"""Show the Cos, Hit, and Ovl results of every evaluated draft in one table."""

import argparse
from pathlib import Path
import sys

from .common import read_jsonl

METRICS = ("cos", "hit", "ovl")
COLUMNS = ("Draft", "n", "Cos", "Hit", "Split votes", "Ovl (n)")


def collect(folder):
    """Group a folder's <draft>-<metric>.jsonl result files by draft name."""
    drafts = {}
    for metric in METRICS:
        for path in sorted(folder.glob(f"*-{metric}.jsonl")):
            name = path.name[: -len(f"-{metric}.jsonl")]
            drafts.setdefault(name, {})[metric] = [record for _, record in read_jsonl(path)]
    return drafts


def summarise(results):
    row = {}
    if "cos" in results:
        scores = [record["cosine"] for record in results["cos"]]
        row["n"] = len(scores)
        row["Cos"] = f"{sum(scores) / len(scores):.2f}" if scores else ""
    if "hit" in results:
        hits = [record["hit"] for record in results["hit"]]
        row["n"] = len(hits)
        row["Hit"] = f"{sum(hits) / len(hits):.1%} ({sum(hits)}/{len(hits)})" if hits else ""
        voted = [record["votes"] for record in results["hit"] if record.get("votes")]
        # A split vote is one the judge calls did not agree on (e.g. 1 or 2 hits out of 3).
        row["Split votes"] = str(sum(0 < sum(v["hit"] for v in votes) < len(votes) for votes in voted)) if voted else ""
    if "ovl" in results:
        scores = [record["ovl"] for record in results["ovl"]]
        row["Ovl (n)"] = f"{sum(scores) / len(scores):.2f} ({len(scores)})" if scores else "(0)"
    return row


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folders", nargs="+", type=Path,
                        help="Folders holding <draft>-cos.jsonl, <draft>-hit.jsonl, and <draft>-ovl.jsonl results")
    args = parser.parse_args()

    rows = []
    try:
        for folder in args.folders:
            for name, results in collect(folder).items():
                label = f"{folder.name}/{name}" if len(args.folders) > 1 else name
                rows.append({"Draft": label, **summarise(results)})
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(f"Summary stopped: {error}", file=sys.stderr)
        return 1
    if not rows:
        print("No *-cos.jsonl, *-hit.jsonl, or *-ovl.jsonl results found.", file=sys.stderr)
        return 1

    widths = {c: max(len(c), *(len(str(row.get(c, ""))) for row in rows)) for c in COLUMNS}
    print("  ".join(c.ljust(widths[c]) if c == "Draft" else c.rjust(widths[c]) for c in COLUMNS))
    for row in rows:
        print("  ".join(str(row.get(c, "")).ljust(widths[c]) if c == "Draft" else str(row.get(c, "")).rjust(widths[c])
                        for c in COLUMNS))
    print("\nHit counts drafts by majority vote; Ovl averages only the drafts that passed Hit.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
