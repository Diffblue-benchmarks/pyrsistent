"""Tests for pyrsistent PVector (persistent vector) implementation."""
import os
import pickle
import pytest

# Force using the Python implementation for testing
os.environ['PYRSISTENT_NO_C_EXTENSION'] = '1'

from pyrsistent._pvector import (
    _bitcount,
    compare_pvector,
    _index_or_slice,
    PythonPVector,
    python_pvector,
    v,
    _EMPTY_PVECTOR,
)


class TestBitcount:
    """Tests for _bitcount helper function."""

    def test_bitcount_zero(self):
        """Test bitcount of 0."""
        assert _bitcount(0) == 0

    def test_bitcount_one(self):
        """Test bitcount of 1."""
        assert _bitcount(1) == 1

    def test_bitcount_powers_of_two(self):
        """Test bitcount of powers of 2."""
        assert _bitcount(2) == 1
        assert _bitcount(4) == 1
        assert _bitcount(8) == 1
        assert _bitcount(16) == 1

    def test_bitcount_multiple_bits(self):
        """Test bitcount of numbers with multiple bits set."""
        assert _bitcount(3) == 2
        assert _bitcount(7) == 3
        assert _bitcount(15) == 4
        assert _bitcount(31) == 5


class TestComparePvector:
    """Tests for compare_pvector helper function."""

    def test_compare_equal(self):
        """Test comparing equal vectors."""
        v1 = python_pvector([1, 2, 3])
        v2 = python_pvector([1, 2, 3])
        import operator
        assert compare_pvector(v1, v2, operator.eq) is True

    def test_compare_less_than(self):
        """Test comparing with less than."""
        v1 = python_pvector([1, 2])
        v2 = python_pvector([1, 3])
        import operator
        assert compare_pvector(v1, v2, operator.lt) is True

    def test_compare_with_list(self):
        """Test comparing with a regular list."""
        v1 = python_pvector([1, 2, 3])
        import operator
        assert compare_pvector(v1, [1, 2, 3], operator.eq) is True


class TestIndexOrSlice:
    """Tests for _index_or_slice helper function."""

    def test_index_when_stop_is_none(self):
        """Test that index is returned when stop is None."""
        assert _index_or_slice(5, None) == 5

    def test_slice_when_stop_is_provided(self):
        """Test that a slice is returned when stop is provided."""
        result = _index_or_slice(2, 5)
        assert isinstance(result, slice)
        assert result.start == 2
        assert result.stop == 5


class TestPythonPVectorConstruction:
    """Tests for PythonPVector construction."""

    def test_empty_pvector(self):
        """Test creating an empty pvector."""
        vec = python_pvector([])
        assert len(vec) == 0

    def test_pvector_with_elements(self):
        """Test creating a pvector with elements."""
        vec = python_pvector([1, 2, 3])
        assert len(vec) == 3

    def test_v_factory_function(self):
        """Test the v() factory function."""
        vec = v(1, 2, 3)
        assert len(vec) == 3
        assert vec[0] == 1
        assert vec[1] == 2
        assert vec[2] == 3

    def test_v_empty(self):
        """Test the v() factory function with no args."""
        vec = v()
        assert len(vec) == 0


class TestPythonPVectorLen:
    """Tests for PythonPVector.__len__ method."""

    def test_len_empty(self):
        """Test length of empty vector."""
        vec = python_pvector([])
        assert len(vec) == 0

    def test_len_with_elements(self):
        """Test length with elements."""
        vec = python_pvector([1, 2, 3, 4, 5])
        assert len(vec) == 5


class TestPythonPVectorGetitem:
    """Tests for PythonPVector.__getitem__ method."""

    def test_getitem_positive_index(self):
        """Test getting item with positive index."""
        vec = python_pvector([1, 2, 3])
        assert vec[0] == 1
        assert vec[1] == 2
        assert vec[2] == 3

    def test_getitem_negative_index(self):
        """Test getting item with negative index."""
        vec = python_pvector([1, 2, 3])
        assert vec[-1] == 3
        assert vec[-2] == 2
        assert vec[-3] == 1

    def test_getitem_slice_all(self):
        """Test slicing entire vector."""
        vec = python_pvector([1, 2, 3])
        result = vec[:]
        assert result is vec

    def test_getitem_slice_partial(self):
        """Test slicing part of vector."""
        vec = python_pvector([1, 2, 3, 4, 5])
        result = vec[1:4]
        assert list(result) == [2, 3, 4]

    def test_getitem_out_of_range(self):
        """Test getting item out of range."""
        vec = python_pvector([1, 2, 3])
        with pytest.raises(IndexError):
            vec[10]


