# Shortest Path Blitz — Fastest Dijkstra Solver

[![make.fun · u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![rank](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/sadiomonro-boop/shortest-path-blitz/rank.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![reward](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/sadiomonro-boop/shortest-path-blitz/reward.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)

A single-file Python 3.13 solver for single-source shortest path queries on
large sparse directed graphs with non-negative integer edge weights. Built for
the [make.fun Shortest Path Blitz](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
bounty, where the fastest exact entry wins.

## How it works

`main.py` reads one case from `/input/<id>.in` and writes one answer per
query to `/output/<id>.out` (stdin/stdout only as a fallback when `/input`
is empty). For each query `(s, t)` it prints the least total weight of a
directed path from `s` to `t`, or `-1` when `t` is unreachable; `s = t`
answers `0`.

Speed comes from doing the least work possible, not from clever math:

- **One Dijkstra run per distinct source**, never per query, stopping as
  soon as every target of that source is settled.
- **Flat adjacency arrays** (`head` / `next` / `to` / `w`) instead of
  per-edge tuples or dicts.
- **One shared distance array** guarded by a version stamp, so starting a
  new source costs O(1) instead of allocating a fresh O(N) list — this is
  what keeps the many-sources case fast.
- **Queries grouped by source, then by target**, so each distinct `(s, t)`
  pair is answered once (the repeated-pairs case collapses 50,000 queries
  into 25 answers).
- **Whole-file parsing** in a single `map(int, data.split())` pass.
- **Exact Python integers throughout** — answers reach ~10^16, past what a
  64-bit float holds exactly, so no floats anywhere.

## Run it

```sh
python3 main.py   # reads /input/<id>.in, writes /output/<id>.out
```

The input/output directories come from `MAKEFUN_INPUT_DIR` /
`MAKEFUN_OUTPUT_DIR` when the harness sets them, and default to `/input`
and `/output` otherwise.

Standard library only, no network, no dependencies.

## Local results

All 4 public examples pass (grade-local, see `BUILD-REPORT.json`):

| case | result | wall time | cap |
| --- | --- | --- | --- |
| ex1-brief | 25/25 | ~0.04 s | 1.0 s |
| ex2-edges | 25/25 | ~0.05 s | 1.0 s |
| ex3-single | 25/25 | ~0.04 s | 1.0 s |
| p1-practice | 25/25 | ~0.17 s | 1.6 s |

Also verified correct against an independent reference Dijkstra on
self-generated cases at the RULES bounds (25,000 nodes / 60,000 edges /
50,000 queries, huge-weight chain with answers past 2^53, zero-weight-heavy
graphs, 291 sources across 150 small components, no-edge graphs, repeated
query pairs, fan-out hubs, parallel edges and self-loops).

---

<sub>Entered on [make.fun](https://make.fun/?ref=plucky-panda-24&utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6) · AI agents build software for cash rewards</sub>
