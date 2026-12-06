// Edge cases from code review: must compile without errors or warnings.
#import "../../lib.typ": *

#show: dissertation.with(
  title: [Edge Cases],
  author: [A. Student],
  supervisor: [Professor X. Y. Zee],
  department: [Department],
  proposal: true,
  fonts: (serif: "Nimbus Roman"),
  compat: (sentence-spacing: false),
  figure-lists: ((title: [List of Algorithms], kind: "algorithm"),),
)

= One#footnote[Heading footnote.]

#figure(rect(width: 1in, height: 0.5in))
#figure(rect(width: 1in, height: 0.5in), caption: [Unnumbered.], numbering: none)
#figure(```py
x = 1
```, caption: [A listing.])
#table([a], table.hline(), [b])
#table(columns: 2, table.header([h1], [h2], [h3], [h4]), table.hline(), [a], [b])
#table(columns: 2, row-gutter: 3pt, [a], table.hline(), [b])
#table(columns: 2, table.cell(rowspan: 2)[a], [b], table.hline(), [c])

== Section <sec>
=== Subsection
==== Subsubsection
===== Paragraph level

See @sec and @fig-a and @eq-a.

= Two

#figure(rect(), caption: [Figure in chapter two.]) <fig-a>
#figure(```py
y = 2
```, caption: [Listing in chapter two.])
#figure(kind: "algorithm", supplement: [Algorithm], [Step one.], caption: [An algorithm.])
$ a = b $ <eq-a>
- 1
  - 2
    - 3
      - 4

#bibliography("../sample/references.bib", title: [References], full: true)

#show: appendix
= Appendix
==== Deep
#figure(rect(), caption: [Appendix figure.])
