r"""Summarize the main vertical list of shipped pages in a TeX ``\showoutput`` log.

Compile a document with ``\showboxdepth=100 \showboxbreadth=10000`` and
``\showoutput`` after ``\begin{document}``, then::

    python tools/tex_boxes.py main.log 3,4

prints, for the given shipped pages (1-based), every glue, kern, penalty and
box of the page's text area, with the first characters of each line box.
"""

import re
import sys


def main() -> None:
    """Print the vertical lists of the requested pages."""
    log = open(sys.argv[1], encoding="latin-1").read()
    pages = log.split("Completed box being shipped out")[1:]
    for n in [int(x) for x in sys.argv[2].split(",")]:
        lines = pages[n - 1].splitlines()
        print(f"===== shipped page {n} {lines[0]}")
        items: list[list[str]] = []
        for line in lines:
            match = re.match(r"^(\.+)\\(.*)", line)
            if not match:
                continue
            depth, body = len(match.group(1)), match.group(2)
            if depth == 4:
                if not body.startswith(("OT1", "OML", "OMS", "pdf", "write", "mark", "openout")):
                    items.append([body, ""])
            elif depth > 4 and items and items[-1][0].startswith(("hbox", "vbox")):
                char = re.match(r"(?:OT1|OML|OMS)/\S+ (.)$", body)
                if char and len(items[-1][1]) < 40:
                    items[-1][1] += char.group(1)
        for body, text in items:
            print("  ", body[:80], ("| " + text) if text else "")


if __name__ == "__main__":
    main()
