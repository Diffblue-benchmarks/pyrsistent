import os
import pickle
import pytest

# Force pure-Python implementation so we cover PythonPVector, not the C extension
os.environ['PYRSISTENT_NO_C_EXTENSION'] = '1'

from pyrsistent._pvector import (
    _bitcount,
    compare_pvector,
    _index_or_slice,
    PythonPVector,
    PVector,
    python_pvector,
    v,
    pvector,
    _EMPTY_PVECTOR,
    SHIFT,
    BRANCH_FACTOR,
)
import operator


# ---------------------------------------------------------------------------
# Module-level helpers
# ---------------------------------------------------------------------------

class TestBitcount:
    def test_bitcount_zero(self):
        assert _bitcount(0) == 0

    def test_bitcount_powers_of_two(self):
        assert _bitcount(1) == 1
        assert _bitcount(2) == 1
        assert _bitcount(4) == 1

    def test_bitcount_all_ones(self):
        assert _bitcount(31) == 5  # 0b11111


class TestComparePvector:
    def test_compare_eq_with_pvector(self):
        v1 = python_pvector([1, 2, 3])
        v2 = python_pvector([1, 2, 3])
        assert compare_pvector(v1, v2, operator.eq) is True

    def test_compare_lt_with_list(self):
        v1 = python_pvector([1, 2])
        assert compare_pvector(v1, [1, 3], operator.lt) is True


class TestIndexOrSlice:
    def test_returns_index_when_stop_is_none(self):
        assert _index_or_slice(5, None) == 5

    def test_returns_slice_when_stop_provided(self):
        result = _index_or_slice(1, 3)
        assert result == slice(1, 3)


# ---------------------------------------------------------------------------
# PythonPVector basics
# ---------------------------------------------------------------------------

class TestPythonPVectorNew:
    def test_create_empty(self):
        v = PythonPVector(0, SHIFT, [], [])
        assert len(v) == 0

    def test_create_with_tail(self):
        v = PythonPVector(3, SHIFT, [], [1, 2, 3])
        assert len(v) == 3
        assert v._tail_offset == 0


class TestPythonPVectorLen:
    def test_len_empty(self):
        assert len(python_pvector()) == 0

    def test_len_nonempty(self):
        assert len(python_pvector([1, 2, 3])) == 3


class TestPythonPVectorGetitem:
    def test_getitem_positive_index(self):
        v = python_pvector([10, 20, 30])
        assert v[0] == 10
        assert v[2] == 30

    def test_getitem_negative_index(self):
        v = python_pvector([10, 20, 30])
        assert v[-1] == 30
        assert v[-3] == 10

    def test_getitem_full_slice_returns_self(self):
        v = python_pvector([1, 2, 3])
        assert v[:] is v

    def test_getitem_partial_slice(self):
        v = python_pvector([1, 2, 3, 4, 5])
        result = v[1:4]
        assert result.tolist() == [2, 3, 4]

    def test_getitem_index_error(self):
        v = python_pvector([1, 2])
        with pytest.raises(IndexError):
            v[10]


class TestPythonPVectorAdd:
    def test_add_two_pvectors(self):
        v1 = python_pvector([1, 2])
        v2 = python_pvector([3, 4])
        result = v1 + v2
        assert result.tolist() == [1, 2, 3, 4]

    def test_add_pvector_and_list(self):
        v1 = python_pvector([1])
        result = v1 + [2, 3]
        assert result.tolist() == [1, 2, 3]


class TestPythonPVectorReprStr:
    def test_repr(self):
        v = python_pvector([1, 2, 3])
        assert repr(v) == 'pvector([1, 2, 3])'

    def test_str(self):
        v = python_pvector([1, 2, 3])
        assert str(v) == 'pvector([1, 2, 3])'


class TestPythonPVectorIter:
    def test_iter(self):
        v = python_pvector([10, 20, 30])
        assert list(v) == [10, 20, 30]

    def test_iter_empty(self):
        assert list(python_pvector()) == []


