"""Compare a Typst-rendered PDF against a LaTeX reference PDF.

Two measurements per page:

* text geometry: words are extracted with PyMuPDF (left edge and glyph
  baseline, which do not depend on the font's declared ascent), aligned by their
  text, and each aligned pair reports its horizontal and vertical offset in
  points. Words that share a line in the reference but not in the output mark a
  line-break difference.
* pixels: both PDFs are rendered with ``pdftoppm``; ImageMagick counts the
  differing pixels and writes an overlay per page (cyan: ink only in the
  reference, red: ink only in the output, black: ink in both).

Usage::

    uv run tests/compare/compare.py REF.pdf OUT.pdf --out-dir DIR [--tolerance 0.5]

The exit status is 1 when any page has an aligned word offset above the
tolerance, a page-count mismatch, unaligned words, or line-break differences.
"""

from __future__ import annotations

import argparse
import difflib
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

import pymupdf

LINE_GROUPING_PT = 2.0
SIZE_TOLERANCE_PT = 0.05
# Zero-width break opportunities, invisible in the PDF.
ZERO_WIDTH = {"\u200b"}


@dataclass(frozen=True)
class Word:
    """A word with its left edge and baseline in PDF points (origin top left)."""

    text: str
    x: float
    baseline: float
    size: float


@dataclass
class PageReport:
    """Comparison results for one page."""

    number: int
    aligned: int
    unaligned_reference: list[str]
    unaligned_output: list[str]
    max_dx: float
    max_dy: float
    worst_words: list[tuple[str, float, float]]
    line_break_differences: list[str]
    size_differences: list[str]
    differing_pixels: int | None = None


def extract_words(pdf: Path) -> list[list[Word]]:
    """Return the words of every page of ``pdf``, split at spaces within text spans."""
    with pymupdf.open(pdf) as document:
        return [page_words(page) for page in document]


def page_words(page: pymupdf.Page) -> list[Word]:
    """Split the text lines of one page into words with baseline positions.

    Words continue across span boundaries (TeX starts a new span at every
    color or font change) and end at whitespace.
    """
    words: list[Word] = []
    for block in page.get_text("rawdict")["blocks"]:
        for line in block.get("lines", []):
            current: list[tuple[dict, float]] = []
            chars = [(c, span["size"]) for span in line["spans"] for c in span["chars"]]
            for char, size in [*chars, (None, 0.0)]:
                if char is not None and char["c"] in ZERO_WIDTH:
                    continue
                if char is not None and not char["c"].isspace():
                    # Typst marks hyphenation points with a soft hyphen.
                    current.append((char | {"c": char["c"].replace("\u00ad", "-")}, size))
                    continue
                if current:
                    first, first_size = current[0]
                    text = "".join(c["c"] for c, _ in current)
                    words.append(Word(text, first["bbox"][0], first["origin"][1], first_size))
                current = []
    return words


def line_ids(words: list[Word]) -> list[int]:
    """Assign a line index to each word by grouping nearby bottom edges."""
    ids: list[int] = []
    current = -1
    last_y = None
    for word in words:
        if last_y is None or abs(word.baseline - last_y) > LINE_GROUPING_PT:
            current += 1
        ids.append(current)
        last_y = word.baseline
    return ids


def compare_page(number: int, reference: list[Word], output: list[Word]) -> PageReport:
    """Align the words of one page and measure their offsets."""
    matcher = difflib.SequenceMatcher(
        a=[w.text for w in reference], b=[w.text for w in output], autojunk=False
    )
    pairs: list[tuple[int, int]] = []
    unaligned_reference: list[str] = []
    unaligned_output: list[str] = []
    for tag, a0, a1, b0, b1 in matcher.get_opcodes():
        if tag == "equal":
            pairs.extend(zip(range(a0, a1), range(b0, b1), strict=True))
            continue
        unaligned_reference.extend(w.text for w in reference[a0:a1])
        unaligned_output.extend(w.text for w in output[b0:b1])

    offsets = [
        (
            reference[i].text,
            output[j].x - reference[i].x,
            output[j].baseline - reference[i].baseline,
        )
        for i, j in pairs
    ]
    worst = sorted(offsets, key=lambda o: max(abs(o[1]), abs(o[2])), reverse=True)[:5]
    return PageReport(
        number=number,
        aligned=len(pairs),
        unaligned_reference=unaligned_reference,
        unaligned_output=unaligned_output,
        max_dx=max((abs(dx) for _, dx, _ in offsets), default=0.0),
        max_dy=max((abs(dy) for _, _, dy in offsets), default=0.0),
        worst_words=worst,
        line_break_differences=find_line_break_differences(reference, output, pairs),
        size_differences=[
            f"`{reference[i].text}` {reference[i].size:.2f}->{output[j].size:.2f}"
            for i, j in pairs
            if abs(reference[i].size - output[j].size) > SIZE_TOLERANCE_PT
        ],
    )


def find_line_break_differences(
    reference: list[Word], output: list[Word], pairs: list[tuple[int, int]]
) -> list[str]:
    """List reference lines whose aligned words do not form one output line."""
    reference_lines = line_ids(reference)
    output_lines = line_ids(output)
    by_reference_line: dict[int, list[tuple[int, int]]] = {}
    for i, j in pairs:
        by_reference_line.setdefault(reference_lines[i], []).append((i, j))
    differences = []
    for members in by_reference_line.values():
        if len({output_lines[j] for _, j in members}) > 1:
            differences.append(" ".join(reference[i].text for i, _ in members))
    return differences


