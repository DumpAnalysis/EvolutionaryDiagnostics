# Evolutionary Diagnostics

This repository contains the calculations for the book
*Evolutionary Diagnostics: How analysts and tools inherit diagnostic knowledge*
by **Dmitry Vostokov**, Software Diagnostics and Observability Institute.

OpenTask, Republic of Ireland, December 2026 · Versions 4 and 5 · 4 × 6 inches · 162 pages

**ISBN-13 978-1-919135-21-2**

Version 5 clarifies the Windows comparison on p. 130. It uses the same
code, data, results and page numbers as [Version 4](https://github.com/DumpAnalysis/EvolutionaryDiagnostics/tree/76bdcdcb456a09809925fa945bb26f161d48db59).

Page 6 maps each result file to a book page. Chapter 0 (pp. 7–12) introduces
the evolutionary concepts. The constructed example on p. 10 returns in
Chapter 4. Earlier page maps and calculations are preserved for
[Version 3](https://github.com/DumpAnalysis/EvolutionaryDiagnostics/tree/169d6611694296dc6adaddf0f35145d5a0b5953f),
[Version 2](https://github.com/DumpAnalysis/EvolutionaryDiagnostics/tree/922acf3ef4b378fdbb3d3307ca609a5e95cbd5f6)
and [Version 1](https://github.com/DumpAnalysis/EvolutionaryDiagnostics/tree/7839bfed5e6fc005634bd9c0a84c80f7b9b1820c).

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

Version 4 adds a separate Windows comparison and checks the three
distinctions in the proof on p. 116. The Windows summaries appear on screen.
All 13 reference CSVs remain byte-identical to Version 3.

Files use UTF-8 and LF line endings. To verify all 805 data rows byte for
byte after the command above, run the following from the same directory.

```sh
python -c "from pathlib import Path as P; import sys; a,b=({p.name:p.read_bytes() for p in P(d).glob('*.csv')} for d in ('results','reproduced')); sys.exit(0 if len(a)==13 and a==b else 'Results differ')"
```

## Where to start

| Question | Book pages | Data or calculation |
| --- | --- | --- |
| Which procedure did the analyst inherit? | 36–37, 113–117 | [Replays](results/windows.csv) and [three test windows](results/table_23.csv) |
| What does Table 3a tell us about Sigma outside Windows? | 34–35 | [Sigma observations](data/sigma_pairs.csv) and [counts](results/sigma.csv) |
| How much does one Windows comparison contribute? | 34–35, 130 | [236 declarations](data/sigma_windows.csv) and the console summary from `checks.py` |
| How many independent handoffs would we need? | 41–43 | [Binomial designs](results/power.csv) |
| Can a missing instruction return? | 78–79 | [One-successor model](results/handoffs.csv) |
| Can a check disappear by chance? | 11, 54–58, 133–134 | [One handoff](results/one_step.csv), [distributions](results/drift.csv) and [ten handoffs](results/table_A1.csv) |
| What if a check changes what loggers record? | 66–70, 134 | [Coupled populations](results/feedback.csv) |
| Which Wait Chain relationships do five characters recover? | 80–82, 98–103 | [Five entries](results/characters.csv) and [75 tree scores](results/trees.csv) |
| What do the same questions miss in the full index? | 103–105 | [Coding](data/wait_chain.csv), [citations](results/citations.csv) and [pairwise distances](results/distances.csv) |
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
* **sigma.csv** summarizes 21 declarations for 20 distinct pairs outside
  Windows at the pinned revision. The first row counts source blocks.
  Rows 2–4 use the six declarations with at least one source block. Row 5
  uses the remaining 15.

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

### What if the owning service counts as a module?

Part 42j shows several applications waiting on a thread in the same service.
A shared owner establishes a thread-level dependency. The account does not
identify a common blocking module. We keep M at zero. The program changes
only M in 42j to one for a sensitivity check. All-zero entries fall from 15
to 14. The number of pairs with zero distance changes from 105 to 91 out of
171. Both 42n and 42o still have five zeros. Neither the published coding
nor the distance file changes in this check. The alternative is a hypothetical
judgment, with no second independent coding claimed.

## Sigma snapshot

We counted files with at least one declared derivation in the rules directory
at [SigmaHQ/sigma revision 97a340d](https://github.com/SigmaHQ/sigma/tree/97a340da810a1dc0a0f937caf462c912a9923528).
The frame included 3,163 YAML files. Counts in the last column are files, so
a rule with several sources contributes one.

| Directory | Rule files | Files declaring a derived relation |
| --- | ---: | ---: |
| application | 99 | 3 |
| category | 9 | 0 |
| cloud | 226 | 0 |
| identity | 24 | 0 |
| linux | 211 | 9 |
| macos | 69 | 3 |
| network | 54 | 4 |
| web | 45 | 2 |
| windows | 2,426 | 217 |

The [observations for Table 3a](data/sigma_pairs.csv) cover all 21 qualifying
files outside the Windows directory. Each names one source. The separate
[Windows sheet](data/sigma_windows.csv) covers the other 217 qualifying
files. The directory is determined by the child file. Every row on either
sheet represents one directed declaration. Keep the samples separate
when reproducing Table 3a.

For Table 3a we resolved each declared source ID at the pinned revision.
The first five columns retain the Version 2 snapshot observations.
Tokens are the first 16 hexadecimal characters of SHA-256 of trimmed lowercase IDs in UTF-8.
These pseudonyms group records without reproducing rule bodies. A filter
block is a detection entry whose name begins with `filter`. A match requires
both name and parsed value to agree. Mapping order is ignored. Sequence
order matters.

Of 21 declarations, one source occurs twice, giving 20 distinct sources.
Separately, the two web entries name each other, giving 20 distinct
unordered pairs. Neither has a block. Table 3a counts both declarations.
Seven source blocks occur across six declarations, with three matches.
The two directions of one pair are dependent, as are comparisons with
a shared source.

The directory and date comparison use the metadata at the pinned revision.
In 15 cases the child has a later creation date, in five the same date and
in one an earlier date. The earlier child is one side of the reciprocal pair.
Date comparisons refer to rule creation fields, not repository timestamps.

## What was present when the child ID first appeared?

Follow first parents from the pinned revision to the root, then number
those revisions from oldest to newest, starting at 1 and ending at 5,332.
The first-parent path follows the main line through merges. It omits
intermediate work on side branches. The columns `First source ID`,
`First child ID` and `First declaration` give the first such revision with
each ID and the first with that directed declaration. IDs were followed
across filenames and multi-document YAML. In the web pair, one ID first
appeared in July 2022 and the other in May 2023. Both declarations entered
the main line together in May 2023.

Apply the exclusions in order. Outside Windows we obtain the following counts.

| Status | Declarations |
| --- | ---: |
| Reciprocal pair, both directions | 2 |
| Declaration added after the child ID first appeared | 7 |
| Source and child IDs first appeared together | 2 |
| Earlier source ID and declaration present at first child ID | 10 |

For the last ten, compare the source in the preceding main-line revision
with the first version carrying the child ID. The last three columns count
prior source blocks, initial child blocks and structural matches. A blank
means excluded, and a zero is a measured count. Only one comparison has
any source blocks at that point. One of its two blocks matches. In two other
comparisons the current matches were absent on both sides at the start.

### Windows declarations and first appearances

We used the same pinned revision, pseudonyms, first-parent numbering
and ordered exclusions. Of the 217 qualifying Windows files, 202 declare
one source, 11 declare two and 4 declare three. The 236 declarations
name 207 distinct sources. Of these declarations, 84 form 42 reciprocal
pairs. The two directions alone cannot establish which way a check travelled.

| Group in order of classification | Declarations |
| --- | ---: |
| Reciprocal, both directions | 84 |
| Declaration first appears after the child rule ID | 62 |
| Source and child rule IDs first appear together | 13 |
| Earlier source ID and declaration at first child ID | 77 |
| Total | 236 |

For the last group we looked for the source ID in the revision immediately
before the first child ID. The column `Source present before child` is blank
for the first three groups. It records `yes` for 76 comparisons and `no` for
one. That source ID first appears at revision 1,231. At revision
[2,651](https://github.com/SigmaHQ/sigma/tree/a8cbfa832d78f91784245e304608dad5f583cd95)
we found a reference to it but no rule carrying it as its own ID. The child
first appears at revision
[2,652](https://github.com/SigmaHQ/sigma/tree/1431992e4e8270799aec3ba6653c750601caa561).
We leave the three block counts blank for this case. A measured zero
means a rule was available for comparison.

Of the 76 comparisons, 14 had prior source blocks. In three of those
comparisons the child matched at least one source block. In two it matched
every source block. Counting blocks gives 14 matches out of 30. The
comparison between revisions 4,007 and 4,008 accounts for 12 matches out
of 12 blocks. Omitting that one comparison leaves two matches out of 18
blocks (p. 130). Multiple blocks in one comparison can share a history.

### Limits of the comparison

First appearance of an ID can lag the actual transfer. A matching block can
also play a different role in a changed procedure. The comparison measures
structural agreement at recorded revisions. Estimating instruction retention
would need evidence of the versions exchanged and a discriminating replay.

The offline script recomputes counts from the coded observations. It does
not fetch repository history or re-extract the original observations.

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

In Table 23 each of the three windows separates a different pair.

| Window | Pair separated | Scoped answer |
| --- | --- | --- |
| Identity missing | Port vs. Scoped | Unknown |
| Late unknown | Cadence first vs. Identity first | Yes, with a visible qualifying run |
| Interleaved with late unknown | Cadence first vs. Scoped | Yes, without such a run |

The last comparison needs a definite scoped answer, which could also
be No on another window. The script checks that no supplied window
separates two of these three pairs. Page 116 proves the general result.
The six columns give six distinct signatures. This is a fixed set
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
