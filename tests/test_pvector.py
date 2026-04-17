"""
Unit tests for PVector functionality.

This module contains comprehensive tests for the PVector persistent vector
implementation and related functionality from pyrsistent._pvector module.

Tests are auto-generated to improve code coverage.
"""

import pytest
from pyrsistent._pvector import (
    PythonPVector, PVector, _bitcount, compare_pvector, _index_or_slice,
    python_pvector, v, pvector, _EMPTY_PVECTOR, BRANCH_FACTOR, BIT_MASK, SHIFT
)
import operator
import pickle


class TestBitcount:
    """Tests for the _bitcount function."""

    def test_bitcount_zero(self):
        """Test bitcount with zero returns 0."""
        result = _bitcount(0)
        assert result == 0

    def test_bitcount_one(self):
        """Test bitcount with 1 returns 1."""
        result = _bitcount(1)
        assert result == 1

    def test_bitcount_all_bits_set(self):
        """Test bitcount with all bits set."""
        result = _bitcount(0xFF)
        assert result == 8

    def test_bitcount_power_of_two(self):
        """Test bitcount with power of two."""
        result = _bitcount(16)
        assert result == 1


class TestComparePvector:
    """Tests for the compare_pvector function."""

    def test_compare_pvector_equal(self):
        """Test comparing two equal pvectors."""
        v1 = pvector([1, 2, 3])
        v2 = pvector([1, 2, 3])
        result = compare_pvector(v1, v2, operator.eq)
        assert result is True

    def test_compare_pvector_not_equal(self):
        """Test comparing two different pvectors."""
        v1 = pvector([1, 2, 3])
        v2 = pvector([1, 2, 4])
        result = compare_pvector(v1, v2, operator.eq)
        assert result is False

    def test_compare_pvector_with_list(self):
        """Test comparing pvector with list."""
        v1 = pvector([1, 2, 3])
        result = compare_pvector(v1, [1, 2, 3], operator.eq)
        assert result is True

    def test_compare_pvector_greater_than(self):
        """Test greater than comparison."""
        v1 = pvector([2, 2, 3])
        v2 = pvector([1, 2, 3])
        result = compare_pvector(v1, v2, operator.gt)
        assert result is True


class TestIndexOrSlice:
    """Tests for the _index_or_slice function."""

    def test_index_or_slice_with_none_stop(self):
        """Test _index_or_slice when stop is None returns index."""
        result = _index_or_slice(5, None)
        assert result == 5

    def test_index_or_slice_with_stop(self):
        """Test _index_or_slice when stop is provided returns slice."""
        result = _index_or_slice(2, 5)
        assert isinstance(result, slice)
        assert result.start == 2
        assert result.stop == 5


class TestPythonPVectorCreation:
    """Tests for PythonPVector creation and basic operations."""

    def test_new_empty_vector(self):
        """Test creating an empty vector."""
        v_empty = _EMPTY_PVECTOR
        assert len(v_empty) == 0

    def test_new_vector_with_elements(self):
        """Test creating a vector with elements."""
        v1 = python_pvector([1, 2, 3])
        assert len(v1) == 3
        assert v1[0] == 1
        assert v1[1] == 2
        assert v1[2] == 3

    def test_vector_len(self):
        """Test __len__ returns correct length."""
        v1 = pvector([1, 2, 3, 4, 5])
        assert len(v1) == 5

    def test_vector_len_empty(self):
        """Test __len__ on empty vector."""
        assert len(_EMPTY_PVECTOR) == 0


