---
name: math-prose
description: The writing standard for mathematical prose. Use when writing, editing or reviewing text that states or proves mathematics (a paper, thesis chapter, proof, derivation, notes or slides, in LaTeX, Markdown or Quarto), including theorem statements, definitions, notation choices and the sentences around equations. How the mathematics is typeset in LaTeX belongs to math-tex.
---

# Mathematical prose

This skill governs the sentences that carry mathematics: how a statement is worded, how symbols sit in a sentence, how notation is chosen and how a proof is told.
The companion skill `math-tex` governs LaTeX source and the typeset page; run both when asked to review a paper as a whole.

The rules come from Halmos, "How to Write Mathematics" (H, by section), Hwang, "Writing in the Age of LaTeX" (Hw, by item), Swanson, *Mathematics into Type* (MiT) and Krantz, *Handbook of Typography for the Mathematical Sciences* (K).
Where they disagree, the choice written here is the owner's.

Precedence: the journal's style, then this skill, then `sci-prose`.
In a paper this skill replaces these `sci-prose` rules: address the reader as "you", numbered imperative steps, the three-word limit on noun clusters, and the Google guide as fallback.

## Review

Review is the default: report findings and leave the text as it is.

1. **Scope.** List the files in scope, following `\input` and `\include` from the root file.
2. **Profile.** `slides` for a presentation; `paper` for everything else, notes and logbook entries included. State it in the report.
3. **Notation list.** Read the whole document once and list every symbol with the place it is defined and each meaning it is given. A symbol here is a letter or macro that names an object of the paper: leave out bound variables (integration variables, summation indices, dummy arguments) and standard operators (`\Pr`, `\E`, `\exp`). Judge two symbols on the page, not in the source: a macro and a raw letter that print alike are one symbol. A figure caption counts as a place of definition. The list is the evidence for the rules under "Notation"; the report shows only the symbols with a problem, and a count of the rest.
4. **Checker.** Where the text is LaTeX and `math-tex` is installed, run its `scripts/check_tex.py --only prose <files in scope>`. Each line is a candidate: open it and keep it only if the rule applies.
5. **Read.** Read every file against each section below, captions and footnotes included.
6. **Report.** Use the format under "Report".

The review is done when every file in scope has findings or a "clean" verdict and every symbol is on the notation list.

Write each finding as one replacement the owner can paste, and collapse repeats of one rule in one file into a single entry that lists every line.

## Statements

State a theorem before its proof and before the discussion that leads to it; a reader follows a proof better knowing what is being proved (H 11).
"Thus we have proved" followed by the theorem is a finding.

Write a theorem as one sentence where possible (H 11): an implication, or a declaration under hypotheses already in force.
Keep "without loss of generality" and "moreover, by Theorem 1" in the proof.
A theorem with a list of hypotheses and a list of conclusions is a theory; name the concept the hypotheses describe.

State the hypotheses before the conclusion, and only the hypotheses the conclusion needs.
Mention the trivial case and say whether it is included (H 11).

Say where each statement stands: proved here, proved elsewhere with a citation, assumed, conjectured, or not known (H 10).
"Obvious" and "easy to see" are for what is true and takes the reader a moment; where they would stall, give the argument or the citation.

## Symbols in sentences

Start every sentence with a word, and every clause after a comma with a word (H 17; K 1.2).

> Poor: "$H(s)$ is the level of the search at time $s$."
> Repair: "The level of the search at time $s$ is $H(s)$."

Separate two formulas with a word (H 17). A list of formulas after "where" or "with", as in "where $a > 0$, $b > 0$ and $c > 0$", is already separated by its sentence.

> Poor: "For invertible $X$, $X^*$ is also invertible."
> Repair: "For invertible $X$, the adjoint $X^*$ is also invertible."

Read each symbol the same way every time: `\in` is the verb "is in".
Write "if $x \in A$, then $x \in B$"; write "for $x$ in $A$" with the word (H 17).
A relation symbol standing for a verb inside a phrase, as in "a number $\le 3$", becomes words. A condition after "for" or "let", as in "for $0 < a < T$", is a formula and stays.

Write "for every", "there exists", "implies" and "if and only if" as words in running text (H 14).
Keep the symbols for a displayed formula that is about logic.

Name the function, not its value: "the function $f$", or "$z \mapsto z^2 + 1$", never "the function $z^2 + 1$" (H 15; K 1.2).

Use no letter only once (H 16): a symbol named in a statement and never used again is a finding. Bound variables are exempt.

> Poor: "Every continuous function $f$ on a compact space is bounded."
> Repair: "Every continuous function on a compact space is bounded."

Cite an equation by a noun and its number: "substituting the series (2.4) into the area formula (1.7)" (Hw 10).
The noun is lower case; "Theorem 2" and "Figure 3" are capitalised (MiT 6.4).
"$g$ satisfies (1)" is wrong when (1) is written for $f$: write "(1) holds with $g$ in place of $f$", or name the property.

## Words

Write "each", "every" or "some", never "any": "any" reads as either quantifier (H 14; Hw).
Follow every mathematical "if" with "then" (H 17).
Recast "if $p$, then if $q$, then $r$" as "if $p$ and $q$, then $r$".

