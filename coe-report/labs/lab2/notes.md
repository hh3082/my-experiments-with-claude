# Lab Session 2, Chapters 3 and 5: notes for the instructor

## Purpose and materials

In both notebooks of this session a small language model carries out one step of a Markov-chain calculation whose correct answer is known in advance, so that every answer the model gives can be scored. In the Chapter 3 notebook the model reads free-text shift reports into states, and a transition matrix is estimated from its reads. In the Chapter 5 notebook the model decides whether a chain is irreducible from its transition matrix. Students measure where the model is wrong and identify the check in the notebook that detects each error. Homework 7 asks for a report on the same two notebooks.

- `slides.pdf`: the 16-page deck shown beside the notebook in NotebookDeck. Slides 1 to 6 accompany the Chapter 3 notebook, slides 7 to 11 the Chapter 5 notebook through its Section 5, and slides 12 to 16 its Section 6 on aperiodicity, which students read on their own.
- `ch03_calibration_lab.ipynb` and `ch05_irreducibility_lab.ipynb`: the notebooks run live.
- Recordings of the session by the AI teaching assistant (Model Calibration, 26 minutes; Irreducibility Cut, 36 minutes) are posted on Brightspace under Agentic AI Labs.

**Before the session.** Each student needs NotebookDeck installed and three models downloaded from the Models menu (*Manage Models…*), namely `qwen2.5:0.5b`, `qwen2.5:3b` and `qwen2.5-3b-markov-classes` (2.5 GB). The Chapter 3 notebook estimates about twenty seconds per 100 shifts, and the Chapter 5 notebook estimates 15 to 20 minutes for its Sections 2 to 4 on an Apple M3 laptop, most of it in Section 3.

**Numbers to expect.** The numbers quoted below come from an instructor run on 2026-11-09 with the notebook defaults, the course models, and Ollama 0.33.3, the version bundled with NotebookDeck. The notebooks set the temperature to 0, but a different machine or Ollama version can still change individual answers, so the pattern across models and sections is what to compare in class.

## Part 1. A chain read from text (slides 1 to 6, Chapter 3 notebook)

**Slide 1, two notebooks.** In both notebooks the correct answer is known, so the model's errors can be measured. The Chapter 3 notebook asks a model to read, and the Chapter 5 notebook asks it to calculate. Aperiodicity, Section 6 of the Chapter 5 notebook, is left for independent reading.

**Slide 2, the simulated record.** Four hundred shifts are simulated from the transition matrix on the slide, over the states up, degraded and down, and each shift is written up as one of three fixed phrases for its state. The record has 177 up, 110 degraded and 113 down shifts, and the true states are kept for scoring.

**Slide 3, what the reader receives.** The reader receives the prompt wording, a few worked examples and one shift report, and it must reply with one of the three labels. The model's weights do not change, so the worked examples are what shows it the meaning of each label. Point out the line the notebook prints before the prompt. With the default choice `first` and four examples, it reads "4 examples: 4 up, 0 degraded, 0 down", because the record opens with a run of up shifts.

**Live, the 0.5B reader with `first` and four examples.** Run `run_reader(PROMPT, model="qwen2.5:0.5b", n=400)`. In the instructor run the reader labelled all 400 shifts up, for an accuracy of 0.44. Point at the following in the output.

- The confusion matrix has a single nonzero column.
- The switch rate is 0, and the Markov $p$ is 1.000, since a constant sequence gives the test nothing to reject.
- The estimated rows for degraded and down are rows of zeros, because the reader never produced either label and those rows have no transitions to count. Section 5 of the notebook states that the row sums of $\widehat P$ are 1 by construction, which holds for a state that the reader assigns to at least one shift before the last. A zero row is the first sign in the matrix that a state has disappeared.

The text's table for this lab (Task 3.2) reports an accuracy of 0.84 for the same prompt, model and simulated shifts. That number does not reproduce with the Ollama build in NotebookDeck, and students who compare their output with the book will notice. The reader is the model together with its prompt and the software that runs it, which is the point of check 6 in Section 5 of the notebook.

**Live, other example choices.** Run the three choices that Section 3 of the notebook asks for, and put the confusion matrices side by side. In the instructor run they gave the following.

| Reader | Accuracy | Errors in the confusion matrix | Markov $p$ |
|---|---|---|---|
| 0.5B, `balanced`, 6 examples | 0.62 | 118 up shifts read as down; 33 degraded shifts read as down | 0.043 |
| 0.5B, `none` | 0.42 | 118 up shifts read as degraded; every down shift read as degraded | 0.542 |
| 0.5B, `degraded-heavy`, 4 examples | 0.72 | every down shift read as degraded | 1.000 |
| 3B, `first`, `balanced` or `none` | 1.00 | none | 0.360 |
| 3B, `degraded-heavy`, 4 examples | 0.92 | 33 degraded shifts read as down | 0.750 |

