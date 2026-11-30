#!/usr/bin/env python3
# Copyright (c) 2026 Harsha Honnappa
# SPDX-License-Identifier: MIT (see LICENSE at the top of the skills folder)
"""Mechanical candidates for a textbook-voice pass over LaTeX, Markdown, or plain text.

Usage: scan.py [--lines A-B] [--only cat,cat] FILE [FILE ...]

Every hit is a candidate for judgment, not a verdict. The scan cannot see
cadence, unclear antecedents, undefined symbols, named results used before they
are introduced, or a theorem with no paragraph after it. Those need a read.
For Beamer files (frame or slide environments) a per-frame density table is appended.
Figure descriptions (\\altfig{...} or the altfigure environment) are scanned for prose but not counted
in words per slide, and preamble lines other than \\title, \\subtitle, \\author and \\date are skipped,
as are TikZ drawing commands outside a tikzpicture. The density table numbers frames as Beamer prints
them, with a letter for frames marked noframenumbering or written as insertedframe (3a, 3b).
In Markdown files YAML front matter and HTML comments are skipped. A Markdown deck (Marp front matter, or
any Markdown file with --slides) is split into slides at each "---" line, and the same table is produced.
"""
import argparse
import bisect
import re
import statistics
import sys

I = re.IGNORECASE

# Course vocabulary is read from the "Course vocabulary" table in ../SKILL.md:
# | Write | Not | Fine in |   (the third column is optional: phrases, separated by
# semicolons, in which the avoided word is correct, for instance "law of large numbers").
# Multi-word entries are matched as phrases. With no table, the check is skipped.
def phrase(w):
    return r"\b" + r"\s+".join(map(re.escape, w.split())) + r"s?\b"


def load_vocab():
    import pathlib
    skill = pathlib.Path(__file__).resolve().parent.parent / "SKILL.md"
    if "--settings" in sys.argv:
        skill = pathlib.Path(sys.argv[sys.argv.index("--settings") + 1])
    vocab, ok = {}, []
    try:
        text = skill.read_text()
    except OSError:
        return vocab, ok
    m = re.search(r"\*\*Course vocabulary:\*\*(.*?)(?:\n- \*\*|\n## )", text, re.S)
    if not m:
        return vocab, ok
    for line in m.group(1).splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 2 or not cells[1] or set(cells[0]) <= set("-: ") or cells[0].lower() == "write":
            continue
        vocab[cells[1]] = cells[0]
        if re.search(phrase(cells[1]), cells[0], I):   # "flow" -> "mass flow rate": the preferred term is fine
            ok.append(cells[0])
        if len(cells) > 2 and cells[2]:
            ok += [x.strip() for x in cells[2].split(";") if x.strip()]
    return vocab, ok


VOCAB, VOCAB_FINE = load_vocab()


