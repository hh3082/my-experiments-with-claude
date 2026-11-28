#!/usr/bin/env python3
# Copyright (c) 2026 Harsha Honnappa
# SPDX-License-Identifier: MIT (see LICENSE at the top of the skills folder)
"""Declare the PDF 2.0 structure namespace on the Document element.

PDF/UA-2 clause 8.2.5.2 requires the structure tree root's single Document
child to sit in the PDF 2.0 standard structure namespace.  The LaTeX tagging
project (testphase phase-III, LaTeX2e 2024-11-01) emits no /Namespaces array at
all, so every element falls back to the PDF 1.7 namespace and the file fails
validation on that one rule.

This adds the namespace and stamps it on the Document element only.  The rest of
the tree keeps the default namespace, where the RoleMap resolves latex-lab's own
type names (text-unit, text, itemize, enumerate).  Those are not standard types
in PDF 2.0, so claiming the namespace for them would be false, and would trade
one failure for several.

The edit is written as an incremental update, so nothing LaTeX produced is
rewritten, and the result is then normalised with qpdf: pypdf's appended xref
stream omits the entry for itself, which qpdf and most readers cope with but
which has no business in a file meant to survive an audit.

    python3 ua2fix.py deck-a11y.pdf
"""
import subprocess, sys, pathlib, shutil, tempfile
from pypdf import PdfWriter
from pypdf.generic import (DictionaryObject, NameObject, ArrayObject,
                           TextStringObject, ArrayObject as _A)

PDF2_SSN = "http://iso.org/pdf2/ssn"


def fix(path):
    w = PdfWriter(str(path), incremental=True)
    st = w._root_object["/StructTreeRoot"].get_object()

    if "/Namespaces" in st:
        print(f"{path.name}: already has /Namespaces, nothing to do")
        return False

    ns = DictionaryObject({NameObject("/Type"): NameObject("/Namespace"),
                           NameObject("/NS"): TextStringObject(PDF2_SSN)})
    ns_ref = w._add_object(ns)
    st[NameObject("/Namespaces")] = ArrayObject([ns_ref])

    doc = st["/K"].get_object()
    if isinstance(doc, _A):
        doc = doc[0].get_object()
    if str(doc.get("/S")) != "/Document":
        raise SystemExit(f"{path.name}: structure root child is {doc.get('/S')}, not /Document")
    doc[NameObject("/NS")] = ns_ref

    tmp = path.with_suffix(".ua2.tmp")
    with open(tmp, "wb") as fh:
        w.write(fh)

    # qpdf rebuilds the cross-reference table; --check afterwards is what tells
    # us the surgery produced a structurally sound file rather than a plausible
    # one.  Warnings on input are expected and are exactly what we are removing.
    clean = path.with_suffix(".ua2.clean")
    subprocess.run(["qpdf", str(tmp), str(clean)], capture_output=True)
    chk = subprocess.run(["qpdf", "--check", str(clean)], capture_output=True)
    if chk.returncode != 0:
        raise SystemExit(f"{path.name}: qpdf --check failed after the edit:\n"
                         + chk.stdout.decode()[:800])
    shutil.move(str(clean), str(path))
    tmp.unlink()
    verify(path)
    print(f"{path.name}: PDF 2.0 namespace declared on the Document element")
    return True


def verify(path):
    """Re-read the written file and confirm the edit is actually in it.

    Belt and braces: a run of this script once reported success on a file that
    came out without the namespace, so the claim is checked against the bytes on
    disk rather than against what we believe we wrote.
    """
    from pypdf import PdfReader
    st = PdfReader(str(path)).trailer["/Root"]["/StructTreeRoot"].get_object()
    doc = st["/K"].get_object()
    if isinstance(doc, _A):
        doc = doc[0].get_object()
    ns = doc.get("/NS")
    ns = ns.get_object().get("/NS") if ns is not None else None
    if "/Namespaces" not in st or str(ns) != PDF2_SSN:
        raise SystemExit(f"{path.name}: edit did not survive the write "
                         f"(/Namespaces={'/Namespaces' in st}, Document /NS={ns})")


if __name__ == "__main__":
    for a in sys.argv[1:]:
        fix(pathlib.Path(a))
