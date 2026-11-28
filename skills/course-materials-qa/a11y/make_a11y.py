#!/usr/bin/env python3
# Copyright (c) 2026 Harsha Honnappa
# SPDX-License-Identifier: MIT (see LICENSE at the top of the skills folder)
r"""Derive a tagged, accessible LaTeX source from a presentation or handout source.

The output is built with LuaLaTeX and the LaTeX tagging project, which tags the
document structure and, through luamml, writes MathML for every formula. The
original source stays the single source of truth; regenerate after every edit.

    python3 make_a11y.py deck.tex          ->  deck-a11y.tex
    python3 make_a11y.py --tables-to-lists deck.tex
    python3 make_a11y.py --define instructorbuild --suffix=-instructor-a11y deck.tex

Figures need alternative text: wrap each in the altfigure environment of
altfigure.tex. The script reports how many figures the source has and how many
are wrapped, and build_a11y.sh fails if any is not.

Each transformation below removes a construct that the tagging project could
not tag when this script was written, and each was measured as a source of
PDF/UA failures. Re-test on your TeX distribution; the list will shrink as the
tagging project matures.

    construct                     replacement                    why
    \includemedia (media9)        its poster argument            widgets cannot be tagged
    beamer columns                side-by-side minipages         unbalanced structure tree
    \emph                         \textit                        inline tag collides with beamer
    \footnote                     parenthesis in the text        Note has no PDF 2.0 role map
    enumerate[label=...]          \renewcommand{\labelenumi}     enumitem labels fail to compile
    tabular (optional)            itemize                        older TeX releases; a plain
                                                                 tabular passed on TeX Live 2025
    frames marked %%A11Y-SKIP     removed                        instructor-only slides
    \title{a, b}                  \title{{a, b}}                 XMP writer splits on commas

Fonts: under LuaLaTeX, pdfLaTeX font packages should be replaced by their
OpenType versions (for instance kpfonts -> kpfonts-otf, or plain fontspec with
Latin Modern). Pass --font-map old=new to do this, and the AMS symbol packages
are dropped because unicode-math covers them.
"""
import argparse
import pathlib
import re

METADATA = "\\DocumentMetadata{testphase={phase-III,math},lang=%s,pdfstandard=ua-2}\n"
LIST_LABELS = (
    "\\providecommand{\\labelitemi}{\\textbullet}\n"
    "\\providecommand{\\labelitemii}{\\textbullet}\n"
    "\\providecommand{\\labelitemiii}{\\textbullet}\n"
    "\\providecommand{\\labelenumi}{\\theenumi.}\n"
    "\\providecommand{\\labelenumii}{\\theenumii.}\n"
    "\\providecommand{\\labelenumiii}{\\theenumiii.}\n"
)


def group(s, i):
    """Return (content, index after) for the {...} group that starts at s[i] == '{'."""
    if s[i] != "{":
        raise ValueError("expected '{' at: " + s[i:i + 40])
    depth, j = 0, i
    while j < len(s):
        if s[j] == "\\":
            j += 2
            continue
        if s[j] == "{":
            depth += 1
        elif s[j] == "}":
            depth -= 1
            if depth == 0:
                return s[i + 1:j], j + 1
        j += 1
    raise ValueError("unbalanced braces")


def skip_ws(s, j):
    while j < len(s) and s[j] in " \t\n":
        j += 1
    return j


def strip_media(s):
    r"""Replace each \includemedia[opts]{poster}{file} by its poster."""
    n = 0
    while True:
        m = re.search(r"\\includemedia\s*", s)
        if not m:
            return s, n
        j = m.end()
        if s[j] == "[":
            depth = 0
            while True:
                depth += {"[": 1, "]": -1}.get(s[j], 0)
                j += 1
                if depth == 0:
                    break
        poster, j = group(s, skip_ws(s, j))
        _, j = group(s, skip_ws(s, j))
        s = s[:m.start()] + poster + s[j:]
        n += 1


