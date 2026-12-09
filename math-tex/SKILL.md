---
name: math-tex
description: The typesetting standard for mathematics in LaTeX. Use when reviewing, checking, fixing or writing a .tex file that contains mathematics (a paper, thesis chapter, notes or beamer slides), with or without its PDF, and for questions on which amsmath or mathtools construct to use for a display, a line break, a fence, an equation number or a cross-reference. The wording of the mathematics belongs to math-prose.
---

# Mathematics in LaTeX

This skill governs how mathematics is set in LaTeX source and how it looks on the page.
The companion skill `math-prose` governs the sentences around it; run both when asked to review a paper as a whole.

The rules come from Swanson, *Mathematics into Type* (MiT), Krantz, *Handbook of Typography for the Mathematical Sciences* (K), Hwang, "Writing in the Age of LaTeX" (Hw), and Halmos, "How to Write Mathematics".
Where they disagree, the choice written here is the owner's.

Precedence: a journal class or style file, then this skill, then the document's own habits.
A document is "for a journal" when it loads that journal's class or says so; then leave numbering style, theorem fonts, the bibliography and page design to the class, and apply the rest.

## Review

Review is the default: report findings and leave the files as they are.

1. **Scope.** List the `.tex` files in scope, following `\input` and `\include` from the root file. A file that is commented out of the root, or empty, is out of scope; name it in the report.
2. **Profile.** `slides` for a `beamer` document; `paper` for everything else, notes and logbook entries included. State the profile in the report. The owner may name it.
3. **Preamble.** Read the root file's preamble and every file it inputs. Note the engine, the packages, the macros the document already defines, and any journal class. Write every replacement in the document's own macros; a passage that bypasses one of them (`\mathbf{1}_A` where the document defines `\ind`) is a finding.
4. **Checker.** Run `python3 <skill>/scripts/check_tex.py --only tex --chktex <the files from step 1>`. Each line is a candidate: open the line, and keep it only if the rule applies. Codes B5 and X2 break the build or a reference; report them first.
5. **Source.** Read every file in scope against [`reference/rules.md`](reference/rules.md), section by section. The checker sees single lines; reading finds the wrong environment for a display, a break in a poor place, inconsistent fences across the lines of one equation, spacing set by hand, and draft residue (notes to self, placeholder text, duplicated lines).
6. **Page.** Read the PDF for the rows of `rules.md` whose check is "PDF", and the `.log` for errors, overfull and underfull lines, and undefined references. When the PDF is missing or older than the source, compile into a scratch folder so the owner's folder is untouched: `latexmk -<engine> -f -shell-escape -interaction=nonstopmode -outdir=<scratch> <root>`; `-f` carries on past an error so references and the bibliography still resolve. A compile error is the first finding. Check in the PDF that each `\cref` prints the right name: on a shared theorem counter a lemma can print as "Theorem".
7. **Report.** Use the format under "Report".

**Re-review.** When asked to re-evaluate after the owner's fixes, review the files the owner changed in full, then compare with the earlier report: list which findings are fixed, which remain, and which faults the fixes introduced. A file the owner did not change is reported as "unchanged; earlier findings stand".

The review is done when every file in scope has findings or a "clean" verdict, every section of `rules.md` has been applied, and every checker line is either reported or listed as dismissed with its reason.

Write each finding as one replacement, in LaTeX, that the owner can paste.
Where a rule leaves a choice, make it, and name the alternative in a clause at most.

## Rules the owner has fixed

These settle points on which the sources differ.

**Number every display.**
In the `paper` profile each display carries a number: `equation`, `align`, `gather`.
First decide whether the formula should be displayed at all (`rules.md`, "Display or text"); a formula run into the text needs no number.
A starred environment, `\[ \]` or `\notag` is a finding.
An author cannot know which equation a reader or referee will want to cite (Hw 10).
One equation gets one number, however many lines it takes.

**Punctuate every display.**
A display is part of its sentence and ends with the comma or period the sentence needs, inside the environment.
Separate equations stacked in one display each end with a comma.
Where the sentence runs on after the display and its grammar takes no mark ("… \diff a" then "for $0 < a < T$"), the display ends bare; dismiss the checker line.

**Upright d, e and i, through macros.**
The differential is `\diff`, Euler's number `\eu`, the imaginary unit `\iu`.
Check that the document defines each of the three it uses, or would use once its bare `d`, `e` and `i` are replaced.
Where one is missing, report it and give the block from [`assets/macros.tex`](assets/macros.tex) to add to the preamble; that file explains how `\diff` gets its spacing.
A bare `dx` or `e^{...}` is then a finding.