# (category, what to do about it, pattern, exclusion pattern or None)
LINE_CHECKS = [
    ("emdash", "em-dash or spaced dash; use commas, parentheses, or two sentences",
     re.compile(r"---|—|\s(?:--|–)\s"), None),
    ("intensifier", "emphatic intensifier; cut unless it is a mathematical quantifier",
     re.compile(r"\b(only|exactly|precisely|genuinely|just|really|in no other way|single most)\b", I),
     re.compile(r"only if|exactly (one|two|three|four|five|once|twice|zero|MATH|\d+)|just (as|before|after)", I)),
    ("tackon", "self-justifying tack-on or mangled idiom; state the result and stop",
     re.compile(r"which is why|which is what|this is what makes|so it pays to|is worth \w+ing|worth (developing|noting|remembering)"
                r"|it is (important|worth|useful) to (note|remember|emphasi[sz]e)|costs? no generality"
                r"|\b(importantly|crucially)\b|the key (point|insight|idea|fact) is", I), None),
    ("parallelism", "clever parallelism or mic-drop; end the paragraph on the last fact",
     re.compile(r"\bnot (just|only|merely)\b.*\bbut\b|, not (whether|what|how|why|that)\b|\bis what\b.*\b(was|is) for\b", I), None),
    ("roadmap", "roadmap or preview list; delete it or fold it into narrative",
     re.compile(r"\b(two|three|four|five|six|several|a few) \w+ (matter|are worth|stand out|deserve)\b"
                r"|\b(two|three|four|five|six|several|a few) (\w+ ){0,3}(things|questions|classes|totals|reasons|ideas|steps"
                r"|facts|parts|points|ingredients|ways|cases|kinds|types|pieces|observations)\b|\bin turn\b", I), None),
    ("enumref", "enumerated or positional reference; repeat the noun",
     re.compile(r"\bthe (former|latter)\b|\bthe (first|second|third|last) (is|are|was|has|carries|gives|says|holds|follows|comes)\b", I), None),
    ("colon", "prose colon; keep list-intro and title colons, cut suspense colons",
     re.compile(r"(?<=[\w)\]])\s?:(?=\s|$)"), None),
    ("narrated", "narrated inference; state the classification directly if it is trivial",
     re.compile(r",? and (therefore|so|hence|thus)\b", I), None),
    ("agent", "human-action idiom on a math object or time period, or a personifying metaphor",
     re.compile(r"\b(wants?|knows?|looks? back|singl(e|es|ing) out|sits? in|falls? away|remembers?|forgets?|cares?|tells? us"
                r"|ships?|lives? in|atoms? of|reorgani[sz]es?|supply of)\b", I), None),
    ("vocab", "course vocabulary: " + "; ".join(f"'{w}' (write {r})" for w, r in VOCAB.items()),
     re.compile("|".join(phrase(w) for w in VOCAB) if VOCAB else r"(?!x)x", I),
     re.compile("|".join(map(re.escape, VOCAB_FINE)), I) if VOCAB_FINE else None),
    ("casual", "contraction or conversational phrasing; formal register",
     re.compile(r"\b\w+n['’]t\b|\b(it|that|there|here|what|let)['’]s\b|\b(we|you|they)['’](ll|re|ve)\b"
                r"|\b(a lot of|kind of|sort of|turns out|of course|basically)\b", I), None),
    ("scarequote", "quotes on a casual word; drop the quotes or the word",
     re.compile(r"``[^`']{1,40}''|(?<![`\w])`[^`']{1,40}'(?!')|“[^”]{1,40}”"), None),
    ("extrapose", "gerund subject inside a wh-clause; write 'what it costs to run X'",
     re.compile(r"\b(what|how much|how long) \w+ing (\w+ ){1,4}(costs?|takes?|requires?|means?)\b", I), None),
    ("question", "rhetorical question; keep it only in academic register",
     re.compile(r"\?"), None),
    ("cite", "sentence-final citation; lead with the authors when the paper is the subject, split joint cites by claim",
     re.compile(r"CITE\s*[.;]"), None),
]

SENT_CHECKS = [
    ("opener", "casual sentence opener",
     re.compile(r"^(Start with|Let us start|Think of|Picture|Imagine|So,?|Now,|Well,|Here is the|The upshot|Note that|Notice that|Recall that|Remember that|That's it)(?=\W)")),
    ("pronoun", "sentence opens on a bare pronoun; check that the antecedent is clear, or repeat the noun",
     re.compile(r"^(This|That|These|Those|It|They) (is|are|was|were|means|gives|shows|makes|follows|holds|lets|allows|turns|has|does)\b")),
]

ORDER = ["emdash", "intensifier", "tackon", "parallelism", "roadmap", "enumref", "colon", "narrated", "agent",
         "vocab", "casual", "scarequote", "opener", "extrapose", "clipped", "pronoun", "question", "cite"]
NOTES = {c: n for c, n, *_ in LINE_CHECKS}
NOTES.update({c: n for c, n, _ in SENT_CHECKS})
NOTES["clipped"] = "sentence of six words or fewer; merge it into its neighbour with a connective (fine on slides and in theorem statements)"

SKIP_ENV = (r"(?:equation|align|alignat|gather|multline|eqnarray|displaymath|flalign|tikzpicture|circuitikz|pgfpicture|axis"
            r"|lstlisting|verbatim|minted|tabular|array|algorithmic)\*?")
BEGIN_SKIP = re.compile(r"\\begin\{(" + SKIP_ENV + r")\}")
HEADING = re.compile(r"\\(chapter|section|subsection|subsubsection|paragraph|frametitle|framesubtitle|title|caption|begin\{(?:frame|slide)\})|^\s*#+\s")
FRAME_BEGIN = re.compile(r"\\begin\{(?:frame|slide|insertedframe)\}")
FRAME_END = re.compile(r"\\end\{(?:frame|slide|insertedframe)\}")
# Preamble lines that carry prose; every other preamble line (macros, \tikzset styles) is skipped.
PREAMBLE_PROSE = re.compile(r"\\(title|subtitle|author|date)\b")
# TikZ drawing commands, whose "--" path syntax is not a dash, when they appear outside a tikzpicture.
TIKZ_LINE = re.compile(r"^\s*\\(draw|fill|filldraw|path|node|pic|coordinate|foreach|shade|clip)\b")
# Accessibility descriptions of figures: read for prose, but not counted in words per slide.
ALT_OPEN = re.compile(r"\\altfig\{|\\begin\{altfigure\}\{")


