# Evolutionary Diagnostics

This repository contains the calculations for the book
*Evolutionary Diagnostics: How analysts and tools inherit diagnostic knowledge*
by **Dmitry Vostokov**, Software Diagnostics and Observability Institute.

OpenTask, Republic of Ireland, December 2026 · Version 1 · 4 × 6 inches · 142 pages  
**ISBN-13 978-1-919135-21-2**

Page 6 of the book is a guide to the examples. The E17 histories are
constructed. The Wait Chain calculations use the author’s coding of five
published descriptions in Table 20.

## Reproduce the results

Download and extract the source archive or clone the repository.

```sh
git clone https://github.com/DumpAnalysis/EvolutionaryDiagnostics.git
cd EvolutionaryDiagnostics
```

From the directory containing [checks.py](checks.py), run Python 3.9 or later.

```sh
python checks.py --out reproduced
```

On Windows with the Python launcher, run the following command.

```bat
py -3 checks.py --out reproduced
```

A successful run ends with `All checks passed.` and writes nine CSVs to
`reproduced`. Compare them with the [reference results](results/).
The script runs offline using only the Python standard library. All inputs
are included and each run is deterministic. The `--out` option keeps your
new results separate. Omitting it replaces same-named files in `results`.

## Where to start

| Question | Where to look in the book | Computed results |
| --- | --- | --- |
| Which procedure did the analyst inherit? | Chapters 3 and 10, Tables 4, 22 and 23 (pp. 29, 103 and 105) | [Replays](results/windows.csv) and [three test windows](results/table_23.csv) |
| Could a missing instruction return? | Chapter 7, Condition B (pp. 69–70) | [Handoffs](results/handoffs.csv) |
| How can a check disappear by chance? | Chapter 5, Tables 9 and 10 (pp. 46 and 49), and the appendix, Table A1 (p. 120) | [One handoff](results/one_step.csv), [distributions](results/drift.csv) and [ten handoffs](results/table_A1.csv) |
| What if a check changes what loggers record? | Chapter 6, Tables 14 and 15 (pp. 58–60), and the appendix (p. 121) | [Coupled populations](results/feedback.csv) |
| Which Wait Chain relationships do the characters recover? | Chapter 9, Table 20 and Figure 6 (pp. 90–94) | [Characters](results/characters.csv) and [tree scores](results/trees.csv) |

## Reading the CSV files

* **windows.csv** reproduces Tables 4 and 22 on pp. 29 and 103. The first
  verdict string is ordered pooled, scoped, dashboard port. The second is
  ordered cadence first, identity first, scoped. Blank fields mean that the
  respective table did not include that window. Y means Yes, N means No and
  U means Unknown. The final two windows appear under “Hide one identity”
  on p. 106.
* **table_23.csv** gives the six procedures on the three windows of Table 23
  (p. 105). The program checks every pair from the ten examples and the
  inadmissible default counterexample on p. 30.
* **handoffs.csv** gives the one-successor model on p. 70. With retention
  and acquisition both at 0.9, the predicted next share is 0.9 regardless
  of the starting share. These are hypothetical probabilities.
* **one_step.csv** gives the four rows of Table 10 on p. 49 with an initial
  count of one carrier among eight. The noncarrier weight is one.
* **drift.csv** checks Table 9 on p. 46 and extends the last row of Table 10.
  Initial counts of 1, 2, 4, 6 and 8 are followed for ten handoffs.
  Each row compares a deterministic share with a finite cohort starting
  at that same share. The last nine columns give the full distribution.
* **table_A1.csv** gives the four percentage columns on p. 120 for one
  and four initial carriers. The table uses exact probabilities rounded
  for display. The complete distributions appear in **drift.csv**.
* **feedback.csv** checks Table 15 on p. 60. The two populations are updated
  simultaneously from their previous values. The control fixes the logger
  share at 0.25. Output extends to handoff 200 for retention of 0.75 and 1.
* **characters.csv** transcribes the C, L, D, S and M columns of Table 20 on
  p. 90. It contains only the original five entries. The comparison of 42n
  and 42o on pp. 72–73 is independent of this reconstruction.
* **trees.csv** scores every unrooted five-tip binary tree for each of the
  four codings discussed on pp. 92–94. The three internal nodes are a central
  node flanked by two nodes each joining a pair of tips. Left and right have
  no evolutionary meaning. A 1 in the final column marks a shortest tree.

## Interpretation and boundaries

Each E17 record belongs to one emitter. Event order is fixed. A match needs at
least four successive records with each of the three gaps in [9, 11] seconds.
The scoped rule groups by emitter within each completion. The port sends all
unknowns to one new label. The drop rule discards unidentified records before
grouping. The two ordered procedures check the whole stream as on pp. 102–103 and
fall back to the scoped procedure when neither check applies.

Missing labels can share any observed emitter, introduce a fresh one or reuse
a newly introduced one. Enumeration uses one representative per partition
up to renaming new labels. The counts in the final two columns are logical
possibilities without probability weights. One match among 15 partitions
suffices to preclude No. Possible assignments need not be equally probable.
The algorithm is intended for these small examples. Outside restrictions on
which identities are possible would change the completion set.

In table order, Identity missing, Late unknown and Interleaved with late
unknown produce six distinct signatures. Removing any one of these windows
loses discrimination. Pages 105–106 give the stronger lower bound for arbitrary
windows under these six precisely specified procedures. This is a fixed set
of alternatives. New implementations can agree on the panel and diverge
elsewhere. Scores alone cannot identify history or an unused instruction.

The repeated finite calculation samples eight successors independently
with replacement from each new generation with relative parental weights
of 2 and 1. Each child of a carrier retains the check independently with
probability 3/4. There is no acquisition. For i carriers the chance per
successor is u = 3i / [2(8 + i)]. The transition probability to j carriers is
C(8,j) u^j (1-u)^(8-j). The initial distribution is concentrated on the
given starting count. Multiplication by this matrix uses exact rational
arithmetic before decimal export. Zero is absorbing. Probability at zero
therefore equals probability of loss by the indicated handoff. The expected
share includes trajectories already at zero. The deterministic share is
the comparison for a large population. The finite expectation is computed separately.

The coupled calculation uses 64 significant decimal digits internally and
exports up to 15. Very small differences from unity can round away. For
the two starting shares 0.25 and retention 0.75 the logger share is about
0.925826 at handoff 200. For perfect retention, the check share is about
0.875991 there. Limiting claims rely on the analytic argument on p. 121.
The script also checks the logger odds update by cross-multiplication.

Each tree score sums independent minimum changes over the included characters.
Each minimum is found by considering all eight binary assignments at the
internal nodes. The original, observed-module-only, omitted-C and amended-42b
codings give score and number of shortest trees (6,6), (5,3), (4,3) and (5,1).
Comparisons of scores across different character sets cannot establish relative support.
Recoding is a sensitivity check. No code here infers copying from a citation,
validates the historical character definitions or estimates rates from an
observed population.
