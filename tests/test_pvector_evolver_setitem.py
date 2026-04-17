"""
Unit tests for PVector.Evolver.__setitem__ method.

This module contains tests for the __setitem__ method which handles setting
values in persistent vectors through the evolver interface, including support
for negative indices, cached leafs, tail optimization, and extra tail management.

Tests are auto-generated to improve code coverage.
"""

import pytest
from pyrsistent._pvector import (
    PythonPVector, pvector, _EMPTY_PVECTOR, BRANCH_FACTOR, SHIFT, BIT_MASK
)


class TestEvolverSetitem:
    """Tests for the Evolver.__setitem__ method."""

    def test_setitem_negative_index_small_vector(self):
        """Test __setitem__ with negative index on small vector (line 201)."""
        v = pvector([1, 2, 3, 4, 5])
        evolver = v.evolver()

        # Set using negative index - should convert to positive
        evolver[-1] = 99
        evolver[-2] = 88

        result = evolver.persistent()
        assert result[-1] == 99
        assert result[-2] == 88
        assert list(result) == [1, 2, 3, 88, 99]

    def test_setitem_negative_index_with_extra_tail(self):
        """Test __setitem__ with negative index when extra_tail exists (line 201)."""
        v = pvector([1, 2, 3, 4, 5])
        evolver = v.evolver()

        # Append to create extra_tail
        evolver.append(6)
        evolver.append(7)

        # Now use negative index - should reference extra_tail elements
        evolver[-1] = 999
        evolver[-2] = 888

        result = evolver.persistent()
        assert list(result) == [1, 2, 3, 4, 5, 888, 999]

    def test_setitem_negative_index_converts_correctly(self):
        """Test __setitem__ correctly converts negative indices (line 201)."""
        v = pvector(list(range(10)))
        evolver = v.evolver()

        # -3 should be position 7 (10 - 3)
        evolver[-3] = 777

        result = evolver.persistent()
        assert result[7] == 777
        assert result[-3] == 777

    def test_setitem_not_in_cache_use_do_set(self):
        """Test __setitem__ uses _do_set when not cached (line 214)."""
        # Create a large vector so we have multi-level tree
        v = pvector(list(range(BRANCH_FACTOR * 2)))
        evolver = v.evolver()

        # Set an index that is not in tail and not cached
        # This should call _do_set
        target_idx = 10
        evolver[target_idx] = 9999

        result = evolver.persistent()
        assert result[target_idx] == 9999

    def test_setitem_not_in_cache_non_tail_index(self):
        """Test __setitem__ paths through _do_set for non-tail indices (line 214)."""
        v = pvector(list(range(BRANCH_FACTOR + 50)))
        evolver = v.evolver()

        # Set multiple indices not in tail to exercise _do_set
        for idx in [5, 15, 25]:
            evolver[idx] = idx * 100

        result = evolver.persistent()
        assert result[5] == 500
        assert result[15] == 1500
        assert result[25] == 2500

    def test_setitem_extra_tail_modification(self):
        """Test __setitem__ modifies extra_tail elements (line 216)."""
        v = pvector([1, 2, 3])
        evolver = v.evolver()

        # Add elements to extra_tail
        evolver.append(4)
        evolver.append(5)
        evolver.append(6)

        # Modify elements in extra_tail
        evolver[3] = 44
        evolver[4] = 55
        evolver[5] = 66

        result = evolver.persistent()
        assert list(result) == [1, 2, 3, 44, 55, 66]

    def test_setitem_extra_tail_negative_index(self):
        """Test __setitem__ with negative indices in extra_tail region (line 201, 216)."""
        v = pvector([1, 2, 3])
        evolver = v.evolver()

        # Add to extra_tail
        evolver.append(4)
        evolver.append(5)

        # Modify using negative indices
        evolver[-1] = 99
        evolver[-2] = 88

        result = evolver.persistent()
        assert list(result) == [1, 2, 3, 88, 99]

    def test_setitem_index_out_of_bounds_below_zero(self):
        """Test __setitem__ raises IndexError for out of bounds negative (line 220)."""
        v = pvector([1, 2, 3])
        evolver = v.evolver()

        # Index too negative should raise IndexError
        with pytest.raises(IndexError):
            evolver[-100] = 999

    def test_setitem_index_out_of_bounds_too_large(self):
        """Test __setitem__ raises IndexError for index beyond length (line 220)."""
        v = pvector([1, 2, 3])
        evolver = v.evolver()

        # Index way beyond end should raise IndexError
        with pytest.raises(IndexError):
            evolver[10] = 999

    def test_setitem_index_out_of_bounds_with_extra_tail(self):
        """Test __setitem__ IndexError with extra_tail present (line 220)."""
        v = pvector([1, 2, 3])
        evolver = v.evolver()

        # Add some extra tail
        evolver.append(4)
        evolver.append(5)

        # Try to access way beyond
        with pytest.raises(IndexError):
            evolver[100] = 999

    def test_setitem_append_at_boundary(self):
        """Test __setitem__ appends when index equals length (line 217-218)."""
        v = pvector([1, 2, 3])
        evolver = v.evolver()

        # Set at exactly the end position - should append
        evolver[3] = 4

        result = evolver.persistent()
        assert list(result) == [1, 2, 3, 4]

    def test_setitem_append_at_boundary_with_extra_tail(self):
        """Test __setitem__ appends beyond extra_tail boundary (line 217-218)."""
        v = pvector([1, 2, 3])
        evolver = v.evolver()

        # Add to extra_tail
        evolver.append(4)
        evolver.append(5)

        # Set at the new end
        evolver[5] = 6

        result = evolver.persistent()
        assert list(result) == [1, 2, 3, 4, 5, 6]

    def test_setitem_gap_between_extra_tail_and_new_index(self):
        """Test __setitem__ raises IndexError when skipping indices (line 220)."""
        v = pvector([1, 2, 3])
        evolver = v.evolver()

        # Add to extra_tail
        evolver.append(4)

        # Try to set at index 6 when length is only 5 - should fail
        with pytest.raises(IndexError):
            evolver[6] = 999

    def test_setitem_sequence_of_operations(self):
        """Test __setitem__ with mixed operations (negative, positive, append)."""
        v = pvector([10, 20, 30])
        evolver = v.evolver()

        # Positive index
        evolver[0] = 100

        # Negative index
        evolver[-1] = 300

        # Append
        evolver[3] = 40

        # In extra_tail
        evolver[3] = 400

        # Another append
        evolver[4] = 50

        result = evolver.persistent()
        assert list(result) == [100, 20, 300, 400, 50]

    def test_setitem_large_vector_non_tail(self):
        """Test __setitem__ on large vector accessing non-tail node (line 214)."""
        # Create a vector larger than one branch level
        large_vec = list(range(BRANCH_FACTOR * 3))
        v = pvector(large_vec)
        evolver = v.evolver()

        # Modify something in the non-tail part
        idx = BRANCH_FACTOR + 5
        evolver[idx] = 8888

        result = evolver.persistent()
        assert result[idx] == 8888
        assert v[idx] == BRANCH_FACTOR + 5  # Original unchanged

    def test_setitem_preserves_immutability(self):
        """Test __setitem__ doesn't modify original vector."""
        v = pvector([1, 2, 3, 4, 5])
        original_values = list(v)
        evolver = v.evolver()

        # Modify multiple indices
        evolver[0] = 100
        evolver[-1] = 500
        evolver.append(6)

        # Original should be unchanged
        assert list(v) == original_values

        result = evolver.persistent()
        assert list(result) == [100, 2, 3, 4, 500, 6]

    def test_setitem_non_integral_index_raises(self):
        """Test __setitem__ with non-integral index raises TypeError (line 197-198)."""
        v = pvector([1, 2, 3])
        evolver = v.evolver()

        with pytest.raises(TypeError):
            evolver["string"] = 999

        with pytest.raises(TypeError):
            evolver[1.5] = 999

        with pytest.raises(TypeError):
            evolver[None] = 999

    def test_setitem_zero_based_indexing(self):
        """Test __setitem__ respects zero-based indexing."""
        v = pvector([10, 20, 30])
        evolver = v.evolver()

        evolver[0] = 11
        evolver[1] = 21
        evolver[2] = 31

        result = evolver.persistent()
        assert list(result) == [11, 21, 31]

    def test_setitem_multiple_negative_indices(self):
        """Test __setitem__ with various negative indices on large vector."""
        v = pvector(list(range(20)))
        evolver = v.evolver()

        # Set multiple positions via negative index
        evolver[-1] = 999
        evolver[-5] = 555
        evolver[-10] = 111

        result = evolver.persistent()
        assert result[-1] == 999
        assert result[-5] == 555
        assert result[-10] == 111
