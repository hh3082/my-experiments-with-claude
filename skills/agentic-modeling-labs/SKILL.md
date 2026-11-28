---
name: agentic-modeling-labs
description: >-
  Procedures and lessons for labs in which students use language models inside a quantitative
  modeling course (engineering, operations research, economics, the sciences): the model as a reader
  of free text, in-context learning versus fine-tuning versus distillation, local models on student
  laptops, constrained decoding, evaluating and quantizing a small fine-tuned model, and labs that
  combine into a project. Use when designing, building or reviewing such a lab, notebook, fine-tune
  or project. Ships Ollama helpers, a reader scorer, blind-test-set prompts and a lab outline.
---

# Agentic modeling labs

The procedures and lessons below come from the labs, notebooks and fine-tuned models of one
undergraduate course in stochastic modeling, and they were tested on a lab for a civil-engineering
course on bridge deterioration. The numbers are evidence from the source course, not guarantees.
They apply to any course in which students build a quantitative model from data that arrives
partly as free text (maintenance logs, inspection reports, lab notebooks, field reports, survey
responses, clinical notes).

## Settings for this course

Fill in this section. If the skill folder is shared or read-only, put the settings in a file named
`course-settings.md` in the course repository or project instructions instead, and read that file.

- **Modeling task of the course:** what students build from the data (for instance a Markov chain
  from equipment logs, a deterioration model from inspection reports, a regression from surveys).
- **Data:** what the free-text entries are, who writes them, which fields are already structured
  (a rating, a date, an identifier), and whether the data can be shared with students.
- **Fields to extract:** each field, its type (a category, several categories, a number, text), and
  a definition of every value.
- **Student hardware:** for instance laptops with 8 GB of memory and no GPU.
- **Runtime:** how students run notebooks and models. The helpers in `templates/local_models.py`
  are written for Ollama; for another runtime, replace their bodies and keep their signatures.
- **AI policy for labs and projects:** for instance required in labs, expected in the project with
  an appendix of the exchanges.

## Files in this skill

| File | Purpose |
|---|---|
| `templates/local_models.py` | Ollama helpers: one model in memory at a time, deterministic chat, schema-constrained reading with categorical, multi-valued, numeric and text fields, a clear error when the server is down |
| `templates/score_reader.py` | score a reader, or a second labeller, against reference labels, field by field, with 95% intervals and the main confusions |
| `templates/blind_set_prompts.md` | prompts for writing and blind-relabelling a test set |
| `templates/lab_outline.md` | the sections of a lab, from the problem to the verification checklist |

## Principles

1. **The language model is a reader, not the model.** It turns free text into labelled data, and its
   errors enter the analysis as measurement error that the student estimates. The formulation of the
   course model stays with the student. In the source course a fine-tune that translated verbal
   problem descriptions into model specifications scored 188 of 200 on template text but 7 of 40 on
   independently written descriptions, and it was dropped, both for that reason and because
   formulation is what the course teaches.
2. **Do not re-extract what is already structured.** If a rating, date or identifier is recorded in
   its own field, use it directly. The reader's job is the free text, and one of its most useful
   outputs is a cross-check between the text and the structured fields (a note describing severe
   spalling beside a rating of 8, for instance).
