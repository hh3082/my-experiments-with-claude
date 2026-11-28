#!/usr/bin/env python3
# Copyright (c) 2026 Harsha Honnappa
# SPDX-License-Identifier: MIT (see LICENSE at the top of the skills folder)
"""Numbers check for <assignment, test or deck name>.

Every number printed in the document appears below as a claim, next to the
computation that produces it. Run this file after every edit to the document;
it exits non-zero if any claim fails, so it can gate a build.

    python3 check_numbers.py                 # check all claims
    python3 check_numbers.py --list          # print every claim and its value
    python3 check_numbers.py --scan hw.tex   # also list numbers in the document
                                             # that are neither givens nor claims

Conventions
- Compute exactly where the problem allows it: fractions.Fraction for rational
  answers, sympy for answers with exp, log, square roots or symbols. `claim`
  compares sympy expressions symbolically, with a high-precision numerical
  comparison as a fallback, so equal expressions written differently pass.
- Compare a decimal on the page at the precision the page prints (`places`).
- Label each claim by where it appears ("P2(b)", "slide 7"), so that a failure
  points at the place to fix.
- Confirm important results by an independent second route with `agree`:
  a closed form against numerical integration, an exact value against a seeded
  simulation, a units check, a limiting case.
- Register every given in the problem statement with `given`, so that changing
  a number in the problem changes every claim that depends on it, and so that
  --scan can tell givens from unexplained numbers.

The worked example is an RC charging circuit; replace it with your own.
"""
from fractions import Fraction as F
import math
import re
import sys

try:
    import sympy as sp
except ImportError:          # sympy is needed only for symbolic answers
    sp = None

FAILURES, CLAIMS, GIVENS = [], [], {}


def given(name, value):
    """Record a given of the problem statement and return it."""
    GIVENS[name] = value
    return value


def _equal(a, b):
    if isinstance(a, (int, F)) and isinstance(b, (int, F)):
        return a == b
    if sp is not None and (isinstance(a, sp.Basic) or isinstance(b, sp.Basic)):
        d = sp.sympify(a) - sp.sympify(b)
        if sp.simplify(sp.expand_log(d, force=True)) == 0:
            return True
        try:   # identities simplify() misses; 50 significant digits
            return abs(sp.N(d, 50)) < sp.Float(10) ** -40
        except TypeError:
            return False
    return a == b


def claim(where, value, printed, places=None):
    """Assert that `value` equals the number `printed` in the document at `where`.

    With `places`, compare after rounding `value` to that many decimals, which
    is how a decimal on the page should be checked.
    """
    if places is not None:
        shown = round(float(value), places)
        ok = shown == printed
    else:
        shown = value
        ok = _equal(value, printed)
    CLAIMS.append((where, value, printed, ok))
    if not ok:
        FAILURES.append(f"{where}: document says {printed}, computed {shown}")


def agree(where, a, b, rel=1e-9, abs_=0.0):
    """Assert that two independent computations of the same quantity agree."""
    ok = math.isclose(float(a), float(b), rel_tol=rel, abs_tol=abs_)
    CLAIMS.append((where + " (two routes)", a, b, ok))
    if not ok:
        FAILURES.append(f"{where}: routes disagree, {float(a)} vs {float(b)}")


def scan(tex_path):
    """Numbers in the document's text that are neither givens nor printed claims.

    Comments, labels, references and drawing environments are skipped. Each number
    listed is either one to add as a claim or given, or one to ignore by eye.
    """
    s = open(tex_path).read()
    s = re.sub(r"(?<!\\)%.*", "", s)
    s = re.sub(r"\\begin\{(tikzpicture|circuitikz|axis)\}.*?\\end\{\1\}", "", s, flags=re.S)
    s = re.sub(r"\\(label|ref|eqref|cite|includegraphics|usepackage|documentclass|vspace|hspace)(\[[^\]]*\])?\{[^}]*\}", "", s)
    known = set()
    for v in list(GIVENS.values()) + [p for _, _, p, _ in CLAIMS]:
        try:
            known.add(round(float(v), 6))
        except (TypeError, ValueError):
            pass
    found = []
    for m in re.finditer(r"(?<![\w.])\d+(?:[.,]\d+)*(?:\.\d+)?", s):
        try:
            x = float(m.group(0).replace(",", ""))
        except ValueError:
            continue
        if round(x, 6) not in known and x not in (0, 1, 2):
            found.append((s.count("\n", 0, m.start()) + 1, m.group(0)))
    return found


# ---- DATA: every given in the problem statement, exactly as printed --------
V_S = given("V_s (V)", 12)
R = given("R (ohm)", 2000)
C = given("C (F)", F(50, 10**6))           # 50 microfarads


# ---- P1(a): time constant -------------------------------------------------
tau = R * C                                 # seconds
claim("P1(a) tau (s)", tau, F(1, 10))

# ---- P1(b): capacitor voltage at t = tau, starting uncharged ----------------
if sp is not None:
    v_tau = V_S * (1 - sp.exp(-1))
    claim("P1(b) exact", v_tau, 12 - 12 * sp.exp(-1))
    claim("P1(b) decimal (V)", v_tau, 7.59, places=2)

    # ---- P1(c): time to reach 90% of V_s --------------------------------------
    t90 = sp.Rational(tau) * sp.log(10)
    claim("P1(c) exact", t90, sp.log(10) / 10)
    claim("P1(c) decimal (ms)", t90 * 1000, 230.3, places=1)

    # Second route: integrate C dv/dt = (V_S - v)/R with classical Runge-Kutta.
    def rk4(t_end, n=20000):
        h, v = t_end / n, 0.0
        f = lambda v: (V_S - v) / (R * float(C))
        for _ in range(n):
            k1 = f(v); k2 = f(v + h * k1 / 2); k3 = f(v + h * k2 / 2); k4 = f(v + h * k3)
            v += h * (k1 + 2 * k2 + 2 * k3 + k4) / 6
        return v
    agree("P1(b)", v_tau, rk4(float(tau)))
    agree("P1(c)", rk4(float(t90)), 0.9 * V_S)

# Units check: ohm * farad = (V/A) * (A s / V) = s, so tau is in seconds.


# ---- report ---------------------------------------------------------------
if __name__ == "__main__":
    if "--list" in sys.argv:
        for where, v, p, ok in CLAIMS:
            print(f"{'ok  ' if ok else 'FAIL'} {where:24s} computed {v}   document {p}")
    if "--scan" in sys.argv:
        path = sys.argv[sys.argv.index("--scan") + 1]
        for line, num in scan(path):
            print(f"unexplained number {num} at {path}:{line}")
    if FAILURES:
        print(f"{len(FAILURES)} of {len(CLAIMS)} claims failed:")
        print("\n".join("  " + f for f in FAILURES))
        sys.exit(1)
    print(f"all {len(CLAIMS)} claims hold")
