// Typst counterpart of features.tex.
#import "../../lib.typ": *

#show: dissertation.with(
  title: [A Considerably Longer Dissertation Title That Needs Two Lines on the Title Page],
  author: "A. Student",
  supervisor: [Professor X. Y. Zee],
  department: [Department of Computer Science \ Edmund A. Hajim School of Engineering and Applied Sciences],
  year: 2026,
  fonts: tex-fonts,
  biographical-sketch: [The author was born somewhere.],
  abstract: [A brief summary.],
  contributors: [This work was supervised by a dissertation committee consisting of Professors X, Y, and Z.],
  foreword: [A foreword starts the arabic page numbering.],
)

= A Chapter Title Long Enough That It Has to Wrap Onto a Second Line

The first paragraph after a chapter heading is not indented.
Footnotes#footnote[A short footnote.] are set in footnote size with a rule above
them.#footnote[A second footnote, long enough to need two lines of footnote text so that
the footnote line spacing can be compared.]

= Mathematics

A paragraph with a numbered equation:
$ E = m c^2 $
and an unnumbered one
#math.equation(block: true, numbering: none, $a^2 + b^2 = c^2$)
followed by text that continues the paragraph.
A longer line of text precedes the next display so that TeX uses the full skip above it:
#math.equation(block: true, numbering: none, $x = (-b plus.minus sqrt(b^2 - 4 a c)) / (2 a)$)
Text after a tall display.

= Lists

== Lists

An itemized list:
- First item.
- Second item, which is long enough to wrap onto a second line of the list so the hanging
  indent shows.
- Third item with a nested list:
  - Nested item.
  - Another nested item.

== More Lists
An enumerated list:
+ One.
+ Two.
A description list:
/ Term: Its description.
/ Another term: Another description.

= Sectioning

== A Section

Text in a section.

=== A Subsection

Text in a subsection.

==== A Subsubsection

Text in a subsubsection.

===== A Paragraph
Text of a paragraph with a run-in heading that is long enough to
wrap onto a second line.

====== A Subparagraph
Text of a subparagraph.

= Floats

== Figures and Tables

Text before a figure.

#figure(rect(width: 3in, height: 1in, fill: black, stroke: none), caption: [A short caption.])
#indent Text between a figure and a table.

#figure(
  table(
    columns: 3,
    align: (left, center, right),
    table.hline(),
    [Left], [Center], [Right],
    table.hline(),
    [a], [b], [c],
    [dd], [ee], [ff],
    table.hline(),
  ),
  caption: [A table caption that is long enough to run over more than a single line, so it is set as a justified paragraph.],
)
#indent Text after a table.

= Citations

== Citations

Parenthetical @Knuth86, textual #cite(<Lamport86>, form: "prose"), several @Knuth86 @Lamport86,
with a page @Knuth86[p.~5], and year only (#cite(<Lamport86>, form: "year")).
A manual @Rochester78.

#bibliography("../sample/references.bib")

#show: appendix

= An Appendix
== Appendix Section
Text in the appendix.
