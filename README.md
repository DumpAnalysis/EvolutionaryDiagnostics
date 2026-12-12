# Evolutionary Diagnostics

This repository contains the calculations for the book
*Evolutionary Diagnostics: How analysts and tools inherit diagnostic knowledge*
by **Dmitry Vostokov**, Software Diagnostics and Observability Institute.

OpenTask, Republic of Ireland, December 2026 · Version 2 · 4 × 6 inches · 162 pages  
**ISBN-13 978-1-919135-21-2**

Page 6 maps each result file to a book page. Chapter 0 (pp. 7–12) introduces
the evolutionary concepts. The constructed example on p. 10 returns in
Chapter 4. For the earlier edition, see the [Version 1 calculations and
page map](https://github.com/DumpAnalysis/EvolutionaryDiagnostics/tree/7839bfed5e6fc005634bd9c0a84c80f7b9b1820c).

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

A successful run ends with `All checks passed.` and writes 13 CSVs to
`reproduced`. Compare them with the [reference results](results/).
The script runs offline using only the Python standard library. All inputs
are included and each run is deterministic. The `--out` option keeps your
new results separate. Omitting it replaces same-named files in `results`.


Files use UTF-8 and LF line endings. To verify all 805 data rows byte for
byte after the command above, run the following from the same directory.

```sh
python -c "from pathlib import Path as P; import sys; a,b=({p.name:p.read_bytes() for p in P(d).glob('*.csv')} for d in ('results','reproduced')); sys.exit(0 if len(a)==13 and a==b else 'Results differ')"
```

## Where to start

| Question | Book pages | Data or calculation |
| --- | --- | --- |
| Which procedure did the analyst inherit? | 36–37, 113–117 | [Replays](results/windows.csv) and [three test windows](results/table_23.csv) |
| What does a declared source tell us? | 34–35 | [Sigma observations](data/sigma_pairs.csv) and [counts](results/sigma.csv) |
| How many independent handoffs would we need? | 41–43 | [Binomial designs](results/power.csv) |
| Can a missing instruction return? | 78–79 | [One-successor model](results/handoffs.csv) |
| Can a check disappear by chance? | 11, 54–58, 133–134 | [One handoff](results/one_step.csv), [distributions](results/drift.csv) and [ten handoffs](results/table_A1.csv) |
| What if a check changes what loggers record? | 66–70, 134 | [Coupled populations](results/feedback.csv) |
| Which Wait Chain relationships do five characters recover? | 80–82, 98–103 | [Five entries](results/characters.csv) and [75 tree scores](results/trees.csv) |
| What do the same questions miss in the full index? | 104–105 | [Coding](data/wait_chain.csv), [citations](results/citations.csv) and [pairwise distances](results/distances.csv) |
| How would we test handoffs between agents? | 75–77, 116–117, 135 | [Proposed protocol](AGENT_STUDY.md), [scorer](agent_chain.py) and [synthetic example](data/agent_example.csv) |

## Reading the CSV files

* **windows.csv** reproduces Tables 4 and 22 on pp. 36 and 114. The first
  verdict string is ordered pooled, scoped, dashboard port. The second is
  ordered cadence first, identity first, scoped. Blank fields mean that the
  respective table did not include that window. Y means Yes, N means No and
  U means Unknown. The final two windows appear under “Hide one identity”
  on p. 117.
* **table_23.csv** gives the six procedures on the three windows of Table 23
  (p. 116). The program checks every pair from the ten examples and the
  inadmissible default counterexample on p. 37.
* **handoffs.csv** gives the one-successor model on p. 79. With retention
  and acquisition both at 0.9, the predicted next share is 0.9 regardless
  of the starting share. These are hypothetical probabilities.
* **one_step.csv** gives the four rows of Table 10 on p. 57 with an initial
  count of one carrier among eight. The noncarrier weight is one.
* **drift.csv** checks Table 9 on p. 54 and extends the last row of Table 10.
  Initial counts of 1, 2, 4, 6 and 8 are followed for ten handoffs.
  Each row compares a deterministic share with a finite cohort starting
  at that same share. The last nine columns give the full distribution.
* **table_A1.csv** gives the four percentage columns on p. 133 for one
  and four initial carriers. The table uses exact probabilities rounded
  for display. The complete distributions appear in **drift.csv**.
* **feedback.csv** checks Table 15 on p. 68. The two populations are updated
  simultaneously from their previous values. The control fixes the logger
  share at 0.25. Output extends to handoff 200 for retention of 0.75 and 1.
* **characters.csv** transcribes the C, L, D, S and M columns of Table 20 on
  p. 98. It contains only the original five entries. The comparison of 42n
  and 42o on p. 81 is independent of this reconstruction.
* **trees.csv** scores every unrooted five-tip binary tree for each of the
  five codings discussed on pp. 100–103. The three internal nodes are a central
  node flanked by two nodes each joining a pair of tips. Left and right have
  no evolutionary meaning. A 1 in the final column marks a shortest tree.
* **power.csv** gives fixed-size tests of retention at most 50% against
  higher retention. For each n from 1 to 40, find the smallest cutoff whose
  upper binomial tail under 50% is at most 5%. An impossible cutoff n + 1
  means the study never rejects at that size. The first designs to reach
  80% and 90% power at 75% retention use 23 and 33 independent handoffs.
  At 24 handoffs the cutoff rises and power falls. The program also prints
  the two-sided Wilson interval for a hypothetical six retained out of eight.
* **citations.csv** gives 22 distinct within-index links in the direction
  citing entry → cited entry. **distances.csv** gives 171 unordered pairs.
  See the coding criteria below.
* **sigma.csv** summarizes the 21 pairs in the supplied observation sheet.
  The first row counts blocks. All other rows count pairs.

## Wait Chain coding

The [19-entry sheet](data/wait_chain.csv) includes a link to each original
post. The Cites column records explicit in-text links to other entries
in the set. It excludes site navigation, automatic related links and comments.
The direction of a citation is opposite to the direction in which a borrowed
instruction might travel. Figure 4 uses a separate assessment of documented
reuse. A link can refer only to the setting of discovery.

* **C** follows a worked dependency through a critical section to its holder.
* **L** uses the message ID to locate the handling thread. A displayed ID or
  a reference to the LPC or ALPC setting is insufficient.
* **D** seeks the same structure in several chains.
* **S** describes alternating requests with new threads servicing them.
* **M** identifies or proposes a common blocking module across chains.
  A shared thread alone does not meet the criterion.

One denotes evidence in the description, zero the absence of the specified
feature in the account. Reserve ? for an unassessable text. All five features
were assessable in this coding. The distance divides differences by jointly
scored characters and is undefined for a pair with none. Fifteen all-zero
rows account for 105 zero distances. This compression is a limitation of
the five questions. It gives no evidence that the underlying mechanisms
are identical. Independent recoding is desirable.

## Sigma snapshot

We compared a sample of 21 declared derivations at
[SigmaHQ/sigma revision 97a340d](https://github.com/SigmaHQ/sigma/tree/97a340da810a1dc0a0f937caf462c912a9923528).
The sample comes from indexed results for the literal `type: derived`
among YML files under application (3), Linux (9), macOS (3), network (4)
and web (2) within the rules directory. These results are a convenience
sample. No completeness or representativeness is assumed.

Each sampled child has one declared source with this relation. We resolved
that identifier to its record at the same revision. Twenty distinct sources
occur, with one appearing twice. The sheet replaces IDs with the first
16 hexadecimal characters of SHA-256 of the trimmed lowercase ID in UTF-8.
These are stable pseudonyms for grouping. The observations contain only
tokens and counts. We compared named entries beginning with `filter`
in the detection mapping, counting agreement of both name and parsed value.
Mapping order is ignored and sequence order is retained.

Seven source blocks occur in six pairs. Three have an exact structural
match. Two of the six pairs match every source block. Two of the 15 children
with no such block in the source have one themselves. These counts describe
the snapshot. Neither historical retention nor equivalence of behavior can be
inferred from them. One source appears in two pairs, so the pairs cannot be
treated as independent observations. The script reproduces the summary from
the observation sheet. It does not retrieve or recode the source repository.

## Interpretation and boundaries

Each E17 record belongs to one emitter. Event order is fixed. A match needs at
least four successive records with each of the three gaps in [9, 11] seconds.
The scoped rule groups by emitter within each completion. The port sends all
unknowns to one new label. The drop rule discards unidentified records before
grouping. The two ordered procedures check the whole stream as on pp. 113–114 and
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
loses discrimination. Pages 116–117 give the stronger lower bound for arbitrary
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
0.875991 there. Limiting claims rely on the analytic argument on p. 134.
The script also checks the logger odds update by cross-multiplication.

Each tree score sums independent minimum changes over the included characters.
Each minimum is found by considering all eight binary assignments at the
internal nodes. The original, observed-module-only, omitted-C,
amended-42b and amended-206 codings give minimum cost and number of
shortest trees (6,6), (5,3), (4,3), (5,1) and (6,1). In the last coding the
pairs are 42b with 198 and 42e with 206, with 42a attached to the central node.
The change is a sensitivity test. It supplies no direction of descent.
Scores from different character sets cannot establish relative support.