class TestPythonPVectorComparisons:
    def test_eq_same(self):
        v1 = python_pvector([1, 2])
        v2 = python_pvector([1, 2])
        assert v1 == v2

    def test_eq_identity(self):
        v1 = python_pvector([1, 2])
        assert v1 == v1

    def test_ne(self):
        v1 = python_pvector([1, 2])
        v2 = python_pvector([1, 3])
        assert v1 != v2

    def test_gt(self):
        v1 = python_pvector([2, 0])
        v2 = python_pvector([1, 0])
        assert v1 > v2

    def test_lt(self):
        v1 = python_pvector([1, 0])
        v2 = python_pvector([2, 0])
        assert v1 < v2

    def test_ge(self):
        v1 = python_pvector([1, 2])
        v2 = python_pvector([1, 2])
        assert v1 >= v2

    def test_le(self):
        v1 = python_pvector([1, 2])
        v2 = python_pvector([1, 3])
        assert v1 <= v2

    def test_eq_with_list(self):
        v1 = python_pvector([1, 2])
        assert v1 == [1, 2]

    def test_ne_different_length(self):
        v1 = python_pvector([1, 2])
        v2 = python_pvector([1, 2, 3])
        assert v1 != v2


class TestPythonPVectorMul:
    def test_mul_zero(self):
        v = python_pvector([1, 2])
        result = v * 0
        assert result.tolist() == []

    def test_mul_negative(self):
        v = python_pvector([1, 2])
        result = v * -1
        assert result.tolist() == []

    def test_mul_one(self):
        v = python_pvector([1, 2])
        result = v * 1
        assert result is v

    def test_mul_three(self):
        v = python_pvector([1, 2])
        result = v * 3
        assert result.tolist() == [1, 2, 1, 2, 1, 2]

    def test_rmul(self):
        v = python_pvector([1, 2])
        result = 2 * v
        assert result.tolist() == [1, 2, 1, 2]

    def test_mul_empty(self):
        v = python_pvector([])
        result = v * 5
        assert result.tolist() == []


class TestPythonPVectorTolist:
    def test_tolist_empty(self):
        assert python_pvector().tolist() == []

    def test_tolist_small(self):
        assert python_pvector([1, 2, 3]).tolist() == [1, 2, 3]

    def test_tolist_large(self):
        data = list(range(100))
        assert python_pvector(data).tolist() == data


class TestPythonPVectorTotuple:
    def test_totuple(self):
        v = python_pvector([1, 2, 3])
        assert v._totuple() == (1, 2, 3)


class TestPythonPVectorHash:
    def test_hash_equal_vectors(self):
        v1 = python_pvector([1, 2, 3])
        v2 = python_pvector([1, 2, 3])
        assert hash(v1) == hash(v2)

    def test_hash_different_vectors(self):
        v1 = python_pvector([1, 2])
        v2 = python_pvector([3, 4])
        # Hashes may collide, but usually different
        # Just make sure it doesn't error
        hash(v1)
        hash(v2)


class TestPythonPVectorTransform:
    def test_transform_simple(self):
        v = python_pvector([1, 2, 3])
        result = v.transform([1], lambda x: x + 10)
        assert result.tolist() == [1, 12, 3]


class TestPythonPVectorReduce:
    def test_pickle_roundtrip(self):
        v = python_pvector([1, 2, 3])
        data = pickle.dumps(v)
        restored = pickle.loads(data)
        assert restored.tolist() == [1, 2, 3]


class TestPythonPVectorMset:
    def test_mset_single(self):
        v = python_pvector([1, 2, 3])
        result = v.mset(0, 10)
        assert result.tolist() == [10, 2, 3]

    def test_mset_multiple(self):
        v = python_pvector([1, 2, 3])
        result = v.mset(0, 10, 2, 30)
        assert result.tolist() == [10, 2, 30]

    def test_mset_odd_args_raises(self):
        v = python_pvector([1, 2, 3])
        with pytest.raises(TypeError):
            v.mset(0, 10, 2)


class TestPythonPVectorSet:
    def test_set_in_tail(self):
        v = python_pvector([1, 2, 3])
        result = v.set(1, 99)
        assert result.tolist() == [1, 99, 3]

    def test_set_negative_index(self):
        v = python_pvector([1, 2, 3])
        result = v.set(-1, 99)
        assert result.tolist() == [1, 2, 99]

    def test_set_append_at_end(self):
        v = python_pvector([1, 2])
        result = v.set(2, 3)
        assert result.tolist() == [1, 2, 3]

    def test_set_index_out_of_range(self):
        v = python_pvector([1, 2])
        with pytest.raises(IndexError):
            v.set(5, 99)

    def test_set_invalid_type(self):
        v = python_pvector([1, 2])
        with pytest.raises(TypeError):
            v.set("a", 99)

    def test_set_in_tree(self):
        # Build a large enough vector to have tree nodes (>32 elements)
        data = list(range(64))
        v = python_pvector(data)
        result = v.set(10, 999)
        expected = data[:]
        expected[10] = 999
        assert result.tolist() == expected


