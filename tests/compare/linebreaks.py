"""Compare where two PDFs break lines and pages.

Extracts the text lines of the body (everything below the running head),
aligns the two line sequences and reports how many lines are identical, and
how many pages start with the same line. Used to tune Typst's line- and
page-breaking parameters against TeX.

Usage::

    uv run tests/compare/linebreaks.py REF.pdf OUT.pdf [--show 10]
"""

from __future__ import annotations

import argparse
import difflib
from pathlib import Path

import pymupdf

# Text above this baseline (in pt) is the running head.
HEAD_LIMIT_PT = 60.0
LINE_GROUPING_PT = 2.0


def body_lines(pdf: Path) -> list[list[str]]:
    """Return the text lines of each page, top to bottom, without running heads."""
    pages: list[list[str]] = []
    with pymupdf.open(pdf) as document:
        for page in document:
            lines: list[str] = []
            pages.append(lines)
            rows: dict[float, list[tuple[float, str]]] = {}
            for block in page.get_text("rawdict")["blocks"]:
                for line in block.get("lines", []):
                    for span in line["spans"]:
                        baseline = span["origin"][1]
                        if baseline < HEAD_LIMIT_PT:
                            continue
                        text = "".join(c["c"] for c in span["chars"])
                        key = next(
                            (y for y in rows if abs(y - baseline) < LINE_GROUPING_PT), baseline
                        )
                        rows.setdefault(key, []).append((span["origin"][0], text))
            for key in sorted(rows):
                text = "".join(t for _, t in sorted(rows[key]))
                lines.append(" ".join(text.replace("\u00ad", "-").split()))
    return pages


def main() -> None:
    """Print the share of identical lines and the first differences."""
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("reference", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--show", type=int, default=0, help="number of differences to print")
    args = parser.parse_args()
    reference_pages = body_lines(args.reference)
    output_pages = body_lines(args.output)
    reference = [line for page in reference_pages for line in page]
    output = [line for page in output_pages for line in page]
    matcher = difflib.SequenceMatcher(a=reference, b=output, autojunk=False)
    same = sum(block.size for block in matcher.get_matching_blocks())
    print(
        f"identical lines: {same}/{len(reference)} ({same / len(reference):.1%});"
        f" output has {len(output)}"
    )
    starts = sum(
        bool(r) and bool(o) and r[0] == o[0]
        for r, o in zip(reference_pages, output_pages, strict=False)
    )
    print(
        f"pages starting with the same line: {starts}/{len(reference_pages)};"
        f" output has {len(output_pages)} pages"
    )
    shown = 0
    for tag, a0, a1, b0, b1 in matcher.get_opcodes():
        if tag == "equal" or shown >= args.show:
            continue
        shown += 1
        print("---")
        print("\n".join("TeX:   " + line for line in reference[a0:a1]))
        print("\n".join("Typst: " + line for line in output[b0:b1]))


if __name__ == "__main__":
    main()