Define a symbol at or before its first use (H 6).
"Where" may follow a display or formula to name the symbols that formula introduces.
A "where" clause that brings in a quantifier or a hypothesis is a finding, because it changes what the sentence before it claimed (H 14).

> Poor: "If $n$ is sufficiently large, then $|a_n| < \varepsilon$, where $\varepsilon$ is a preassigned positive number."
> Repair: "If $\varepsilon$ is a preassigned positive number and $n$ is sufficiently large, then $|a_n| < \varepsilon$."

Use a technical term in its exact sense and in one sense: a "sequence" has an order, statements that have been proved are not "equivalent", "contain" is for $\in$ and "include" for $\subset$ (H 15).
Coin a term only when no existing one serves.

Spell out "if and only if", "such that", "with respect to" and "without loss of generality".
"i.e." and "e.g." are allowed; punctuate them one way throughout.
"cf." means "compare", and "see" points to a source (Hw 2).

## Person and mood

Prefer the imperative where it fits: "Let", "Suppose", "Substitute $p$ for $q$", "To find $P$, multiply $q$ by $r$" (H 13).
"We" means the author and the reader together: "we obtain", "we can now prove".
"We" may also name the authors for what the authors did: "we simulated 1000 trees".
Write neither "I" nor "one".
"Given" comes from a verb: "given $p$, find $q$", never "given $p$, there is a $q$". Conditioning in probability, "given $Z = z$, the ages are independent", is standard and stays.
A document that mixes these conventions has a finding at each minority use.

## Notation

Choose notation before writing and keep it (H 6; K 1.2).
The hard findings, each shown by the notation list:

- a symbol with two meanings;
- a concept with two symbols;
- a symbol used before it is defined, or never defined;
- a letter used only once.

Keep the letters the field has frozen for their usual objects: $n$ for an integer, $\varepsilon$ for a small positive number (H 6).
Keep families of letters in harmony: $ax + by$ or $a_1 x_1 + a_2 x_2$, never $a x_1 + b x_2$.
Reserve $\in$ for membership and $\varepsilon$ for the number.
Prefer a word to a symbol where the word is as short and as exact (H 16; Hw 5).

Report these under "Consider": stacked accents, an embellishment under a letter, an index list long enough to read better as arguments, a large expression used as an argument without a name (K 1.2; MiT 2.4.6).

## Proofs and derivations

Write a proof forward, from what is known towards what is wanted (H 16).
A chain of equalities is welcome, and each step that is not routine carries its reason: in a sentence before the display, in a clause after it, or in a short line of text between its lines.
Report an unexplained step under "Consider" with the reason you would add.

When two proofs share their steps, the shared part is a lemma (H 12).
"By the same method as in Theorem 1" is a finding where the method could be stated once.

Repeat a parallel statement in the same words in the same order, and say which words changed (H 12).

## Punctuation and spelling

Punctuate a formula as the clause it is: a display ends with the comma or period its sentence needs (H 17; MiT 2.6).
A clause set off by commas takes two commas: "$a_x = b$, $x > 1$, is a class of functions" (MiT 2.6.3).
Place a period or comma outside closing quotation marks unless it belongs to the quotation (H 19; MiT 2.6.4).

Use an en dash between two people's names and in a range, and a hyphen inside one person's name and inside a compound: "Heine–Borel", "pages 3–42", "finite-dimensional space" (K 3.3; MiT 2.6.5).
Keep the document's own spelling variety and its own habit for prefixes ("nonnegative" or "non-negative").
Report the minority form as an inconsistency.

Give a cited result its place in the source: a theorem, section or page number (Hw 3).
Name the authors in the sentence when the citation is its subject or object: "Jones and Smirnov [18] show", never "[18] shows" (Hw 4).

## Slides profile

In a presentation these rules stand: everything under "Notation", "any", "if and only if" spelled out, and symbols read one way.
These are relaxed: fragments may replace sentences, a formula may start a line, and a display may go unpunctuated if all do.
"Statements" and "Proofs and derivations" apply only to what the slides claim to prove.

## Editing

When asked to edit or rewrite, apply the rules to the text.
Leave an equation, a definition and a theorem statement as written, and put the proposed change in the report for the author.
A clearer sentence that alters the mathematics is a wrong result.
Keep every qualifier that changes the meaning, such as "almost surely" or "for sufficiently small $h$".

## Report

```markdown
# math-prose review: <root file>

Profile: <paper | slides>. Scope: <files reviewed>. Out of scope: <files not input, empty files>.

## First
At most ten findings, ranked by how much they cost a reader: an unproved step, a wrong or circular reference, a symbol never defined, an unfinished proof, draft residue (notes to self, and journal-template placeholder text).

## Notation
| Symbol | Meaning | Defined at | Problem |

## Findings
### <file>
- `<file>:<line>` <rule, with its source> — "<the passage>" → "<the replacement>"

## Consider
- `<file>:<line>` <advisory rule> — <suggestion>
- Grammar and typos: <one list of `file:line` and fix>
- Claims outside the mathematics (about the data or the application) that need support: <list>

## For the author
Suspected slips in the mathematics, seen while reading; not checked.
- `<file>:<line>` <what looks wrong>

## Clean
- <files with no findings>
```

List in the notation table every symbol with a problem, and state how many symbols had none.
