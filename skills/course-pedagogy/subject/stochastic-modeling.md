# Subject file: an undergraduate course in stochastic modeling

A completed example of `TEMPLATE.md`, for a junior-level course in probability models, Markov chains,
Markov decision processes and queues. Use it as a model when writing the file for your own subject. Its thesis and its lab conventions are this instructor's choices; do not carry them
over to another course.

## Readers and prerequisites

Juniors in industrial engineering who have had one probability course, linear algebra,
single-variable calculus and elementary ODEs. Most have not seen proofs beyond a first course, and
many have not met indicator functions, limsup or almost-sure convergence.

## Thesis

- Model building is a craft. A model is never handed to the modeler; it is chosen, trading realism
  against tractability, and each tool is taught with the judgment for when it applies.
- Randomness enters a model to represent uncertainty in inputs and outputs. A useful model maps a
  description of random inputs and deterministic mechanics to a distribution of outputs, and
  assigning probabilities is itself an assumption to be justified by data. For instance, a tax
  computation is deterministic arithmetic on random inputs, which makes it a stochastic system,
  although it is not a Markov chain.
- A distribution can be *written* from assumptions, *fitted* to data, or *borrowed* from a
  pre-trained generative model and steered. The borrowed route needs the least data and gives the
  least control, so validation matters more.
- Agents make delegation of computation easy, whereas deciding whether to trust the result is not
  easy. The mathematics of the course is what lets a student check work that was delegated.

## Order of topics, and why

| Part | Chapters |
|---|---|
| Foundations | Why model randomness; probability refresher; stochastic processes and the Markov property |
| Discrete-time chains | DTMCs; classification of states; limiting and stationary behavior; absorption, hitting times and first passage |
| From description to decision | Markov reward processes; MDPs (characterizing the optimum); solving MDPs (computing it) |
| Continuous time | Poisson process; renewal and renewal reward; birth-death chains; CTMCs; rewards and decisions in continuous time |
| Queueing, and agentic synthesis | M/M/1 and beyond; networks; agentic workflows; a capstone |

- The chapter on stochastic processes uses a general index set, and the DTMC chapter then
  specializes to the integers. The first draft drifted into discrete time while claiming generality,
  and the general treatment fixed the flow.
- Rewards and MDPs come before continuous time, so that a course can cover Chapters 1 to 10 with no
  continuous-time prerequisite.
- MDPs are split into two chapters on the seam between characterizing the optimum (model, backward
  induction, evaluation, Bellman equation, contraction, average cost) and computing it (value
  iteration, policy iteration, linear programming).
- Renewal theory sits directly after the Poisson process, since it drops the assumption of
  exponential gaps, and renewal reward pairs with the Markov reward chapter.
- Birth-death chains come before general CTMCs and are built from the Poisson process: competing
  exponentials, the rate diagram and balance across a cut, which reduces to a recursion with no
  linear system to solve. In a short term, general CTMC machinery (generator, global balance,
  Kolmogorov equations, uniformization) can be cut while birth-death chains and M/M/1 are kept.
- Within discounting, place discounting immediately after the definition of a reward process.

## Introducing a concept

- Confusions to address, each with a side-by-side contrast:
  - periodicity, a property of the $n$-step probabilities, against a periodic-looking sample path;
  - a walk as an outcome against the event $\{X_n=x_n\}$, which is the set of walks ending in $x_n$;
  - $p^{(n)}_{ij}$ against $(p_{ij})^n$;
  - expected counts (the fundamental matrix) against probabilities (absorption probabilities).
- Computations to display rather than describe: matrix powers for $n=1,2,3$ side by side, and the
  events behind a probability written out before the probability is computed.
- Register: Solberg's (second person and inclusive "we", motivation by what breaks in a calculation,
  practical numbered procedures), with theorem-proof rigor kept and without his scare quotes or
  chatty asides.

## Running examples

- One primary system carries the text. In the source text it is a semiconductor fab (lots, lithography, etch,
  deposition, inspection), and the etch tool replaces any generic "machine".
- Secondary systems appear beside the primary one, not in place of it: a vertical lift module
  (automated storage), an orbital shell with debris, a mobile robot and a multi-tool line. Every
  promise an introduction makes about a running system must be backed by a later example or dropped.
- Do not drop the running system into a passage where it is not doing work as an example.
- Prefer real data and say where model and data disagree. The Poisson lectures used time-stamped
  line tests (UCI SECOM) and bike-share trip starts; the slides state that the real rate varies by
  hour and that ten-minute counts are overdispersed (variance over mean 1.36). A continuous time
  index has to be justified from observations.
- Homework sets can reuse the chains that students formulated earlier ("In Problem N of Homework K
  you formulated ..."), so that computation is done on models the student built.

## Figures

- Use vector figures whose coordinates come from a real simulation, never typed by hand.
- Give every example a state-transition diagram together with its matrix.
- Useful figures: several sample paths overlaid with one highlighted (the process is
  the distribution over paths, a sample path is one draw); a trellis showing walks as mutually
  exclusive and the event $\{X_n=j\}$ as a union of walks; Chapman-Kolmogorov in two panels; global
  and detailed balance as flows across a cut; simulations for recurrence and transience.

## Results: derived, stated, postulated

- State theorems with intuition and give a few instructive proofs (Chapman-Kolmogorov, first-step
  analysis); cite the rest.
- Optional advanced mathematics goes in marked in-chapter boxes, never in an appendix. Examples
  include Cox's derivation of conditional probability from the associativity of "and",
  memorylessness implying the exponential distribution, the Kolmogorov extension theorem, and
  dynamic programming on the trellis compared with breadth-first search.
- Callout environments with distinct purposes help: example, modeling idea, agent note (where
  delegation is natural or fails silently) and advanced.

## Idealizations and conventions

- The Markov property and time-homogeneity are modeling assumptions, stated where the model is
  built, with the choice of state that makes them plausible and a check against data where there is
  data.
- State spaces are finite unless stated otherwise, and the results that need finiteness say so.
- Vectors are row vectors, and a distribution multiplies a transition matrix from the left.

## Exercises and labs

- Homework problems seed end-of-chapter exercises, and representative ones become worked examples.
  Book exercises should not duplicate the current homework.
- Verify every exercise numerically before it is written down.
- Every chapter after the first ends with a numbered agentic lab whose tasks later chapters cite.
  Each lab lists the steps it takes from the loop Specify, Calibrate, Solve, Validate, with
  runnable code and a verification checklist for the student, and no verbatim prompt transcripts.
  See the `agentic-modeling-labs` skill.

## Known gaps

- The draft text did not cover the principle of optimality before the Bellman equation; it was taught
  in lecture through a shortest-route example (a drive between two cities through three towns).
- Notation for the state distribution and for a policy differed between the text and the slides;
  settle one convention before the term starts.

---

Copyright © 2026 Harsha Honnappa. Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/); the scripts are under the MIT License (see LICENSE at the top of the skills folder).
