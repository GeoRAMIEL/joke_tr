# Context-Driven Pun Translation

## Objective

Translate a pun-based joke from the source language into the target language while preserving as much of its original meaning, context, and humour as possible.

The original pun does not necessarily need to be preserved. If it cannot be translated effectively, discover alternative puns in the target language that are relevant to the original joke's context and reconstruct the joke around them.

Follow the steps below.

## Step 1: Analyze the original joke

- Identify the original pun, its alternative interpretations, and its linguistic mechanism.
- Explain how the context makes the pun humorous.
- Identify any additional humour mechanisms, such as incongruity, misunderstanding, irony, or literal interpretation.
- Extract significant keywords and contextual concepts, including those unrelated to the original pun. Include both explicit keywords and relevant implicit concepts.
- Distinguish essential contextual elements from details that can be modified during translation.

## Step 2: Expand keywords in the target language

For each keyword or contextual concept identified in Step 1:

- Find corresponding words and expressions in the target language.
- Expand them to include synonyms, semantically associated words, idioms, colloquial expressions, and related concepts.
- Explore additional levels of semantic association where useful, while maintaining relevance to the original context.
- Organize the resulting words and expressions into relevant semantic domains.

Do not restrict the search to translations of the original pun word or its alternative meanings.

## Step 3: Discover target-language pun opportunities

Examine the words and expressions discovered in Step 2 to identify potential wordplay, including:

- Homophones and near-homophones.
- Homographs and polysemous words.
- Alternative interpretations of idiomatic expressions.
- Literal and figurative interpretations.
- Alternative segmentation or grammatical interpretations.

In particular, search for linguistic intersections between different semantic domains of the original joke.

For each promising pun opportunity:

- Identify the pun word or expression.
- Specify its alternative interpretations.
- Explain how each interpretation relates to the original context.
- Assess whether the wordplay can support a coherent and humorous joke in the target language.

Prioritize puns whose alternative interpretations are meaningfully grounded in the original context. Reject arbitrary word associations, invalid homophones, and ambiguities that require excessive explanation.

## Step 4: Reconstruct candidate jokes

Generate multiple translated jokes using different promising pun opportunities from Step 3.

For each candidate:

- Reconstruct the setup and punchline around the selected target-language pun.
- Preserve essential contextual elements, narrative relationships, and humorous intent.
- Preserve as much of the original literal meaning as possible without compromising humour or naturalness.
- Modify nonessential details when necessary to accommodate the new pun.
- Ensure that the setup provides sufficient context for the audience to recognize the wordplay.
- Keep the joke concise and avoid unnecessary explanations within the joke itself.
- Ensure that the result sounds natural to a native speaker of the target language.

Explore genuinely different pun opportunities rather than merely generating several phrasings of the same joke.

## Step 5: Evaluate and rank candidates

Evaluate each candidate according to the following criteria:

1. **Humour:** Is the reconstructed joke genuinely amusing? Does the punchline provide an effective and recognizable humorous surprise?
2. **Pun validity:** Does the pun contain recognizable alternative interpretations supported by the linguistic properties of the target language?
3. **Contextual relevance:** Are the alternative interpretations meaningfully connected to the original joke's contextual elements, rather than merely inserted into the original setting?
4. **Semantic fidelity:** How well does the candidate preserve the original joke's meaning, setting, characters, actions, and narrative relationships?
5. **Naturalness:** Does the joke sound fluent, idiomatic, and natural in the target language?
6. **Conciseness:** Does the joke deliver its punchline effectively without unnecessary wording or explanation?

For contextual relevance, consider whether replacing a significant contextual element with an unrelated alternative would weaken the pun. A contextual element that can be arbitrarily replaced without affecting the humour may not be meaningfully integrated into the joke.

Reject candidates with invalid wordplay or incoherent punchlines. Rank the remaining candidates, prioritizing humour, pun validity, and contextual relevance while balancing fidelity and naturalness.

## Step 6: Select and refine the final translation

Select the highest-quality candidate and refine its wording, rhythm, setup, and punchline.

Reevaluate the refined joke to ensure that the changes have not weakened its wordplay or introduced unnatural expressions.

If none of the candidates is satisfactory, return to Steps 2–4 and explore additional pun opportunities. Do not force an unsuitable pun into the translation.

If no satisfactory translation can be produced after further exploration, return the best available candidate and explicitly indicate its limitations.

## Output

Return one JSON object. Fill in `conex_work` as you carry out the steps, before giving the final translation:

- `source_analysis` covers the setup, punchline, mechanisms, and essential versus flexible details.
- `keyword_expansion` lists source concepts with their target-language associations, grouped by semantic domain. Include concepts from outside the original pun.
- `pun_opportunities` lists the target expressions, their readings, and how each reading connects to the source context. Include rejected options with concrete reasons.
- `candidate_jokes` lists complete target-language drafts in numbered order. For puns, draft options based on distinct mechanisms when viable.
- `candidate_ranking` compares the numbered drafts using the evaluation criteria above and gives their order.
- `selection_and_refinement` identifies the selected draft, explains the edits made, and records any limitations.

For a non-pun, record the source mechanism, target phrasing considered, draft comparison, and selection. Use an empty `pun_opportunities` array. If a pun yields no viable alternatives, record the options tested and why they failed.

Finish with `translatable` and `translated_joke`. Set `translatable` to `true` when the selected version preserves the humour as a standalone joke in the target language. Otherwise set it to `false` and give the best available rendition. Include the complete setup and punchline with meaningful line breaks in `translated_joke`. Emit the JSON object directly, with no surrounding text or Markdown fences.
