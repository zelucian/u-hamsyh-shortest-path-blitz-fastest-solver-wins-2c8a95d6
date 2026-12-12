# Shortest Path Blitz

[![Bounty](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![Rank](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/zelucian/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/rank.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![Reward](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/zelucian/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/reward.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)

Exact shortest paths for up to 50,000 queries on a directed graph with
nonnegative weights up to 10^12 (distances can exceed 2^53), in pure
Python 3.13 standard library. The grader mode reads the single
`/input/<id>.in` file and writes `/output/<id>.out`; `argv[1]`/`argv[2]`
override the paths for local testing.

## Algorithm

- **Parse once, in C where possible:** the whole file is read as bytes
  and converted with `list(map(int, data.split()))`, then walked with a
  single index pointer — no per-line Python work.
- **Adjacency list** of `(v, w)` tuples, sized `n + 1` so both 0-based
  and 1-based node ids work unchanged. Self-loops are dropped (they can
  never shorten a nonnegative path); parallel edges and zero weights
  are kept and handled naturally by Dijkstra.
- **Queries grouped by source**, so each distinct source pays for one
  Dijkstra run no matter how many queries share it. `s == t` answers 0
  immediately; unreachable targets stay at the pre-filled `-1`.
- **Dijkstra with `heapq` and early stop:** a run ends as soon as every
  distinct target of its group is settled (a single-target group checks
  one node id, larger groups track a remaining-target set).
- **Stamped scratch arrays:** `dist`/`stamp` are allocated once and
  reused across sources (`stamp[v] == mark` means `dist[v]` belongs to
  the current run). Many sources with small reachable regions therefore
  never pay an O(N) array allocation per source, and no dict hashing is
  paid per relaxation.
- **No-edge fast path:** with `m == 0`, adjacency/grouping/Dijkstra are
  skipped entirely; only `s == t` queries answer 0, the rest `-1`.
- Output is one `"\n".join(map(str, ans))` write; the output directory
  is created if needed. Memory is O(N + M + Q).

## Validation

- Kit examples (`ex1-brief`, `ex2-edges`, `ex3-single`, `p1-practice`)
  via argv mode: all byte-identical to the reference outputs.
- 500 randomized small/medium graphs checked against a Bellman-Ford
  brute force, including zero weights, parallel edges, self-loops,
  unreachable targets, repeated queries, `s == t`, weights at 10^12,
  and 1-based node ids: all exact.
- Benchmarks at the spec ceiling (N=25000, M=60000, Q=50000): one
  source with 50k queries, ~20k sources over disjoint 8-node blocks, a
  single point-to-point query, and the no-edge case. The authoring VM
  was heavily CPU-contended during measurement (even the 10-byte
  `ex3-single` example took ~0.19 s of mostly interpreter startup), so
  absolute times there are not representative of the grader; the
  workload shapes all complete with the parse step, not Dijkstra, as
  the dominant cost.

## Self-judge notes (3 rounds)

**Round 1 — correctness edges.** Audited zero weights (Dijkstra is
valid for nonnegative weights, including 0), parallel edges,
self-loops (dropping them is safe), repeated queries, `s == t`,
distances beyond 2^53 (Python ints are exact), unreachable targets,
and node-id base (the `n + 1` adjacency makes 0- and 1-based ids both
work). Found and fixed a real budget bug: the empty-input guard called
`data.split()`, splitting the entire input a second time before the
real parse. Also added the `m == 0` fast path for the no-edge test
category. Verdict after fixes: examples and randomized brute-force
checks pass.

**Round 2 — parse/heap speed.** Compared parse strategies
(`map(int, data.split())` is the fastest stdlib option; slice-zip
adjacency/grouping loops were not reliably faster) and Dijkstra
distance storage. The original two-variant design (flat list for few
sources, dict for many) had a blow-up risk: many sources each reaching
much of the graph would pay dict hashing on every relaxation.
Replaced both variants with the single stamped-array Dijkstra, which
is list-fast per relaxation and allocation-free per source, then
re-ran the full validation (examples + 500 randomized cases + ceiling
benchmarks). Verdict: keep.

**Round 3 — memory and bidirectional search.** Considered
bidirectional Dijkstra for single-query groups and rejected it:
building the reverse graph doubles adjacency memory and build time on
every test, and the spec's reach bound constrains forward reachability
only — a zero-weight reverse flood could explore far more than the
forward run it was meant to shortcut, while one forward Dijkstra over
60k edges is already small next to parsing. Parallel-edge
deduplication was likewise rejected (dedup bookkeeping costs more than
the relaxations it saves). Final memory O(N + M + Q). Verdict: ship.
