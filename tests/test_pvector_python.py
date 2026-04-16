import os
import pickle
import pytest
from pyrsistent._pvector import (
    PythonPVector, python_pvector, _bitcount, compare_pvector,
    _index_or_slice, _EMPTY_PVECTOR, SHIFT, BRANCH_FACTOR
)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def pv(*elements):
    """Build a PythonPVector from arguments (always uses Python implementation)."""
    return python_pvector(elements)


def pv_from(iterable):
    return python_pvector(iterable)


# ---------------------------------------------------------------------------
# _bitcount
# ---------------------------------------------------------------------------

def test_bitcount_zero():
    assert _bitcount(0) == 0


def test_bitcount_positive():
    assert _bitcount(7) == 3


def test_bitcount_one():
    assert _bitcount(1) == 1


# ---------------------------------------------------------------------------
# compare_pvector
# ---------------------------------------------------------------------------

def test_compare_pvector_equal():
    import operator
    v1 = pv(1, 2, 3)
    v2 = pv(1, 2, 3)
    assert compare_pvector(v1, v2, operator.eq) is True


def test_compare_pvector_not_equal():
    import operator
    v1 = pv(1, 2, 3)
    v2 = pv(1, 2, 4)
    assert compare_pvector(v1, v2, operator.eq) is False


def test_compare_pvector_with_list():
    import operator
    v1 = pv(1, 2, 3)
    assert compare_pvector(v1, [1, 2, 3], operator.eq) is True


# ---------------------------------------------------------------------------
# _index_or_slice
# ---------------------------------------------------------------------------

def test_index_or_slice_no_stop():
    assert _index_or_slice(3, None) == 3


def test_index_or_slice_with_stop():
    result = _index_or_slice(1, 4)
    assert isinstance(result, slice)
    assert result.start == 1
    assert result.stop == 4


# ---------------------------------------------------------------------------
# PythonPVector basic construction and length
# ---------------------------------------------------------------------------

def test_new_empty_vector():
    v = python_pvector()
    assert len(v) == 0


def test_new_vector_with_elements():
    v = pv(1, 2, 3)
    assert len(v) == 3


# ---------------------------------------------------------------------------
# __getitem__
# ---------------------------------------------------------------------------

def test_getitem_positive_index():
    v = pv(10, 20, 30)
    assert v[0] == 10
    assert v[2] == 30


def test_getitem_negative_index():
    v = pv(10, 20, 30)
    assert v[-1] == 30
    assert v[-3] == 10


def test_getitem_slice_full():
    v = pv(1, 2, 3)
    assert v[:] is v


def test_getitem_slice_partial():
    v = pv(1, 2, 3, 4)
    result = v[1:3]
    assert list(result) == [2, 3]


# ---------------------------------------------------------------------------
# __add__
# ---------------------------------------------------------------------------

def test_add_two_vectors():
    v1 = pv(1, 2)
    v2 = pv(3, 4)
    result = v1 + v2
    assert list(result) == [1, 2, 3, 4]


# ---------------------------------------------------------------------------
# __repr__ and __str__
# ---------------------------------------------------------------------------

def test_repr():
    v = pv(1, 2, 3)
    assert repr(v) == 'pvector([1, 2, 3])'


def test_str():
    v = pv(1, 2, 3)
    assert str(v) == 'pvector([1, 2, 3])'


# ---------------------------------------------------------------------------
# __iter__
# ---------------------------------------------------------------------------

def test_iter():
    v = pv(1, 2, 3)
    assert list(v) == [1, 2, 3]


# ---------------------------------------------------------------------------
# __ne__, __eq__, comparison operators
# ---------------------------------------------------------------------------

def test_eq_same_object():
    v = pv(1, 2, 3)
    assert v == v


def test_eq_equal_vectors():
    assert pv(1, 2, 3) == pv(1, 2, 3)


def test_ne_different_vectors():
    assert pv(1, 2) != pv(1, 3)