class TestPythonPVectorGetItem:
    """Tests for PythonPVector __getitem__ method."""

    def test_getitem_positive_index(self):
        """Test getting item at positive index."""
        v1 = pvector([10, 20, 30, 40, 50])
        assert v1[0] == 10
        assert v1[2] == 30
        assert v1[4] == 50

    def test_getitem_negative_index(self):
        """Test getting item at negative index."""
        v1 = pvector([10, 20, 30, 40, 50])
        assert v1[-1] == 50
        assert v1[-2] == 40
        assert v1[-5] == 10

    def test_getitem_slice_identity(self):
        """Test slice that returns the same vector."""
        v1 = pvector([1, 2, 3])
        result = v1[:]
        assert result is v1

    def test_getitem_slice_start_stop(self):
        """Test slice with start and stop."""
        v1 = pvector([1, 2, 3, 4, 5])
        result = v1[1:3]
        assert list(result) == [2, 3]

    def test_getitem_slice_negative_indices(self):
        """Test slice with negative indices."""
        v1 = pvector([1, 2, 3, 4, 5])
        result = v1[-3:-1]
        assert list(result) == [3, 4]

    def test_getitem_out_of_range(self):
        """Test getting item out of range raises IndexError."""
        v1 = pvector([1, 2, 3])
        with pytest.raises(IndexError):
            _ = v1[10]

    def test_getitem_negative_out_of_range(self):
        """Test getting item with large negative index raises IndexError."""
        v1 = pvector([1, 2, 3])
        with pytest.raises(IndexError):
            _ = v1[-10]


class TestPythonPVectorAdd:
    """Tests for PythonPVector __add__ method."""

    def test_add_two_vectors(self):
        """Test adding two vectors."""
        v1 = pvector([1, 2])
        v2 = pvector([3, 4])
        result = v1 + v2
        assert list(result) == [1, 2, 3, 4]

    def test_add_vector_with_list(self):
        """Test adding vector with list."""
        v1 = pvector([1, 2])
        result = v1 + [3, 4]
        assert list(result) == [1, 2, 3, 4]

    def test_add_empty_vectors(self):
        """Test adding empty vectors."""
        result = _EMPTY_PVECTOR + _EMPTY_PVECTOR
        assert len(result) == 0

    def test_add_to_empty(self):
        """Test adding to empty vector."""
        result = _EMPTY_PVECTOR + [1, 2, 3]
        assert list(result) == [1, 2, 3]


class TestPythonPVectorRepr:
    """Tests for PythonPVector string representations."""

    def test_repr(self):
        """Test __repr__ returns proper string."""
        v1 = pvector([1, 2, 3])
        repr_str = repr(v1)
        assert repr_str == 'pvector([1, 2, 3])'

    def test_str(self):
        """Test __str__ returns proper string."""
        v1 = pvector([1, 2, 3])
        str_str = str(v1)
        assert str_str == 'pvector([1, 2, 3])'

    def test_repr_empty(self):
        """Test __repr__ for empty vector."""
        repr_str = repr(_EMPTY_PVECTOR)
        assert repr_str == 'pvector([])'


class TestPythonPVectorIter:
    """Tests for PythonPVector __iter__ method."""

    def test_iter_basic(self):
        """Test iterating over vector."""
        v1 = pvector([1, 2, 3])
        result = list(iter(v1))
        assert result == [1, 2, 3]

    def test_iter_for_loop(self):
        """Test using vector in for loop."""
        v1 = pvector([10, 20, 30])
        result = []
        for item in v1:
            result.append(item)
        assert result == [10, 20, 30]

    def test_iter_empty(self):
        """Test iterating over empty vector."""
        result = list(iter(_EMPTY_PVECTOR))
        assert result == []