At temperature 0 the reader gives the same label every time it sees the same phrase, and the record uses nine fixed phrases, so its errors come in whole phrases. For instance, the 33 degraded shifts misread by both the 0.5B `balanced` reader and the 3B `degraded-heavy` reader are all reports of the phrase "chamber pressure out of band, still processing at reduced rate". A hand-labelled sample that contains each phrase once would find every error in this table, which is check 3 of Section 5.

**Slide 4, one label changes two counts.** A misread label changes the count of the transition into that shift and the count of the transition out of it. The note at the foot of the slide says that rows with observed departures sum to 1 after normalization, and the zero rows of the 0.5B `first` reader are the case that the note excludes. For the 3B `degraded-heavy` reader, the estimated probability of going from degraded to down is 0.455, whereas the true probability is 0.20 and the estimate from the true states is 0.264.

**Slide 5, accuracy and the location of the errors.** An accuracy of 0.92 hides the fact that every error of the 3B `degraded-heavy` reader is a degraded shift read as down. The perfect 3B readers still have $\max|\widehat P - P| = 0.100$, which is the sampling error of 400 shifts and not an error of the reader. To isolate the reader's error, compare its $\widehat P$ with the $\widehat P$ estimated from the true states.

**Slide 6, the Markov test.** The test compares a one-step description of the sequence with a two-step one. The 0.5B `balanced` reader gives $p = 0.043$, which rejects one step of memory at the 5% level, although the true chain is first order by construction and the true states give $p = 0.360$. The rejection is produced by the reader's errors, which is the case that the corruption demonstration in Section 4 of the notebook constructs on purpose. The test is applied to the sequence it receives and cannot separate the memory of the tool from the memory of the reader.

## Part 2. Is the chain irreducible? (slides 7 to 11, Chapter 5 notebook)

**Slide 7, the matrix as a directed graph.** Draw an edge from $i$ to $j$ exactly when $p_{ij} > 0$. The absence of a direct edge does not make a state unreachable, as the path $1 \to 2 \to 3$ in Example A shows.

**Slide 8, two searches.** The forward pass collects the states that state 1 can reach, and the backward pass collects the states that can reach state 1. The chain is irreducible when both passes collect every state. Section 1 of the notebook prints two test matrices with their reference answers from the class code of the Section 5.6 lab.

**Live, Section 2, the forward pass.** Run `forward_pass()`. The default test set has 12 matrices, 6 in which every state is reachable from state 1 and 6 in which some state is not. In the instructor run the 0.5B model listed every state for 12 of 12 matrices and the 3B model for 8 of 12, and neither was right on more than 1 of the 6 matrices with an unreachable state. Point at the row "Listed every state as reachable" before the row of correct lists, since a model that always names every state scores 6 of 12. With the `"visit"` wording both models listed every state for all 12.

**Slide 10, changing the matrix.** The notebook runs this test before the material of slide 9. If a model computes its list from the matrix, removing every route into a state should change its list, and the cell `perturbation()` tests this. In the instructor run the 0.5B model gave the same list before and after the change for 11 of 11 matrices and the 3B model for 6 of 11, and neither gave the correct list for any changed matrix. The model's list does not track the matrix.

**Slide 9, a complete forward pass is half the check.** A chain can be reducible even when the forward pass collects every state, as Example C shows, since state 1 reaches state 3 but state 3 cannot reach state 1. The editable cell at the end of Section 2 asks students to build such a chain; the matrix of Example C is one answer.

**Live, Section 3, written working.** The prompts ask the model to list the edges out of each state and to carry out both passes round by round. In the instructor run the 0.5B model never wrote a final-answer line (24 of 24 replies). The 3B model answered "irreducible" for 11 of 12 matrices when the prompt offered that answer first and for 8 of 12 when it offered "not irreducible" first, so its verdict depends on the order of the two options. It gave the correct missing-state lists for none of the 6 reducible matrices. Then run `show_trace("qwen2.5:3b", 0)` and ask the class for the first wrong step. Row 1 of the matrix is $[1, 0, 0, 0]$, yet in step 1 the model writes that state 1 leads to states 2, 3 and 4, and everything after step 1 follows from that misreading. The error is in copying the matrix into edges, before any search takes place, and that step is the one to check first in any written working.

**Live, Section 4, the code as a tool.** With the reference code offered as a tool, both models called it for all 12 matrices and both final answers were correct for all 12. The 3B model copied one matrix outside the 0.005 tolerance, and its answer for that matrix was still correct. When the tool reports states numbered from 0 while the prompt numbers them from 1, both models repeated the tool's numbers and gave wrong lists for all 6 reducible matrices, although every final answer stayed correct. When a tool does the calculation, the copy of the input and the numbering convention of the output remain to be verified.

