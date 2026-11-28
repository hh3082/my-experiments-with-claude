---
name: subject-checks
description: >-
  Notation, vocabulary and correctness checks for the technical content of a course in any
  quantitative field: a register of notation, a list of claims that are often stated wrongly in the
  subject, and the procedure for verifying any definition, derivation, number, inference or claim
  before it reaches students. Use when writing or reviewing a definition, derivation, solution key,
  slide, handout or test, and when an error is found. The subject-specific content lives in a subject
  file; a completed file for Markov models is included as an example.
---

# Subject checks

Language models, and people, misstate the same results in a subject again and again. This skill keeps
those results in a *subject file*, together with the course notation and vocabulary, and checks new
material against it. The file grows: every error found in the course material is added to it.

## Settings for this course

Fill in this section. If the skill folder is shared or read-only, put the settings in a file named
`course-settings.md` in the course repository or project instructions instead, and read that file.

- **Subject file:** `subject/<your-subject>.md`. Copy `subject/TEMPLATE.md` to start one, and see
  `subject/markov-models.md` for a completed example.
- **Notation source:** the file that defines the course notation (a LaTeX macro file, a notation page
  in the text, a table in the syllabus). If there is none, write the register from the course text
  and mark it as unconfirmed until the instructor approves it.

## Procedure: check a piece of material

1. Read the subject file.
2. **Notation.** Check every symbol against the notation register: the same object has the same
   symbol everywhere, every symbol is defined before use with its type, range and units, and the
   notation source is followed (in LaTeX, no notation is hard-coded that a macro defines).
3. **Vocabulary.** Check terms against the vocabulary list.
4. **Known misstatements.** Check each claim against the list of claims often stated wrongly. Quote
   any match and give the correct statement.
5. **Claims not on the list.** For each remaining technical claim, decide whether it holds as
   stated. Check signs and sign conventions, directions of inequalities, units and dimensions,
   conditions and idealizations (initial conditions, steady state, linearity, ideal components,
   independence, convergence), and quantifiers (for all or there exists; necessary or sufficient).
   Test the claim in a limiting case and try to construct a counterexample before accepting it.
6. **Inferences and scope.** For each "since X, Y" or "therefore", check that Y follows from X, not
   only that X and Y are each true. For each claim, check the range over which it holds ("maximizes
   power" is not "maximizes efficiency").
7. **Numbers.** Every number is produced by a script that asserts it, and important results agree by
   two independent routes, for instance a closed form against a numerical solution, or a units check
   against a limiting case. The `course-materials-qa` skill has a template; without it, write a short
   script that recomputes and asserts each number.
8. **Report** in one table, ordered by severity:

   | Location | Type | As written | Problem | Correct statement | Established by | Severity |
   |---|---|---|---|---|---|---|

   Type is one of claim, inference, scope, number, notation, undefined symbol, ambiguity. Established
   by is one of derivation, counterexample, computation, units, limiting case, simulation, source,
   or *not verified*. Severity is *wrong* (a student would learn something false), *incomplete* (true
   only under an unstated condition) or *unclear*. Report refuted claims as plainly as confirmed
   ones, and list after the table what was not checked.

## Procedure: when an error is found

1. Correct it everywhere it appears (text, slides, homework, keys).
2. Add it to "Claims that are often stated wrongly" in the subject file, with the correct statement
   and its evidence.
3. If the error came from the course text, record it there as well.

In one course an automated pass over slide narrations found an error on two slides that traced back
to a false sentence in the course text; both were fixed and the claim was added to the list.

## Procedure: start a subject file

1. Copy `subject/TEMPLATE.md`.
2. Fill in the notation register from the notation source, or from the course text if there is none.
3. Seed the list of misstatements from the errors found in past keys and slides, the common student
   errors recorded in grading, and the results whose conditions are easy to drop in this subject. A
   new course has no history; seed the list from general knowledge of the subject and mark it
   *provisional* until the instructor has reviewed it.
4. For each entry, add the evidence: a counterexample, a short computation, a units check, a
   limiting case or a simulation.
5. A list written by the same assistant that wrote the material shares its blind spots. Have the instructor or
   a second reviewer (an agent started fresh, without the material) review the list, or give a
   source for each entry, before using it to check material written by the same assistant.

---

Copyright © 2026 Harsha Honnappa. Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/); the scripts are under the MIT License (see LICENSE at the top of the skills folder).
