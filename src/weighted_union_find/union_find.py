"""A weighted union-find (disjoint-set) structure - built from
scratch - maintains a partition of elements into disjoint sets,
supporting "union" (merge two sets) and "find" (which set does this
element belong to) in near-constant amortized time, via two
independent optimizations: union by weight (size) and path
compression.

## Why union always attaches the root of the SMALLER tree underneath
the root of the LARGER tree, rather than attaching arbitrarily (say,
always making the first argument's root the new overall root)

The height of a tree built purely by repeated unions, with no
optimization at all, can grow as large as the number of union
operations performed (a long chain) - and find's cost is
proportional to that height. Always attaching the smaller tree
underneath the larger one guarantees that any element's distance to
its root can only increase when that element's own tree is the one
being attached *underneath* another, which happens to it at most
O(log n) times total (because each such event at least doubles the
size of the tree containing it) - this is what bounds every tree's
height by O(log n) and keeps `find` from degrading to the
chain-like worst case an unweighted union could produce.

## Why path compression makes every node ON the path from a
queried element to its root point DIRECTLY to the root, rather than
only updating the one node that was actually queried

A future `find` call for any element that was merely *on the path*
of a previous query (not the element originally queried) would
otherwise still have to walk the same long chain again - compressing
only the queried element's own pointer helps that one specific
element but leaves every intermediate node just as deep as before.
Flattening the *entire* path in one pass is what makes the
structure's amortized cost per operation approach O(1) (technically
the inverse Ackermann function, effectively constant for any
practical input size): once a path is compressed, every node that
was on it benefits from the flattening on its own next query, not
just the one element that triggered this particular find.

## Why combining BOTH optimizations (union by weight AND path
compression) together, rather than relying on either one alone, is
what achieves the near-constant amortized bound, instead of just an
O(log n) bound from weighting alone

Union by weight alone already guarantees O(log n) tree height, and
path compression alone already keeps paths from staying long once
compressed - but it's the specific *combination* that Tarjan's
analysis shows achieves the much tighter inverse-Ackermann bound: a
weighted-but-uncompressed tree can still cost O(log n) per find
indefinitely (since nothing shortens it after the fact), while the
combination means paths flattened by compression can never grow
long again in a way the weighting invariant would allow, closing
off exactly the adversarial sequences that would otherwise keep
costing O(log n) per operation forever.
"""

from __future__ import annotations

__all__ = ["WeightedUnionFind"]


class WeightedUnionFind:
    """A disjoint-set structure over `n` elements, numbered 0
    through n-1, initially each in its own singleton set."""

    def __init__(self, n):
        if n < 1:
            raise ValueError("n must be at least 1")
        self._parent = list(range(n))
        self._weight = [1] * n
        self._num_sets = n

    def find(self, element):
        """Returns the representative (root) of the set containing
        `element`, flattening the entire path to the root."""
        root = element
        while self._parent[root] != root:
            root = self._parent[root]

        # second pass: point every node on the path directly to the root
        current = element
        while self._parent[current] != root:
            next_node = self._parent[current]
            self._parent[current] = root
            current = next_node

        return root

    def union(self, a, b):
        """Merges the sets containing `a` and `b`. Returns True if
        they were in different sets (a merge happened), False if
        they were already in the same set."""
        root_a = self.find(a)
        root_b = self.find(b)
        if root_a == root_b:
            return False

        if self._weight[root_a] < self._weight[root_b]:
            root_a, root_b = root_b, root_a

        self._parent[root_b] = root_a
        self._weight[root_a] += self._weight[root_b]
        self._num_sets -= 1
        return True

    def connected(self, a, b):
        return self.find(a) == self.find(b)

    def set_size(self, element):
        return self._weight[self.find(element)]

    @property
    def num_sets(self):
        return self._num_sets
