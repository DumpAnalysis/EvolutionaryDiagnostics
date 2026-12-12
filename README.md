# Evolutionary Diagnostics

*How analysts and tools inherit diagnostic knowledge*  
Dmitry Vostokov, Software Diagnostics and Observability Institute

This repository accompanies Revision 34 of the article (12 December 2026).
The calculations and page numbers are the same as in Revision 33. The
examples are constructed. The five Wait Chain character vectors are the
author’s coding of the published descriptions in Table 20.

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
The script uses the Python standard library and runs offline. It needs no
article file or random seed. The `--out` option keeps your new results
separate. Omitting it replaces same-named files in `results`.

## Where to start

| Question | Article | Computed results |
| --- | --- | --- |
| Which procedure did the analyst inherit? | Tables 4, 22 and 23, pp. 11, 43–44 | [Replays](results/windows.csv) and [three test windows](results/table_23.csv) |
| Could a missing instruction return? | Condition B, p. 29 | [Handoffs](results/handoffs.csv) |
| How can a check disappear by chance? | Tables 9, 10 and A1, pp. 19–20, 50 | [One handoff](results/one_step.csv), [distributions](results/drift.csv) and [ten handoffs](results/table_A1.csv) |
| What if a check changes what loggers record? | Tables 14–15, pp. 24–25 and appendix, p. 50 | [Coupled populations](results/feedback.csv) |
| Which Wait Chain relationships do the characters recover? | Table 20 and Figure 6, pp. 38–39 | [Characters](results/characters.csv) and [tree scores](results/trees.csv) |

## Reading the CSV files

* **windows.csv** reproduces Tables 4 and 22 on pp. 11 and 43. The first
  published string is ordered pooled, scoped, dashboard port. The second is
  ordered cadence first, identity first, scoped. Blank fields mean that the
  respective table did not include that window. Y means Yes, N means No and
  U means Unknown. The last two windows are the new controls on p. 44.
* **table_23.csv** gives the six procedures on the three windows of Table 23
  (p. 44). The program checks every pair from the ten examples and the
  inadmissible default counterexample on p. 11.
* **handoffs.csv** gives the one-successor model on p. 29. With retention
  and acquisition both at 0.9, the predicted next share is 0.9 regardless
  of the starting share. These are hypothetical probabilities.
* **one_step.csv** gives the four rows of Table 10 on p. 20 with an initial
  count of one carrier among eight. The noncarrier weight is one.
* **drift.csv** checks Table 9 on p. 19 and extends the last row of Table 10.
  Initial counts of 1, 2, 4, 6 and 8 are followed for ten handoffs.
  Each row compares a deterministic share with a finite cohort starting
  at that same share. The last nine columns give the full distribution.
* **table_A1.csv** gives the four percentage columns on p. 50 for one
  and four initial carriers. The table uses exact probabilities rounded
  for display. The complete distributions appear in **drift.csv**.
* **feedback.csv** checks Table 15 on p. 25. The two populations are updated
  simultaneously from their previous values. The control fixes the logger
  share at 0.25. Output extends to handoff 200 for retention of 0.75 and 1.
* **characters.csv** transcribes the C, L, D, S and M columns of Table 20 on
  p. 38. It contains only the original five entries. The comparison on p. 30
  of 42n and 42o is independent of this reconstruction.
* **trees.csv** scores every unrooted five-tip binary tree for each of the
  four codings discussed on p. 39. The three internal nodes are a central
  node flanked by two nodes each joining a pair of tips. Left and right have
  no evolutionary meaning. A 1 in the final column marks a shortest tree.

## Interpretation and boundaries

Each E17 record belongs to one emitter. Event order is fixed. A match needs at
least four successive records with each of the three gaps in [9, 11] seconds.
The scoped rule groups by emitter within each completion. The port sends all
unknowns to one new label. The drop rule discards unidentified records before
grouping. The two ordered procedures check the whole stream as on p. 43 and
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
loses discrimination. Page 44 gives the stronger lower bound for arbitrary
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
0.875991 there. Limiting claims rely on the analytic argument on p. 50.
The script also checks the logger odds update by cross-multiplication.

Each tree score sums independent minimum changes over the included characters.
Each minimum is found by considering all eight binary assignments at the
internal nodes. The original, observed-module-only, omitted-C and amended-42b
codings give score and number of shortest trees (6,6), (5,3), (4,3) and (5,1).
Comparisons of scores across different character sets cannot establish relative support.
Recoding is a sensitivity check. No code here infers copying from a citation,
validates the historical character definitions or estimates rates from an
observed population.