def test_gt():
    assert pv(2, 3) > pv(1, 3)


def test_lt():
    assert pv(1, 3) < pv(2, 3)


def test_ge():
    assert pv(2, 3) >= pv(2, 3)


def test_le():
    assert pv(1, 3) <= pv(2, 3)


# ---------------------------------------------------------------------------
# __mul__ / __rmul__
# ---------------------------------------------------------------------------

def test_mul_zero():
    v = pv(1, 2, 3)
    assert v * 0 is _EMPTY_PVECTOR


def test_mul_negative():
    v = pv(1, 2)
    assert v * -1 is _EMPTY_PVECTOR


def test_mul_one():
    v = pv(1, 2)
    assert v * 1 is v


def test_mul_two():
    v = pv(1, 2)
    result = v * 2
    assert list(result) == [1, 2, 1, 2]


def test_rmul():
    v = pv(1, 2)
    result = 3 * v
    assert list(result) == [1, 2, 1, 2, 1, 2]


def test_mul_empty():
    result = _EMPTY_PVECTOR * 5
    assert result is _EMPTY_PVECTOR


# ---------------------------------------------------------------------------
# tolist / _totuple
# ---------------------------------------------------------------------------

def test_tolist_empty():
    assert python_pvector().tolist() == []


def test_tolist_nonempty():
    assert pv(1, 2, 3).tolist() == [1, 2, 3]


def test_totuple():
    assert pv(1, 2, 3)._totuple() == (1, 2, 3)


# ---------------------------------------------------------------------------
# __hash__
# ---------------------------------------------------------------------------

def test_hash_equal_vectors():
    assert hash(pv(1, 2, 3)) == hash(pv(1, 2, 3))


def test_hash_in_set():
    s = {pv(1, 2), pv(1, 2)}
    assert len(s) == 1


# ---------------------------------------------------------------------------
# transform
# ---------------------------------------------------------------------------

def test_transform_simple():
    v = pv(1, 2, 3)
    result = v.transform([1], lambda x: x * 10)
    assert result[1] == 20


# ---------------------------------------------------------------------------
# __reduce__ (pickle)
# ---------------------------------------------------------------------------

def test_reduce_pickle():
    v = pv(1, 2, 3)
    pickled = pickle.dumps(v)
    restored = pickle.loads(pickled)
    assert list(restored) == [1, 2, 3]


# ---------------------------------------------------------------------------
# mset
# ---------------------------------------------------------------------------

def test_mset_basic():
    v = pv(1, 2, 3)
    result = v.mset(0, 10, 2, 30)
    assert list(result) == [10, 2, 30]


def test_mset_odd_args_raises():
    v = pv(1, 2, 3)
    with pytest.raises(TypeError):
        v.mset(0, 1, 2)


# ---------------------------------------------------------------------------
# set
# ---------------------------------------------------------------------------

def test_set_in_tail():
    v = pv(1, 2, 3)
    result = v.set(2, 99)
    assert result[2] == 99
    assert v[2] == 3


def test_set_negative_index():
    v = pv(1, 2, 3)
    result = v.set(-1, 99)
    assert result[2] == 99


def test_set_append_at_end():
    v = pv(1, 2, 3)
    result = v.set(3, 4)
    assert list(result) == [1, 2, 3, 4]


def test_set_out_of_range_raises():
    v = pv(1, 2, 3)
    with pytest.raises(IndexError):
        v.set(10, 99)


def test_set_invalid_type_raises():
    v = pv(1, 2, 3)
    with pytest.raises(TypeError):
        v.set('a', 99)


def test_set_in_root():
    # Build a vector large enough to have root nodes
    v = pv_from(range(BRANCH_FACTOR + 5))
    result = v.set(0, 999)
    assert result[0] == 999
    assert v[0] == 0


# ---------------------------------------------------------------------------
# append
# ---------------------------------------------------------------------------