class TestPythonPVectorAdd:
    """Tests for PythonPVector.__add__ method."""

    def test_add_vectors(self):
        """Test adding two vectors."""
        v1 = python_pvector([1, 2])
        v2 = python_pvector([3, 4])
        result = v1 + v2
        assert list(result) == [1, 2, 3, 4]

    def test_add_list(self):
        """Test adding a list to a vector."""
        vec = python_pvector([1, 2])
        result = vec + [3, 4]
        assert list(result) == [1, 2, 3, 4]


class TestPythonPVectorRepr:
    """Tests for PythonPVector.__repr__ and __str__ methods."""

    def test_repr_empty(self):
        """Test repr of empty vector."""
        vec = python_pvector([])
        assert repr(vec) == "pvector([])"

    def test_repr_with_elements(self):
        """Test repr of vector with elements."""
        vec = python_pvector([1, 2, 3])
        assert repr(vec) == "pvector([1, 2, 3])"

    def test_str_equals_repr(self):
        """Test str equals repr."""
        vec = python_pvector([1, 2, 3])
        assert str(vec) == repr(vec)


class TestPythonPVectorIter:
    """Tests for PythonPVector.__iter__ method."""

    def test_iter_empty(self):
        """Test iterating empty vector."""
        vec = python_pvector([])
        assert list(vec) == []

    def test_iter_with_elements(self):
        """Test iterating vector with elements."""
        vec = python_pvector([1, 2, 3])
        assert list(vec) == [1, 2, 3]


class TestPythonPVectorEquality:
    """Tests for PythonPVector equality methods."""

    def test_eq_same_vector(self):
        """Test equality with same vector."""
        vec = python_pvector([1, 2, 3])
        assert vec == vec

    def test_eq_equal_vectors(self):
        """Test equality of equivalent vectors."""
        v1 = python_pvector([1, 2, 3])
        v2 = python_pvector([1, 2, 3])
        assert v1 == v2

    def test_ne_different_vectors(self):
        """Test inequality of different vectors."""
        v1 = python_pvector([1, 2, 3])
        v2 = python_pvector([1, 2, 4])
        assert v1 != v2

    def test_eq_with_list(self):
        """Test equality with a list."""
        vec = python_pvector([1, 2, 3])
        assert vec == [1, 2, 3]


class TestPythonPVectorComparison:
    """Tests for PythonPVector comparison methods."""

    def test_gt_vectors(self):
        """Test greater than comparison."""
        v1 = python_pvector([1, 2, 4])
        v2 = python_pvector([1, 2, 3])
        assert v1 > v2

    def test_lt_vectors(self):
        """Test less than comparison."""
        v1 = python_pvector([1, 2, 3])
        v2 = python_pvector([1, 2, 4])
        assert v1 < v2

    def test_ge_vectors(self):
        """Test greater than or equal comparison."""
        v1 = python_pvector([1, 2, 3])
        v2 = python_pvector([1, 2, 3])
        assert v1 >= v2
        v3 = python_pvector([1, 2, 4])
        assert v3 >= v1

    def test_le_vectors(self):
        """Test less than or equal comparison."""
        v1 = python_pvector([1, 2, 3])
        v2 = python_pvector([1, 2, 3])
        assert v1 <= v2
        v3 = python_pvector([1, 2, 2])
        assert v3 <= v1


class TestPythonPVectorMul:
    """Tests for PythonPVector.__mul__ method."""

    def test_mul_by_zero(self):
        """Test multiplying by zero returns empty vector."""
        vec = python_pvector([1, 2, 3])
        result = vec * 0
        assert len(result) == 0

    def test_mul_by_negative(self):
        """Test multiplying by negative returns empty vector."""
        vec = python_pvector([1, 2, 3])
        result = vec * -1
        assert len(result) == 0

    def test_mul_by_one(self):
        """Test multiplying by one returns same vector."""
        vec = python_pvector([1, 2, 3])
        result = vec * 1
        assert result is vec

    def test_mul_by_positive(self):
        """Test multiplying by positive number."""
        vec = python_pvector([1, 2])
        result = vec * 3
        assert list(result) == [1, 2, 1, 2, 1, 2]

    def test_rmul(self):
        """Test right multiplication."""
        vec = python_pvector([1, 2])
        result = 2 * vec
        assert list(result) == [1, 2, 1, 2]

    def test_mul_empty_vector(self):
        """Test multiplying empty vector."""
        vec = python_pvector([])
        result = vec * 5
        assert len(result) == 0


