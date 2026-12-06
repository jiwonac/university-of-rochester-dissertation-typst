# meliora-rochester

A Typst template for University of Rochester dissertations. It reproduces the
University's LaTeX template ([Overleaf](https://www.overleaf.com/latex/templates/university-of-rochester-dissertation/vytybmqytypw),
by Dan Gildea), which implements the
[dissertation manual](https://www.rochester.edu/graduate-education/academic-resources/dissertation-manual/):
the same page geometry, Times text at one and a half spacing, page numbers at
the top right, the title page, the required front matter, chapter and section
headings, the table of contents, footnotes, floats and a natbib-style
bibliography.

The goal is output that cannot be told apart from the LaTeX template. On the
template's sample document, every page up to the body text matches the
LaTeX PDF to within 0.5 pt; see [Fidelity](#fidelity) for what still differs.

## Usage

```typ
#import "@preview/meliora-rochester:0.1.0": *

#show: dissertation.with(
  title: [The Title of the Dissertation],
  author: "Your Name",
  supervisor: [Professor Advisor Name],
  department: [Department of Your Field \ School of Your Department],
  year: 2027,
  dedication: [For the people who made this possible.],
  biographical-sketch: [Degrees and positions held, in the third person.],
  acknowledgments: [Thanks to your advisor, committee and family.],
  abstract: [The problem, the approach and the main results.],
  contributors: [The committee, contributions of others, and funding.],
)

= Introduction
Cite sources as @Knuth81.

#bibliography("references.bib")

#show: appendix
= Supplementary material
```

Start a project from the template with
`typst init @preview/meliora-rochester:0.1.0`. The package needs Typst 0.14
or later.

The front matter goes into `dissertation` as arguments and is printed in the
order the manual requires: title page, dedication, table of contents, list of
tables, list of figures, biographical sketch, acknowledgments, abstract,
contributors and funding sources. Pages are numbered in roman numerals until
the first chapter, which starts at 1.

| Argument | Default | Meaning |
|---|---|---|
| `title`, `author`, `supervisor`, `department` | required | Title page. Separate lines with `\`. |
| `degree` | `[Doctor of Philosophy]` | |
| `university` | `[University of Rochester \ Rochester, New York]` | |
| `year` | current year | Year of expected degree conferral. |
| `proposal` | `false` | Title page of a thesis proposal. |
| `dedication`, `acknowledgments` | `none` | Optional pages. |
| `biographical-sketch`, `abstract`, `contributors` | `none` | Required by the manual. |
| `list-of-tables`, `list-of-figures` | `true` | |
| `figure-lists` | `()` | Lists of further figure kinds, e.g. `((title: [List of Algorithms], kind: "algorithm"),)`. |
| `extra-lists`, `extra-front-matter` | `none` | Further lists, or sections such as a disclaimer made with `front-matter-section(title, body)`. |
| `foreword` | `none` | A foreword; arabic numbering starts with it. |
| `fonts` | `default-fonts`: Nimbus Roman, Nimbus Mono, New Computer Modern Math | See [Fonts](#fonts); `tex-fonts` adds Nimbus Roman TeX. |
| `link-color` | `rgb(0%, 0%, 50%)` | Links, citations and table-of-contents entries. |
| `compat` | `true` | TeX emulation switches; see [TeX emulation](#tex-emulation). |

The package also exports `appendix` (letters the following chapters),
`indent` (see below), `front-matter-section`, the font presets
`default-fonts` and `tex-fonts`, and the `TeX` and `LaTeX` logos. Headings
below `===` are unnumbered, as below `\subsection` in LaTeX. A title given to
`bibliography` replaces "Bibliography".

### Coming from LaTeX

| LaTeX | Typst |
|---|---|
| `\chapter{..}`, `\section{..}`, `\subsection{..}`, `\subsubsection{..}` | `=`, `==`, `===`, `====` |
| `\paragraph{..}`, `\subparagraph{..}` (run-in) | `=====`, `======` |
| `\chapter*{..}` | `#heading(numbering: none, outlined: false)[..]` |
| `\cite{k}`, `\citet{k}` | `#cite(<k>, form: "prose")` → Lamport (1986) |
| `\citep{k}` | `@k` → (Lamport, 1986) |
| `\citep[p.~5]{k}` | `@k[p.~5]` |
| `\citeyearpar{k}` | `(#cite(<k>, form: "year"))` |
| `\begin{equation}` | `$ ... $` (numbered) |
| `\[ .. \]` | `#math.equation(block: true, numbering: none, $..$)` |
| `\begin{figure}[h] .. \caption{..}` | `#figure(.., caption: [..])` |
| `\begin{figure}[t]`, `[b]` | `#figure(.., placement: top)`, `bottom` |
| `Figure~\ref{x}` | `Figure~#ref(<x>, supplement: none)` (`@x` prints and links "Figure 1.1" whole) |
| `\hline` | `table.hline()` |
| `\begin{quote}`, `\begin{verbatim}` | `#quote(block: true)[..]`, a raw block |
| `itemize`, `enumerate`, `description` | `-`, `+`, `/ Term: ..` |
| `\appendix` | `#show: appendix` |

LaTeX indents a paragraph that follows a list, quotation or verbatim block
when a blank line separates them; Typst never does. Start such a paragraph
with `#indent`.

## Fonts

pdfTeX's `times` package sets text in URW Nimbus Roman and code in Nimbus
Mono, the metric clones of Times and Courier that ship with Ghostscript
(package `fonts-urw-base35` on Debian and Ubuntu). Math stays Computer Modern,
for which Typst bundles New Computer Modern Math. TeX Gyre Termes and Cursor
serve as fallbacks.

For exact line widths, install "Nimbus Roman TeX": Nimbus Roman with the
kerning and ligatures of TeX's Times metrics. The OpenType Nimbus Roman kerns
about eight times as many letter pairs as TeX does, which moves words by up to
a point per line and changes some line breaks. The script
[`make_tex_fonts.py`](https://github.com/jiwonac/meliora-rochester-typst/blob/v0.1.0/tools/make_tex_fonts.py) in the repository builds it
from your local fonts and TeX Live; run it with [uv](https://docs.astral.sh/uv/)
in a clone of the repository:

```bash
uv run tools/make_tex_fonts.py --output ~/.local/share/fonts/nimbus-roman-tex
```

Then pass `fonts: tex-fonts` to `dissertation`.

On typst.app, upload the generated `.otf` files (or the URW Nimbus fonts) to
the project.

## TeX emulation

Several TeX behaviors have no Typst counterpart. The template emulates them,
each behind a switch of the `compat` argument. `compat: false` turns all of
them off; a dictionary such as `compat: (sentence-spacing: false)` turns off
single ones.

| Switch | TeX behavior |
|---|---|
| `sentence-spacing` | Wider space after `.`, `?`, `!` and `:` unless an uppercase letter precedes them (`\nonfrenchspacing`). Use `~` after abbreviations. |
| `line-breaking` | Justification limits and costs tuned so Typst breaks lines where TeX does: 86% of lines identical on a 980-line test corpus, against 70% with Typst's defaults. |
| `page-breaking` | Allows a paragraph's first or last line alone on a page, as TeX's penalties of 500 do. |
| `flush-margins` | No hanging punctuation in the margin. |
| `display-skips` | Smaller skips around an unnumbered display after a short line (`\abovedisplayshortskip`). The line width is estimated for paragraphs of several lines. |
| `verbatim-glyphs` | `'`, `` ` ``, `^` and `~` in code print as ’ ‘ ˆ ˜, as in LaTeX's OT1 encoding. |
| `page-shrink` | Shrinks the gaps on a page (`\parskip` by up to 1.5 pt, section and display skips) to fit material that would not fit at natural spacing, as TeX's page builder does; pages of the table of contents and the lists of figures and tables are filled with TeX's page-breaking costs. On the 96-page test book, 45 pages start on the same line as in LaTeX, against 12 without; compiles take about 2.5 times as long. |
| `citation-link-parens` | Colors only the author and year of a citation, as hyperref does. |

## Fidelity

The repository's [tests](https://github.com/jiwonac/meliora-rochester-typst/blob/v0.1.0/tests) compare the output with PDFs compiled
from the original LaTeX template and report each word's offset in points. The title page
(thesis and proposal), dedication, table of contents and lists of figures and
tables (including ones longer than a page), front matter, headings, lists,
footnotes, in-text and top figures, tables, verbatim and quotations match to
within 0.5 pt. These differences remain:

- **Line breaks.** Typst's line breaker and hyphenation differ from TeX's, so
  about one line in seven breaks differently, which can move later page
  breaks. Within a line, TeX gives the space after a sentence three times the
  stretch of other spaces; Typst stretches all spaces alike, so words can sit
  up to 2 pt apart from LaTeX's.
- **Floats.** `placement: top` and `bottom` float like LaTeX's `[t]` and
  `[b]`, but LaTeX's further rules are not emulated: it never puts a top
  float on a chapter's first page, limits the share of a page floats may
  take, and can set pages of floats only.
- **Page breaks.** With `page-shrink`, pages hold the same material as in
  LaTeX unless line breaks differ earlier in the chapter, and lines on
  shrunk pages sit within 0.2 pt of LaTeX's. The emulation does not model
  TeX's page penalties (it leaves a page fully shrunk where a paragraph's
  first line ends it), list or float spacing, or content in plain blocks and
  grids; and lists nested five levels deep need too many layout passes.
- **Math.** Scripts are 70% of the text size (New Computer Modern Math) rather
  than TeX's 67%, and TeX can shrink the spaces around math operators to fit
  a line. Whether the line before a display counts as short is estimated when
  that paragraph has several lines.
- **Bibliography.** Entries follow plainnat for articles, books (with
  editors, series, editions), conference papers, chapters, reports, theses,
  manuals, unpublished and miscellaneous works. Typst
  cannot tell PhD from master's theses in a citation style, so PhD thesis
  titles are not italic as in plainnat. For entries without an author,
  natbib labels and sorts by the BibTeX `key` field, which Typst does not
  read. Bibliography pages are not shrunk to fit (their entries settle too
  late in Typst's layout passes).

## Development

The [repository](https://github.com/jiwonac/meliora-rochester-typst) holds
the tests and the font builder. `tests/run.sh` compiles the test documents and
compares them with the LaTeX references in `tests/reference`; `tests/run.sh
--rebuild-references` first recompiles those from the `.tex` sources with the
original `ur_thesis.sty`. The tests need TeX Live, uv, and the Nimbus Roman
TeX fonts in `build/fonts` (`uv run tools/make_tex_fonts.py --output
build/fonts`). Set `TYPST` to test another compiler, such as Typst 0.14.

## License

The package is licensed under MIT, except the files in `template/`, which
`typst init` copies into a new project: they are licensed under MIT-0, so a
dissertation started from them carries no license terms. The layout follows
the LaTeX template by Dan Gildea, licensed CC BY 4.0; see [LICENSE](LICENSE).