class TestPythonPVectorEquality:
    """Tests for PythonPVector equality comparisons."""

    def test_eq_same_vectors(self):
        """Test equality of identical vectors."""
        v1 = pvector([1, 2, 3])
        v2 = pvector([1, 2, 3])
        assert v1 == v2

    def test_eq_same_object(self):
        """Test equality of same object."""
        v1 = pvector([1, 2, 3])
        assert v1 == v1

    def test_eq_different_vectors(self):
        """Test inequality of different vectors."""
        v1 = pvector([1, 2, 3])
        v2 = pvector([1, 2, 4])
        assert not (v1 == v2)

    def test_eq_with_list(self):
        """Test equality comparison with list."""
        v1 = pvector([1, 2, 3])
        assert v1 == [1, 2, 3]

    def test_ne_different_vectors(self):
        """Test __ne__ with different vectors."""
        v1 = pvector([1, 2, 3])
        v2 = pvector([1, 2, 4])
        assert v1 != v2

    def test_ne_same_vectors(self):
        """Test __ne__ with identical vectors."""
        v1 = pvector([1, 2, 3])
        v2 = pvector([1, 2, 3])
        assert not (v1 != v2)


class TestPythonPVectorOrdering:
    """Tests for PythonPVector ordering comparisons."""

    def test_gt_greater(self):
        """Test __gt__ with greater vector."""
        v1 = pvector([2, 2, 3])
        v2 = pvector([1, 2, 3])
        assert v1 > v2

    def test_gt_less(self):
        """Test __gt__ returns false when not greater."""
        v1 = pvector([1, 2, 3])
        v2 = pvector([2, 2, 3])
        assert not (v1 > v2)

    def test_lt_less(self):
        """Test __lt__ with lesser vector."""
        v1 = pvector([1, 2, 3])
        v2 = pvector([2, 2, 3])
        assert v1 < v2

    def test_lt_greater(self):
        """Test __lt__ returns false when not less."""
        v1 = pvector([2, 2, 3])
        v2 = pvector([1, 2, 3])
        assert not (v1 < v2)

    def test_ge_greater(self):
        """Test __ge__ with greater vector."""
        v1 = pvector([2, 2, 3])
        v2 = pvector([1, 2, 3])
        assert v1 >= v2

    def test_ge_equal(self):
        """Test __ge__ with equal vectors."""
        v1 = pvector([1, 2, 3])
        v2 = pvector([1, 2, 3])
        assert v1 >= v2

    def test_le_less(self):
        """Test __le__ with lesser vector."""
        v1 = pvector([1, 2, 3])
        v2 = pvector([2, 2, 3])
        assert v1 <= v2

    def test_le_equal(self):
        """Test __le__ with equal vectors."""
        v1 = pvector([1, 2, 3])
        v2 = pvector([1, 2, 3])
        assert v1 <= v2


class TestPythonPVectorMul:
    """Tests for PythonPVector __mul__ method."""

    def test_mul_basic(self):
        """Test basic multiplication."""
        v1 = pvector([1, 2])
        result = v1 * 3
        assert list(result) == [1, 2, 1, 2, 1, 2]

    def test_mul_by_one(self):
        """Test multiplication by 1."""
        v1 = pvector([1, 2, 3])
        result = v1 * 1
        assert result is v1

    def test_mul_by_zero(self):
        """Test multiplication by 0."""
        v1 = pvector([1, 2, 3])
        result = v1 * 0
        assert result is _EMPTY_PVECTOR

    def test_mul_by_negative(self):
        """Test multiplication by negative number."""
        v1 = pvector([1, 2, 3])
        result = v1 * -1
        assert result is _EMPTY_PVECTOR

    def test_rmul(self):
        """Test reverse multiplication."""
        v1 = pvector([1, 2])
        result = 2 * v1
        assert list(result) == [1, 2, 1, 2]


class TestPythonPVectorList:
    """Tests for PythonPVector tolist and related methods."""

    def test_tolist(self):
        """Test tolist conversion."""
        v1 = pvector([1, 2, 3, 4, 5])
        result = v1.tolist()
        assert result == [1, 2, 3, 4, 5]
        assert isinstance(result, list)

    def test_tolist_empty(self):
        """Test tolist on empty vector."""
        result = _EMPTY_PVECTOR.tolist()
        assert result == []

    def test_totuple(self):
        """Test _totuple conversion."""
        v1 = pvector([1, 2, 3])
        result = v1._totuple()
        assert result == (1, 2, 3)
        assert isinstance(result, tuple)