3. **Two kinds of error.** Separate the reader's errors (the text says one thing and the label says
   another) from errors in the source records (the inspector's rating disagrees with the
   inspector's own note). Both matter, and the lab should measure each.
4. **Code does arithmetic.** Never paste raw numbers into a prompt and ask for a statistic. Code
   computes counts and diagnostics; the model reads or reasons over them; a criterion such as
   held-out likelihood decides between proposals. Have the model copy numbers as written and let
   code map them to categories; in the source course this raised accuracy on such entries from 15
   to 27 of 36.
5. **Fields that hold several values** (several defects, several recommended actions) are lists, not
   a single "dominant" value. If the course model needs one value, write the rule that chooses it in
   code, where the student can see and change it.
6. **Show failure on purpose.** Use two model sizes, so that students see one fail and one succeed.
   In the source course, adding in-context examples improved a 3B model and made a 0.5B model worse.
7. **Small models fail in ways that look like answers.** Asked a yes-or-no question about a small
   matrix, models of 3B parameters or fewer returned a constant answer set by the order of the
   examples in the prompt, and written reasoning did not help. A tool call that computed the answer
   gave 40 of 40 from 3B upward.
8. **A schema guarantees a valid label, not a correct one.** Constrained decoding rescues choice
   tasks, not counting or arithmetic. Define every value in the prompt.
9. **Teach in-context learning, fine-tuning and distillation on the same task,** and say that each
   produces a reader. In-context learning was enough for extraction in the source course, whereas
   the course model was always fitted in code.
10. **Data and privacy.** Use real records when they can be shared. When the structured part is
    public and the text is not (public condition ratings with private inspection notes, for
    instance), fit a simulator or write synthetic text calibrated to the public fields, and give
    students its output, never the simulator.

## Procedure: design a lab

1. Write the problem and the decision first (section 1 of `templates/lab_outline.md`). Name the one
   task delegated to the language model and the tasks the student keeps.
2. Fill in the fields to extract, with a definition of every value, and decide which fields are
   already structured and which are cross-checked against the text.
3. Write the reader prompt yourself and run it on a sample of entries labelled by hand, scoring it
   with `templates/score_reader.py`. Size the sample for the precision you need: at 32 right out of
   40 the 95% interval runs from about 65% to 90%, so a decision between two readers that differ by
   five points needs a few hundred entries. If the best available model cannot reach the accuracy
   the lab needs, change the task, not the threshold.
4. Build the notebook from the outline. It must run end to end from a fresh kernel and fall back to
   stored labels when no model is available.
5. Write the automatic flags for suspicious labels. Some are generic (a missing field, a value
   outside its range, a number far from the median), and the rest come from the subject (a
   condition that improves with no repair recorded between inspections, an impossible transition,
   a repair that does not restore the expected state).
6. Show how the reader's error carries into the course model: re-estimate with the hand-corrected
   subsample, or simulate label errors at the measured rate, and compare the conclusions.
7. Write the verification checklist last: the questions a student answers to show which delegated
   results can be trusted.
8. Run the notebook on the slowest supported machine and record the time.

## Procedure: evaluate or fine-tune a reader

1. Build a blind test set with `templates/blind_set_prompts.md`. In the source course the two blind
   labellings agreed on every entry of three sets of about 275 entries after reconciliation.
2. Score the base model, with in-context examples, before training anything.
3. If fine-tuning is needed, generate training entries from templates and from rewording by a larger
   model, with a check that rewording preserves every number.
4. Train in rounds, each aimed at the largest error category of the previous round, and evaluate each
   round on a fresh blind set.
5. Quantize for the student hardware and measure accuracy and speed at each level on a CPU limited to
   the number of threads a laptop has. In the source course accuracy held from Q8_0 down to Q4_K_M and
   collapsed at Q3_K_M, and Q4_K_M was also the fastest.
6. Publish one file, then download it fresh and check that it reproduces the local labels.
7. Prefer short, program-generated reasoning traces for training small models. In the source course
   a model trained on traces from a large reasoning model did worse, since most of its answers ran to
   the token limit.

## Procedure: run on student laptops

1. Load one model at a time with `holding(model)` from `templates/local_models.py`; it unloads every
   other model first and unloads this one afterwards, even after an error.
2. Use temperature 0 so that results repeat, and set a token limit on every call.
3. Check what the runtime provides before using a package; ship data as CSV if a data-frame library
   is not available.
4. Give students a setup check that loads each model once and reports the time.
5. If notebooks are generated by a script, never overwrite an instructor's live edits; keep a
   timestamped backup and refuse to copy when the target has changed since the last build.

## Procedure: labs as bricks for a project

1. List the steps of the final project and map each to the lab that teaches it. In the source
   course the bricks were reading a log into states, checking the structure of the estimated model,
   and estimating a decision model, valuing the current policy and finding and certifying the best
   one.
2. Collect the bricks in one module with explicit inputs, and chain them in a project workbook.
3. Require a hand solution of a small case as well, so that the notebook does not replace the methods
   of the course.
4. A course assistant for the project can be restricted by a system prompt written in course
   notation and a search over the course notes. It should decline to write the report, and its log
   can be submitted with the report.
5. Check any model-drafted project brief against the actual data before adopting it. In the source
   course one brief assumed a maintenance log that the shop did not keep.

## Notebook prose

Hold notebook text to the standard of the course text (the `textbook-voice` skill, if installed):
course vocabulary throughout, every table column naming what is compared against what (never a bare
"right" or "no verdict"), and the problem stated before any reference to a chapter or example number.

## AI policy that went with the labs

Homework allowed AI with a one-line disclosure, tests prohibited it, labs required it and the project
expected it with an appendix. No AI-detection software was used, because of its false positives.

---

Copyright © 2026 Harsha Honnappa. Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/); the scripts are under the MIT License (see LICENSE at the top of the skills folder).