def flatten_columns(s):
    """Rebuild beamer columns as top-aligned minipages placed side by side."""
    pat = re.compile(r"\\begin\{columns\}(?:\[[^\]]*\])?\s*(.*?)\\end\{columns\}", re.S)

    def rewrite(m):
        cols = re.findall(r"\\begin\{column\}(?:\[[^\]]*\])?\{([^}]*)\}(.*?)\\end\{column\}", m.group(1), re.S)
        if not cols:
            return m.group(1)
        parts = ["\\begin{minipage}[t]{%s}\\vspace{0pt}%s\\end{minipage}" % (w, c) for w, c in cols]
        return "\\noindent " + "\\hfill ".join(parts)

    n = len(pat.findall(s))
    return pat.sub(rewrite, s), n


def inline_footnotes(s):
    r"""Turn each \footnote{...} into a parenthesis in the running text."""
    n = 0
    while True:
        j = s.find("\\footnote{")
        if j < 0:
            return s, n
        body, k = group(s, j + len("\\footnote"))
        s = s[:j] + " (" + body + ")" + s[k:]
        n += 1


def tables_to_lists(s):
    """Turn each tabular into an itemize, one item per row, cells joined by commas."""
    n = 0
    pat = re.compile(r"\\begin\{tabular\}\{[^}]*\}(.*?)\\end\{tabular\}", re.S)
    while True:
        m = pat.search(s)
        if not m:
            return s, n
        body = re.sub(r"\\(toprule|midrule|bottomrule|hline)", "", m.group(1))
        rows = [r.strip() for r in re.split(r"\\\\(?:\[[^\]]*\])?", body) if r.strip()]
        items = ["  \\item " + ", ".join(c.strip() for c in r.split("&") if c.strip()) for r in rows]
        s = s[:m.start()] + "\\begin{itemize}\n" + "\n".join(items) + "\n\\end{itemize}" + s[m.end():]
        n += 1


def drop_marked_frames(s):
    r"""Remove each frame (or slide environment) preceded by a line holding %%A11Y-SKIP."""
    n = 0
    while True:
        i = s.find("%%A11Y-SKIP")
        if i < 0:
            return s, n
        m = re.compile(r"\\begin\{(frame|slide)\}").search(s, i)
        if not m:
            raise SystemExit("%%A11Y-SKIP with no frame after it")
        end = "\\end{%s}" % m.group(1)
        j = s.index(end, m.end()) + len(end)
        s = s[:i] + s[j:].lstrip("\n")
        n += 1


def plain_title(s):
    r"""The \title text with commands removed, for the PDF metadata."""
    i = s.find("\\title{")
    if i < 0:
        return None
    body, _ = group(s, i + len("\\title"))
    body = re.sub(r"\\[a-zA-Z]+\*?(\[[^\]]*\])?", " ", body)
    return " ".join(body.replace("{", " ").replace("}", " ").split())


ENUM_COUNTERS = {"\\alph*": "\\alph{%s}", "\\Alph*": "\\Alph{%s}", "\\arabic*": "\\arabic{%s}",
                 "\\roman*": "\\roman{%s}", "\\Roman*": "\\Roman{%s}"}


def enumitem_labels(s):
    r"""Replace enumitem's label=... options, which fail under the tagging project.

    The first label found for each list depth becomes a 
enewcommand of the standard
    \labelenumi, \labelenumii, ... in the preamble, and every enumerate option is removed.
    Lists that used a different label at the same depth get the first one, with a warning.
    """
    depth, labels, out, warn = 0, {}, [], False
    pos = 0
    for m in re.finditer(r"\\(begin|end)\{enumerate\}(\[[^\]]*\])?", s):
        out.append(s[pos:m.start()])
        pos = m.end()
        if m.group(1) == "end":
            depth -= 1
            out.append(m.group(0))
            continue
        depth += 1
        opt = m.group(2) or ""
        lab = re.search(r"label\s*=\s*\{?([^,\]}]*(?:\{[^}]*\})?[^,\]}]*)\}?", opt)
        if lab:
            text = lab.group(1).strip()
            if depth in labels and labels[depth] != text:
                warn = True
            labels.setdefault(depth, text)
        out.append("\\begin{enumerate}")
    out.append(s[pos:])
    s = "".join(out)
    if not labels:
        return s, 0
    names = {1: "i", 2: "ii", 3: "iii", 4: "iv"}
    defs = ""
    for d, text in sorted(labels.items()):
        counter = "enum" + names.get(d, "iv")
        for star, fmt in ENUM_COUNTERS.items():
            text = text.replace(star, fmt % counter)
        defs += "\\renewcommand{\\label%s}{%s}\n" % (counter, text)
    s = s.replace("\\begin{document}", defs + "\\begin{document}", 1)
    if warn:
        print("warning: lists at the same depth used different labels; the first was kept")
    return s, len(labels)


