# Futoshiki Blitz: Fastest Inequality Grid Solver

make.fun bounty entry. A Python 3.13 Futoshiki solver (`main.py`) that reads a
batch of puzzles from `/input/<id>.in` and writes the solved grids to
`/output/<id>.out` (falling back to stdin/stdout when run by hand).

Approach: bitmask candidate domains per cell, queue-driven constraint
propagation (singleton elimination across rows/columns plus inequality bound
trimming through empty cells), and depth-first search branching on the cell
with the fewest remaining values.

[![make.fun](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![rank](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/yipchiuwong/makefun-futoshiki/rank.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![reward](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/yipchiuwong/makefun-futoshiki/reward.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
