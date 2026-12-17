# Futoshiki Blitz: Fastest Inequality Grid Solver

Bitmask-domain Futoshiki solver for the make.fun bounty
[Futoshiki Blitz](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989):
queue-driven propagation (singleton removal from rows/columns, inequality
bounds trimmed through empty cells via per-mask tables, hidden singles on
changed units only), then MRV search with degree tie-breaking and descending
value order. Pure Python 3.13 standard library; reads the batch from
`/input/<id>.in` and writes solved grids to `/output/<id>.out`.

![make.fun](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989.svg)
![rank](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/shincanx/futoshiki-1318b/rank.svg)
![reward](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/shincanx/futoshiki-1318b/reward.svg)