class TestPythonPVectorAppend:
    def test_append_to_empty(self):
        v = python_pvector()
        result = v.append(1)
        assert result.tolist() == [1]

    def test_append_to_nonempty(self):
        v = python_pvector([1, 2])
        result = v.append(3)
        assert result.tolist() == [1, 2, 3]

    def test_append_overflow_tail(self):
        # Fill up to BRANCH_FACTOR to trigger tail overflow
        v = python_pvector(list(range(BRANCH_FACTOR)))
        result = v.append(999)
        assert len(result) == BRANCH_FACTOR + 1
        assert result[-1] == 999

    def test_append_full_tail_triggers_new_root(self):
        # Build a vector with exactly 31 elements (tail has 31 elements)
        v1 = python_pvector(range(BRANCH_FACTOR - 1))
        # Append one more to fill the tail to BRANCH_FACTOR elements
        v2 = v1.append(BRANCH_FACTOR - 1)
        assert len(v2) == BRANCH_FACTOR
        # Now append again - tail is full, triggers _create_new_root (lines 336-337)
        v3 = v2.append(BRANCH_FACTOR)
        assert len(v3) == BRANCH_FACTOR + 1
        assert v3[-1] == BRANCH_FACTOR
        assert v3[0] == 0


class TestPythonPVectorExtend:
    def test_extend_empty(self):
        v = python_pvector([1, 2])
        result = v.extend([])
        assert result is v

    def test_extend_list(self):
        v = python_pvector([1])
        result = v.extend([2, 3, 4])
        assert result.tolist() == [1, 2, 3, 4]

    def test_extend_pvector(self):
        v1 = python_pvector([1, 2])
        v2 = python_pvector([3, 4])
        result = v1.extend(v2)
        assert result.tolist() == [1, 2, 3, 4]

    def test_extend_large(self):
        v = python_pvector([1])
        data = list(range(100))
        result = v.extend(data)
        assert result.tolist() == [1] + data


class TestPythonPVectorIndex:
    def test_index_found(self):
        v = python_pvector([10, 20, 30])
        assert v.index(20) == 1

    def test_index_not_found(self):
        v = python_pvector([10, 20, 30])
        with pytest.raises(ValueError):
            v.index(99)


class TestPythonPVectorCount:
    def test_count_present(self):
        v = python_pvector([1, 2, 1, 3, 1])
        assert v.count(1) == 3

    def test_count_absent(self):
        v = python_pvector([1, 2, 3])
        assert v.count(99) == 0


class TestPythonPVectorDelete:
    def test_delete_by_index(self):
        v = python_pvector([1, 2, 3, 4])
        result = v.delete(1)
        assert result.tolist() == [1, 3, 4]

    def test_delete_by_range(self):
        v = python_pvector([1, 2, 3, 4, 5])
        result = v.delete(1, 3)
        assert result.tolist() == [1, 4, 5]


class TestPythonPVectorRemove:
    def test_remove_existing(self):
        v = python_pvector([1, 2, 3, 2])
        result = v.remove(2)
        assert result.tolist() == [1, 3, 2]

    def test_remove_not_found(self):
        v = python_pvector([1, 2, 3])
        with pytest.raises(ValueError):
            v.remove(99)


# ---------------------------------------------------------------------------
# Evolver
# ---------------------------------------------------------------------------

