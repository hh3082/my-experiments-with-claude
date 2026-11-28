# Outline of an agentic modeling lab

Copy this outline into the notebook or handout and replace each line with the
lab's own content. Sections marked (optional) can be dropped.

1. **The problem.** The system, the decision or question, and the data the
   student is given, in two or three paragraphs. Open with the problem, not
   with a reference to a chapter or example number.
2. **What the language model will do, and what it will not.** One paragraph
   naming the task delegated to the model (for instance reading inspection
   notes into defect fields) and the tasks kept by the student (formulating the
   course model, estimating, analysing, deciding).
3. **Write the prompt header.** The student writes the definitions of the
   fields and values the model must produce. Provide a cell for it and an
   example of a good definition for one value.
4. **Run the reader on a small sample.** Ten to forty entries, with the model
   loaded through `holding(model)`. Show the entries and the labels side by side.
5. **Check the reader.** Flag suspicious labels automatically (generic flags
   and flags from the subject; see the skill) and have the student inspect and
   correct the flagged entries. Report the reader's accuracy on a hand-labelled
   subsample with `score_reader.py`, and the cross-check between the text and
   any structured fields.
6. **Build the course model from the labels.** In code, not by the language
   model: the estimates the course teaches (a transition matrix, a regression,
   a reliability curve), with the uncertainty that comes from the reader's
   errors.
7. **Analyse and decide.** The course method, applied to the estimated model.
8. **Check the answer independently.** A second route to the same answer: an
   optimality certificate, a second algorithm, a simulation, a held-out
   comparison, or a comparison with a published value.
9. **What would change the decision.** (optional) Sensitivity of the decision
   to the reader's error rate or to the estimates.
10. **Verification checklist.** Three to six questions the student answers in
    the report, each about whether a delegated result can be trusted.

Rules for the notebook itself

- It runs end to end from a fresh kernel, with stored labels as a fallback
  when no model is available.
- Implementation code is collapsed but readable; the cells the student edits
  are marked.
- Every table column names what is compared against what.
- The vocabulary matches the course's.

---

Copyright © 2026 Harsha Honnappa. Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/); the scripts are under the MIT License (see LICENSE at the top of the skills folder).
