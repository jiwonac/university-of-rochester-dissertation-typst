#!/usr/bin/env bash
# Compile a LaTeX test document with the original ur_thesis.sty into a
# reference PDF.  Usage: tools/build_reference.sh TEX_FILE OUTPUT_PDF
set -euo pipefail
repo="$(cd "$(dirname "$0")/.." && pwd)"
tex="$(realpath "$1")"
out="$(realpath -m "$2")"
build="$(mktemp -d)"
trap 'rm -rf "$build"' EXIT
cp "$repo/tests/latex/ur_thesis.sty" "$build/"
cp "$repo/tests/sample/references.bib" "$build/"
# Bibliographies next to the test document.
find "$(dirname "$tex")" -maxdepth 1 -name "*.bib" -exec cp {} "$build/" \;
cp "$tex" "$build/main.tex"
(cd "$build" && latexmk -pdf -interaction=nonstopmode -no-shell-escape main.tex >/dev/null 2>&1) \
  || { echo "LaTeX failed; see log:" >&2; tail -40 "$build/main.log" >&2; exit 1; }
cp "$build/main.pdf" "$out"
echo "$out"
