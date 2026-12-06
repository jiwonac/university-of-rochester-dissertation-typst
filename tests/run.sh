#!/usr/bin/env bash
# Compile every test document and compare it with its LaTeX reference.
# Requires the TeX-kerned fonts in build/fonts (tools/make_tex_fonts.py).
# Usage: [TYPST=path/to/typst] tests/run.sh [--rebuild-references]
set -euo pipefail
cd "$(dirname "$0")/.."
typst=${TYPST:-typst}
out=build/tests
mkdir -p "$out"
if [[ "${1:-}" == "--rebuild-references" ]]; then
  uv run tests/features2/make.py
  for name in features features2 bibliography corpus; do
    tools/build_reference.sh "tests/$name/$name.tex" "tests/reference/$name.pdf"
  done
fi
status=0
for test in sample/main features/features features2/features2 bibliography/bibliography; do
  name=$(basename "$(dirname "$test")")
  "$typst" compile --root . --font-path build/fonts "tests/$test.typ" "$out/$name.pdf"
  echo "== $name"
  uv run tests/compare/compare.py "tests/reference/$name.pdf" "$out/$name.pdf" \
    --out-dir "$out/$name" > "$out/$name.log" || status=1
  head -1 "$out/$name.log"
done
echo "== edge cases (must compile without warnings)"
if "$typst" compile --root . tests/edge/edge.typ "$out/edge.pdf" 2>&1 | grep -E "^(warning|error)"; then
  status=1
else
  echo ok
fi
"$typst" compile --root . --font-path build/fonts tests/corpus/corpus.typ "$out/corpus.pdf"
echo "== corpus"
uv run tests/compare/linebreaks.py tests/reference/corpus.pdf "$out/corpus.pdf"
echo "Reports: $out/*/report.md"
exit $status