class TestPythonPVectorHash:
    """Tests for PythonPVector __hash__ method."""

    def test_hash_same_content(self):
        """Test hash of vectors with same content."""
        v1 = pvector([1, 2, 3])
        v2 = pvector([1, 2, 3])
        assert hash(v1) == hash(v2)

    def test_hash_different_content(self):
        """Test hash of vectors with different content."""
        v1 = pvector([1, 2, 3])
        v2 = pvector([1, 2, 4])
        assert hash(v1) != hash(v2)

    def test_hash_in_set(self):
        """Test using pvector in a set."""
        v1 = pvector([1, 2, 3])
        v2 = pvector([1, 2, 3])
        v3 = pvector([1, 2, 4])
        s = {v1, v2, v3}
        assert len(s) == 2

    def test_hash_as_dict_key(self):
        """Test using pvector as dictionary key."""
        v1 = pvector([1, 2, 3])
        v2 = pvector([1, 2, 3])
        d = {v1: 'value'}
        assert d[v2] == 'value'


class TestPythonPVectorTransform:
    """Tests for PythonPVector transform method."""

    def test_transform_basic(self):
        """Test transform method."""
        from pyrsistent import ny
        v1 = pvector([1, 2, 3])
        result = v1.transform([ny], lambda x: x + 1)
        # Transform should apply transformation to matching elements
        assert len(result) == 3


class TestPythonPVectorReduce:
    """Tests for PythonPVector __reduce__ (pickling)."""

    def test_pickle_vector(self):
        """Test pickling a pvector."""
        v1 = pvector([1, 2, 3])
        pickled = pickle.dumps(v1)
        v2 = pickle.loads(pickled)
        assert v1 == v2

    def test_pickle_empty_vector(self):
        """Test pickling an empty pvector."""
        pickled = pickle.dumps(_EMPTY_PVECTOR)
        v2 = pickle.loads(pickled)
        assert len(v2) == 0


class TestPythonPVectorMset:
    """Tests for PythonPVector mset method."""

    def test_mset_single(self):
        """Test mset with single index-value pair."""
        v1 = pvector([1, 2, 3])
        result = v1.mset(1, 99)
        assert list(result) == [1, 99, 3]

    def test_mset_multiple(self):
        """Test mset with multiple index-value pairs."""
        v1 = pvector([1, 2, 3])
        result = v1.mset(0, 10, 2, 30)
        assert list(result) == [10, 2, 30]

    def test_mset_odd_args_raises(self):
        """Test mset with odd number of args raises TypeError."""
        v1 = pvector([1, 2, 3])
        with pytest.raises(TypeError) as exc_info:
            v1.mset(0, 10, 1)
        assert "even number of arguments" in str(exc_info.value)


class TestPythonPVectorSet:
    """Tests for PythonPVector set method."""

    def test_set_within_bounds(self):
        """Test set with valid index."""
        v1 = pvector([1, 2, 3])
        result = v1.set(1, 99)
        assert list(result) == [1, 99, 3]

    def test_set_negative_index(self):
        """Test set with negative index."""
        v1 = pvector([1, 2, 3])
        result = v1.set(-1, 99)
        assert list(result) == [1, 2, 99]

    def test_set_at_end_appends(self):
        """Test set at end appends element."""
        v1 = pvector([1, 2, 3])
        result = v1.set(3, 4)
        assert list(result) == [1, 2, 3, 4]

    def test_set_out_of_bounds_raises(self):
        """Test set beyond end raises IndexError."""
        v1 = pvector([1, 2, 3])
        with pytest.raises(IndexError):
            v1.set(5, 99)

    def test_set_non_integral_index_raises(self):
        """Test set with non-integral index raises TypeError."""
        v1 = pvector([1, 2, 3])
        with pytest.raises(TypeError):
            v1.set("invalid", 99)