SLIDES_FLAG = "--slides" in sys.argv


def braced(code, start):
    """The contents of the brace group opening at code[start] (which is "{"), nested braces included."""
    depth = 0
    for i in range(start, len(code)):
        depth += {"{": 1, "}": -1}.get(code[i], 0)
        if depth == 0:
            return code[start + 1:i]
    return code[start + 1:]


def frame_title(code):
    m = re.search(r"\\begin\{(?:frame|slide|insertedframe)\}(?:<[^>]*>)?(?:\[[^\]]*\])?(?=\{)", code)
    if not m:
        m = re.search(r"\\frametitle(?=\{)", code)
    return braced(code, m.end()) if m else None


def split_alt(code, depth):
    """Split a source line into the part outside and the part inside an alt-text argument.

    depth is the brace depth inside an open alt-text argument carried from earlier lines (0 if none).
    Returns (outside, inside, depth at the end of the line)."""
    out, ins, i = [], [], 0
    while i < len(code):
        if depth == 0:
            m = ALT_OPEN.search(code, i)
            if not m:
                out.append(code[i:])
                break
            out.append(code[i:m.start()])
            i, depth = m.end(), 1
            continue
        c = code[i]
        if c == "\\" and i + 1 < len(code):
            ins.append(code[i:i + 2])
            i += 2
            continue
        if c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0:
                i += 1
                continue
        ins.append(c)
        i += 1
    return "".join(out), "".join(ins), depth
ABBREV = re.compile(r"\b(e\.g|i\.e|cf|et al|Fig|Figs|Sec|Secs|Eq|Eqs|Ch|vs|resp|Thm|Prop|Def)\.")


class Masker:
    """Reduce a source line to its prose: comments, math, and markup removed."""

    def __init__(self):
        self.env = None       # name of a skipped environment we are inside
        self.display = None   # closing token of an open display, r"\]" or "$$"
        self.inline = False   # inside $...$ that wrapped across lines
        self.fence = False    # inside a Markdown code fence

    def blank(self):
        self.display = None
        self.inline = False

    def __call__(self, line):
        s = re.sub(r"(?<!\\)%.*", "", line.rstrip("\n"))
        if s.lstrip().startswith("```"):
            self.fence = not self.fence
            return ""
        if self.fence:
            return ""
        if self.env:
            tok = "\\end{%s}" % self.env
            end = s.find(tok)
            if end < 0:
                return ""
            s, self.env = s[end + len(tok):], None
        m = BEGIN_SKIP.search(s)
        while m:
            tok = "\\end{%s}" % m.group(1)
            end = s.find(tok, m.end())
            if end < 0:
                s, self.env = s[:m.start()] + " MATH ", m.group(1)
                break
            s = s[:m.start()] + " MATH " + s[end + len(tok):]
            m = BEGIN_SKIP.search(s)
        if self.display:
            end = s.find(self.display)
            if end < 0:
                return ""
            s, self.display = s[end + 2:], None
        s = re.sub(r"(?<!\\)\\\[.*?\\\]", " MATH ", s)
        s = re.sub(r"\$\$.*?\$\$", " MATH ", s)
        m = re.search(r"(?<!\\)\\\[|\$\$", s)
        if m and not self.env:
            self.display = "\\]" if m.group(0) == "\\[" else "$$"
            s = s[:m.start()] + " MATH "
        s = s.replace("\\$", " dollars ")
        if self.inline:
            end = s.find("$")
            if end < 0:
                return ""
            s, self.inline = s[end + 1:], False
        s = re.sub(r"\$[^$]*\$", " MATH ", s)
        s = re.sub(r"\\\(.*?\\\)", " MATH ", s)
        i = s.find("$")
        if i >= 0:
            s, self.inline = s[:i] + " MATH ", True
        s = re.sub(r"\\(label|input|include|includegraphics|bibliography|bibliographystyle|usepackage|index|vspace|hspace"
                   r"|setcounter|addcontentsline|documentclass)\*?(\[[^\]]*\])*\{[^}]*\}", " ", s)
        s = re.sub(r"\\(eq|page|auto|name|[Cc])?ref\*?\{[^}]*\}", " REF ", s)
        s = re.sub(r"\\[A-Za-z]*cite[A-Za-z]*\*?(\[[^\]]*\])*\{[^}]*\}", " CITE ", s)
        s = re.sub(r"\\(begin|end)\{[^}]*\}(\[[^\]]*\])?", " ", s)
        s = re.sub(r"\\[A-Za-z@]+\*?", " ", s)
        s = re.sub(r"\\.", " ", s)
        s = s.replace("{", "").replace("}", "").replace("~", " ")
        return re.sub(r"[ \t]+", " ", s).strip()


