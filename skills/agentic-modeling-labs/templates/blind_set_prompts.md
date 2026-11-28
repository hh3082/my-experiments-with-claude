# Prompts for building a blind test set for a reader

A blind test set is written independently of any training data or prompt
examples, and labelled twice by agents that do not see each other's labels.
Start each agent fresh. Fill in the parts in angle brackets.

## 1. Writer

> Write <n> entries of the kind a <who writes them, for instance a bridge
> inspector or a shift supervisor> would write in <the kind of record> after
> <the event or period>. Vary the length, the vocabulary, abbreviations, typing
> errors and the order in which facts appear, the way real entries vary. Some
> entries should omit a fact, mention several values for one field, or mention
> an action that was only recommended and not carried out.
>
> <If the reader was fine-tuned or prompted with examples:> Do not use any of
> these phrasings: <a few phrasings from the training data or the prompt
> examples>.
>
> For each entry, record the true value of each field: <field, its type, and a
> definition of every value>. Output one JSON object per line, with the entry
> text under "entry" and the labels under their field names:
> {"id": ..., "entry": "...", <fields>}.

Keep the writer's file as set A.

## 2. Blind relabeller

> Below are <n> entries. For each, give the value of each field: <the same
> field definitions as for the writer>. Use null where an entry does not state
> a value, and a list where it states several. Output one JSON object per line:
> {"id": ..., <fields>}.

Give this agent the entries and ids only, never the labels of set A. Its file
is set B.

## 3. Reconcile

1. Compare the two labellings with `score_reader.py A.jsonl B.jsonl`; the
   "entry" key is ignored by default.
2. For each disagreement, decide the correct label by reading the entry and
   the definitions. If the definitions do not settle it, they are ambiguous, so
   fix them and the prompt, and relabel.
3. Use the set once A and B agree on every entry after reconciliation, and
   record the agreement rate before reconciliation.
4. Never train on a blind set or use its entries as prompt examples, and write
   a fresh set for each round of training.

---

Copyright © 2026 Harsha Honnappa. Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/); the scripts are under the MIT License (see LICENSE at the top of the skills folder).