**`\eu^{...}` or `\exp(...)`.**
Write `\eu^{u}` when `u` is simple.
Write `\exp(u)` when `u` holds a fraction, an integral, a sum or a superscript of its own.
Both may appear in one paragraph.
Make this replacement before judging the fence order: the new `\exp(…)` adds a level of fences.

**Fractions.**
Slash a fraction in running text and in a sub- or superscript, with enough parentheses to keep the meaning: `(a + 1)/b`.
Stack a fraction in a display.

**Blackboard bold through macros.**
Number sets and expectation (`\R`, `\N`, `\E` and their kin) are blackboard bold, each defined once in the preamble; `\mathbb` or `\symbb` in the body is a finding.
Probability may be the roman `\Pr` or a blackboard-bold macro; either passes when the document uses one sign for it throughout.

**Cross-references.**
Use `\cref` for a theorem, section, figure or table.
For an equation, write a describing noun and `\eqref`: "the age density~\eqref{eq:age-density}".
`\autoref` and a bare `\ref` are findings.

## Fences

**Explicit sizes.**
Size every fence by hand, `\bigl( ... \bigr)` up to `\Biggl( ... \Biggr)`, or through a `\DeclarePairedDelimiter` macro.
`\left`, `\right` and `\middle` are findings: they cannot span a line break, and around a sum with limits they choose a size too large.
Replace `\middle|` with `\bigm\vert` at the matching size.
Write the side on every size command, `\Biggl(` and `\Biggr)`, never `\Bigg(`: without it TeX spaces the fence as an ordinary symbol.
Parentheses of ordinary height need no size command.

**Order.**
Fences nest outward as parentheses, then brackets, then braces, and parentheses may be nested in parentheses once.
The deepest shape is `\{ [ ( ( ) ) ] \}`.
Function-argument parentheses count as a level: `\exp((a + b) f(x))` has two levels and passes; `\exp((a + g(x)) f(x))` has three, so the outer pair becomes brackets.
Three levels of parentheses, brackets inside parentheses, and braces inside either are findings.
Skipping a shape is allowed: `\{ ( ) \}` keeps the order.
A fence with a fixed meaning keeps its shape and is exempt: an interval `(a, b]`, a set `\{x : x > 0\}`, a norm, an inner product.
A pair that groups nothing, as in `((x))` or `(\eu^{a})`, is deleted rather than reshaped; that leaves the mathematics as it was.

**One shape per group across lines.**
In a multi-line equation, find the most deeply nested line and assign its fences by the order above.
Give the same group the same fence on every other line, even where a shallower line could have used parentheses, so the reader can follow a group down the lines.
This is advisory where a fence with a fixed meaning stands in the way.

## Multi-line displays

Choose the environment by what the display is.

| The display is | Construct |
|---|---|
| One equation with several verbs (MiT 3.3.5a) | `equation` with `split`, `&` before each verb |
| One equation with a long left side | `split` with `\MoveEqLeft` on the first line and `&=` on the rest; `&LHS ... \\ &\qquad= ...` is equivalent |
| One equation, right side broken at `+` or `-` (MiT 3.3.5b) | `split` with `={}&` on the first line and `&+` on the rest |
| The same, with a first line too long for that (MiT 3.3.5c) | `split` with `\MoveEqLeft`, then `&+` |
| One equation broken inside fences (MiT 3.3.5d) | `\hphantom{{}=\Bigl\{}` at the start of each continuation line |
| Several separate equations, aligned on their verbs (MiT 3.3.3) | `align`, a comma after each |
| Several separate equations, each centred | `gather`, a comma after each |
| An equation and its condition | `\qquad` before the condition |
| Cases whose entries hold integrals, sums or fractions | `dcases` (`mathtools`), which sets the entries in display style |
| A case too long for one line | `aligned[t]` inside the case, `&` at the start of each line, `&\quad +` on the continuation; the condition stays on the first line |
| Words between the lines of one equation | end the `split` and continue in a second display; `\intertext` inside `split` displaces the number |

`align` or `multline` for a single equation is a finding: `align` numbers each line as if it were its own equation, and `split` gives the one number, centred on the block.
`eqnarray` and `$$` are findings.
A `split` row has one `&`; a second one stops the build.
`aligned` as the whole body of an `equation` is a finding: use `split`. The one exception is a proof that ends in the display, below.