def test_append_to_empty():
    result = _EMPTY_PVECTOR.append(1)
    assert list(result) == [1]


def test_append_multiple():
    v = pv(1, 2)
    result = v.append(3).append(4)
    assert list(result) == [1, 2, 3, 4]


def test_append_fills_tail():
    # Fill exactly to trigger a new root creation
    v = pv_from(range(BRANCH_FACTOR))
    result = v.append(BRANCH_FACTOR)
    assert len(result) == BRANCH_FACTOR + 1
    assert result[BRANCH_FACTOR] == BRANCH_FACTOR


# ---------------------------------------------------------------------------
# extend
# ---------------------------------------------------------------------------

def test_extend_empty():
    v = pv(1, 2)
    assert v.extend([]) is v


def test_extend_nonempty():
    v = pv(1, 2)
    result = v.extend([3, 4, 5])
    assert list(result) == [1, 2, 3, 4, 5]


def test_extend_large():
    v = pv_from(range(100))
    result = v.extend(range(100, 200))
    assert len(result) == 200
    assert result[150] == 150


def test_extend_pvector():
    v1 = pv(1, 2)
    v2 = pv(3, 4)
    result = v1.extend(v2)
    assert list(result) == [1, 2, 3, 4]


# ---------------------------------------------------------------------------
# index / count
# ---------------------------------------------------------------------------

def test_index():
    v = pv(1, 2, 3, 2)
    assert v.index(2) == 1


def test_index_with_range():
    v = pv(1, 2, 3, 2)
    assert v.index(2, 2) == 3


def test_count():
    v = pv(1, 2, 2, 3)
    assert v.count(2) == 2


# ---------------------------------------------------------------------------
# delete / remove
# ---------------------------------------------------------------------------

def test_delete_single():
    v = pv(1, 2, 3, 4)
    result = v.delete(1)
    assert list(result) == [1, 3, 4]


def test_delete_range():
    v = pv(1, 2, 3, 4, 5)
    result = v.delete(1, 3)
    assert list(result) == [1, 4, 5]


def test_remove_first_occurrence():
    v = pv(1, 2, 3, 2)
    result = v.remove(2)
    assert list(result) == [1, 3, 2]


# ---------------------------------------------------------------------------
# evolver
# ---------------------------------------------------------------------------

def test_evolver_append():
    v = pv(1, 2, 3)
    e = v.evolver()
    e.append(4)
    assert len(e) == 4
    assert e[3] == 4


def test_evolver_extend():
    v = pv(1, 2)
    e = v.evolver()
    e.extend([3, 4])
    assert len(e) == 4


def test_evolver_set():
    v = pv(1, 2, 3)
    e = v.evolver()
    e.set(1, 99)
    assert e[1] == 99


def test_evolver_setitem():
    v = pv(1, 2, 3)
    e = v.evolver()
    e[0] = 10
    assert e[0] == 10


def test_evolver_setitem_negative():
    v = pv(1, 2, 3)
    e = v.evolver()
    e[-1] = 99
    assert e[2] == 99


def test_evolver_setitem_append_at_end():
    v = pv(1, 2)
    e = v.evolver()
    e[2] = 3
    assert len(e) == 3


def test_evolver_setitem_out_of_range_raises():
    v = pv(1, 2)
    e = v.evolver()
    with pytest.raises(IndexError):
        e[10] = 99


def test_evolver_setitem_invalid_type_raises():
    v = pv(1, 2)
    e = v.evolver()
    with pytest.raises(TypeError):
        e['a'] = 99


def test_evolver_getitem_in_extra_tail():
    v = pv(1, 2)
    e = v.evolver()
    e.append(100)
    assert e[2] == 100


def test_evolver_getitem_negative_in_extra_tail():
    v = pv(1, 2)
    e = v.evolver()
    e.append(100)
    assert e[-1] == 100


def test_evolver_getitem_invalid_type_raises():
    v = pv(1, 2, 3)
    e = v.evolver()
    with pytest.raises(TypeError):
        _ = e['a']