class TestPythonPVectorAppend:
    """Tests for PythonPVector append method."""

    def test_append_single(self):
        """Test appending single element."""
        v1 = pvector([1, 2])
        result = v1.append(3)
        assert list(result) == [1, 2, 3]
        assert len(result) == 3

    def test_append_to_empty(self):
        """Test appending to empty vector."""
        result = _EMPTY_PVECTOR.append(1)
        assert list(result) == [1]

    def test_append_preserves_original(self):
        """Test that append doesn't modify original."""
        v1 = pvector([1, 2])
        v2 = v1.append(3)
        assert list(v1) == [1, 2]
        assert list(v2) == [1, 2, 3]


class TestPythonPVectorExtend:
    """Tests for PythonPVector extend method."""

    def test_extend_with_list(self):
        """Test extending with a list."""
        v1 = pvector([1, 2])
        result = v1.extend([3, 4, 5])
        assert list(result) == [1, 2, 3, 4, 5]

    def test_extend_with_vector(self):
        """Test extending with another vector."""
        v1 = pvector([1, 2])
        v2 = pvector([3, 4])
        result = v1.extend(v2)
        assert list(result) == [1, 2, 3, 4]

    def test_extend_empty(self):
        """Test extending with empty sequence."""
        v1 = pvector([1, 2])
        result = v1.extend([])
        assert result is v1

    def test_extend_to_empty(self):
        """Test extending empty vector."""
        result = _EMPTY_PVECTOR.extend([1, 2, 3])
        assert list(result) == [1, 2, 3]


class TestPythonPVectorIndex:
    """Tests for PythonPVector index method."""

    def test_index_found(self):
        """Test index of existing element."""
        v1 = pvector([10, 20, 30, 20])
        assert v1.index(20) == 1

    def test_index_not_found(self):
        """Test index of non-existent element raises ValueError."""
        v1 = pvector([1, 2, 3])
        with pytest.raises(ValueError):
            v1.index(99)

    def test_index_with_start(self):
        """Test index with start parameter."""
        v1 = pvector([10, 20, 30, 20])
        assert v1.index(20, 2) == 3


class TestPythonPVectorCount:
    """Tests for PythonPVector count method."""

    def test_count_existing(self):
        """Test count of existing element."""
        v1 = pvector([1, 2, 2, 3, 2])
        assert v1.count(2) == 3

    def test_count_not_found(self):
        """Test count of non-existent element."""
        v1 = pvector([1, 2, 3])
        assert v1.count(99) == 0

    def test_count_empty(self):
        """Test count on empty vector."""
        assert _EMPTY_PVECTOR.count(1) == 0


class TestPythonPVectorDelete:
    """Tests for PythonPVector delete method."""

    def test_delete_single_index(self):
        """Test deleting single element by index."""
        v1 = pvector([1, 2, 3, 4, 5])
        result = v1.delete(2)
        assert list(result) == [1, 2, 4, 5]

    def test_delete_range(self):
        """Test deleting range of elements."""
        v1 = pvector([1, 2, 3, 4, 5])
        result = v1.delete(1, 3)
        assert list(result) == [1, 4, 5]

    def test_delete_negative_index(self):
        """Test deleting with negative index."""
        v1 = pvector([1, 2, 3])
        result = v1.delete(-1)
        assert list(result) == [1, 2]


class TestPythonPVectorRemove:
    """Tests for PythonPVector remove method."""

    def test_remove_existing(self):
        """Test removing existing element."""
        v1 = pvector([1, 2, 3, 2, 4])
        result = v1.remove(2)
        assert list(result) == [1, 3, 2, 4]

    def test_remove_not_found(self):
        """Test removing non-existent element raises ValueError."""
        v1 = pvector([1, 2, 3])
        with pytest.raises(ValueError):
            v1.remove(99)

    def test_remove_first_occurrence(self):
        """Test remove only removes first occurrence."""
        v1 = pvector([1, 2, 3, 2])
        result = v1.remove(2)
        assert list(result) == [1, 3, 2]