class TestPythonPVectorTolist:
    """Tests for PythonPVector.tolist method."""

    def test_tolist_empty(self):
        """Test tolist of empty vector."""
        vec = python_pvector([])
        assert vec.tolist() == []

    def test_tolist_with_elements(self):
        """Test tolist with elements."""
        vec = python_pvector([1, 2, 3])
        assert vec.tolist() == [1, 2, 3]


class TestPythonPVectorTotuple:
    """Tests for PythonPVector._totuple method."""

    def test_totuple_empty(self):
        """Test _totuple of empty vector."""
        vec = python_pvector([])
        assert vec._totuple() == ()

    def test_totuple_with_elements(self):
        """Test _totuple with elements."""
        vec = python_pvector([1, 2, 3])
        assert vec._totuple() == (1, 2, 3)


class TestPythonPVectorHash:
    """Tests for PythonPVector.__hash__ method."""

    def test_hash_equal_vectors(self):
        """Test that equal vectors have equal hashes."""
        v1 = python_pvector([1, 2, 3])
        v2 = python_pvector([1, 2, 3])
        assert hash(v1) == hash(v2)

    def test_hash_usable_as_dict_key(self):
        """Test PVector can be used as dictionary key."""
        vec = python_pvector([1, 2, 3])
        d = {vec: "value"}
        assert d[python_pvector([1, 2, 3])] == "value"


class TestPythonPVectorTransform:
    """Tests for PythonPVector.transform method."""

    def test_transform_simple(self):
        """Test simple transform."""
        vec = python_pvector([1, 2, 3])
        result = vec.transform([1], lambda x: x * 10)
        assert list(result) == [1, 20, 3]


class TestPythonPVectorReduce:
    """Tests for PythonPVector.__reduce__ method (pickling)."""

    def test_pickle_roundtrip(self):
        """Test pickling and unpickling a vector."""
        vec = python_pvector([1, 2, 3])
        pickled = pickle.dumps(vec)
        unpickled = pickle.loads(pickled)
        assert list(unpickled) == [1, 2, 3]


class TestPythonPVectorMset:
    """Tests for PythonPVector.mset method."""

    def test_mset_single(self):
        """Test mset with single key-value pair."""
        vec = python_pvector([1, 2, 3])
        result = vec.mset(1, 20)
        assert list(result) == [1, 20, 3]

    def test_mset_multiple(self):
        """Test mset with multiple key-value pairs."""
        vec = python_pvector([1, 2, 3])
        result = vec.mset(0, 10, 2, 30)
        assert list(result) == [10, 2, 30]

    def test_mset_odd_args_raises(self):
        """Test mset with odd number of args raises TypeError."""
        vec = python_pvector([1, 2, 3])
        with pytest.raises(TypeError):
            vec.mset(0, 10, 2)


