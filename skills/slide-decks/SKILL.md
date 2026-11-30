---
name: slide-decks
description: >-
  Rules for drafting and revising lecture slide decks (Beamer or similar) that the instructor
  annotates live and talks through. Use before drafting a new deck, when adding, splitting or
  revising slides, and whenever the author says a slide is cryptic, dense, verbose, out of context,
  or written in a clipped or cute register. Covers settings, slide structure, bullets, lead-in and
  recall slides, figures, continuity across slides, mathematics on slides, numbering, and the check
  to run before showing a deck to the author.
---

# Slide decks

A deck is a different object from a chapter. The instructor annotates it in class, talks through it,
and in many courses shares it with students beforehand, so a slide carries less text than a page
but every word on it must still be understood by a student who does not have the book open. These
rules were assembled from one instructor's corrections of AI-drafted decks over a semester of an
undergraduate probability course. The recurring failure was not too few rules but compression under
the pressure of a small slide, under which bullets turned into fragments, labels and metaphors. The author fixed
this by splitting slides, adding lead-in slides and drawing figures, and never by shortening
sentences further.

For prose register this skill defers to `textbook-voice`; its rules on intensifiers, em-dashes,
cadence, vocabulary and technical claims hold on slides as well. For answer toggles, accessible PDFs
and numbers checks it defers to `course-materials-qa`. If either skill is not installed, the rules
below still apply.

## Settings for this course

Edit this section and nothing else. If the skill folder is shared or read-only, put the settings in
a file named `course-settings.md` in the course repository instead, and read that file.

- **Reference deck:** a deck the author has approved, used to match density and register. *(Give
  the file. Leave blank and the assistant will ask.)*
- **Words per slide:** the median of the reference deck. *(In one course the author's own decks had
  a median of 56 words per slide, whereas the first AI drafts had 135.)*
- **Slide cap:** the largest number of content slides for one lecture. *(For instance, 22 for a
  75-minute lecture.)*
- **Decks shared before class:** yes or no. If yes, no solution appears on any slide students
  receive.
- **Slide numbers cited elsewhere:** yes or no. If homework or tests cite slide numbers, slides are
  never renumbered (see "Numbering").
- **Level:** the course level and prerequisites, as in `textbook-voice`.
- **Build:** the command that compiles a deck.

## Roles

The author decides what each slide says and how the deck is ordered. The assistant drafts on
request, verifies claims, notation and numbers, and builds the deck. Do not move, merge or
restructure slides beyond what was asked; propose the change and wait. When asked for new slides,
first give a short list of the slides with the single idea of each, unless the author asked for the
slides themselves.

## Structure

1. One idea per slide. When a slide is dense, split it into two slides rather than compress its
   sentences.
2. Before every example, model or case, add a lead-in slide (or a recall slide, if the example
   appeared earlier) that states the full problem in words, with its figure or state diagram. Do
   not assume the students have the book open, read the optional material or did the bonus problem.
   An example that arrives with no description is the most common complaint about drafted decks.
3. Each slide says how it relates to the quantity on the slide before it. If the relation cannot be
   stated in one bullet, add a bridge slide.
4. Keep general statements and the specific example on separate slides, or at least in separate
   bullets, and say when the deck passes from one to the other.
5. Intuition goes on the slide and derivations go in class. A calculation the instructor will carry
   out live gets its own slide with room to write. Do not add derivations the author did not ask for.
6. Pitch the deck to the level in the settings. Material beyond the level (a technical refinement,
   an extension to pricing or control, a general theorem where a matrix computation suffices) is
   dropped, not compressed.
7. End the deck with a question that leads to the next lecture, rather than naming the next
   lecture's result before it is introduced.

## Bullets

8. Two or three bullets per slide, and each bullet a plain, complete sentence that states its
   reason. A bullet may be longer than a headline when the extra words carry the reasoning.
   - Before: "$\E[D]=1.5$, and $4/1.5 = 8/3 \approx 2.667$ is short of $2.875$."
   - After: "Each retrieval asks for $1.5$ items on average, so dividing gives
     $4/1.5 \approx 2.67$ retrievals. The chain gives $2.875$."
9. No coined labels, metaphors or cute phrasing ("off the grid", "paying back", "the totals
   explode"). Use the technical term, defined. A device the course has already defined (for instance
   exponential "clocks" for competing rates) is fine, provided the deck recalls it in one bullet
   before using it.
10. No bolded one-word bullet headers, no noun-pair subtitles ("Costs and consequences"), and no
    callbacks to an earlier slide compressed past the point of meaning.
11. Every noun needs its context on the slide. "Counts of cases" means nothing unless the slide says
    counts of what, over which period.
12. The course vocabulary of `textbook-voice` holds on slides. Space pressure is where it slips
    (for instance "chance" for "probability").

## Mathematics

13. Write the mathematics, not a paraphrase. "The cost is smaller under policy $\pi$" becomes the
    inequality $V^{\pi}(i) \le V^{\pi'}(i)$.
14. Define every symbol on the slide where it first appears, in a bullet or in a "where" line under
    the display, with its type and range. A symbol defined three slides earlier is recalled on the
    slide that uses it.
15. Use the notation of the earlier slides and of the course text. A quantity introduced earlier
    ($V^*$, $\min_\pi V^\pi$) is referred to by that name, not re-derived in words.
16. Keep counts and probabilities apart, and keep conditional and unconditional quantities apart,
    across the whole deck. Two quantities with different meanings never share a formula without a
    bullet that says why.

## Figures

17. Figure first. A definition of a process, a sample path, a timeline or a wall of bullets about a
    structure becomes a figure (a timeline with numbers, a state diagram, a tree).
18. Every arrow, colour, label and mark in a figure is referred to in the bullets or removed.
19. Wrap each figure for accessibility as `course-materials-qa` requires, and update its
    description whenever the figure changes.

## Numbers and data

20. Numbers in an example are grounded in a real setting where one exists, and a data source is
    cited on the slide where the data appear.
21. Every number on a slide is checked by a script, as for an assessment.
22. If decks are shared before class, the answer to an in-class question is never on the next
    slide; hide it with the answer toggle of `course-materials-qa`.

## Numbering

23. Respect the slide cap in the settings. If the deck runs over, propose what to split into the
    next lecture rather than compressing slides.
24. If slide numbers are cited elsewhere, inserted slides (lead-in, recall, bridge) are left
    unnumbered, in Beamer with `\begin{frame}[noframenumbering]`, so that existing references stay
    valid. Never renumber without checking every citation.

## The check before showing a deck

1. Run the `textbook-voice` scanner on the deck for words per slide and the mechanical patterns.
   Compare the median with the reference deck, and treat slides well above it as candidates for a
   split.
2. Read each slide as a student who has not seen the book, and check that every noun and symbol is
   defined on the slide, that the relation to the previous slide is stated, and that each bullet
   says what it means.
3. Read each figure against its bullets (rule 18).
4. Build the deck, open the rendered PDF, and look at every changed slide for overflow, overlap and
   unreadable figures. A slide that compiles can still be unreadable.
5. Report what was changed slide by slide, what was not checked, and any slide that was moved or
   renumbered.

---

Copyright © 2026 Harsha Honnappa. Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