When a proof ends in a multi-line display, set the lines in `aligned` inside the `equation` and put `\qedhere` at the end of the last row, after the period: `… \diff t. \qedhere \end{aligned}`.
The number stays centred on the block and the box ends the last line.
Inside `split`, `\qedhere` removes the equation number; after `\end{aligned}` it centres the box on the block, away from the last line.
A blank line before or after a display starts a new paragraph; the lead-in and the display are one sentence.

A case broken over two lines:

```latex
\begin{cases}
  \begin{aligned}[t]
    &\int_\tau^{T} \ind{A}(t) \mu(t) \diff t \\
    &\quad + \ind{A}(T) \exp\Bigl(-\int_\tau^{T} \mu(t) \diff t\Bigr),
  \end{aligned}
  & \text{if } d = +1, \\[1ex]
  0, & \text{if } d = -1.
\end{cases}
```

Break before a verb where one exists, next before a conjunction outside all fences, and inside fences only when nothing else fits.
The operator starts the new line.

For a break inside fences the continuation must start to the right of the opening fence, so the reader sees that the line is still inside:

```latex
\begin{equation}
  \begin{split}
    f(x) &= g(x) \\
         &= \Bigl\{ \sum_{k=1}^{n} a_k x^k + \int_0^x g(t) \diff t \\
         &\hphantom{{}=\Bigl\{} + \frac{a}{b} h(x) - C x^2 \Bigr\} \\
         &\le C.
  \end{split}
\end{equation}
```

The `\hphantom` holds exactly what stands before the first term on the line above, and both fences have the same explicit size.
`multlined` inside the fences pushes the last line to the right margin, and `aligned[t]` leaves a gap after the fence before a sum or integral; neither meets the rule.

## Theorem bodies

A theorem body is slanted where the text font has a slanted face, and italic where it has none.
Find the text font in the preamble.
Computer Modern and Latin Modern have a slanted face; for a `fontspec` font, look for one with `fc-list : family style | grep -i '<family>'` (an "Oblique" or "Slanted" style).
Where the face exists and the body is italic, report it with a `\newtheoremstyle` that uses `\slshape`.
Where it does not exist, say nothing.
Definitions, remarks and examples have a roman body.

## Bibliography

Where no journal class decides, the default is [`assets/bibliography.tex`](assets/bibliography.tex): `biblatex` with numbered citations, the list alphabetical by author, `\textcite` for "Jones and Smirnov [18]" and `\parencite[Theorem 2]{key}` for a pinpoint.
Report a document that departs from it, with the lines to change.

## Slides profile

For a `beamer` document these rules stand: the `\diff`, `\eu`, `\iu` macros, explicit fence sizes and fence order, blackboard bold through macros, the multi-line table, and no `$$` or `eqnarray`.
These are relaxed: a display needs no number, and a number that nothing cites is a finding; display punctuation may be left out if it is left out throughout; any citation style is accepted.
The "Enunciations", bibliography and "Page" rules are not applied.

## Preamble

Follow the document's preamble, and suggest changes to it where a rule needs one: a missing `mathtools`, the three macros, a `\DeclarePairedDelimiter`, a shared theorem counter, a `cleveref` option.
Put these under "Preamble" in the report, each with the lines to add.

## Editing

When asked to fix or edit, apply the findings to the files, preamble suggestions included.
A change of environment, fence, macro, spacing or punctuation leaves the mathematics as it was; make it.
A change that could alter the mathematics (a regrouping, a slashed fraction whose parentheses are in doubt, a renamed symbol) goes in the report for the author instead.
Wording findings belong to `math-prose`; leave the wording unless asked to fix that too.
After editing, rerun the checker, and compile if the document compiled before.

## Report

```markdown
# math-tex review: <root file>

Profile: <paper | slides>. Journal class: <name | none>. PDF: <read | compiled to scratch | none>.
Scope: <files reviewed>. Out of scope: <files not input, empty files>.

## First
Faults a reader sees: compile errors, undefined or wrong references, overprinting, lines in the margin, draft residue.
- `<file>:<line>` <fault> → <fix>

## Preamble
- <what to add or change, with the lines>

## Findings
### <file>
- `<file>:<line>` <rule, with its source> — `<source as written>` → `<replacement>`

## Consider
- `<file>:<line>` <advisory rule> — <suggestion>

## For the author
Suspected slips in the mathematics, seen while reading; not checked.
- `<file>:<line>` <what looks wrong>

## Dismissed
- `<file>:<line>` [<code>] <why the rule does not apply>

## Clean
- <files with no findings>
```

In a fix task, the "Findings" list holds what was applied, and "For the author" also holds what was left alone and why.
Group repeated findings of one rule in one file under a single entry that lists every line.
Give the count of findings per rule at the end.
