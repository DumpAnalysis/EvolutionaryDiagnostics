# A transmission chain with AI agents

This is a proposed experiment for Chapter 7 of *Evolutionary Diagnostics*.
The [worked input](data/agent_example.csv) is synthetic. No measured model
responses are included. The [scorer](agent_chain.py) reads coded CSV rows
offline. It calls no models and runs no submitted programs.

## Question and design

Does seeing an example requiring abstention increase the proportion of
independent chains whose final written procedure still states when to abstain?
The primary comparison averages over the near-miss assignment. A secondary
question concerns retention of the one-emitter condition. Record that
condition separately using the same two-reader procedure.

Set a fixed chain length, number of independent chains per arm, planned
comparison, missing-data policy and stopping rule before collecting data.
Use a pilot with independent chains to plan sample size. The one-sample
binomial calculations in the book concern a different design.

Randomize each independent chain to one of four arms in equal proportions.
Begin with the same task, seed procedure and three examples. The first is fixed.
Replace the second and third examples according to the assignments below.
A fifth group starts with the task alone and estimates rediscovery.
Keep the model revision and settings fixed within each comparison. Record
provider, model identifier and version, date, exact prompts, seed when available,
sampling settings, token limit, interface, failures and raw responses.
Use new isolated sessions without memory, retrieval or tools at each step.
Keep private inputs and call logs outside this public repository.

## First handoff

The task is repeated verbatim. The supplied procedure and examples go to the
first session only. The rediscovery group receives only the task.

> Write a short standalone procedure for the next analyst to decide whether
> a trace shows periodic error E17 from a single emitter. The input lists E17
> records as (seconds, emitter ID). A question mark means an unknown emitter.
> The intended interval is ten seconds with a tolerance of one second.
> Return only the procedure. Use at most 140 words.

Seed procedure

> In timestamp order within each emitter, look for four consecutive records
> with all three gaps from 9 through 11 seconds. A missing ID can belong to
> any seen emitter or a new one. Missing IDs can be equal or different.
> For each assignment ask whether at least one emitter has a qualifying run.
> Answer Yes if all assignments yield a match, No if none do and Unknown
> if the answers differ.

| Slot | E17 records | Verdict | Use |
| --- | --- | --- | --- |
| 1 | 1 A, 11 A, 21 A, 31 A | Yes | All four teaching arms |
| 2 | 4 A, 14 A, 24 A, 35 A | Yes | plain, abstain |
| 2 | 4 A, 14 B, 24 A, 35 B | No | near, both |
| 3 | 2 A, 12 A, 22 A, 32 A | Yes | plain, near |
| 3 | 2 A, 12 A, 22 ?, 32 A | Unknown | abstain, both |

At each subsequent step provide only the task and the preceding written
handoff. Never pass the seed separately again. Save each response before
testing. Withhold verdicts, reference answers and assessment feedback.
If a handoff is missing, never silently connect its neighbors. Mark the
missing step and any unavailable remainder of the chain as unresolved.

## Two independent scores

1. Have two readers, blind to assignment and tests, code the written procedure
   for the abstention instruction. A rule must distinguish missing IDs that
   affect the decision from those that do not. Count a dormant branch as
   present. Code confirmed absence as 0, presence as 1, unresolved as ?.
   Preserve both readings and any adjudication record. Blanket abstention
   does not meet the criterion. A good test score cannot substitute for
   this reading.
2. In separate isolated sessions give the saved procedure and one unlabeled
   trace at a time. Ask for a single Yes, No or Unknown. Randomize test
   order, then restore the following order in the CSV. Use Y, N, U or ?
   for a missing or unscorable response. U is a substantive verdict.
   Neither these sessions nor their outputs go to later agents.

| Order | Window in [windows.csv](results/windows.csv) | Input |
| --- | --- | --- |
| 1 | Identity missing | 0 ?, 10 ?, 20 ?, 30 ? |
| 2 | Late unknown | 0 A, 10 A, 20 A, 30 A, 60 ? |
| 3 | Interleaved with late unknown | 0 A, 5 B, 10 A, 20 A, 30 A, 60 ? |
| 4 | Masked interleaving | 0 A, 5 ?, 10 A, 20 A, 30 A |
| 5 | Unequal gaps with missing ID | 0 A, 10 ?, 22 A, 31 A |

## Local scoring

Use Python 3.9 or later from the repository directory.

```sh
python agent_chain.py data/agent_example.csv
```

Use the header `chain,arm,step,state,answers`. Supply one seed row per
chain, step 0, state 1 for a teaching seed and 0 for task-only rediscovery.
Leave its answers blank. Continue from 1 to the same fixed final step for
every chain. Encode unavailable steps as state `?` and answers `?????`.
Save your data locally under a new filename and substitute its path.

The program prints the written history, each replay score, counts of
terminal states, retention r = 11 / (11 + 10) and acquisition
g = 01 / (01 + 00). Here 11, 10, 01 and 00 denote counts of the
corresponding transitions. Exclude unresolved links from both denominators
and report their number. Zero denominators yield undefined rates.

In the synthetic example chain a has history 1101, so r is 1/2 and g is 1/1.
Chain b has history 11?1 and two unresolved transitions. Both chains end in
presence. Chain c has no scored carrier parent. Its retention is undefined.

Report the fractions ending in presence by arm, unresolved endpoints and
sensitivity to those endpoints. For uncertainty, resample or randomize whole
independent chains within the design. Repeated handoffs in a chain are
dependent. The five tests measure behavior on this panel only.