class TestPythonPVectorEvolver:
    """Tests for PythonPVector.Evolver class."""

    def test_evolver_creation(self):
        """Test creating an evolver."""
        v1 = pvector([1, 2, 3])
        evolver = v1.evolver()
        assert evolver is not None
        assert len(evolver) == 3

    def test_evolver_getitem(self):
        """Test getting items from evolver."""
        v1 = pvector([1, 2, 3])
        evolver = v1.evolver()
        assert evolver[0] == 1
        assert evolver[1] == 2
        assert evolver[2] == 3

    def test_evolver_getitem_negative(self):
        """Test getting negative index from evolver."""
        v1 = pvector([1, 2, 3])
        evolver = v1.evolver()
        assert evolver[-1] == 3
        assert evolver[-2] == 2

    def test_evolver_setitem(self):
        """Test setting items in evolver."""
        v1 = pvector([1, 2, 3])
        evolver = v1.evolver()
        evolver[1] = 99
        result = evolver.persistent()
        assert list(result) == [1, 99, 3]

    def test_evolver_append(self):
        """Test appending to evolver."""
        v1 = pvector([1, 2])
        evolver = v1.evolver()
        evolver.append(3)
        result = evolver.persistent()
        assert list(result) == [1, 2, 3]

    def test_evolver_extend(self):
        """Test extending evolver."""
        v1 = pvector([1, 2])
        evolver = v1.evolver()
        evolver.extend([3, 4])
        result = evolver.persistent()
        assert list(result) == [1, 2, 3, 4]

    def test_evolver_set(self):
        """Test set method on evolver."""
        v1 = pvector([1, 2, 3])
        evolver = v1.evolver()
        evolver.set(1, 99)
        result = evolver.persistent()
        assert list(result) == [1, 99, 3]

    def test_evolver_delete(self):
        """Test delete method on evolver."""
        v1 = pvector([1, 2, 3, 4])
        evolver = v1.evolver()
        evolver.delete(1)
        result = evolver.persistent()
        assert list(result) == [1, 3, 4]

    def test_evolver_delitem(self):
        """Test __delitem__ on evolver."""
        v1 = pvector([1, 2, 3, 4])
        evolver = v1.evolver()
        del evolver[1]
        result = evolver.persistent()
        assert list(result) == [1, 3, 4]

    def test_evolver_is_dirty_false(self):
        """Test is_dirty returns False initially."""
        v1 = pvector([1, 2, 3])
        evolver = v1.evolver()
        assert evolver.is_dirty() is False

    def test_evolver_is_dirty_true(self):
        """Test is_dirty returns True after modification."""
        v1 = pvector([1, 2, 3])
        evolver = v1.evolver()
        evolver[0] = 99
        assert evolver.is_dirty() is True

    def test_evolver_persistent_no_changes(self):
        """Test persistent returns same vector when no changes."""
        v1 = pvector([1, 2, 3])
        evolver = v1.evolver()
        result = evolver.persistent()
        assert result is v1

    def test_evolver_setitem_non_integral_raises(self):
        """Test __setitem__ with non-integral index raises TypeError."""
        v1 = pvector([1, 2, 3])
        evolver = v1.evolver()
        with pytest.raises(TypeError):
            evolver["invalid"] = 99

    def test_evolver_getitem_non_integral_raises(self):
        """Test __getitem__ with non-integral index raises TypeError."""
        v1 = pvector([1, 2, 3])
        evolver = v1.evolver()
        with pytest.raises(TypeError):
            _ = evolver["invalid"]

    def test_evolver_setitem_out_of_bounds_append(self):
        """Test __setitem__ at end appends."""
        v1 = pvector([1, 2])
        evolver = v1.evolver()
        evolver[2] = 3
        result = evolver.persistent()
        assert list(result) == [1, 2, 3]

    def test_evolver_len(self):
        """Test __len__ on evolver."""
        v1 = pvector([1, 2, 3])
        evolver = v1.evolver()
        assert len(evolver) == 3
        evolver.append(4)
        assert len(evolver) == 4


