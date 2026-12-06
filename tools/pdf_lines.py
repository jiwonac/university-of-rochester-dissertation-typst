"""Print the text lines of PDF pages with baseline, left edge, size and font.

Usage::

    uv run tools/pdf_lines.py FILE.pdf [3,4]
"""

import sys

import pymupdf


def main() -> None:
    """Print one row per baseline for the requested pages (default: all)."""
    document = pymupdf.open(sys.argv[1])
    pages = [int(p) for p in sys.argv[2].split(",")] if len(sys.argv) > 2 else None
    for n in pages or range(1, len(document) + 1):
        print("== page", n)
        rows: dict[float, list[tuple[float, float, str, str]]] = {}
        for block in document[n - 1].get_text("rawdict")["blocks"]:
            for line in block.get("lines", []):
                for span in line["spans"]:
                    text = "".join(c["c"] for c in span["chars"])
                    font = span["font"].split("+")[-1]
                    rows.setdefault(round(span["origin"][1], 2), []).append(
                        (span["origin"][0], span["size"], font, text)
                    )
        for y in sorted(rows):
            spans = sorted(rows[y])
            x, size, font, _ = spans[0]
            text = " ".join(t for *_, t in spans)
            print(f"{y:8.2f} x={x:7.2f} {size:6.3f} {font[:22]:22s} | {text[:70]}")


if __name__ == "__main__":
    main()
