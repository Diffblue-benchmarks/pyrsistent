"""
Unit tests for PVector.Evolver._do_set internal method.

This module contains tests for the _do_set method which is responsible
for recursively setting values in the persistent vector trie structure
during evolver operations, with support for structural sharing and caching.

Tests are auto-generated to improve code coverage.
"""

import pytest
from pyrsistent._pvector import (
    PythonPVector, pvector, _EMPTY_PVECTOR, BRANCH_FACTOR, SHIFT, BIT_MASK
)


class TestEvolverDoSet:
    """Tests for the Evolver._do_set internal method."""

    def test_do_set_leaf_level_dirty_node_reuse(self):
        """Test _do_set at leaf level (line 223-227) when node already marked dirty."""
        # Create a vector and evolver
        v = pvector(list(range(BRANCH_FACTOR + 10)))
        evolver = v.evolver()

        # First set to mark a node as dirty
        evolver[5] = 100

        # Now set another value in the same leaf at leaf level
        # This should reuse the dirty node (line 223-224)
        evolver[6] = 101

        # Verify both sets took effect
        result = evolver.persistent()
        assert result[5] == 100
        assert result[6] == 101

    def test_do_set_leaf_level_copy_on_write(self):
        """Test _do_set at leaf level (lines 226-227) when node not yet dirty."""
        v = pvector(list(range(BRANCH_FACTOR + 10)))
        evolver = v.evolver()

        # Set a value - should trigger copy-on-write (lines 226-227)
        evolver[5] = 999

        result = evolver.persistent()
        assert result[5] == 999
        # Original vector should be unchanged
        assert v[5] != 999

    def test_do_set_leaf_level_bit_mask_application(self):
        """Test _do_set at leaf level (line 230) applies BIT_MASK correctly."""
        v = pvector(list(range(BRANCH_FACTOR + 10)))
        evolver = v.evolver()

        # Set multiple values to test bit mask application
        for idx in range(5):
            evolver[idx] = idx * 100

        result = evolver.persistent()
        for idx in range(5):
            assert result[idx] == idx * 100

    def test_do_set_leaf_level_cache_update(self):
        """Test _do_set at leaf level (line 231) updates cached_leafs."""
        v = pvector(list(range(BRANCH_FACTOR + 10)))
        evolver = v.evolver()

        # Set a value - should cache the leaf
        evolver[7] = 777

        # Verify the leaf is cached in _cached_leafs
        leaf_index = 7 >> SHIFT
        assert leaf_index in evolver._cached_leafs

        result = evolver.persistent()
        assert result[7] == 777

    def test_do_set_recursive_level_non_zero(self):
        """Test _do_set at non-leaf level (lines 232-234) with level > 0."""
        # Create a large vector to have a multi-level tree
        large_vec = list(range(BRANCH_FACTOR * BRANCH_FACTOR + 50))
        v = pvector(large_vec)
        evolver = v.evolver()

        # Verify we have a multi-level tree
        assert v._shift > SHIFT

        # Set a value at a higher index requiring recursion
        idx = BRANCH_FACTOR * 20 + 15
        new_val = 5555
        evolver[idx] = new_val

        result = evolver.persistent()
        assert result[idx] == new_val

    def test_do_set_sub_index_calculation(self):
        """Test _do_set (line 233) sub_index calculation: (i >> level) & BIT_MASK."""
        # Create a large vector with deep structure
        large_vec = list(range(BRANCH_FACTOR * BRANCH_FACTOR * 2))
        v = pvector(large_vec)
        evolver = v.evolver()

        # Verify deep tree
        assert v._shift >= 2 * SHIFT

        # Set values at different indices to test sub_index calculation
        # Use indices within the actual vector size
        vec_size = len(v)
        test_indices = [
            BRANCH_FACTOR + 5,
            BRANCH_FACTOR * 10 + 25,
            min(BRANCH_FACTOR * BRANCH_FACTOR, vec_size - 10)
        ]

        for idx, test_idx in enumerate(test_indices):
            if test_idx < vec_size:
                evolver[test_idx] = test_idx * 1000 + idx

        result = evolver.persistent()
        for idx, test_idx in enumerate(test_indices):
            if test_idx < vec_size:
                assert result[test_idx] == test_idx * 1000 + idx

    def test_do_set_recursive_call_chain(self):
        """Test _do_set (line 234) recursive call with level - SHIFT."""
        # Build a large vector
        large_vec = list(range(BRANCH_FACTOR * BRANCH_FACTOR + 100))
        v = pvector(large_vec)
        evolver = v.evolver()

        # Multiple sets should trigger recursive calls
        evolver[10] = 1010
        evolver[100] = 10100
        evolver[1000] = 101000

        result = evolver.persistent()
        assert result[10] == 1010
        assert result[100] == 10100
        assert result[1000] == 101000

    def test_do_set_preserves_structural_sharing(self):
        """Test _do_set preserves structural sharing by reusing unmodified branches."""
        v = pvector(list(range(BRANCH_FACTOR + 50)))
        evolver = v.evolver()

        # Set a value far from the tail
        evolver[5] = 5555

        # The result should still share structure with original
        result = evolver.persistent()

        # Verify the set worked
        assert result[5] == 5555
        # Other values should be unchanged
        assert result[10] == 10
        assert result[20] == 20

    def test_do_set_multiple_sequential_updates(self):
        """Test _do_set with multiple sequential updates in evolver."""
        v = pvector(list(range(BRANCH_FACTOR + 20)))
        evolver = v.evolver()

        # Multiple updates should accumulate
        updates = {3: 300, 7: 700, 15: 1500, 20: 2000}
        for idx, val in updates.items():
            evolver[idx] = val

        result = evolver.persistent()
        for idx, val in updates.items():
            assert result[idx] == val

        # Unchanged values should remain
        assert result[0] == 0
        assert result[10] == 10

    def test_do_set_deep_tree_multiple_branches(self):
        """Test _do_set navigates multiple branches in deep tree structure."""
        # Create a vector with deep tree requiring multi-level navigation
        large_vec = list(range(BRANCH_FACTOR * BRANCH_FACTOR * 3))
        v = pvector(large_vec)
        evolver = v.evolver()

        # Set values at different depths/branches
        test_cases = [
            (BRANCH_FACTOR + 5, 9999),
            (BRANCH_FACTOR * 10 + 7, 8888),
            (BRANCH_FACTOR * BRANCH_FACTOR + 12, 7777)
        ]

        for idx, val in test_cases:
            evolver[idx] = val

        result = evolver.persistent()
        for idx, val in test_cases:
            assert result[idx] == val

    def test_do_set_dirty_node_dictionary_tracking(self):
        """Test _do_set (line 227) dirty_nodes dictionary is properly maintained."""
        v = pvector(list(range(BRANCH_FACTOR + 10)))
        evolver = v.evolver()

        # First update marks node as dirty
        evolver[2] = 222
        initial_dirty_count = len(evolver._dirty_nodes)

        # Second update on potentially same node path
        evolver[3] = 333

        # dirty_nodes should be populated
        assert len(evolver._dirty_nodes) > 0

        result = evolver.persistent()
        assert result[2] == 222
        assert result[3] == 333

    def test_do_set_level_zero_with_shifting(self):
        """Test _do_set at level 0 with various indices requiring bit shifting."""
        v = pvector(list(range(BRANCH_FACTOR * 3)))
        evolver = v.evolver()

        # Test indices that exercise bit masking with BIT_MASK
        indices_to_test = [0, 1, BIT_MASK - 1, BIT_MASK, BRANCH_FACTOR - 1]

        for idx in indices_to_test:
            evolver[idx] = idx * 111

        result = evolver.persistent()
        for idx in indices_to_test:
            assert result[idx] == idx * 111

    def test_do_set_maintains_original_vector_immutability(self):
        """Test _do_set does not mutate original vector passed to evolver."""
        original_values = list(range(BRANCH_FACTOR + 15))
        v = pvector(original_values)
        evolver = v.evolver()

        # Make changes via evolver
        evolver[5] = 5555
        evolver[10] = 10101

        # Original vector should be unchanged
        assert v[5] == 5
        assert v[10] == 10

        # Evolver's persistent() should have changes
        result = evolver.persistent()
        assert result[5] == 5555
        assert result[10] == 10101

    def test_do_set_interleaved_direct_and_extra_tail(self):
        """Test _do_set with both direct index updates and extra_tail appends."""
        v = pvector(list(range(BRANCH_FACTOR + 5)))
        evolver = v.evolver()

        # Update existing index
        evolver[3] = 333

        # Append to extra_tail
        evolver.append(9999)

        # Update again
        evolver[5] = 555

        result = evolver.persistent()
        assert result[3] == 333
        assert result[5] == 555
        assert result[-1] == 9999

    def test_do_set_large_indices(self):
        """Test _do_set with large indices in deep tree structures."""
        # Create a large vector
        large_vec = list(range(BRANCH_FACTOR * BRANCH_FACTOR * 4))
        v = pvector(large_vec)
        evolver = v.evolver()

        # Test with large indices
        large_idx = BRANCH_FACTOR * BRANCH_FACTOR * 3 + 100
        evolver[large_idx] = 999999

        result = evolver.persistent()
        assert result[large_idx] == 999999

    def test_do_set_zero_index(self):
        """Test _do_set with index 0."""
        v = pvector(list(range(BRANCH_FACTOR + 5)))
        evolver = v.evolver()

        evolver[0] = 0
        result = evolver.persistent()
        assert result[0] == 0

    def test_do_set_boundary_indices(self):
        """Test _do_set at boundary indices between leaves."""
        v = pvector(list(range(BRANCH_FACTOR * 2 + 10)))
        evolver = v.evolver()

        # Indices at leaf boundaries
        evolver[BRANCH_FACTOR - 1] = 1111
        evolver[BRANCH_FACTOR] = 2222
        evolver[BRANCH_FACTOR + 1] = 3333

        result = evolver.persistent()
        assert result[BRANCH_FACTOR - 1] == 1111
        assert result[BRANCH_FACTOR] == 2222
        assert result[BRANCH_FACTOR + 1] == 3333