class TestPythonFunctions:
    """Tests for module-level functions."""

    def test_python_pvector_empty(self):
        """Test python_pvector with no args."""
        result = python_pvector()
        assert len(result) == 0

    def test_python_pvector_with_list(self):
        """Test python_pvector with list."""
        result = python_pvector([1, 2, 3])
        assert list(result) == [1, 2, 3]

    def test_v_function(self):
        """Test v function."""
        result = v(1, 2, 3)
        assert list(result) == [1, 2, 3]

    def test_v_empty(self):
        """Test v function with no args."""
        result = v()
        assert len(result) == 0


class TestPVectorLargeScale:
    """Tests for large vectors."""

    def test_large_vector_creation(self):
        """Test creating and accessing large vector."""
        large_list = list(range(1000))
        v1 = pvector(large_list)
        assert len(v1) == 1000
        assert v1[0] == 0
        assert v1[999] == 999
        assert v1[-1] == 999

    def test_large_vector_append_sequence(self):
        """Test appending to build large vector."""
        v1 = _EMPTY_PVECTOR
        for i in range(100):
            v1 = v1.append(i)
        assert len(v1) == 100
        assert v1[50] == 50

    def test_large_vector_extend(self):
        """Test extending large vector."""
        v1 = pvector(list(range(100)))
        v2 = v1.extend(list(range(100, 200)))
        assert len(v2) == 200
        assert v2[100] == 100


class TestPVectorStructuralSharing:
    """Tests for structural sharing behavior."""

    def test_append_creates_new_vector(self):
        """Test that append creates new vector."""
        v1 = pvector([1, 2, 3])
        v2 = v1.append(4)
        assert v1 is not v2
        assert len(v1) == 3
        assert len(v2) == 4

    def test_set_creates_new_vector(self):
        """Test that set creates new vector."""
        v1 = pvector([1, 2, 3])
        v2 = v1.set(1, 99)
        assert v1 is not v2
        assert list(v1) == [1, 2, 3]
        assert list(v2) == [1, 99, 3]

    def test_extend_creates_new_vector(self):
        """Test that extend creates new vector."""
        v1 = pvector([1, 2])
        v2 = v1.extend([3, 4])
        assert v1 is not v2
        assert len(v1) == 2
        assert len(v2) == 4


class TestPVectorEdgeCases:
    """Tests for edge cases and corner cases."""

    def test_vector_with_none_elements(self):
        """Test vector containing None elements."""
        v1 = pvector([1, None, 3])
        assert v1[1] is None
        assert len(v1) == 3

    def test_vector_with_mixed_types(self):
        """Test vector with mixed element types."""
        v1 = pvector([1, "two", 3.0, None])
        assert v1[0] == 1
        assert v1[1] == "two"
        assert v1[2] == 3.0
        assert v1[3] is None

    def test_nested_vectors(self):
        """Test vector containing other vectors."""
        v1 = pvector([1, 2])
        v2 = pvector([3, 4])
        v3 = pvector([v1, v2])
        assert v3[0] is v1
        assert v3[1] is v2

    def test_vector_equality_with_different_types(self):
        """Test vector equality with different types."""
        v1 = pvector([1, 2, 3])
        assert v1 == [1, 2, 3]
        assert not (v1 == "invalid")


