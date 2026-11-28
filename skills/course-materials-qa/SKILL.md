---
name: course-materials-qa
description: >-
  Procedures for building, checking and releasing course materials in a quantitative course:
  homework, solution keys, rubrics, tests, practice tests, slide decks, accessible PDFs and uploads to
  a learning management system. Use when writing or reviewing any assessment or deck, before releasing
  a file to students, and when making slides or handouts accessible. Ships a numbers-check template,
  cold-review prompts, an answer-hiding macro, and a LaTeX-to-PDF/UA-2 build with validation.
---

# Quality assurance for course materials

Drafting course material with an AI assistant is fast, and the time saved goes into checking. The
procedures below are the checks that caught real errors in one course, in both directions: the
instructor caught mistakes in drafted material, and the checks caught mistakes in the instructor's
own slides. Report both kinds plainly.

## Settings for this course

Fill in this section; the procedures refer to it. If the skill folder is shared or read-only, put
the settings in a file named `course-settings.md` in the course repository or project instructions instead, and read that file.

- **Material covered so far:** where the assistant can read it (a syllabus, a list of lectures, or a
  folder of decks). Assessments may use nothing beyond it. If nothing can be read, list the topics
  here.
- **Assessment policy:** for instance open book and notes, calculators allowed, no networked devices
  and no AI on tests; AI allowed with disclosure on homework.
- **Build commands:** how decks, handouts and keys are compiled.
- **Release channel:** where files are posted (the learning management system, a course site), and
  who signs in.

## Files in this skill

| File | Purpose |
|---|---|
| `templates/check_numbers.py` | a script in which every number in a document is a labelled, checked claim |
| `templates/reviewer_prompts.md` | prompts for cold solvers and skeptics, and the report format |
| `templates/answer_toggle.tex` | an `\answer` macro that hides in-class answers from the student PDF |
| `a11y/altfigure.tex` | an `altfigure` environment that gives each figure alternative text in the tagged PDF |
| `a11y/build_a11y.sh` | derive, compile, fix and validate a PDF/UA-2 version of a LaTeX source |
| `a11y/make_a11y.py`, `a11y/ua2fix.py`, `a11y/check_pdf.sh` | the steps that the build script runs |

## Procedure: write an assessment

1. Read the material covered so far and list the concepts the assessment may use.
2. Draft the problems. Put every given in one data block of a copy of `templates/check_numbers.py`
   and compute every answer there, exactly where the problem allows it (fractions for rational
   answers, sympy for answers with exponentials, logarithms or roots), and confirm the important
   ones by a second route (numerical integration, simulation, a limiting case, a units check).
3. Write the key from the script's output, never from a separate calculation, and run the script
   with `--scan` on the document to list any number that is neither a given nor a checked claim.
4. Check each problem against these rules:
   - no concept or term outside the list from step 1;
   - no reference to slide, theorem, equation or page numbers, since students should not need the
     deck to read a question;
   - every quantity defined, with units, and every symbol given its range;
   - every signed quantity (a current, a force, a flow, a profit) given a reference direction or sign
     convention, and every time or position given its origin;
   - the wording admits one reading (the cold review in the next procedure tests this).
5. Wrap every figure in `altfigure` with a description complete enough to solve from, then
   render the PDF and look at every figure: polarities, arrows, labels and their placement. In one
   test a reversed source polarity and two overlapping labels passed every automatic check.
6. For a test, estimate the time per problem and write the test to take less time than the period.
   State the format on the cover (the assessment policy from the settings).
7. Run the cold review.

## Procedure: cold review

1. Start two or three independent agents with the cold-solver prompt in
   `templates/reviewer_prompts.md`, giving each the problem statements only, with figures as their
   alternative text. If the harness cannot start agents, solve cold yourself from the statements
   alone and say in the report that the review was not independent.
2. Compare their answers with the key part by part and recompute every disagreement; decide by
   computation, never by majority.
3. Collect the ambiguities they quote. For a practice set or a high-stakes test, give each finding to
   a skeptic agent that tries to refute it.
4. Report to the author in the table format of the prompts file, then state what was not reviewed.