**Slide 11 and Section 5, the fine-tuned model.** The fine-tuned model is a copy of `qwen2.5:3b` trained further on 5,464 worked answers written by a program, every line of which is correct. Its training chains had 4 to 9 states, and the slide marks 3 and 10 states as sizes the model never saw. Both models receive the same prompt, and `distilled_run()` scores each against the Python reference by chain size. In the instructor run the fine-tuned model gave the correct verdict and both correct missing-state lists for every default matrix (8 of 3 or 4 states, 6 of 8 states, 4 of 10 states). The original 3B model gave correct verdicts for 5 of 8, 3 of 6 and 1 of 4, and no correct list at any size. It answered "not irreducible" for 7 of the 8 small matrices and "irreducible" for all 6 matrices of 8 states, which suggests that its verdict follows the size of the matrix rather than its entries. Point out the cost in the time row (43, 67 and 60 seconds for the fine-tuned model against 6, 7 and 17 for the original), which comes from the several hundred tokens of working it writes for each matrix. Four matrices of 10 states are a small test. The notebook reports a larger one in which the fine-tuned model found both lists for 32 of 40 reducible chains of 10 states, against 250 of 250 for 5 to 9 states, so its accuracy drops on chains larger than those of its training.

## Part 3. Aperiodicity (slides 12 to 16, Section 6 of the Chapter 5 notebook)

Slide 1 assigns this part as independent reading, and it does not appear in the recordings. If it is taught, the slides go as follows.

- **Slide 12, return walks.** The period of state $i$ is $d(i) = \gcd\{n \ge 1 : (P^n)_{ii} > 0\}$. Example A has no self-loop, yet its returns to state 1 in 2 and 3 steps give $d = 1$.
- **Slide 13, which classes decide the answer.** The answer depends on the periods of the closed classes and not on those of the transient classes. In Example B the transient class $\{2, 3\}$ has period 2 and the answer is yes, whereas in Example D the closed class $\{2, 3, 4\}$ has period 3 and the answer is no, although state 1 has a self-loop. Example D catches a model that decides by looking for a positive diagonal entry, and Example B a model that takes the answer over all classes, which are the two shortcuts the notebook's added test matrices are built to catch. Matrices 50 and 51 of the notebook have the same two shapes.
- **Slide 14, level labelling.** In Example A the levels from a forward pass are 0, 1 and 2, the four edges have values $\delta(u, v) = \mathrm{lev}(u) + 1 - \mathrm{lev}(v)$ equal to 0, 2, 0 and 3, and $\gcd(2, 3) = 1$. Every edge inside the class has to be listed, which is the step the 3B model skipped in the reply described below.
- **Slide 15, a cycle and two special cases.** The closed class of Example D gives $\gcd(0, 0, 3) = 3$. A self-loop has value 1, which forces period 1, and a state with no return walk, such as states 1 and 2 of Example C, is given period 0.
- **Slide 16, the three approaches.** The slide ends with the instruction to check class membership, labels and periods before the final line, which the replies below illustrate.

Section 6 asks whether every closed class of a chain has period 1, on 8 matrices of 3 or 4 states by default, two from each of four groups (irreducible or reducible, with every closed class aperiodic or not). In the instructor run the results were as follows.

- **Guided level labelling.** The prompt supplies the matrix, the correct classes and the method. The 0.5B model answered "no" for all 8 matrices and the 3B model found the correct period of every class for 1 of 8. The 0.5B score of 4 of 8 correct answers is the score of the constant answer.
- **The period code as a tool.** The 3B model called the tool, copied the matrix and reported every class and the answer correctly for all 8 matrices. The 0.5B model made no tool call for one matrix and reported every class correctly for 4 of 8.
- **Full classification by the original and the fine-tuned 3B model.** The prompt supplies the matrix and the definitions, and no method. The fine-tuned model reported every class correctly for 8 of 8 matrices of 3 or 4 states, 4 of 4 of 8 states and 3 of 4 of 10 states, against 1 of 8, 0 of 4 and 0 of 4 for the original model.

Two replies are worth showing in class, one from the full classification and one from the guided test. For matrix 50, `show_both_replies` prints the original model's line `CLASS {1, 2}: closed, transient, period 1`, which labels one class both closed and transient, next to the fine-tuned model's complete working. For matrix 41, the guided reply of the 3B model in the instructor run lists an edge from state 2 to itself for an entry of 0.000, omits two edges of the matrix, and assigns levels that give an edge the value $-1$, which levels from a forward pass cannot produce. It still reports the correct period, so a correct period is no evidence that the working is correct. The commentary that the notebook prints under this reply describes the reply saved in an earlier run, in which the model omitted the edge from 3 to 1, and a fresh run can differ from it, as the notebook warns.
