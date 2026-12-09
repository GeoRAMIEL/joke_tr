"""Translate English jokes using Pun2Pun's original CVO conversation format."""

import re
from pathlib import Path
import sys
from textwrap import dedent

if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from src.data.filter_rjokes import DEFAULT_MODEL, create_response
from src.translate.translate_rjokes import main

# English translation of the prompt in
# thirdparty/Pun2Pun/infer/translation/openai_infer_cvo.py.
PROMPT = """
A homophonic pun uses two words that sound the same or similar but have
different meanings.
A homographic pun uses a single word that can be understood in two different
ways, or two words that have the same or similar written forms but different
meanings.

The following Constant-Variable Optimization theory can help you complete the
task.

This is a task of translating a pun from the source language into a pun in the
target language. Focus primarily on word choice. Apply Constant-Variable
theory to improve the translation. The steps and the definitions of the three
constants and three variables are given below.

### Introduction to Constant-Variable Theory

**Constants** and **variables** are the basic elements used to analyze the
structure of puns in translation. Puns in the source and target languages often
use different combinations of words. To preserve their meanings accurately,
break down and match the constants and variables.

#### Three Constants (Source Meanings, SMs)

1. **Constant 1 (SM1)** is the **key word or phrase in the source language
   where the pun occurs**. It carries the pun and has two lexical or semantic
   meanings.
   - It is one word or phrase, written as [SM1].

2. **Constant 2 (SM2)** consists of two elements:
   - **A (Anchor)** is the semantic basis that guides the reader to recognize
     the meaning of the pun, usually a key concept or semantic association
     that directly evokes that meaning.
   - **B (Bridge)** is the supporting word that combines with Constant 1 to
     produce the pun's meaning.

   Write Constant 2 as [A, B].

3. **Constant 3 (Source Pragmatic Meaning, SPM)** is the pragmatic meaning of
   **the overall pun effect in the source language**. It comes from combining
   Constant 1 with the Bridge from Constant 2.
   - It is a pair of words, written as [SM1 + B].

#### Three Variables (Target Meanings, TMs)

1. **Variable 1 (TM1)** is a key word or phrase in the target language found
   by **enumerating possibilities around source-language Constant 1**. It
   should recreate the two source meanings and form the basis of the pun in
   the target language.
   - It is one word or phrase, written as [TM1].

2. **Variable 2 (TM2)** supports the pun in the target language and
   corresponds to Constant 2. There are usually two possibilities:
   - Combine both meanings of Constant 2 (SM2).
   - In some cases, select only one meaning so the pun sounds natural.
   - It is one word or phrase, written as [TM2].

3. **Variable 3 (TPM)** is the pragmatic meaning that recreates the overall
   pun effect in the target language. It draws on the meanings of Variables 1
   and 2 to recreate the two source meanings (TPM1, TPM2) and the rhetorical
   effect of the pun.
   - It is a pair of words, written as [TPM1, TPM2].
   - For a homophonic effect, use two homophones, such as [scents, cents].
   - For a homographic effect, use two meanings of the same word, such as
     [bank of a river, bank that holds money].

Identify the three constants, enumerate variables around the constants, and
adjust the wording of the variables to match the three pairs as closely as
possible: SM1-TM1, SM2-TM2, and SPM-TPM.

Your task:
Translate the English pun into {language}. Preserve the original pun effect as
much as possible or recreate a pun in the target language.

Let's think step by step like this (Use English indicators "Analysis:" and "Final Answer:", keep your final answer in one line, no further explanation after):

Analysis:
1. ...
2. ...
3. ...
...

Final Answer:
...
"""


def translate(joke, language, key):
    sentence = joke["sentence"]
    prompt = PROMPT.format(language=language.capitalize())
    response = create_response({
        "model": DEFAULT_MODEL,
        "messages": [
            {"role": "system", "content": dedent(prompt)},
            {"role": "user", "content": sentence},
        ],
    }, key, endpoint="https://api.openai.com/v1/chat/completions")
    try:
        message = response["choices"][0]["message"]
    except (KeyError, IndexError, TypeError) as error:
        raise ValueError("OpenAI response is missing its assistant message") from error
    if message.get("refusal"):
        raise ValueError("OpenAI refused to translate the joke")
    answer = message.get("content")
    if not isinstance(answer, str) or not answer.strip():
        raise ValueError("OpenAI returned an empty translation")
    final_answer = re.search(r"Final Answer:\s*(.+)$", answer, re.DOTALL)
    return {
        "english_joke": sentence,
        "explanation": "",
        "translated_joke": final_answer[1].strip() if final_answer else answer,
        "full_reply": answer,
    }


if __name__ == "__main__":
    sys.exit(main(translate_joke=translate, description=__doc__))
