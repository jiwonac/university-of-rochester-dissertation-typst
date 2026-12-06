// Typst counterpart of bibliography.tex.
#import "../../lib.typ": *

#show: dissertation.with(
  title: [Bibliography Test],
  author: "A. Student",
  supervisor: [Professor X. Y. Zee],
  department: [Department of Computer Science],
  year: 2026,
  fonts: tex-fonts,
  list-of-tables: false,
  list-of-figures: false,
)

= Citations

Two authors #cite(<Smith2001>, form: "prose"), same authors and year #cite(<Smith2001b>, form: "prose"), three authors
#cite(<Lee2010>, form: "prose"), @Garcia2015, @Turner1999, editor @Edited2005,
@Report2012, @Doctor2018, @Web2020, @Draft2021.

#bibliography("types.bib")