def render_pages(pdf: Path, prefix: Path, dpi: int) -> list[Path]:
    """Render ``pdf`` to grayscale PNGs named ``prefix-N.png``."""
    subprocess.run(["pdftoppm", "-r", str(dpi), "-gray", "-png", str(pdf), str(prefix)], check=True)
    return sorted(prefix.parent.glob(f"{prefix.name}-*.png"))


def pixel_difference(reference: Path, output: Path, overlay: Path) -> int:
    """Count differing pixels and write a colored overlay image."""
    result = subprocess.run(
        ["compare", "-metric", "AE", str(reference), str(output), "null:"],
        capture_output=True,
        text=True,
    )
    subprocess.run(
        ["magick", str(reference), str(output), str(output), "-combine", str(overlay)],
        check=True,
    )
    return int(float(result.stderr.split()[0]))


def page_matches(report: PageReport, tolerance: float) -> bool:
    """Whether a page matches its reference within the tolerance."""
    return not (
        max(report.max_dx, report.max_dy) > tolerance
        or report.unaligned_reference
        or report.unaligned_output
        or report.line_break_differences
        or report.size_differences
    )


def format_report(reports: list[PageReport], page_counts: tuple[int, int], tolerance: float) -> str:
    """Render the page reports as Markdown."""
    matching = sum(page_matches(r, tolerance) for r in reports)
    lines = [
        f"Pages: reference {page_counts[0]}, output {page_counts[1]};"
        f" {matching} match within {tolerance} pt",
        "",
        "| Page | Aligned | Unaligned ref/out | Max dx (pt) | Max dy (pt) "
        "| Line-break diffs | Pixels |",
        "|---|---|---|---|---|---|---|",
    ]
    for r in reports:
        lines.append(
            f"| {r.number} | {r.aligned} | {len(r.unaligned_reference)}/{len(r.unaligned_output)} "
            f"| {r.max_dx:.2f} | {r.max_dy:.2f} | {len(r.line_break_differences)} "
            f"| {r.differing_pixels} |"
        )
    for r in reports:
        details = []
        if r.worst_words and max(r.max_dx, r.max_dy) > 0.01:
            details.append(
                "Largest offsets (word, dx, dy): "
                + ", ".join(f"`{t}` {dx:+.2f} {dy:+.2f}" for t, dx, dy in r.worst_words)
            )
        if r.unaligned_reference:
            details.append("Only in reference: " + " ".join(r.unaligned_reference[:40]))
        if r.unaligned_output:
            details.append("Only in output: " + " ".join(r.unaligned_output[:40]))
        if r.size_differences:
            details.append("Font size differs: " + ", ".join(r.size_differences[:10]))
        details.extend(f"Line split differently: {d}" for d in r.line_break_differences[:10])
        if details:
            lines += ["", f"### Page {r.number}", ""] + [f"- {d}" for d in details]
    return "\n".join(lines) + "\n"


def is_failure(reports: list[PageReport], page_counts: tuple[int, int], tolerance: float) -> bool:
    """Decide whether the comparison fails."""
    if page_counts[0] != page_counts[1]:
        return True
    return not all(page_matches(r, tolerance) for r in reports)


def parse_args() -> argparse.Namespace:
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("reference", type=Path, help="LaTeX reference PDF")
    parser.add_argument("output", type=Path, help="Typst PDF to check")
    parser.add_argument("--out-dir", type=Path, required=True, help="where to write the report")
    parser.add_argument("--tolerance", type=float, default=0.5, help="max word offset in pt")
    parser.add_argument("--dpi", type=int, default=100, help="render resolution for pixel diffs")
    parser.add_argument("--no-pixels", action="store_true", help="skip rendering")
    return parser.parse_args()


def main() -> int:
    """Run the comparison and write ``report.md`` into the output directory."""
    args = parse_args()
    args.out_dir.mkdir(parents=True, exist_ok=True)
    reference_pages = extract_words(args.reference)
    output_pages = extract_words(args.output)
    page_counts = (len(reference_pages), len(output_pages))
    reports = [
        compare_page(n, ref, out)
        for n, (ref, out) in enumerate(zip(reference_pages, output_pages, strict=False), start=1)
    ]

    if not args.no_pixels:
        for stale in args.out_dir.glob("*.png"):
            stale.unlink()
        reference_pngs = render_pages(args.reference, args.out_dir / "ref", args.dpi)
        output_pngs = render_pages(args.output, args.out_dir / "out", args.dpi)
        for report, ref_png, out_png in zip(reports, reference_pngs, output_pngs, strict=False):
            overlay = args.out_dir / f"diff-{report.number:02d}.png"
            report.differing_pixels = pixel_difference(ref_png, out_png, overlay)

    text = format_report(reports, page_counts, args.tolerance)
    (args.out_dir / "report.md").write_text(text)
    print(text)
    return 1 if is_failure(reports, page_counts, args.tolerance) else 0


if __name__ == "__main__":
    sys.exit(main())
