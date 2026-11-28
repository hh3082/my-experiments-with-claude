#!/usr/bin/env bash
# Copyright (c) 2026 Harsha Honnappa
# SPDX-License-Identifier: MIT (see LICENSE at the top of the skills folder)
# Build an accessible PDF/UA-2 companion of a LaTeX deck or handout, then validate it.
#
#   ./build_a11y.sh deck.tex [extra make_a11y.py options]
#   ./build_a11y.sh deck.tex --define instructorbuild --suffix=-instructor-a11y
#
# Steps: derive the tagged source (make_a11y.py), compile it three times with
# LuaLaTeX, declare the PDF 2.0 structure namespace (ua2fix.py), and validate
# with veraPDF against PDF/UA-2. Requires lualatex, python3 with pypdf, qpdf
# and verapdf. Run it outside any cloud-synced folder, since a sync client can
# read the PDF mid-build and leave a truncated or conflicted copy.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
src="$1"; shift
dir="$(dirname "$src")"; stem="$(basename "${src%.tex}")"

suffix="-a11y"
for x in ${@+"$@"}; do case "$x" in --suffix=*) suffix="${x#--suffix=}";; esac; done
python3 "$here/make_a11y.py" ${@+"$@"} "$src"
cd "$dir"
out="$stem$suffix"
for i in 1 2 3; do
  lualatex -interaction=nonstopmode "$out.tex" > /dev/null || true
done
[ -s "$out.pdf" ] || { echo "no PDF produced; see $out.log"; exit 1; }
# Beamer and the tagging project's footnote code clash at \begin{document} with an
# "Undefined control sequence ... __fnote_tmp:w" error. The PDF is still complete and
# passes PDF/UA-2, so that one error is tolerated; any other error stops the build.
errs=$(grep -A2 '^! ' "$out.log" | grep -v -- '--' | paste - - - | grep -v '__fnote_tmp' || true)
[ -z "$errs" ] || { echo "LaTeX errors:"; echo "$errs" | head -10; exit 1; }
python3 "$here/ua2fix.py" "$out.pdf"
read figs alts < "$out.figs"
EXPECT_ALT="$alts" "$here/check_pdf.sh" "$out.pdf" || status=1
if [ "$alts" -lt "$figs" ]; then
  echo "  FAIL  $((figs - alts)) of $figs figure(s) in the source are not wrapped in altfigure (see altfigure.tex)"
  status=1
fi
exit ${status:-0}
