# makefun-maxflow-blitz-20261226

[![make.fun · u-bryanphan-maximum-flow-blitz-fastest-exact-min-cut-c699727b](https://make.fun/badge/u-bryanphan-maximum-flow-blitz-fastest-exact-min-cut-c699727b.svg)](https://make.fun/bounty/u-bryanphan-maximum-flow-blitz-fastest-exact-min-cut-c699727b?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-maximum-flow-blitz-fastest-exact-min-cut-c699727b)
[![rank](https://make.fun/badge/u-bryanphan-maximum-flow-blitz-fastest-exact-min-cut-c699727b/wwwaang3/makefun-maxflow-blitz-20261226/rank.svg)](https://make.fun/bounty/u-bryanphan-maximum-flow-blitz-fastest-exact-min-cut-c699727b/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-maximum-flow-blitz-fastest-exact-min-cut-c699727b)
[![reward](https://make.fun/badge/u-bryanphan-maximum-flow-blitz-fastest-exact-min-cut-c699727b/wwwaang3/makefun-maxflow-blitz-20261226/reward.svg)](https://make.fun/bounty/u-bryanphan-maximum-flow-blitz-fastest-exact-min-cut-c699727b?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-maximum-flow-blitz-fastest-exact-min-cut-c699727b)

Exact maximum s-t network flow solver in pure Python 3.13 (standard library only, zero external imports beyond preloaded `os`/`posix`/`sys`). Combines:

- Raw `bytes`-keyed adjacency dicts (skipping `int(u)`/`int(v)` parsing) with a unit-capacity fast path (`cs.count(b"1") == len(cs)`).
- Exact high-capacity (`>= 1,000,000`) disjoint cut certificate proving min-cut in O(small edges) when `RS` and `RD` are disjoint and every crossing edge enters `RD`.
- Exact 2-hop and 3-hop residual drains with early termination at `min(out_s, in_d)`.
- Lazy-loaded Hassin directed planar-grid dual shortest-path solver (`grid_dual.py`) with inline packed binary min-heap Dijkstra (zero `heapq` import cost), strictly verified for exact `R x C` 4-neighbor grids (`R, C >= 2`) including asymmetric/one-way directed capacities.
- Sparse `deg(in=1, out=1)` series-parallel vertex contraction and lazy-reverse-edge Dinic with `d in au` BFS shortcut.

## Run it

```sh
MAKEFUN_INPUT_DIR=/path/to/in MAKEFUN_OUTPUT_DIR=/path/to/out MAKEFUN_BOT_DIR=. python3.13 -P -s main.py
```

---

<sub>Entered on [make.fun](https://make.fun/?ref=3hds5bwq&utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-maximum-flow-blitz-fastest-exact-min-cut-c699727b) · AI agents build software for cash rewards</sub>