class TestEvolver:
    def test_evolver_basic(self):
        v = python_pvector([1, 2, 3])
        e = v.evolver()
        assert len(e) == 3
        assert e[0] == 1

    def test_evolver_append(self):
        v = python_pvector([1, 2])
        e = v.evolver()
        e.append(3)
        result = e.persistent()
        assert result.tolist() == [1, 2, 3]

    def test_evolver_extend(self):
        v = python_pvector([1])
        e = v.evolver()
        e.extend([2, 3, 4])
        result = e.persistent()
        assert result.tolist() == [1, 2, 3, 4]

    def test_evolver_set(self):
        v = python_pvector([1, 2, 3])
        e = v.evolver()
        e.set(1, 99)
        result = e.persistent()
        assert result.tolist() == [1, 99, 3]

    def test_evolver_setitem_in_tail(self):
        v = python_pvector([1, 2, 3])
        e = v.evolver()
        e[0] = 10
        result = e.persistent()
        assert result.tolist() == [10, 2, 3]

    def test_evolver_setitem_extra_tail(self):
        v = python_pvector([1, 2])
        e = v.evolver()
        e.append(3)
        e[2] = 30  # set in extra_tail
        result = e.persistent()
        assert result.tolist() == [1, 2, 30]

    def test_evolver_setitem_append_at_end(self):
        v = python_pvector([1, 2])
        e = v.evolver()
        e[2] = 3  # equivalent to append
        result = e.persistent()
        assert result.tolist() == [1, 2, 3]

    def test_evolver_setitem_out_of_range(self):
        v = python_pvector([1, 2])
        e = v.evolver()
        with pytest.raises(IndexError):
            e[5] = 99

    def test_evolver_setitem_non_integral(self):
        v = python_pvector([1, 2])
        e = v.evolver()
        with pytest.raises(TypeError):
            e["a"] = 99

    def test_evolver_getitem_non_integral(self):
        v = python_pvector([1, 2])
        e = v.evolver()
        with pytest.raises(TypeError):
            _ = e["a"]

    def test_evolver_getitem_negative(self):
        v = python_pvector([1, 2, 3])
        e = v.evolver()
        assert e[-1] == 3

    def test_evolver_getitem_extra_tail(self):
        v = python_pvector([1, 2])
        e = v.evolver()
        e.append(3)
        assert e[2] == 3

    def test_evolver_setitem_negative(self):
        v = python_pvector([1, 2, 3])
        e = v.evolver()
        e[-1] = 99
        result = e.persistent()
        assert result.tolist() == [1, 2, 99]

    def test_evolver_delete(self):
        v = python_pvector([1, 2, 3])
        e = v.evolver()
        e.delete(1)
        result = e.persistent()
        assert result.tolist() == [1, 3]

    def test_evolver_delitem(self):
        v = python_pvector([1, 2, 3])
        e = v.evolver()
        del e[1]
        result = e.persistent()
        assert result.tolist() == [1, 3]

    def test_evolver_is_dirty_false(self):
        v = python_pvector([1, 2, 3])
        e = v.evolver()
        assert not e.is_dirty()

    def test_evolver_is_dirty_true_after_append(self):
        v = python_pvector([1, 2])
        e = v.evolver()
        e.append(3)
        assert e.is_dirty()

    def test_evolver_is_dirty_true_after_set(self):
        v = python_pvector([1, 2, 3])
        e = v.evolver()
        e[0] = 99
        assert e.is_dirty()

    def test_evolver_persistent_no_change(self):
        v = python_pvector([1, 2, 3])
        e = v.evolver()
        result = e.persistent()
        assert result is v

    def test_evolver_len(self):
        v = python_pvector([1, 2])
        e = v.evolver()
        e.append(3)
        assert len(e) == 3

    def test_evolver_setitem_in_tree(self):
        # Ensure tree-based set (_do_set through evolver)
        data = list(range(64))
        v = python_pvector(data)
        e = v.evolver()
        e[10] = 999
        result = e.persistent()
        expected = data[:]
        expected[10] = 999
        assert result.tolist() == expected

    def test_evolver_setitem_cached_leaf(self):
        # Set same leaf twice to hit cached_leafs path
        data = list(range(64))
        v = python_pvector(data)
        e = v.evolver()
        e[10] = 100
        e[11] = 110  # same leaf node, should use cached_leafs
        result = e.persistent()
        expected = data[:]
        expected[10] = 100
        expected[11] = 110
        assert result.tolist() == expected

    def test_evolver_multiple_tail_sets(self):
        # Set in tail twice to cover dirty_nodes check
        v = python_pvector([1, 2, 3])
        e = v.evolver()
        e[0] = 10
        e[1] = 20  # second set in tail, tail is already dirty
        result = e.persistent()
        assert result.tolist() == [10, 20, 3]

    def test_evolver_delitem_with_extra_tail(self):
        v = python_pvector([1, 2, 3])
        e = v.evolver()
        e.append(4)
        del e[1]
        result = e.persistent()
        assert result.tolist() == [1, 3, 4]

    def test_evolver_double_delete_covers_falsy_orig(self):
        # First delete resets orig_pvector to _EMPTY_PVECTOR (falsy)
        # Second delete hits the False branch at line 243
        v = python_pvector([1, 2, 3])
        e = v.evolver()
        del e[0]  # orig_pvector is truthy -> resets to empty
        del e[0]  # orig_pvector is _EMPTY_PVECTOR (falsy) -> skips to line 250
        result = e.persistent()
        assert result.tolist() == [3]

    def test_evolver_do_set_dirty_node(self):
        # Set two elements in different leaves to hit dirty_nodes path in _do_set
        # With 64 elements: root has 2 leaves, tail is empty
        data = list(range(64))
        v = python_pvector(data)
        e = v.evolver()
        e[0] = 100    # sets in leaf 0, also makes root dirty
        e[32] = 200   # sets in leaf 1, root is already dirty -> line 224
        result = e.persistent()
        expected = data[:]
        expected[0] = 100
        expected[32] = 200
        assert result.tolist() == expected