class TestPythonPVectorDoSet:
    """Tests for PythonPVector _do_set internal method."""

    def test_do_set_leaf_level_basic(self):
        """Test _do_set at leaf level (level=0) with small vector."""
        v1 = pvector([1, 2, 3, 4, 5])
        result = v1.set(2, 99)
        assert list(result) == [1, 2, 99, 4, 5]
        assert result[2] == 99

    def test_do_set_leaf_level_first_element(self):
        """Test _do_set at leaf level for first element."""
        v1 = pvector([10, 20, 30])
        result = v1.set(0, 100)
        assert list(result) == [100, 20, 30]
        assert result[0] == 100

    def test_do_set_leaf_level_last_element(self):
        """Test _do_set at leaf level for last element in tail."""
        v1 = pvector(list(range(40)))
        result = v1.set(39, 999)
        assert result[39] == 999
        assert len(result) == 40

    def test_do_set_recursive_level_one(self):
        """Test _do_set with one level of recursion (level > 0)."""
        # Create a large vector to trigger recursive call
        v1 = pvector(list(range(100)))
        result = v1.set(50, 999)
        assert result[50] == 999
        # Verify all other elements unchanged
        for i in range(100):
            if i != 50:
                assert result[i] == i
            else:
                assert result[i] == 999

    def test_do_set_recursive_deep_vector(self):
        """Test _do_set with deep recursive structure."""
        # Create a very large vector
        v1 = pvector(list(range(1000)))
        result = v1.set(500, 'changed')
        assert result[500] == 'changed'
        # Verify some other elements unchanged
        assert result[0] == 0
        assert result[999] == 999
        assert result[250] == 250
        assert result[750] == 750

    def test_do_set_preserves_structure_sharing(self):
        """Test that _do_set creates new nodes while preserving structural sharing."""
        v1 = pvector(list(range(100)))
        v2 = v1.set(10, 'ten')
        v3 = v1.set(20, 'twenty')
        # Both should be different from original
        assert list(v2) != list(v1)
        assert list(v3) != list(v1)
        # But different from each other too
        assert list(v2) != list(v3)
        # Original unchanged
        assert v1[10] == 10
        assert v1[20] == 20

    def test_do_set_with_different_types(self):
        """Test _do_set with different value types."""
        v1 = pvector([1, 2, 3, 4, 5])
        v2 = v1.set(1, 'string')
        assert v2[1] == 'string'
        v3 = v2.set(2, 3.14)
        assert v3[2] == 3.14
        v4 = v3.set(3, None)
        assert v4[3] is None

    def test_do_set_large_vector_multiple_changes(self):
        """Test multiple _do_set operations on large vector."""
        v1 = pvector(list(range(200)))
        v2 = v1.set(50, 'fifty')
        v3 = v2.set(150, 'one-fifty')
        v4 = v3.set(100, 'hundred')
        assert v4[50] == 'fifty'
        assert v4[100] == 'hundred'
        assert v4[150] == 'one-fifty'


class TestPVectorIntegration:
    """Integration tests combining multiple operations."""

    def test_multiple_operations_sequence(self):
        """Test sequence of multiple operations."""
        v1 = _EMPTY_PVECTOR
        v1 = v1.append(1)
        v1 = v1.append(2)
        v1 = v1.extend([3, 4])
        v1 = v1.set(1, 99)
        v2 = v1.append(5)
        assert list(v2) == [1, 99, 3, 4, 5]

    def test_evolver_with_multiple_operations(self):
        """Test evolver with multiple sequential operations."""
        v1 = pvector([1, 2, 3])
        evolver = v1.evolver()
        evolver[0] = 10
        evolver.append(4)
        evolver.extend([5, 6])
        evolver[2] = 30
        result = evolver.persistent()
        assert list(result) == [10, 2, 30, 4, 5, 6]

    def test_slice_and_operations(self):
        """Test slicing followed by operations."""
        v1 = pvector([1, 2, 3, 4, 5])
        v2 = v1[1:4]
        assert list(v2) == [2, 3, 4]
        v3 = v2.append(99)
        assert list(v3) == [2, 3, 4, 99]
