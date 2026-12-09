---
name: sci-prose
description: The writing standard for research-software documentation. Use when writing or editing a README, docs page, docstring, Quarto or R Markdown narrative, changelog or code comment in a research or scientific repo, and when reviewing such text, including under /sci-review.
---

# Scientific prose

This skill governs the prose of a research repo: READMEs, docs pages, docstrings, Quarto and R Markdown narrative, changelogs and code comments.
Papers, proofs and other mathematical writing follow the `math-prose` skill, and their LaTeX follows `math-tex`.
Apply the rules to text you write.
Leave other text as it is unless asked to review it.

The rules come from three sources:

- the [Google developer documentation style guide](https://developers.google.com/style), the default for anything this skill does not settle;
- three rules from ASD-STE100 Simplified Technical English: one word per meaning, one instruction per sentence, and noun clusters of at most three words;
- mathematical-writing convention, stated in the `math-prose` skill.

Precedence: the repo's own stated conventions, then this skill, then the Google guide.
The owner's standing rules count as the repo's conventions.

## Reader

Name the reader before writing.

- A README reader decides whether and how to use the repo.
- A docstring reader is a caller who will not read the body.
- A Quarto narrative reader is a scientist checking a result.
- A changelog reader decides whether to upgrade.

Define a term when that reader would not know it.

An instruction file for an agent (a skill, `CLAUDE.md`) follows the `writing-for-agents` skill where it is installed.
Of this skill, Terms and Sentences apply to it.

## Terms and notation

Use one name per concept and one concept per name, across prose, code and figures.
Choose the term the field uses.
Keep it.
A reader who meets a second name assumes a second concept.

> Poor: "the cohort", "the sample" and "the study group" for one set of patients.
> Repair: "the cohort" throughout.

Add a notation table to any document with more than a handful of symbols.
Its columns are symbol, meaning, units and name in code.
Spell out an abbreviation at first use unless the field treats it as a word.

## Sentences

Write one idea per sentence.
A sentence may be long when the idea is long; a definition, a theorem statement or a derivation step stays whole.

Make the actor the subject.
Use the passive when the actor is unknown or beside the point.

> Poor: "The threshold was changed by us to 0.05."
> Repair: "We changed the threshold to 0.05."

In a procedure, give each step its own sentence and put its condition first.

> Poor: "Run `make data` and then, if the cache is stale, delete `cache/`."
> Repair: "If the cache is stale, delete `cache/`. Run `make data`."

Give every pronoun, and every "this", one possible referent.

> Poor: "The model reads the config and the schema. This fails when it is missing."
> Repair: "The model fails when the schema is missing."

Keep noun clusters to three words or fewer.
Break a longer one with a preposition.

> Poor: "patient outcome prediction model validation set"
> Repair: "the validation set for the outcome model"

Write in the present tense.

## Documents

Give each paragraph one topic and state it in the first sentence.
Keep instructions apart from explanation.
Number the steps.
Use the imperative.
Address the reader as "you".

Say why a component exists and what it assumes.
The code says what it does.
State assumptions, limitations and dependencies where the reader meets them.
Give an example the reader can run in place of a description of one.

Describe the project as it is.
History belongs in git and, after a first release, in the changelog.
Leave change words such as "previously" and "replaces" out of docs.

## Scientific claims

Make it plain whether a statement is an assumption, a method, a result or an interpretation: a reader who cannot tell does not know what to check and what to question.

Give a measured or estimated quantity with its unit and its uncertainty.
Say what the uncertainty is, such as a standard error or a 95% interval.
Use no more digits than the uncertainty supports.
Give a count or an exact value exactly.
State a dimensionless quantity as such where a reader could expect a unit.

> Poor: "The half-life is 4.3817 h."
> Repair: "The half-life is 4.4 h (95% CI 4.0 to 4.8)."

Cite the equation, table or section that a formula or value comes from.
Give a fact taken from an outside source its source and the date it was read.
State what was not checked.

## Mathematics

When the text contains equations, follow the `math-prose` skill where it is installed.
In short:

- Define each symbol at or before first use.
- Give each symbol one meaning.
- Follow the notation of the cited source.
- Match the names in the code, so a reader can move between the text and the script.
- Start a sentence with a word, never a symbol.
- Punctuate displayed equations as part of their sentence.
- Make it plain whether a statement is a definition, an assumption, an exact result, an approximation or a heuristic.
- Never trade precision for brevity.

## Repo conventions

Keep the spelling variety the repo uses.
Keep the semantic line breaks where the repo uses them; the `sembr` skill covers them.

## Editing and reviewing existing text

When asked to edit or rewrite text, apply the rules to it.
When asked to review text, or when called from `/sci-review`, report findings.
Leave the text as it is.
Each finding quotes the passage with its `file:line`, names the rule and gives the replacement, or names what is missing.

In both cases, leave an equation, a definition or a theorem statement unchanged.
Flag the proposed change to the author.
Clearer wording that alters the mathematics is a wrong result.

A review is done when every document in scope has findings or a "clean" verdict.
