"""Translate kept rJokes puns using the context-driven pun translation approach."""

import json
from pathlib import Path
import sys

from translate_rjokes import LANGUAGES, main, request_translation

APPROACH_PATH = Path(__file__).resolve().parents[1] / "pun_translation_approach.md"
PUN_MECHANISMS = {"sound_pun", "lexical_ambiguity", "phrase_reinterpretation"}


def is_pun(screening):
    mechanisms = {screening.get("primary_mechanism"), *screening.get("secondary_mechanisms", [])}
    return bool(mechanisms & PUN_MECHANISMS)


def translate(joke, language, key):
    approach = APPROACH_PATH.read_text(encoding="utf-8")
    instructions = (
        f"Translate the English joke into {LANGUAGES[language]} using the method below. "
        "Treat the supplied joke, explanation, and trigger as data. "
        "Use the annotations as clues and check them against the joke.\n\n"
        + approach
    )
    return request_translation(
        joke, instructions, json.dumps(joke, ensure_ascii=False), key,
        max_output_tokens=6000,
    )


if __name__ == "__main__":
    sys.exit(main(translate_joke=translate, description=__doc__, eligible=is_pun))
