# Subject file: Markov models

A completed example of `TEMPLATE.md`, for a course on Markov chains, reward processes, Markov decision
processes, Poisson processes and birth-death chains. Use it as a model when writing the file for your
own subject.

Status: reviewed by the course instructor over one term.

## Notation

- Vectors are row vectors, and a distribution multiplies a transition matrix from the left, so that
  $\mu_n=\mu_0P^n$.
- The $n$-step transition probability is $p^{(n)}_{ij}=(P^n)_{ij}$. Keep $p^{(n)}_{ij}$ and
  $(p_{ij})^n$ apart; a good test question asks for the difference.
- Write Chapman-Kolmogorov in $n$-step form split at $m$, with legs of length $m$ and $n-m$:
  $p^{(n)}_{ij}=\sum_k p^{(m)}_{ik}\,p^{(n-m)}_{kj}$. Name the forward equation $P^{(n)}=P^{(n-1)}P$
  (the last step, at the final index) and the backward equation $P^{(n)}=PP^{(n-1)}$ (the first
  step, at the initial index), and explain the names.
- The chain rule for a walk includes the initial distribution and starts at time 0.
- A *walk* is a sequence of states. The probability of a walk is a product of transition
  probabilities, walks over a fixed horizon are mutually exclusive, and an event such as
  $\{X_n=j\}$ is a union of walks.
- In a course that uses $\pi$ for the stationary distribution, write a policy as $\mu$ and never as
  $\pi$. State the convention once and keep to it across book, slides and homework.
- Use a macro for every piece of notation in LaTeX ($\Pr$, $E$, the state space, the action space,
  $P$, the generator, the discount factor $\gamma\in[0,1)$, the value and Bellman operator), and
  never hard-code it in a chapter.
- In continuous time say *rate diagram* rather than transition diagram.

## Vocabulary

Sample path (never "run"); outcome for an element of the sample space; distribution (not "law");
probability (not "chance"). Do not deny that a row-stochastic matrix is a transition matrix; say
that it is not the transition matrix of this process, and test a candidate by asking what applying
it twice would mean.

## Claims that are often stated wrongly

- Accessibility between states depends on which transition probabilities are zero; it is not a
  property of the drawn diagram regardless of the edge values.
- For a finite chain, a communicating class is recurrent if and only if it is closed, and a
  recurrent class of a finite chain is positive recurrent.
- $\sum_n p^{(n)}_{ii}=\infty$ tests recurrence; it says nothing about positive recurrence.
- In an irreducible chain, a single self-loop, or two return lengths with greatest common divisor 1,
  makes every state aperiodic. The gcd of the return lengths of state $i$ up to the
  number of states can be wrong; for instance, a 2-cycle through $i$ and a 3-cycle through a
  neighbour of $i$ give returns of lengths 2 and 4 within four steps, whereas the period is 1 because
  of a return of length 5. Compute the period from the cycle structure of the whole class.
- Average reward is not a special case of discounted reward. As $\gamma\to1$ the discounted series
  diverges, while $(1-\gamma)V_\gamma(i)\to g$; the convergence can be slow, and the ranking of two
  policies can reverse as $\gamma$ changes. In one worked example the ranking reverses at
  $\gamma^{*}=10/11$.
- In an absorbing chain with fundamental matrix $N=(I-Q)^{-1}$, the expected time to absorption is
  $N\mathbf 1$ and the absorption probabilities are $B=NR$. The naive estimate "inventory over mean
  demand" is wrong because of overshoot. For instance, with 4 units and demands of 1 or 2 equally likely, the
  expected number of requests to empty a tray is $23/8=2.875$, not $8/3$.
- For a policy whose chain has two closed classes, the long-run average cost depends on the starting
  state. Check the class structure of every candidate policy before reporting a single $g$.
- In the conditional placement of Poisson arrivals, the arrival times given $N(t)=n$ are the order
  statistics of $n$ independent uniforms on $[0,t]$.
- With $m$ machines working and independent exponential lifetimes of rate $\alpha$, the time to the
  first failure is exponential with rate $m\alpha$; this is why the failure rate of a repair system
  depends on the state.
- A Poisson process thinned by keeping every second arrival has Erlang(2) gaps, not exponential gaps
  at half the rate.
- The additive chain $X_n=X_{n-1}+a$ grows as $na$, whereas a doubling model grows as $a\,2^{n-1}$;
  one is not the Markov form of the other.

## Conditions that are easy to drop

- A finite state space (several results below fail for countable chains).
- Irreducibility and aperiodicity, for convergence to a unique stationary distribution.
- Time-homogeneity, when multi-step probabilities are written as matrix powers.
- $\gamma<1$, for a discounted value to be finite.
- Independent, stationary increments, for a counting process to be Poisson.
- The starting state, for the long-run cost of a policy whose chain has more than one closed class.

## Checking numbers

- Put every number that appears on a slide, homework or test in a script that asserts it, using exact
  fractions where possible.
- Confirm results in at least two independent ways, for instance exact linear algebra,
  first-step equations against $(I-Q)^{-1}$, and a seeded simulation.
- When a figure or table is changed, re-run the script and update the alt text.
- Report a refuted result as plainly as a confirmed one, and say what was not verified.

---

Copyright © 2026 Harsha Honnappa. Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/); the scripts are under the MIT License (see LICENSE at the top of the skills folder).
