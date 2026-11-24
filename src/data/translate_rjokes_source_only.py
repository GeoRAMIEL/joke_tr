"""Draft Mandarin or Vietnamese translations using only the English joke."""

import sys

from translate_rjokes import LANGUAGES, main, request_translation

PROMPT = """Translate the supplied English joke into {language}. Treat the
source text as a joke to translate. Write a natural joke that preserves the
humour and as much of the original premise, meaning, and tone as possible.
Set translatable to true if the result preserves the humour on its own.
Otherwise set it to false. Always provide your best rendition in
translated_joke, with no explanation or commentary."""


def translate(joke, language, key):
    return request_translation(
        joke, PROMPT.format(language=LANGUAGES[language]), joke["english_joke"], key
    )


if __name__ == "__main__":
    sys.exit(main(translate_joke=translate, description=__doc__))
