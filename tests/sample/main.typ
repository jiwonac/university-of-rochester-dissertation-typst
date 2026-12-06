// Line-for-line replica of the LaTeX template's main.tex, used to compare the
// port against the LaTeX output (`tests/reference/sample.pdf`).
#import "../../lib.typ": *

#show: dissertation.with(
  title: [Hast Thou Slain the Jabberwock?],
  author: "A. Student",
  supervisor: [Professor X. Y. Zee],
  department: [Department of Computer Science \ Edmund A. Hajim School of Engineering and Applied Sciences],
  year: 2026,
  fonts: tex-fonts,
  dedication: [To \.\.\.],
  biographical-sketch: [Previous degrees and experience.],
  acknowledgments: [Thanks to collaborators and supporters.],
  abstract: [A brief summary.],
  contributors: [
    This work was supervised by a dissertation committee consisting of Professors
    X, Y, and Z.
    This material is based upon work supported by the National Science Foundation Award
    XXXXXXX.  Any opinions, findings, and conclusions or recommendations
    expressed in this material are those of the author and do not necessarily
    reflect the views of above named organization.
  ],
)

= Introduction

= Latex Tips

== Citations

This template uses the `natbib`
package.
Use the command `\cite` for citations in parentheses.
Use the command `\citet` for citations in text.
Use the command `\citeyearpar` for the year only, in parentheses.
For example,
```
    ... as in \LaTeX\ \cite{Lamport86} ...
    ... and \citet{Knuth86} claims ...
    ... and Knuth's later work \citeyearpar{Knuth86} claims ...
```
will result in
#quote(block: true)[
\.\.\. as in #LaTeX #cite(<Lamport86>, form: "prose") \.\.\. \
\.\.\. and #cite(<Knuth86>, form: "prose") claims \.\.\. \
\.\.\. and Knuth's later work (#cite(<Knuth86>, form: "year")) claims \.\.\.
]

#indent You can change the template to use another citation style if you prefer.  The only requirement is that citations appear in the style "accepted in your field."

== Math

Use `\log` and `\exp`, not `log` and `exp`.

Blank lines start a new paragraph - don't start
a new paragraph after an equation in the middle of a sentence.
Use
```
\[ e^{\pi i} = -1 \]
where $i=\sqrt{-1}.$
```
NOT
```
\[ e^{\pi i} = -1 \]

where $i=\sqrt{-1}.$
```
in order to avoid having the word "where" indented as the
beginning of a new paragraph.

Use `\left(` and `\right)` to get parens that are the right size for whatever is inside them.

For a variable or function name consisting of more than one letter, use `\mathit{func}` or `\mathrm{func}`.  Otherwise, latex interprets this as $f*u*n*c$.

For angled brackets to denote tuples, use `\langle` and `\rangle`, not `<` and `>`.

== Text

TeX assumes that a period ends a sentence unless it follows an uppercase letter.
Use `Smith et al.\ claim`, not `Smith et al. claim`.
At the end of a sentence, use `consisting of an NP\@.`, not `consisting of an NP.`.

"et al." is "et al.", not "et. al." or "et. al"

= Conclusion

#bibliography("references.bib")

#show: appendix

= More stuff
