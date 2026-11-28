#!/usr/bin/env bash
# Copyright (c) 2026 Harsha Honnappa
# SPDX-License-Identifier: MIT (see LICENSE at the top of the skills folder)
# Check PDFs for the accessibility properties that are easy to lose silently.
#
#   ./check_pdf.sh file.pdf [more.pdf ...]
#
# Files whose name ends in -a11y.pdf must pass PDF/UA-2 in veraPDF; other files
# get the remaining checks only. Exits non-zero if any check fails.
# Requires pdffonts, pdftotext (poppler), qpdf, python3, and verapdf for the PDF/UA step.
set -uo pipefail
fails=0
ok()  { printf '  ok    %s\n' "$1"; }
bad() { printf '  FAIL  %s\n' "$1"; fails=$((fails+1)); }
tmp="$(mktemp -d)"; trap 'rm -rf "$tmp"' EXIT

for pdf in "$@"; do
  printf '%s\n' "$pdf"
  [ -s "$pdf" ] || { bad "missing or empty"; continue; }

  noemb=$(pdffonts "$pdf" | awk 'NR>2 && $(NF-3)=="no" {print $1}' | sort -u | tr '\n' ' ')
  [ -z "$noemb" ] && ok "all fonts embedded" || bad "fonts not embedded: $noemb"

  lig=$(pdftotext "$pdf" - 2>/dev/null | python3 -c "import sys; t=sys.stdin.read(); print(sum(t.count(c) for c in 'ﬀﬁﬂﬃﬄ'))")
  [ "$lig" -eq 0 ] && ok "text layer searchable (no ligature codepoints)" || bad "$lig ligature codepoints; search will miss words"

  qpdf --qdf --object-streams=disable "$pdf" "$tmp/q.pdf" 2>/dev/null
  grep -aq '/Lang' "$tmp/q.pdf" && ok "/Lang set" || bad "/Lang missing"
  if grep -aq '<dc:title>' "$tmp/q.pdf" || pdfinfo "$pdf" 2>/dev/null | grep -q '^Title:.*[A-Za-z]'; then
    ok "title set"; else bad "title missing"; fi
  grep -aq '/StructTreeRoot' "$tmp/q.pdf" && ok "tagged (structure tree present)" || printf '  note  untagged\n'
  w=$(grep -ac '/Subtype /Widget' "$tmp/q.pdf" || true)
  [ "$w" -eq 0 ] && ok "no form-field widgets" || bad "$w widget annotations (embedded media?)"

  case "$pdf" in
    *-a11y.pdf)
      nfig=$(grep -ac '/S /Figure' "$tmp/q.pdf" || true)
      nalt=$(python3 - "$tmp/q.pdf" <<'PY'
import re, sys
d = open(sys.argv[1], 'rb').read()
print(sum(1 for m in re.finditer(rb'(\d+) 0 obj\s*(.*?)endobj', d, re.S)
          if b'/S /Figure' in m.group(2) and b'/Alt' in m.group(2)))
PY
)
      want=${EXPECT_ALT:-0}
      if [ "$nalt" -ge "$want" ] && [ "$nalt" -eq "$nfig" ]; then ok "$nalt Figure element(s), all with /Alt"
      else bad "$nalt of $nfig Figure element(s) have /Alt; $want expected from the source"; fi
      if command -v verapdf >/dev/null; then
        verapdf -f ua2 --format mrr "$pdf" > "$tmp/ua.xml" 2>/dev/null
        python3 - "$tmp/ua.xml" <<'PY' || fails=$((fails+1))
import sys, xml.etree.ElementTree as ET
r = ET.parse(sys.argv[1]).getroot()
bad = [(e.get('clause'), e.get('testNumber'), int(e.get('failedChecks') or 0))
       for e in r.iter() if e.tag.endswith('rule') and e.get('status') == 'failed']
if not bad:
    print("  ok    PDF/UA-2 conformant (veraPDF)")
else:
    print(f"  FAIL  PDF/UA-2: {len(bad)} rules failing, {sum(b[2] for b in bad)} checks")
    for c, t, n in sorted(bad, key=lambda x: -x[2])[:6]:
        print(f"          clause {c}-{t}  x{n}")
    sys.exit(1)
PY
      else
        bad "verapdf not installed"
      fi;;
  esac
done
[ "$fails" -eq 0 ] && echo "all checks passed" || echo "$fails check(s) failed"
exit $((fails > 0))
