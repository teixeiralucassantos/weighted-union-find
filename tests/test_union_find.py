import random

import pytest

from weighted_union_find import WeightedUnionFind


def _brute_find_set_index(sets, element):
    for i, s in enumerate(sets):
        if element in s:
            return i
    raise ValueError("element not found")


class TestWeightedUnionFind:
    def test_basic_union_find_connected(self):
        uf = WeightedUnionFind(10)
        assert uf.num_sets == 10
        assert uf.union(0, 1) is True
        assert uf.union(0, 1) is False
        assert uf.connected(0, 1)
        assert not uf.connected(0, 2)

        uf.union(1, 2)
        assert uf.connected(0, 2)
        assert uf.num_sets == 8
        assert uf.set_size(0) == 3

    def test_matches_a_brute_force_set_tracker_across_many_random_unions(self):
        """The strongest available correctness check: 300 random
        union operations over 50 elements, cross-checked at every
        step against an independent brute-force tracker that
        maintains explicit sets and recomputes membership from
        scratch, followed by an exhaustive final cross-check of
        every pair's connectivity."""
        random.seed(29)
        n = 50
        uf = WeightedUnionFind(n)
        brute_sets = [{i} for i in range(n)]

        for _ in range(300):
            a = random.randint(0, n - 1)
            b = random.randint(0, n - 1)

            idx_a = _brute_find_set_index(brute_sets, a)
            idx_b = _brute_find_set_index(brute_sets, b)
            already_connected = idx_a == idx_b

            merge_happened = uf.union(a, b)
            assert merge_happened != already_connected

            if not already_connected:
                merged = brute_sets[idx_a] | brute_sets[idx_b]
                brute_sets = [s for i, s in enumerate(brute_sets) if i not in (idx_a, idx_b)]
                brute_sets.append(merged)

        for a in range(n):
            for b in range(n):
                idx_a = _brute_find_set_index(brute_sets, a)
                idx_b = _brute_find_set_index(brute_sets, b)
                assert uf.connected(a, b) == (idx_a == idx_b), (a, b)

        assert uf.num_sets == len(brute_sets)
        for s in brute_sets:
            rep = next(iter(s))
            assert uf.set_size(rep) == len(s)

    def test_invalid_n_raises(self):
        with pytest.raises(ValueError):
            WeightedUnionFind(0)
        with pytest.raises(ValueError):
            WeightedUnionFind(-5)
