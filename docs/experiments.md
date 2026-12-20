# Experiments and limits

## What the simulation measures

[Raw output](../benchmarks/results.json) was produced with
`PYTHONPATH=../rift:../parallax:../strata python3 -m benchmarks.replay`.
Each world is a fully specified assignment consistent with the named rules.
Each question is evaluated separately. For each starting case the runner:

1. follows the recommended tests in every allowed world,
2. checks that each returned answer agrees with that world,
3. compares the largest path cost with the reported bound,
4. enumerates every fixed measurement subset and finds the least expensive
   subset that separates all pairs with opposite answers.

| Case and question | Worlds | Adaptive maximum | Fixed price |
|---|---:|---:|---:|
| Echo · archive | 12 | 3 | 5 |
| Echo · single | 12 | 0 | 0 |
| Echo · signal | 12 | 0 | 0 |
| Relay · arrive | 12 | 4 | 4 |
| Relay · backup | 12 | 2 | 2 |
| Relay · exposed | 12 | 1 | 1 |
| Twins · duplicate | 10 | 4 | 4 |
| Twins · sample | 10 | Impossible | Impossible |
| Twins · possible | 10 | 0 | 0 |

Only the archive question has a strict cost improvement. The other seven
solvable questions tie the fixed strategy. In the ninth, neither approach
can guarantee an answer. Prices and the three scenarios were explicitly
constructed for this demonstration. No savings on external workloads are inferred.

## Reproducible checks

- RIFT compares 300 generated cases against exhaustive truth tables. The seed
  is 4201 and the largest generated model contains six atoms. Another check
  counts assignments for simple ordered formulas with up to 160 atoms.
- PARALLAX compares every three-input Boolean function with explicit-world
  search, then executes its policy on all eight assignments. Costs are
  2, 1 and 3 in atom order.
- STRATA checks persistence, version binding, stale writes and branch isolation.
- ABYSS checks all 243 + 27 + 81 combinations of unknown, false and true
  measurements in the offline atlas. It verifies feasible point counts,
  witness polarity and the worst-case recurrence across all three questions
  in each case.
- Node tests exercise the embedded JavaScript through a small simulated DOM
  and replay a captured JSON export with the Python CLI. They do not measure
  rendering, touch interaction or screen-reader behavior.

## Interpretation

An irreducible core guarantees that no single member can be dropped from
that core without losing the deduction or contradiction. A different core can
be shorter. When a question is undecided, a nearest opposing pair minimizes
the number of different atom values. This is a logical comparison. It does
not estimate effects of real-world interventions.

A plan is optimal under deterministic binary tests and additive fixed costs.
The comparison excludes noise, unreliable sources, latency and resource
contention. The optional NEXUS price is a separate estimate denominated in
simulated US dollars. It is never added to measurement credits.