class TestPythonPVectorEvolver:
    """Tests for PythonPVector.Evolver class."""

    def test_evolver_creation(self):
        """Test creating an evolver."""
        vec = python_pvector([1, 2, 3])
        evolver = vec.evolver()
        assert len(evolver) == 3

    def test_evolver_getitem(self):
        """Test evolver getitem."""
        vec = python_pvector([1, 2, 3])
        evolver = vec.evolver()
        assert evolver[0] == 1
        assert evolver[1] == 2
        assert evolver[2] == 3

    def test_evolver_getitem_negative(self):
        """Test evolver getitem with negative index."""
        vec = python_pvector([1, 2, 3])
        evolver = vec.evolver()
        assert evolver[-1] == 3

    def test_evolver_getitem_invalid_type(self):
        """Test evolver getitem with invalid type."""
        vec = python_pvector([1, 2, 3])
        evolver = vec.evolver()
        with pytest.raises(TypeError):
            evolver["invalid"]

    def test_evolver_append(self):
        """Test evolver append."""
        vec = python_pvector([1, 2, 3])
        evolver = vec.evolver()
        evolver.append(4)
        assert len(evolver) == 4
        assert evolver[3] == 4

    def test_evolver_extend(self):
        """Test evolver extend."""
        vec = python_pvector([1, 2, 3])
        evolver = vec.evolver()
        evolver.extend([4, 5])
        assert len(evolver) == 5

    def test_evolver_set(self):
        """Test evolver set."""
        vec = python_pvector([1, 2, 3])
        evolver = vec.evolver()
        evolver.set(1, 20)
        assert evolver[1] == 20

    def test_evolver_setitem(self):
        """Test evolver setitem."""
        vec = python_pvector([1, 2, 3])
        evolver = vec.evolver()
        evolver[1] = 20
        assert evolver[1] == 20

    def test_evolver_setitem_negative(self):
        """Test evolver setitem with negative index."""
        vec = python_pvector([1, 2, 3])
        evolver = vec.evolver()
        evolver[-1] = 30
        assert evolver[2] == 30

    def test_evolver_setitem_append(self):
        """Test evolver setitem at end appends."""
        vec = python_pvector([1, 2, 3])
        evolver = vec.evolver()
        evolver[3] = 4
        assert len(evolver) == 4
        assert evolver[3] == 4

    def test_evolver_setitem_out_of_range(self):
        """Test evolver setitem out of range."""
        vec = python_pvector([1, 2, 3])
        evolver = vec.evolver()
        with pytest.raises(IndexError):
            evolver[10] = 100

    def test_evolver_setitem_invalid_type(self):
        """Test evolver setitem with invalid type."""
        vec = python_pvector([1, 2, 3])
        evolver = vec.evolver()
        with pytest.raises(TypeError):
            evolver["invalid"] = 1

    def test_evolver_delete(self):
        """Test evolver delete."""
        vec = python_pvector([1, 2, 3])
        evolver = vec.evolver()
        evolver.delete(1)
        result = evolver.persistent()
        assert list(result) == [1, 3]

    def test_evolver_delitem(self):
        """Test evolver delitem."""
        vec = python_pvector([1, 2, 3])
        evolver = vec.evolver()
        del evolver[1]
        result = evolver.persistent()
        assert list(result) == [1, 3]

    def test_evolver_persistent(self):
        """Test evolver persistent."""
        vec = python_pvector([1, 2, 3])
        evolver = vec.evolver()
        evolver[1] = 20
        result = evolver.persistent()
        assert list(result) == [1, 20, 3]

    def test_evolver_persistent_unchanged(self):
        """Test evolver persistent when unchanged returns original."""
        vec = python_pvector([1, 2, 3])
        evolver = vec.evolver()
        result = evolver.persistent()
        assert result is vec

    def test_evolver_is_dirty(self):
        """Test evolver is_dirty."""
        vec = python_pvector([1, 2, 3])
        evolver = vec.evolver()
        assert not evolver.is_dirty()
        evolver.append(4)
        assert evolver.is_dirty()

    def test_evolver_getitem_from_extra_tail(self):
        """Test evolver getitem from extra tail."""
        vec = python_pvector([1, 2, 3])
        evolver = vec.evolver()
        evolver.append(4)
        evolver.append(5)
        assert evolver[3] == 4
        assert evolver[4] == 5

    def test_evolver_setitem_in_extra_tail(self):
        """Test evolver setitem in extra tail."""
        vec = python_pvector([1, 2, 3])
        evolver = vec.evolver()
        evolver.append(4)
        evolver[3] = 40
        assert evolver[3] == 40


class TestPythonPVectorSet:
    """Tests for PythonPVector.set method."""

    def test_set_value(self):
        """Test setting a value."""
        vec = python_pvector([1, 2, 3])
        result = vec.set(1, 20)
        assert list(result) == [1, 20, 3]

    def test_set_negative_index(self):
        """Test setting with negative index."""
        vec = python_pvector([1, 2, 3])
        result = vec.set(-1, 30)
        assert list(result) == [1, 2, 30]

    def test_set_at_end_appends(self):
        """Test setting at end appends."""
        vec = python_pvector([1, 2, 3])
        result = vec.set(3, 4)
        assert list(result) == [1, 2, 3, 4]

    def test_set_invalid_type(self):
        """Test set with invalid type raises TypeError."""
        vec = python_pvector([1, 2, 3])
        with pytest.raises(TypeError):
            vec.set("invalid", 1)

    def test_set_out_of_range(self):
        """Test set out of range raises IndexError."""
        vec = python_pvector([1, 2, 3])
        with pytest.raises(IndexError):
            vec.set(10, 100)


class TestPythonPVectorAppend:
    """Tests for PythonPVector.append method."""

    def test_append_to_empty(self):
        """Test appending to empty vector."""
        vec = python_pvector([])
        result = vec.append(1)
        assert list(result) == [1]

    def test_append_to_existing(self):
        """Test appending to existing vector."""
        vec = python_pvector([1, 2])
        result = vec.append(3)
        assert list(result) == [1, 2, 3]


