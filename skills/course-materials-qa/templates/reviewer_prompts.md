# Prompts for a cold review of an assessment

Use these when the harness can start independent agents. Give each agent the
problem statements only (no key, no rubric, no checks script), and start each one
fresh so it shares no context with the author or with the other reviewers. Fill
in the parts in angle brackets.

Figures: a reviewer that cannot see the PDF needs each figure as text. Give the
alternative text of every figure (see `a11y/altfigure.tex`), which also tests
whether that text is complete enough to solve from.

If the harness cannot start independent agents, the author's assistant can play
the cold solver itself, working from the problem statements alone, but it has
seen the key, so say in the report that the review was not independent.

## 1. Cold solver (run two or three, independently)

> You are a careful student who has completed <course name, level>. The material
> covered so far is <topics, or a list of chapter and section titles>; you may use
> nothing beyond it. Solve the problems below completely, showing each step, and
> give every numerical answer in the form and precision the problem asks for,
> and also exactly (a fraction or closed form) where one exists.
>
> While solving, record every point where the problem is ambiguous, where two
> readings give different answers, where a needed quantity is missing or
> contradicted, where a signed quantity has no stated reference direction or
> sign convention, where a time or a quantity could be measured from two
> origins, or where the problem relies on a concept outside the material
> listed. Quote the words that cause each issue.
>
> Report in two parts: (A) your answers, one line per part, labelled as in the
> problem; (B) the issues, one per line, each with the quoted words, the two
> readings if any, and whether it changes an answer.
>
> <problem statements>

## 2. Comparison (done by the author's assistant, not by an agent)

1. Compare each solver's answers with the key and with each other, part by part.
2. For every disagreement, decide which is right by recomputing, not by majority.
   A disagreement between two solvers that both differ from the key is a strong
   sign that the problem statement is ambiguous.
3. Merge the issue lists, dropping duplicates.

## 3. Skeptic (one per finding, optional for practice sets)

> Below is a problem statement and one reported issue with it. Your task is to
> refute the issue if you can. Read the problem as a student who has covered
> <topics> would read it. If the issue is real, say so and give the smallest
> change to the wording that removes it without changing the intended answer.
> If it is not real, explain in one paragraph why the wording is unambiguous.
>
> <problem statement> / <issue>

## 4. Report to the author

One table, one row per finding:

| Problem | Finding | Evidence (quoted words or two answers) | Changes an answer? | Proposed fix |
|---|---|---|---|---|

Then one line stating what was checked and what was not (for instance, "the
optional problem was not reviewed").

---

Copyright © 2026 Harsha Honnappa. Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/); the scripts are under the MIT License (see LICENSE at the top of the skills folder).