def snippet(s, a, b, width=48):
    lo, hi = max(0, a - width), min(len(s), b + width)
    return ("…" if lo else "") + s[lo:a] + "[" + s[a:b] + "]" + s[b:hi] + ("…" if hi < len(s) else "")


def sentences(text):
    """Yield (offset, sentence) for the sentences of a paragraph."""
    safe = ABBREV.sub(lambda m: m.group(0).replace(".", "_"), text)
    pos = 0
    for m in re.finditer(r"(?<=[.!?])[)'\"’”]*\s+(?=[\"`“(]*[A-Z])", safe):
        yield pos, text[pos:m.start()].strip()
        pos = m.end()
    if text[pos:].strip():
        yield pos, text[pos:].strip()


def scan(path, hits, frames):
    mask, par, frame = Masker(), [], None
    state = {"kind": "prose", "slides": False, "alt": 0}
    with open(path, encoding="utf-8", errors="replace") as fh:
        src = fh.read()
    preamble = "\\begin{document}" in src
    md = path.lower().endswith((".md", ".markdown"))
    lines = src.splitlines(True)
    front = 0
    if md and lines and lines[0].strip() == "---":   # YAML front matter
        for i in range(1, len(lines)):
            if lines[i].strip() in ("---", "..."):
                front = i + 1
                break
    head = "".join(lines[:front])
    md_slides = md and (SLIDES_FLAG or bool(re.search(r"^\s*(marp|revealjs|revealOptions|slideNumber)\s*:", head, re.M | I)))
    if md_slides:
        state["slides"] = True
        frame = {"line": front + 1, "title": "", "items": [], "words": 0, "inserted": False}
    in_comment = False

    def flush():
        """Check the accumulated paragraph as one string, so that wrapped source lines do not hide a match."""
        if not par:
            return
        starts, text = [], ""
        for _, t in par:
            starts.append(len(text))
            text += t + " "

        def line(pos):
            return par[bisect.bisect_right(starts, pos) - 1][0]

        for cat, _, rx, excl in LINE_CHECKS:
            if cat == "colon" and state["kind"] == "heading":
                continue
            dead = [(e.start(), e.end()) for e in excl.finditer(text)] if excl else []
            for m in rx.finditer(text):
                if not any(lo <= m.start() < hi for lo, hi in dead):
                    hits.append((cat, path, line(m.start()), snippet(text, m.start(), m.end())))
        if state["kind"] != "heading":
            for pos, sent in sentences(text):
                words = re.findall(r"[A-Za-z][A-Za-z'’-]*", sent)
                if (state["kind"] == "prose" and not state["slides"] and 2 <= len(words) <= 6
                        and sent.endswith(".") and sent[0] != "(" and "MATH" not in words):
                    hits.append(("clipped", path, line(pos), sent))
                for cat, _, rx in SENT_CHECKS:
                    m = rx.search(sent)
                    if m:
                        hits.append((cat, path, line(pos), snippet(sent, m.start(), m.end())))
        par.clear()
        state["kind"] = "prose"

    if True:
        for ln, raw in enumerate(lines, 1):
            if ln <= front:
                continue
            if md:
                if in_comment or raw.lstrip().startswith("<!--"):
                    in_comment = "-->" not in raw
                    continue
                if md_slides and raw.strip() == "---":
                    flush()
                    mask.blank()
                    if frame is not None:
                        frames.append((path, frame))
                    frame = {"line": ln + 1, "title": "", "items": [], "words": 0, "inserted": False}
                    continue
            if not raw.strip():
                mask.blank()
                flush()
                continue
            code = re.sub(r"(?<!\\)%.*", "", raw)
            if preamble:
                if "\\begin{document}" in code:
                    preamble = False
                if not PREAMBLE_PROSE.search(code):
                    continue
            if TIKZ_LINE.search(code):
                continue
            _, alt_text, state["alt"] = split_alt(code, state["alt"])
            if not md and FRAME_BEGIN.search(code):
                state["slides"] = True
                frame = {"line": ln, "title": "", "items": [], "words": 0,
                         "inserted": bool(re.search(r"insertedframe|noframenumbering", code))}
            ft = frame_title(code)
            if frame is not None and ft is not None:
                frame["title"] = ft
            if md_slides and frame is not None and not frame["title"]:
                hm = re.match(r"\s*#+\s+(.*)", code)
                if hm:
                    frame["title"] = hm.group(1).strip()
            s = mask(raw)
            heading = bool(HEADING.search(code))
            item = bool(re.search(r"\\item\b|^\s*([-*+]|\d+\.)\s", code))
            if re.fullmatch(r"[\s|:\-]+", s or "x"):   # Markdown rule or table separator
                continue
            if frame is not None and not heading:
                n = len(re.findall(r"[A-Za-z][A-Za-z'’-]*", s))
                if alt_text:
                    alt_prose = re.sub(r"\$[^$]*\$|\\[A-Za-z@]+\*?", " ", alt_text)
                    n = max(0, n - len(re.findall(r"[A-Za-z][A-Za-z'’-]*", alt_prose)))
                frame["words"] += n
                if item:
                    frame["items"].append(n)
                elif frame["items"]:
                    frame["items"][-1] += n
            if not md and FRAME_END.search(code) and frame is not None:
                frames.append((path, frame))
                frame = None
            if not s:
                continue
            if heading:
                flush()
                state["kind"] = "heading"
                par.append((ln, s))
                flush()
            elif item:
                flush()
                state["kind"] = "item"
                par.append((ln, s))
            else:
                par.append((ln, s))
    flush()
    if md_slides and frame is not None:
        frames.append((path, frame))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("files", nargs="+")
    ap.add_argument("--lines", help="report only hits in this line range, e.g. 120-180")
    ap.add_argument("--only", help="comma-separated categories: " + ",".join(ORDER))
    ap.add_argument("--slides", action="store_true",
                    help="treat Markdown files as decks split at '---' lines (automatic with marp: in the front matter)")
    ap.add_argument("--settings", help="file holding the Course vocabulary table (default: ../SKILL.md)")
    args = ap.parse_args()
    lo, hi = (int(x) for x in args.lines.split("-")) if args.lines else (1, 10**9)
    only = set(args.only.split(",")) if args.only else set(ORDER)

    hits, frames = [], []
    for path in args.files:
        scan(path, hits, frames)
    hits = [h for h in hits if lo <= h[2] <= hi and h[0] in only]

    for cat in ORDER:
        rows = [h for h in hits if h[0] == cat]
        if rows:
            print("== %s (%d): %s" % (cat, len(rows), NOTES[cat]))
            for _, path, ln, text in rows:
                print("%s:%d: %s" % (path, ln, text))
            print()
    print("%d candidates in %d categories. Candidates are not verdicts." % (len(hits), len({h[0] for h in hits})))

    # Printed slide numbers, per file: a numbered frame steps the count, an inserted frame takes a letter.
    count, letter, prev = 0, 0, None
    for p, f in frames:
        if p != prev:
            count, letter, prev = 0, 0, p
        if f["inserted"]:
            letter += 1
            f["number"] = "%d%s" % (count, chr(ord("a") + (letter - 1) % 26))
        else:
            count, letter = count + 1, 0
            f["number"] = str(count)
    frames = [(p, f) for p, f in frames if lo <= f["line"] <= hi]
    words = [f["words"] for _, f in frames if f["words"] > 0]
    if words:
        print("\n== frames (%d, of which %d with words): median %d words, max %d. Compare against a reference deck"
              " before cutting." % (len(frames), len(words), statistics.median(words), max(words)))
        print("%6s %6s %6s %6s %8s  %s" % ("slide", "line", "items", "words", "longest", "title"))
        for _, f in frames:
            print("%6s %6d %6d %6d %8d  %s" % (f["number"], f["line"], len(f["items"]), f["words"],
                                              max(f["items"], default=0), f["title"]))


if __name__ == "__main__":
    sys.exit(main())