In one course, three cold reviewers found no mathematical errors in a homework but several
ambiguities, for instance an inventory "restocked once empty" in a problem where the empty state
was meant to be absorbing. In a circuits test of this skill, two reviewers matched every value of
the key and still found a time that could be read from two origins and two quantities with no
reference direction.

## Procedure: practice variant of a test

1. Keep the concepts and the structure of each question, and change the setting and every number.
2. Compare the variant with the real test sentence by sentence and rewrite any sentence that repeats
   the test's wording.
3. Give the variant its own checks script and its own cold review.
4. Do not release a variant of a test that has not yet been given if the variant would reveal its
   questions.

## Procedure: homework that builds on earlier homework

- Reuse models that students formulated in earlier sets, so that they compute on their own work,
  and open such a problem by citing the earlier one ("In Problem 3 of Homework 2 you formulated ...").
- When a lecture ends early, list the homework parts that depend on the slides not reached, and move
  or cut them before release.
- When slides are added or moved, find every homework citation of a slide number and update it. Do
  not renumber slides, theorems or examples without this check.

## Procedure: decks

1. One idea per slide, two or three short bullets, a display for each equation.
2. If decks are shared before class, write in-class answers with `\answer{...}` from
   `templates/answer_toggle.tex` and build both versions. Check the student PDF with
   `pdftotext deck.pdf - | grep <a word from an answer>`; it should find nothing.
3. Keep a script of the deck's numbers, as for an assessment.
4. Wrap every figure in `altfigure`, and update its description with every change to the figure.

## Procedure: accessible PDFs

1. Keep the presentation or handout source as the single source of truth.
2. Run `a11y/build_a11y.sh source.tex` outside any cloud-synced folder. The script derives
   `source-a11y.tex`, compiles it three times with LuaLaTeX and the LaTeX tagging project
   (`\DocumentMetadata{testphase={phase-III,math},pdfstandard=ua-2}`), declares the PDF 2.0
   structure namespace, and validates the result against PDF/UA-2 with veraPDF.
   veraPDF does not detect a figure without alternative text, so the build also counts figures in
   the source and Figure elements with alternative text in the PDF, and fails if any figure lacks
   it. Wrap each figure in `altfigure` (from `a11y/altfigure.tex`) to pass.
3. Mark slides that should not appear in the accessible version (a decorative photograph, for
   instance) with a line `%%A11Y-SKIP` directly above the frame.
4. The accessible build is of the student version. For an accessible instructor version of a deck
   that uses `\answer`, run
   `a11y/build_a11y.sh deck.tex --define instructorbuild --suffix=-instructor-a11y`.
5. If validation fails, read the failing clause in the report. The usual causes are embedded media,
   beamer columns, footnotes, enumitem list labels and (on older TeX releases) tables;
   `make_a11y.py` converts all of these, and `--tables-to-lists` converts tables.
6. Do not open and re-save the accessible PDF in Acrobat, which in one course stripped the alt text.

Tested on TeX Live 2025: beamer decks and article handouts with display mathematics, footnotes,
tables, enumitem labels and circuitikz figures passed PDF/UA-2 in veraPDF and the alternative-text
check. Plain beamer raises one known error at
`\begin{document}` under the tagging project (`__fnote_tmp:w`); the PDF is still complete and
conformant, and the build script tolerates that error only. In one course this route took a deck
from about 700 failed PDF/UA checks to none. A book that pdfLaTeX cannot tag can be made accessible
as an HTML edition with MathML (LaTeXML), with TikZ figures externalized.

Requirements: `lualatex`, Python 3 with `pypdf`, `qpdf`, poppler's `pdffonts` and `pdftotext`, and
`verapdf`.

## Procedure: release

1. Search the file for instructor-only content (answers, notes, rubric text).
2. Upload, then download the posted copy and compare it with the local file byte for byte
   (`shasum -a 256`).
3. Leave sign-in and two-factor steps to the instructor.
4. Before posting anything about a class (an announcement, an analysis), remove student names and
   individual scores.
5. Do not publish a test or its contents before it is given, or the solution of a project before it
   is due.

---

Copyright © 2026 Harsha Honnappa. Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/); the scripts are under the MIT License (see LICENSE at the top of the skills folder).
