# Skills for writing and teaching a course with an AI assistant

Each folder holds one skill: a `SKILL.md` file of instructions that an AI model reads before it helps
with a particular task in a course, together with the scripts and templates the instructions use.
The skills are independent, so a course can use one of them or all six.

| Skill | Use it when | Ships with |
|---|---|---|
| `textbook-voice` | drafting or editing prose for a course, in any field | a prose scanner |
| `slide-decks` | drafting or revising lecture slide decks | a Beamer environment for inserted slides that keeps cited slide numbers; it uses the scanner of `textbook-voice` |
| `course-materials-qa` | building or releasing homework, tests, slide decks and accessible PDFs | a numbers-check template, cold-review prompts, an answer-hiding macro, a PDF/UA-2 build |
| `course-pedagogy` | planning chapters, lectures or homework, or drafting new teaching material | a subject-file template and a completed example |
| `subject-checks` | writing or checking notation, derivations, numbers and technical claims | a subject-file template and a completed example |
| `agentic-modeling-labs` | designing labs, notebooks or fine-tuned models that students use with a language model | Ollama helpers, a reader scorer, blind-test-set prompts, a lab outline |

## Installing

Each `SKILL.md` starts with a short header giving its `name` and a `description`, which a harness uses
to decide when to load the skill.

- **Claude Code:** copy a skill's folder into `~/.claude/skills/` to use it in every project, or into
  `.claude/skills/` inside a course repository to use it in that repository. Keep the whole folder,
  since the instructions refer to the scripts and templates beside them.
- **Other harnesses:** paste the body of `SKILL.md` into the system prompt, or load it as a context
  document, and make the folder's other files readable by the model.

## Adapting

Every skill has a "Settings for this course" section near the top. Fill in that section and leave
the rules and procedures as they are.

- `course-pedagogy` and `subject-checks` also read a *subject file* that holds the decisions for one
  course or subject. Copy `subject/TEMPLATE.md` in the skill's folder, fill it in, and name it in the
  settings. Each skill includes a completed subject file (for stochastic modeling and for Markov
  models) as an example of the level of detail.
- `textbook-voice` ships before/after pairs drawn from real corrections and a set constructed for
  other fields. Replace the constructed pairs with your own corrections as they accumulate, and put
  your course vocabulary into both the settings and the scanner.
- The figures quoted in `course-materials-qa` and `agentic-modeling-labs` come from one course and
  are given as evidence, not targets.

## Requirements

The scripts need Python 3. The accessible-PDF build in `course-materials-qa` also needs LuaLaTeX,
`pypdf`, `qpdf`, poppler and veraPDF; the helpers in `agentic-modeling-labs` need `requests` and an
Ollama server.

## License

Copyright © 2026 Harsha Honnappa. The instructions and documentation (the Markdown files) are licensed under
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), so they may be copied and adapted with credit. The scripts and
LaTeX templates are licensed under the MIT License. See `LICENSE` in this folder.

---

Copyright © 2026 Harsha Honnappa. Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/); the scripts are under the MIT License (see LICENSE at the top of the skills folder).