def test_evolver_delete():
    v = pv(1, 2, 3)
    e = v.evolver()
    e.delete(1)
    result = e.persistent()
    assert list(result) == [1, 3]


def test_evolver_delitem():
    v = pv(1, 2, 3)
    e = v.evolver()
    del e[1]
    result = e.persistent()
    assert list(result) == [1, 3]


def test_evolver_len():
    v = pv(1, 2, 3)
    e = v.evolver()
    assert len(e) == 3


def test_evolver_is_dirty_false():
    v = pv(1, 2, 3)
    e = v.evolver()
    assert not e.is_dirty()


def test_evolver_is_dirty_true():
    v = pv(1, 2, 3)
    e = v.evolver()
    e[0] = 99
    assert e.is_dirty()


def test_evolver_persistent_unchanged():
    v = pv(1, 2, 3)
    e = v.evolver()
    result = e.persistent()
    assert result is v


def test_evolver_persistent_changed():
    v = pv(1, 2, 3)
    e = v.evolver()
    e.append(4)
    result = e.persistent()
    assert list(result) == [1, 2, 3, 4]


def test_evolver_setitem_in_root():
    v = pv_from(range(BRANCH_FACTOR + 5))
    e = v.evolver()
    e[0] = 999
    result = e.persistent()
    assert result[0] == 999


def test_evolver_setitem_tail():
    v = pv_from(range(BRANCH_FACTOR + 3))
    e = v.evolver()
    e[BRANCH_FACTOR + 1] = 999
    result = e.persistent()
    assert result[BRANCH_FACTOR + 1] == 999


# ---------------------------------------------------------------------------
# python_pvector / v factory functions
# ---------------------------------------------------------------------------

def test_python_pvector_empty():
    v = python_pvector()
    assert len(v) == 0


def test_python_pvector_iterable():
    v = python_pvector([1, 2, 3])
    assert list(v) == [1, 2, 3]


# ---------------------------------------------------------------------------
# Large vector tests (push_tail / create_new_root overflow)
# ---------------------------------------------------------------------------

def test_large_vector_construction():
    # More than BRANCH_FACTOR^2 to exercise multi-level trie
    size = BRANCH_FACTOR * BRANCH_FACTOR + 1
    v = pv_from(range(size))
    assert len(v) == size
    assert v[0] == 0
    assert v[size - 1] == size - 1


def test_large_vector_set_in_root():
    size = BRANCH_FACTOR * BRANCH_FACTOR + 1
    v = pv_from(range(size))
    result = v.set(50, 9999)
    assert result[50] == 9999
    assert v[50] == 50


def test_push_tail_descend_existing_child():
    # Requires level > SHIFT and an existing child slot (lines 393-396).
    # Overflow to shift=10 happens at ~1057 elements; push at ~1089 descends into root[1].
    size = BRANCH_FACTOR * BRANCH_FACTOR + BRANCH_FACTOR + BRANCH_FACTOR + 1
    v = pv_from(range(size))
    assert len(v) == size
    assert v[0] == 0
    assert v[size - 1] == size - 1
    # Verify elements in trie interior are intact
    assert v[BRANCH_FACTOR * BRANCH_FACTOR] == BRANCH_FACTOR * BRANCH_FACTOR


def test_push_tail_alloc_new_path():
    # Requires level > SHIFT and no existing child slot (lines 398-399).
    # Happens when the second level-1 subtree overflows and a third slot is needed (~2081 elements).
    size = BRANCH_FACTOR * BRANCH_FACTOR * 2 + BRANCH_FACTOR + 1
    v = pv_from(range(size))
    assert len(v) == size
    assert v[0] == 0
    assert v[size - 1] == size - 1
    assert v[BRANCH_FACTOR * BRANCH_FACTOR * 2] == BRANCH_FACTOR * BRANCH_FACTOR * 2