class TestPythonPVectorExtend:
    """Tests for PythonPVector.extend method."""

    def test_extend_with_list(self):
        """Test extending with a list."""
        vec = python_pvector([1, 2])
        result = vec.extend([3, 4])
        assert list(result) == [1, 2, 3, 4]

    def test_extend_with_empty(self):
        """Test extending with empty returns same vector."""
        vec = python_pvector([1, 2])
        result = vec.extend([])
        assert result is vec

    def test_extend_with_pvector(self):
        """Test extending with another pvector."""
        v1 = python_pvector([1, 2])
        v2 = python_pvector([3, 4])
        result = v1.extend(v2)
        assert list(result) == [1, 2, 3, 4]


class TestPythonPVectorIndex:
    """Tests for PythonPVector.index method."""

    def test_index_found(self):
        """Test index when value is found."""
        vec = python_pvector([1, 2, 3, 2])
        assert vec.index(2) == 1

    def test_index_with_range(self):
        """Test index with start and stop."""
        vec = python_pvector([1, 2, 3, 2])
        assert vec.index(2, 2) == 3

    def test_index_not_found(self):
        """Test index when value is not found."""
        vec = python_pvector([1, 2, 3])
        with pytest.raises(ValueError):
            vec.index(10)


class TestPythonPVectorCount:
    """Tests for PythonPVector.count method."""

    def test_count_existing(self):
        """Test counting existing values."""
        vec = python_pvector([1, 2, 2, 3, 2])
        assert vec.count(2) == 3

    def test_count_nonexistent(self):
        """Test counting nonexistent value."""
        vec = python_pvector([1, 2, 3])
        assert vec.count(10) == 0


class TestPythonPVectorDelete:
    """Tests for PythonPVector.delete method."""

    def test_delete_by_index(self):
        """Test deleting by index."""
        vec = python_pvector([1, 2, 3])
        result = vec.delete(1)
        assert list(result) == [1, 3]

    def test_delete_by_range(self):
        """Test deleting by range."""
        vec = python_pvector([1, 2, 3, 4, 5])
        result = vec.delete(1, 3)
        assert list(result) == [1, 4, 5]


class TestPythonPVectorRemove:
    """Tests for PythonPVector.remove method."""

    def test_remove_existing(self):
        """Test removing existing value."""
        vec = python_pvector([1, 2, 3, 2])
        result = vec.remove(2)
        assert list(result) == [1, 3, 2]

    def test_remove_nonexistent(self):
        """Test removing nonexistent value raises ValueError."""
        vec = python_pvector([1, 2, 3])
        with pytest.raises(ValueError):
            vec.remove(10)


class TestPythonPVectorLargeVectors:
    """Tests for PythonPVector with large vectors (covering trie operations)."""

    def test_large_vector_creation(self):
        """Test creating a large vector."""
        vec = python_pvector(range(100))
        assert len(vec) == 100
        assert vec[0] == 0
        assert vec[99] == 99

    def test_large_vector_set(self):
        """Test setting values in a large vector."""
        vec = python_pvector(range(100))
        result = vec.set(50, 500)
        assert result[50] == 500
        assert result[49] == 49
        assert result[51] == 51

    def test_large_vector_extend(self):
        """Test extending a large vector."""
        vec = python_pvector(range(50))
        result = vec.extend(range(50, 100))
        assert len(result) == 100
        assert list(result) == list(range(100))

    def test_very_large_vector(self):
        """Test with vector larger than branch factor."""
        # Branch factor is 32, so create vector with multiple levels
        vec = python_pvector(range(1000))
        assert len(vec) == 1000
        assert vec[0] == 0
        assert vec[500] == 500
        assert vec[999] == 999

    def test_very_large_vector_set(self):
        """Test set on vector with multiple trie levels."""
        vec = python_pvector(range(1000))
        result = vec.set(500, 5000)
        assert result[500] == 5000
        assert result[499] == 499
        assert result[501] == 501

    def test_evolver_on_large_vector(self):
        """Test evolver on large vector."""
        vec = python_pvector(range(100))
        evolver = vec.evolver()
        evolver[50] = 500
        evolver.append(100)
        result = evolver.persistent()
        assert len(result) == 101
        assert result[50] == 500
        assert result[100] == 100