def brace_title(s):
    i = s.find("\\title{")
    if i < 0:
        return s
    j = i + len("\\title")
    body, k = group(s, j)
    return s if body.startswith("{") else s[:j] + "{{" + body + "}}" + s[k:]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("source")
    ap.add_argument("--lang", default="en-US")
    ap.add_argument("--title", help="document title for assistive technology (default: the \\title text)")
    ap.add_argument("--tables-to-lists", action="store_true")
    ap.add_argument("--define", action="append", default=[], metavar="NAME",
                    help="define \\NAME before the source is read (for instance instructorbuild)")
    ap.add_argument("--suffix", default="-a11y", help="appended to the output name (default -a11y)")
    ap.add_argument("--font-map", action="append", default=[], metavar="OLD=NEW",
                    help="replace \\usepackage{OLD} by \\usepackage{NEW}")
    a = ap.parse_args()

    src = pathlib.Path(a.source)
    s = src.read_text()
    if "\\DocumentMetadata" in s:
        raise SystemExit("source already has \\DocumentMetadata; run this on the original")
    report = {}
    s = re.sub(r"\\usepackage(\[[^\]]*\])?\{media9\}\n?", "", s)
    s, report["frames skipped"] = drop_marked_frames(s)
    s, report["media replaced by poster"] = strip_media(s)
    s, report["columns flattened"] = flatten_columns(s)
    s, report["footnotes inlined"] = inline_footnotes(s)
    s, report["enumitem labels converted"] = enumitem_labels(s)
    if a.tables_to_lists:
        s, report["tables to lists"] = tables_to_lists(s)
    report["emph to textit"] = s.count("\\emph{")
    s = s.replace("\\emph{", "\\textit{")
    for pkg in ("inputenc", "fontenc", "amsfonts", "amssymb"):
        s = re.sub(r"\\usepackage(\[[^\]]*\])?\{%s\}\n?" % pkg, "", s)
    for fm in a.font_map:
        old, new = fm.split("=", 1)
        s = s.replace("\\usepackage{%s}" % old, "\\usepackage{%s}" % new)
    title = a.title or plain_title(s)
    s = brace_title(s)
    if title:
        hs = ("\\makeatletter\\@ifpackageloaded{hyperref}{}{\\usepackage{hyperref}}\\makeatother\n"
              "\\hypersetup{pdftitle={%s},pdfdisplaydoctitle=true}\n" % title.replace(",", ""))
        s = s.replace("\\begin{document}", hs + "\\begin{document}", 1)
    else:
        print("warning: no \\title found and no --title given; the PDF will have no title")
    s = re.sub(r"(\\documentclass(\[[^\]]*\])?\{[^}]*\}\n)", lambda m: m.group(1) + LIST_LABELS, s, count=1)
    s = METADATA % a.lang + "".join("\\def\\%s{}\n" % d for d in a.define) + s

    dst = src.with_name(src.stem + a.suffix + ".tex")
    dst.write_text("% Generated by make_a11y.py from " + src.name + ". Edit the original and regenerate.\n" + s)
    figs = len(re.findall(r"\\begin\{(?:tikzpicture|circuitikz)\}|\\includegraphics", s))
    alts = s.count("\\begin{altfigure}")
    print(dst.name + ": " + ", ".join(f"{k} = {v}" for k, v in report.items()))
    print(f"figures in source = {figs}, altfigure environments = {alts}")
    (dst.with_suffix(".figs")).write_text(f"{figs} {alts}\n")


if __name__ == "__main__":
    main()