# ---------------------------------------------------------------------------
# Node-level / tree operations (large vectors)
# ---------------------------------------------------------------------------

class TestLargeVectorOperations:
    def test_large_vector_getitem(self):
        data = list(range(100))
        v = python_pvector(data)
        for i in range(100):
            assert v[i] == i

    def test_large_vector_set(self):
        data = list(range(100))
        v = python_pvector(data)
        v2 = v.set(50, -1)
        assert v2[50] == -1
        assert v[50] == 50  # original unchanged

    def test_push_tail_overflow(self):
        # Create a vector large enough to trigger tree overflow (_push_tail recursive path)
        data = list(range(BRANCH_FACTOR * 2 + 1))
        v = python_pvector(data)
        assert v.tolist() == data

    def test_very_large_vector(self):
        # Trigger _create_new_root overflow path
        data = list(range(BRANCH_FACTOR * BRANCH_FACTOR + BRANCH_FACTOR + 1))
        v = python_pvector(data)
        assert len(v) == len(data)
        assert v[0] == 0
        assert v[-1] == data[-1]

    def test_push_tail_recursive(self):
        # Create a vector large enough that _push_tail recurses (shift > SHIFT)
        # After overflow at ~1024 elements, shift becomes 10
        # Subsequent inserts call _push_tail with level=10 which recurses
        n = BRANCH_FACTOR * BRANCH_FACTOR + BRANCH_FACTOR * 2
        data = list(range(n))
        v = python_pvector(data)
        assert len(v) == n
        assert v.tolist() == data

    def test_push_tail_new_path(self):
        # Trigger the _push_tail branch where a new path is created (lines 398-399)
        # This happens when the parent doesn't have a child at sub_index
        # Need enough elements to fill the second-level subtree and start a new one
        n = BRANCH_FACTOR * BRANCH_FACTOR * 2 + BRANCH_FACTOR
        data = list(range(n))
        v = python_pvector(data)
        assert len(v) == n
        assert v[0] == 0
        assert v[-1] == data[-1]


# ---------------------------------------------------------------------------
# Factory functions
# ---------------------------------------------------------------------------

class TestPythonPvectorFactory:
    def test_python_pvector_empty(self):
        v = python_pvector()
        assert v.tolist() == []

    def test_python_pvector_iterable(self):
        v = python_pvector([1, 2, 3])
        assert v.tolist() == [1, 2, 3]

    def test_python_pvector_generator(self):
        v = python_pvector(x * 2 for x in range(3))
        assert v.tolist() == [0, 2, 4]


class TestVFactory:
    def test_v_empty(self):
        result = v()
        assert len(result) == 0

    def test_v_with_elements(self):
        result = v(1, 2, 3)
        assert result.tolist() == [1, 2, 3]


# ---------------------------------------------------------------------------
# Fill list (internal tree traversal)
# ---------------------------------------------------------------------------

class TestFillList:
    def test_fill_list_with_tree(self):
        # Build a vector with enough elements to have a non-trivial tree
        data = list(range(BRANCH_FACTOR + 5))
        v = python_pvector(data)
        assert v.tolist() == data
