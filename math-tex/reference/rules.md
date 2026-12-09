# Rule table

One row per rule.
"Source" gives the section: MiT is Swanson, *Mathematics into Type* (updated edition, AMS, 1999); K is Krantz, *Handbook of Typography for the Mathematical Sciences*; Hw is Hwang, "Writing in the Age of LaTeX".
"Code" is the code `scripts/check_tex.py` prints; a row without one is checked by reading the source, the `.log` or the PDF, as "Check" says.
A row marked *advisory* goes in the report's "Consider" list.

## Contents

- [Spacing](#spacing)
- [Symbols and type](#symbols-and-type)
- [Fractions, exponents and scripts](#fractions-exponents-and-scripts)
- [Fences](#fences)
- [Display or text](#display-or-text)
- [Breaking in text](#breaking-in-text)
- [Displays](#displays)
- [Numbers and cross-references](#numbers-and-cross-references)
- [Enunciations](#enunciations)
- [Text typography](#text-typography)
- [Page](#page)

## Spacing

TeX sets most spacing from the class of each symbol, so the rule is to give each symbol its class and to add by hand only the spaces listed here.

| Rule | Source | Construct | Check |
|---|---|---|---|
| No space between a number and the symbol it multiplies, or around fences and scripts | MiT 3.1.2 | Type nothing; remove `\,` and `~` put there by hand | source |
| Thin space around a verb (`=`, `\le`, `\in`, `\to`) and a conjunction (`+`, `\cup`, `\otimes`) | MiT 3.1.3a-b; K 2.7 | Automatic for relation and binary symbols; give a new one its class with `\mathrel{}` or `\mathbin{}` | source |
| A sign used as an adjective (`-2`, `\pm 3`) has no space after it | MiT 3.1.3c | Automatic at the start of a formula or after a verb or opening fence; after `&` in an alignment write `{}-x` only when the sign is binary | PDF |
| Thin space after the commas of a list | MiT 3.1.3d | Automatic; write `x_1, \dots, x_n`, never `x_1,\dots,x_n` joined by hand kerns | source |
| Thin space before a differential | MiT 3.1.3e, 3.1.3i | `\diff` (see `assets/macros.tex`); TeX adds no space before a bare `d` | M2 |
| Thin space after a roman function name, none before a fence | MiT 3.1.3f; K 2.8 | `\sin`, `\log`, `\exp`; a new name through `\DeclareMathOperator` or `\operatorname` | M3 |
| Thin space around a single bar or a colon used as a symbol | MiT 3.1.3g | `\mid` for "given" and "such that", never a bare `|`; `\colon` in `f\colon A \to B`; `\lvert x \rvert` for paired bars | M5 |
| Thin space before a back subscript | MiT 3.1.3h | `a\,{}_2x`, or `\prescript` from `mathtools` | source |
| Thick space before the parenthesis of a congruence | MiT 3.1.4a | `\pmod{q}`; `\bmod` for the binary operator | source |
| Thick space before a condition in text | MiT 3.1.4b | `$t_n$ $(n = 1, 2, \dots)$` as two formulas, or `\ (n = 1, 2, \dots)` | source |
| Em quad between a formula and words in a display, and around a conjunction | MiT 3.1.5; K 2.7 | `\quad\text{for some } q`, `\quad\text{or}\quad` | source |
| Two-em quad between two equations on one line, and before a condition on the equation | MiT 3.1.6; K 2.7 | `x = a, \qquad y = b`; `x^n = A \qquad (n = 0, 1, \dots, p)` | source |
| Multiple integrals share their spacing | K 2.7 | `\iint`, `\iiint`; never `\int\!\!\int` | source |
| No space set by hand where TeX spaces the symbols | MiT 3.1.2-3.1.3; K 2.7 | remove `\!\cdot\!`, `\quad,` and kin; give a symbol its class instead | K1 |

## Symbols and type

| Rule | Source | Construct | Check |
|---|---|---|---|
| A variable is italic wherever it stands, including alone in text | MiT 2.3.1; K 2.8 | `$x$` in running text | source |
| An abbreviation of a word is roman: functions, operators, named properties, subscripts that are labels | MiT 2.3.2, 2.4.5, Table 5 | `\DeclareMathOperator`, `\operatorname`; `x_{\mathrm{max}}`; `\text{}` only for words of the sentence | M3 |
| The differential, Euler's number and the imaginary unit are upright | house rule (ISO 80000-2) | `\diff`, `\eu`, `\iu` from `assets/macros.tex` | M0, M2 |
| Number sets and the expectation sign are blackboard bold, each through a macro; probability is `\Pr` or a blackboard-bold macro, one sign throughout | K 2.8; MiT 2.4.8e, Table 5 | `\R`, `\N`, `\E` defined once in the preamble; `\Pr` | M1 |
| A vector is bold, not an arrow | MiT 2.4.8a | one macro, such as `\vect{x}` | source |
| One embellishment per letter; none under a letter | MiT 2.4.6; K 1.2, 2.8 | a superscript mark (`A'`, `A^*`, `A^\sim`), or another alphabet; *advisory* | source |
| A wide hat, tilde or bar over a group gives way to a function-style name | MiT 2.4.7; K 1.2 | `\mathcal{F}(A + B)` for a wide hat; `(A + B)^\sim`; *advisory* | source |
| A long index list is an argument list | K 1.2; MiT App. A 13 | `E(j_1, \dots, j_k)` for `E_{j_1 \dots j_k}`; *advisory* | source |
| A matrix or large expression used as an argument gets a name first | K 1.2 | "Let $A = \dots$ and consider $F(A)$"; *advisory* | source |
| Dots are a command, and sit on the axis between operators | K 2.8 | `\dots` (amsmath picks the height); `\dotsb`, `\dotsc` when it cannot tell | M4 |
| Angle brackets are their own symbols | MiT 2.4.3 | `\langle x, y \rangle`, never `< x, y >` | source |
| Radicals in one formula stand at one height | K 2.8 | `\sqrt{\mathstrut a}`; a power `(a - b)^{1/2}` in text | PDF |

## Fractions, exponents and scripts

| Rule | Source | Construct | Check |
|---|---|---|---|
| A fraction in running text is slashed, with parentheses that keep the meaning | MiT 2.4.1a, 2.5.2; K 1.2 | `(a + 1)/b`; `\sin(a/x)`, not `\sin a/x` | R1 |
| A fraction in a sub- or superscript is slashed | MiT 2.4.1d; K 1.2 | `x^{1/2}`, `y_{(a+b)/(x-z)}` | R1 |
| A fraction in a display is stacked, unless every line of the display fits slashed with no loss of clarity | MiT 2.5.2a | `\frac`; never `\tfrac` beside `\frac` in one display | source |
| A numerical fraction in text is a case fraction or slashed | MiT 2.4.1b | `\tfrac12`, or `1/2` | source |
| `e` with a simple exponent; `exp` when the exponent holds a fraction, integral, sum or its own superscript | MiT 2.4.2c, App. A 5; K 1.2 | `\eu^{-\lambda t}`; `\exp\Bigl(-\int_0^a \lambda(t) \diff t\Bigr)` | E1, M2 |
| Limits sit above and below in a display and beside in text | MiT 2.4.4, 2.4.5 | Automatic; never `\limits` or `\displaystyle` in running text | source |
| A superscript sits over its subscript, except in tensor notation | MiT 2.4.2b | `x_i^n`; `T^{a}{}_{b}` to stagger | source |
| Binomial coefficients and matrices are displayed, or set small in text | MiT 2.4.8c-d | `\binom`, `pmatrix` in a display; `\tbinom`, `psmallmatrix` in text | PDF |

## Fences

| Rule | Source | Construct | Check |
|---|---|---|---|
| Every fence has an explicit size | K 2.8; house rule | `\bigl( \bigr)`, `\Bigl[ \Bigr]`, `\biggl\{ \biggr\}`; `\bigm\vert` for a middle bar; or `\DeclarePairedDelimiter` | F1 |
| A size command names its side | house rule | `\Biggl(` and `\Biggr)`, `\bigm\vert`; never `\Bigg(` | F3 |
| The size clears the tallest thing inside, not its limits | K 2.8 | around a `\sum` with limits, `\biggl( \biggr)`, one step below what `\left` picks | PDF |
| Fences nest outward as `( )`, `[ ]`, `\{ \}`; parentheses may be doubled once | MiT 2.4.3; house rule | deepest shape `\{[(( ))]\}`; see `SKILL.md` | F2 |
| A pair that opens on one line and closes on another has one size | K 2.6 ex. III | the same `\Bigl`/`\Bigr` on both lines | source |
| Lines broken inside a fence stay visually inside it | MiT 3.3.5d | see "Multi-line displays" in `SKILL.md` | PDF |
| Fences are balanced | MiT 2.4.3, 2.6.1 | count pairs; `chktex` warnings 9, 10, 17 | chktex |

## Display or text

| Rule | Source | Construct | Check |
|---|---|---|---|
| A formula that spreads the lines of a paragraph is displayed | MiT 2.4.1a, 2.4.8d; K 1.3 | a stacked fraction, limits on a sum, a matrix, compound scripts | R1, PDF |
| A formula that is referred to is displayed | MiT 3.3; K 1.3 | a numbered environment | source |
| A display of a few symbols that nothing refers to is run into the text | MiT 2.5.1, 3.3 | `$ $` | source |
| Several short equations share a line | MiT 2.5.3 | `x = a, \qquad y = b` | source |

## Breaking in text

TeX breaks an inline formula only after a verb or conjunction outside fences and braces.
A bad break shows in the PDF or as an overfull line in the `.log`.

| Rule | Source | Construct | Check |
|---|---|---|---|
| Break at a verb outside fences, or at a thick space | MiT 3.2.2 rules 1-2 | Automatic; to forbid a break, brace the formula `${a = b}$`; to allow one, `\allowbreak` | PDF |
| No break after a sum, product or integral until its term ends | MiT 3.2.2 rules 3-4 | reword, or display the formula | PDF |
| No break inside fences | MiT 3.2.2 rule 6 | reword, or display the formula | PDF |
| A break between two fenced factors shows a multiplication sign | MiT 3.2.2 rule 5 | `(a + b) \times (c + d)` at the break | PDF |
| In logic, break before `\land`, `\lor`, `\to` and the quantifiers, not at `=` or `\in` | MiT 3.2.2 rule 7 | a display with explicit breaks | PDF |
| A formula that will not break well is displayed or the sentence is reworded | MiT 3.2, 3.3; K 1.5 | the author rewords; never `\sloppy` | log, PDF |

## Displays

| Rule | Source | Construct | Check |
|---|---|---|---|
| Every display carries a number (papers and notes) | Hw 10 (Fisher's rule) | `equation`, `align`, `gather`; never a starred form, `\[ \]` or `\notag` | N1 |
| No obsolete display commands | amsmath | never `$$` or `eqnarray` | B3 |
| A `split` row has one alignment point | amsmath | one `&` per row outside nested environments | B5 |
| Words between the lines of one equation do not sit inside `split` | amsmath | end the display and start another; `\shortintertext` only in `align` | B4 |
| A display and its lead-in are one paragraph | LaTeX practice | no blank line before or after the display | B6 |
| One equation with several verbs: one number, verbs aligned | MiT 3.3.5a | `equation` with `split`, `&` before each verb | B1 |
| A long left side: later verbs two em from the left | MiT 3.3.5a; K 2.6 ex. V | `split` with `\MoveEqLeft`, or `&LHS` then `&\qquad=` | PDF |
| A long right side broken at a conjunction: align right of the first verb | MiT 3.3.5b | `split` with `={}&` then `&+` | PDF |
| The same with a long first line: two em from the left | MiT 3.3.5c | `split` with `\MoveEqLeft`, then `&+` | PDF |
| A break inside fences lines up right of the opening fence | MiT 3.3.5d | `\hphantom{{}=\Bigl\{}` at the start of each continuation line | PDF |
| In a display, break before an operator, never after | MiT 3.3.4 rule A; K 2.6 ex. I | the operator starts the new line | B2 |
| Break at a verb first, then at a conjunction outside fences, then inside fences | MiT 3.3.4 rules A-C, 3.3.5 | in that order of preference | source |
| A product broken between factors shows `\times` at the start of the new line | MiT 3.2.2 rule 5; K 2.6 ex. II | `\\ &\times \Bigl[ \dots` | source |
| An expression too long to break well gets names for its parts | K 2.6 ex. II | "Let $\alpha = \dots$ and $\beta = \dots$. Then $A = \alpha\beta$." | source |
| Separate equations in one display align on their first verbs, or each is centred | MiT 3.3.3 | `align`, or `gather` | source |
| A word between displayed equations ends the alignment, or is set as intertext | MiT 3.3.3 | `\shortintertext{and}` (`mathtools`) to keep it; two displays to end it | source |
| A display is punctuated as part of its sentence; separate equations each end in a comma | MiT 2.6; Halmos 17 | `.` or `,` inside the environment, after the last symbol | P1 |
| A condition on a displayed equation follows it after two em | MiT 3.1.6b | `\qquad (n = 0, 1, \dots)` or `\qquad\text{for } t > 0` | source |
| Cases without tall braces where the meaning allows | MiT 2.4.3a | `cases`, or `dcases` from `mathtools` when entries hold fractions | source |
| A case too long for one line breaks inside the case | MiT 3.3.5 | `aligned[t]` in the case; the condition stays on the first line | PDF |
| A display that collides with its number moves, or breaks | MiT 3.3.2 | break the display; never shrink the type | PDF |

## Numbers and cross-references

| Rule | Source | Construct | Check |
|---|---|---|---|
| Equation numbers stand on one side throughout, centred on a multi-line equation | MiT 3.3.1, 6.6.1 | `leqno` or the default; `split` centres the number | PDF |
| Theorems, lemmas, propositions, definitions and remarks share one counter, within sections | Hw 9 | `\newtheorem{lemma}[theorem]{Lemma}`; `\numberwithin{equation}{section}` in a long paper | source |
| A reference to an enunciation, section, figure or table carries its capitalised name | MiT 6.4.1 | `\cref{thm:main}` (`cleveref` with `capitalise`, `noabbrev`) | X1 |
| A reference to an equation is a describing noun and the number | Hw 10 (Mermin); MiT 6.4.2 | `the area formula~\eqref{eq:area}`; the noun is lower case | X1 |
| A label names the thing, not its number | LaTeX practice | `\label{eq:age-density}`; never `\label{eq:3}` | source |
| A reference key has no spaces | LaTeX practice | `\cref{thm:a,thm:b}` | X2 |
| Each reference prints the name of what it points to | Hw 9 | check the PDF; a lemma on a shared counter can print as "Theorem" | PDF |
| A number never starts a line alone | K 2.8 | `~` before `\eqref`, `\ref` and `\cite`; `\cref` needs none | chktex 2 |

## Enunciations

| Rule | Source | Construct | Check |
|---|---|---|---|
| Theorems, lemmas, propositions and corollaries: bold head, body set off from the text | MiT 6.3.1 | `amsthm` style `plain` | source |
| The body is slanted where the text font has a slanted face, italic where it has none | K 3.2; house rule | see "Theorem bodies" in `SKILL.md` | source |
| Definitions, remarks and examples: bold head, roman body | MiT 6.3.2 | `amsthm` style `definition` | source |
| Proofs: italic head, roman body, an end mark | MiT 6.3.4; K 1.4 | `proof` environment; `\qedhere` when the proof ends in a display or list, at the end of the last row inside `aligned` for a multi-line display, never inside `split` | Q1 |

## Text typography

| Rule | Source | Construct | Check |
|---|---|---|---|
| Hyphen inside a compound and inside one person's name | K 3.3; MiT 2.6.5 | `-` | source |
| En dash for a range and between two people's names | K 3.3 | `--`: `pages 3--42`, `Heine--Borel` | chktex 8 |
| Em dash without spaces, used sparingly | K 3.3 | `---` | source |
| Quotation marks through the quoting command; punctuation outside unless it belongs to the quotation | Halmos 19; MiT 2.6.4 | `\enquote{}` (`csquotes`) | source |
| A space after an abbreviation's period is an ordinary space | K 3.6 | `e.g.\ `, `cf.\ `; `~` between initials and before a number | chktex 12, 13 |
| Footnotes are rare | K 3.2 | fold the remark into the text | source |
| A quotation over a sentence long is displayed | K 3.2 | `\blockquote` or `quote` | source |
| A citation is a number in brackets, with any pinpoint after the number | MiT 6.5; Hw 3 | `\parencite[Theorem 2]{key}` | source |
| An author named in the sentence comes from the citation command | Hw 4 | `\textcite{key}` | source |
| The reference list is numbered and alphabetical by author, with full titles | Hw 4; MiT 6.8 | `assets/bibliography.tex` | source |

## Page

Apply this section when the document uses no journal class.
Under a journal class, still report lines in the margin, overprinting and an equation number pushed off its line, under "First"; leave the rest to the class.

| Rule | Source | Construct | Check |
|---|---|---|---|
| No line runs into the margin | K 1.5 | reword, hyphenate (`\hyphenation{}`), or display the formula | log `Overfull \hbox` |
| No loose line | K 1.5 | reword | log `Underfull \hbox (badness` over 5000 |
| No page break inside a multi-line equation, or between a lead-in and its display | K 2.8 | leave `\allowdisplaybreaks` off; reword to move the break. A display wrapped in a list environment (`adjustwidth`) can break before it whatever `\nopagebreak` says: wrap it in an environment that sets `\@beginparpenalty=\@M` | PDF |
| A heading has at least two lines of its section below it on the page | K 1.5, 2.8 | automatic in standard classes | PDF |
| No widow or orphan | K 1.5, 2.8 | `\widowpenalty=10000 \clubpenalty=10000`; `\displaywidowpenalty=10000` for the line before a display | PDF |
| A figure sits at the top or bottom of a page, in the section that cites it | MiT 6.7.1 | `[tb]` placement | PDF |
| A table's caption stands above it, a figure's below | MiT 6.7 | `\caption` before `tabular`, after `\includegraphics` | source |
