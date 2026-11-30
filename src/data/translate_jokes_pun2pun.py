"""Translate English jokes from Pun2Pun-style JSON using the CVO strategy."""

import sys

from translate_rjokes import LANGUAGES, main, request_translation

# English rendering of thirdparty/Pun2Pun/infer/translation/openai_infer_cvo.py.
PROMPT = """A homophonic pun uses two words with the same or similar
pronunciation and different meanings to create wordplay.
A homographic pun uses one word that can be understood in two ways, or two
words with the same or similar written forms and different meanings.

The following Constant-Variable Optimization theory can help you complete
the task.

This is a task of translating a pun from the source language into a pun in
the target language. Focus mainly on word choice. Apply Constant-Variable
theory to improve the translation. The steps and definitions of the three
constants and three variables are given below.

### Introduction to Constant-Variable Theory

Constants and variables are the basic elements for analyzing the structure of
puns in translation. Puns often use different combinations of words in the
source and target languages. To preserve their meanings accurately, break
down and match the constants and variables.

#### Three Constants (Source Meanings, SMs)

1. **Constant 1 (SM1)** is the core word or phrase that carries the pun in the
   source language. It has two meanings at the lexical or semantic level.
   It is one word or phrase, written as [SM1].

2. **Constant 2 (SM2)** consists of two elements, written as [A, B].
   - **A (Anchor)** is the semantic basis that guides the reader to recognize
     the pun, typically a key concept or semantic association that directly
     brings its meaning to mind.
   - **B (Bridge)** is the supporting word that combines with SM1 to create
     the pun's meaning.

3. **Constant 3 (Source Pragmatic Meaning, SPM)** is the pragmatic meaning of
   the overall pun effect in the source language. It comes from combining
   SM1 with the bridge B. It is a pair of words, written as [SM1 + B].

#### Three Variables (Target Meanings, TMs)

1. **Variable 1 (TM1)** is a core word or phrase in the target language
   selected by enumerating possibilities around SM1. It should recreate the
   two source meanings and form the basis of the target pun. It is one word
   or phrase, written as [TM1].

2. **Variable 2 (TM2)** supports the pun in the target language and
   corresponds to SM2. It can combine both meanings of SM2 or use just one
   when that makes the pun sound natural. It is one word or phrase, written
   as [TM2].

3. **Variable 3 (Target Pragmatic Meaning, TPM)** is the pragmatic meaning
   that recreates the overall pun effect in the target language. It draws on
   TM1 and TM2 to recreate the source's two meanings and its rhetorical
   effect. Write the pair as [TPM1, TPM2].
   - For a homophonic effect, give the two similarly pronounced words,
     for example [嗅, 锈].
   - For a double-meaning effect, give the two senses, for example
     [“金钱”豹, “钱”的味道].

Identify the three constants, enumerate variables around them, and adjust
the wording of the variables to match the three pairs as closely as
possible: SM1-TM1, SM2-TM2, and SPM-TPM.

Your task:
Translate the supplied English pun into {language}. Preserve the original
pun effect as much as possible or recreate a pun in the target language.

Think through the CVO steps, then put only your final answer in
translated_joke. Set translatable to true if the result preserves the
humour on its own and false otherwise."""


def translate(joke, language, key):
    sentence = joke["sentence"]
    return request_translation(
        {"english_joke": sentence, "explanation": ""},
        PROMPT.format(language=LANGUAGES[language]), sentence, key,
    )


if __name__ == "__main__":
    sys.exit(main(translate_joke=translate, description=__doc__))
