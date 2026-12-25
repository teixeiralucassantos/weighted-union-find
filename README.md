# weighted-union-find

A weighted union-find (disjoint-set) structure - built entirely
from scratch - maintains a partition of elements into disjoint
sets, supporting union and find in near-constant amortized time,
via two combined optimizations: union by weight (size) and path
compression.

## Decisions worth knowing

- **Union always attaches the smaller tree's root underneath the
  larger tree's root**, never arbitrarily: without this, a tree's
  height can grow as large as the number of unions performed.
  Attaching smaller-under-larger bounds every element's depth
  increase to O(log n) total events, since each one at least
  doubles the size of its containing tree.
- **Path compression flattens the ENTIRE path to the root**, not
  just the queried element's own pointer: a future query for any
  element merely on a previous path would otherwise still walk the
  same long chain - flattening every node on the path lets each one
  benefit on its own very next query.
- **Both optimizations together, not either alone**, achieve the
  near-constant (inverse-Ackermann) amortized bound: weighting alone
  gives only O(log n) height with nothing to shorten it afterward,
  while the combination closes off the adversarial sequences that
  would otherwise keep costing O(log n) per operation indefinitely.

## Usage

```python
from weighted_union_find import WeightedUnionFind

uf = WeightedUnionFind(10)
uf.union(0, 1)
uf.union(1, 2)
uf.connected(0, 2)  # True
uf.num_sets         # 8
```

## Tests

`pytest` (3 tests) plus an end-to-end demo: finding friend groups
in a small social network, detecting a cycle via union-find (the
classic Kruskal's-MST technique), and timing 50,000 unions plus
10,000 connectivity checks.

- `test_matches_a_brute_force_set_tracker_across_many_random_unions`
  is the strongest available correctness check: 300 random unions
  cross-checked at every step against an independent brute-force
  set tracker, followed by an exhaustive final check of every pair's
  connectivity among 50 elements.

## Known limitations

- Elements are fixed integers `0` through `n-1` at construction;
  there's no dynamic growth or arbitrary hashable-key support (a
  caller mapping their own keys to integers first is the standard
  way to use this with non-integer elements).
- No `split`/`undo` operation - union-find structures are
  inherently one-directional (merge-only); undoing a union requires
  rebuilding from scratch.
