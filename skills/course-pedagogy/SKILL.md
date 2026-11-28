---
name: course-pedagogy
description: >-
  How to plan and draft a chapter, lecture sequence or homework set for an undergraduate course in a
  technical or quantitative field (engineering science, operations research, applied mathematics,
  economics): ordering topics, introducing a concept, stating idealizations, choosing and staging
  running examples, figures, depth of derivations, exercises and labs. Use when planning or reviewing
  course structure or drafting new teaching material. Course-specific decisions live in a subject file
  that this skill reads; a completed subject file for a stochastic modeling course is included.
---

# Course pedagogy

This skill holds the general procedure, and a *subject file* holds the decisions for one course (its
readers, topic order, running examples, conventions and known gaps). Read the subject file before
planning or drafting anything.

## Settings for this course

Fill in this section. If the skill folder is shared or read-only, put the settings in a file named
`course-settings.md` in the course repository or project instructions instead, and read that file.

- **Subject file:** the path of the course's subject file. Copy `subject/TEMPLATE.md` to start one;
  `subject/stochastic-modeling.md` is a completed example of the level of detail, whose thesis and
  lab conventions are one instructor's choices and should not be carried over.
- **Course text and syllabus:** where the assistant can read them, or "none".
- **Related courses:** the prerequisite and parallel courses whose conventions students bring with
  them (for instance a chemistry course with a different sign convention).

## Principles

1. **Application first.** Introduce each tool through the question it answers, then formalize, then
   compute, and teach the judgment for when the tool applies along with the tool.
2. **Define the object of analysis before any equation.** Name the system, its boundary, the
   quantities that cross it and their units (a control volume, a free body, a circuit node, a state
   space), and draw it in every example.
3. **State every idealization and justify it.** Each assumption (steady state, negligible kinetic
   energy, ideal components, independence, linearity) is stated where it is used, with the reason it
   holds here, by an order-of-magnitude estimate where possible, and with the case in which it fails.
4. **Example before terminology.** State a definition in one plain sentence, restate it in words, and
   comment on the word that carries the weight. Attach a name only after the idea is on the page.
5. **Definitions before the simplifications they license,** and the general case before the special
   cases.
6. **Connect back explicitly** to where a prerequisite idea appeared, in this course or in a related
   one, and say where a related course uses a different convention (a sign, a symbol, a unit).
7. **Anticipate confusions.** Keep a list of the confusions students in this subject actually have
   (in the subject file), and show the contrast for each, side by side where possible.
8. **Show, do not tell.** Write out the full computation rather than describing it: the general
   balance or equation first, then each term removed or simplified with its reason, then the result.
   Do not compress derivations.
9. **Say what a result buys** in one paragraph after it.
10. **Units and kinds of quantity.** Keep amounts and rates apart (kJ and kW, counts and
    probabilities), and gauge and absolute values apart; carry units through every worked example.
11. **One primary running example,** with secondary examples beside it rather than in place of it.
    If the full analysis of the primary example needs tools that come late in the term, stage it:
    use one component or one question per unit and assemble the whole near the end. Every promise an
    introduction makes about a running example is kept by a later section or dropped.
12. **Physical plausibility.** Check every example as a practitioner would (a sealed tank full of
    liquid cannot be heated safely; a 3 m/s flow in a 1 cm pipe is not laminar) before writing it up.
13. **Real data where possible,** and say where model and data disagree.
14. **Figures from computation.** Generate the coordinates of a figure from a real calculation or
    simulation, never by hand, and show each model in all the representations the course uses.
15. **Rigor by layers.** For each result decide whether it is derived, stated with intuition, or
    taken as a postulate or empirical law, and put optional advanced material in marked boxes in the
    chapter rather than in an appendix.
16. **Exercises are computed before they are written.** Compute every answer in a script first (the
    `course-materials-qa` skill has a template). Where an answer needs tabulated data (property
    tables, standard values), name the source and the interpolation tolerance in the script; if the
    source is not available, mark the answer as not computed rather than supplying a value from
    memory.

## Procedure: plan a chapter or a lecture sequence

1. Read the subject file, and the sections of the course text that the plan covers. If there is no
   course text, plan from the syllabus and say so in the plan.
2. List the concepts in order, with the prerequisite each rests on, and check that every
   prerequisite appears earlier. A term used before it is defined is the most common defect.
3. For each concept, choose the example that carries it, the idealizations it needs, and the
   confusion it must address (from the subject file).
4. Decide what is derived, what is stated, and what goes in an advanced box.
5. Choose the figures, and for each name the computation that produces it.
6. Write the exercises or homework problems that go with the plan, and compute their answers.
7. Report the plan as an ordered list, with the open decisions marked for the author.

Never invent cross-references. Where a reference to the course text belongs but the section is not
known, write a visible placeholder such as `[ref: where enthalpy is defined]`.

## Procedure: draft a section

1. Open with the question or the example, not with the definition.
2. Draw or describe the system and its boundary before the first equation.
3. Introduce each term and symbol at first use, with its units.
4. Write each derivation in full from a principle already on the page, removing terms one at a time
   with the idealization that removes each.
5. After each result, add the paragraph that says what it allows the reader to do.
6. Close the section on its last fact, without a summary or a preview.
7. If the `textbook-voice` skill is installed, apply it; otherwise match the register of the course
   text or of a passage the author has written.

## Procedure: when teaching exposes a gap

When a lecture has to teach something the course text lacks, or the text and the slides disagree,
record it under "Known gaps" in the subject file with the date and the fix used in class, so that the
next revision of the text can address it.

---

Copyright © 2026 Harsha Honnappa. Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/); the scripts are under the MIT License (see LICENSE at the top of the skills folder).