class TestPushTailRecursive:
    """Tests for PythonPVector._push_tail method recursive paths."""

    def test_push_tail_recursive_existing_child(self):
        """Test _push_tail when recursing into an existing child (lines 393-396).

        This test creates a vector large enough to have multiple trie levels,
        then continues appending to trigger recursive push into existing subtree.
        """
        # Create a vector with more than 32 elements to have a non-empty root
        # After 32 elements, tail gets pushed to root, creating first level
        # After 64 elements (2 * 32), we push another tail to existing root child
        vec = python_pvector(range(64))

        # The vector now has root with children
        # Adding more elements will trigger _push_tail with recursive case
        # Append elements to fill up multiple tails
        for i in range(64, 96):
            vec = vec.append(i)

        assert len(vec) == 96
        assert vec[0] == 0
        assert vec[63] == 63
        assert vec[95] == 95

    def test_push_tail_recursive_with_multiple_levels(self):
        """Test _push_tail recursive path with larger vectors.

        A vector with > 1024 elements has at least 2 levels of trie structure,
        ensuring _push_tail is called recursively.
        """
        # Create a vector that spans multiple trie levels
        # This exercises the recursive _push_tail (lines 393-396)
        vec = python_pvector(range(1100))

        assert len(vec) == 1100
        # Verify data integrity across trie levels
        assert vec[0] == 0
        assert vec[31] == 31  # End of first node
        assert vec[32] == 32  # Start of second node
        assert vec[1023] == 1023  # Around level boundary
        assert vec[1024] == 1024  # Around level boundary
        assert vec[1099] == 1099

    def test_push_tail_new_path_creation(self):
        """Test _push_tail when creating a new path (lines 398-399).

        When the parent doesn't have a child at the required sub_index,
        _push_tail creates a new path.
        """
        # Start with exactly 32 elements (one full tail pushed to root)
        vec = python_pvector(range(32))
        # Now append more to fill another tail
        for i in range(32, 64):
            vec = vec.append(i)

        # At 64 elements, root should have 2 children
        # Continue filling to trigger more structure
        for i in range(64, 1025):
            vec = vec.append(i)

        assert len(vec) == 1025
        # Verify correctness
        assert vec[0] == 0
        assert vec[1024] == 1024

    def test_push_tail_boundary_at_32_elements(self):
        """Test behavior at the 32-element boundary (BRANCH_FACTOR).

        When the tail is full (32 elements), appending triggers _create_new_root
        which calls _push_tail.
        """
        # Create vector with exactly 32 elements
        vec = python_pvector(range(32))
        assert len(vec) == 32

        # Append one more to trigger tail push to root
        vec = vec.append(32)
        assert len(vec) == 33
        assert vec[32] == 32

        # Continue to 64 elements
        for i in range(33, 65):
            vec = vec.append(i)

        assert len(vec) == 65
        assert vec[64] == 64

    def test_push_tail_incremental_growth_past_1024(self):
        """Test incremental growth past 1024 elements.

        At 1024 elements (32 * 32), the trie gets a new level,
        exercising deeper _push_tail recursion.
        """
        # Build up incrementally around the 1024 boundary
        vec = python_pvector(range(1020))

        # Add elements one at a time around the level boundary
        for i in range(1020, 1030):
            vec = vec.append(i)
            assert vec[i] == i

        assert len(vec) == 1030
        assert list(vec) == list(range(1030))

    def test_push_tail_extend_large_sequence(self):
        """Test _push_tail via extend with a large sequence.

        The extend method internally uses _mutating_extend which calls
        _mutating_insert_tail, triggering _push_tail multiple times.
        """
        vec = python_pvector([])

        # Extend with large sequences to trigger multiple _push_tail calls
        vec = vec.extend(range(2000))

        assert len(vec) == 2000
        assert vec[0] == 0
        assert vec[999] == 999
        assert vec[1999] == 1999

    def test_push_tail_three_level_trie(self):
        """Test with a vector large enough for three trie levels.

        At 32^2 = 1024 elements, we need 2 levels.
        Beyond that exercises deeper recursion in _push_tail.
        """
        # Create a vector that exercises 3 levels of the trie
        # This ensures _push_tail recurses multiple times
        vec = python_pvector(range(2048))

        assert len(vec) == 2048
        # Verify data at various positions
        assert vec[0] == 0
        assert vec[31] == 31
        assert vec[1023] == 1023
        assert vec[1024] == 1024
        assert vec[2047] == 2047
