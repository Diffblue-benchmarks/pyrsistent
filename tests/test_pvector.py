import operator
import pickle
import pytest

from pyrsistent._pvector import (
    PythonPVector,
    PVector,
    python_pvector,
    v,
    _bitcount,
    compare_pvector,
    _index_or_slice,
    BRANCH_FACTOR,
    SHIFT,
)


# ---------------------------------------------------------------------------
# _bitcount
# ---------------------------------------------------------------------------

def test_bitcount_zero():
    assert _bitcount(0) == 0


def test_bitcount_one():
    assert _bitcount(1) == 1


def test_bitcount_seven():
    # 7 = 0b111 -> 3 bits
    assert _bitcount(7) == 3


def test_bitcount_power_of_two():
    # 8 = 0b1000 -> 1 bit
    assert _bitcount(8) == 1


def test_bitcount_bitmask():
    # BIT_MASK = 31 = 0b11111 -> 5 bits
    assert _bitcount(31) == 5


# ---------------------------------------------------------------------------
# compare_pvector
# ---------------------------------------------------------------------------

def test_compare_pvector_equal():
    v1 = python_pvector([1, 2, 3])
    v2 = python_pvector([1, 2, 3])
    assert compare_pvector(v1, v2, operator.eq) is True


def test_compare_pvector_not_equal():
    v1 = python_pvector([1, 2, 3])
    v2 = python_pvector([1, 2, 4])
    assert compare_pvector(v1, v2, operator.eq) is False


def test_compare_pvector_with_plain_list():
    v1 = python_pvector([1, 2, 3])
    assert compare_pvector(v1, [1, 2, 3], operator.eq) is True


def test_compare_pvector_gt():
    v1 = python_pvector([2, 3])
    v2 = python_pvector([1, 3])
    assert compare_pvector(v1, v2, operator.gt) is True


# ---------------------------------------------------------------------------
# _index_or_slice
# ---------------------------------------------------------------------------

def test_index_or_slice_no_stop():
    assert _index_or_slice(3, None) == 3


def test_index_or_slice_with_stop():
    result = _index_or_slice(1, 4)
    assert result == slice(1, 4)


# ---------------------------------------------------------------------------
# PythonPVector construction
# ---------------------------------------------------------------------------

def test_pvector_new_creates_instance():
    pv = python_pvector([1, 2, 3])
    assert isinstance(pv, PythonPVector)


def test_pvector_new_empty():
    pv = python_pvector([])
    assert len(pv) == 0


def test_pvector_new_sets_count():
    pv = python_pvector([1, 2, 3])
    assert pv._count == 3


def test_pvector_new_sets_tail_offset():
    pv = python_pvector([1, 2, 3])
    assert pv._tail_offset == pv._count - len(pv._tail)


# ---------------------------------------------------------------------------
# __len__
# ---------------------------------------------------------------------------

def test_pvector_len_empty():
    pv = python_pvector([])
    assert len(pv) == 0


def test_pvector_len_nonempty():
    pv = python_pvector([1, 2, 3, 4, 5])
    assert len(pv) == 5


# ---------------------------------------------------------------------------
# __getitem__
# ---------------------------------------------------------------------------

def test_pvector_getitem_positive_index():
    pv = python_pvector([10, 20, 30])
    assert pv[0] == 10
    assert pv[1] == 20
    assert pv[2] == 30


def test_pvector_getitem_negative_index():
    pv = python_pvector([10, 20, 30])
    assert pv[-1] == 30
    assert pv[-2] == 20


def test_pvector_getitem_full_slice_returns_self():
    pv = python_pvector([1, 2, 3])
    result = pv[:]
    assert result is pv


def test_pvector_getitem_partial_slice():
    pv = python_pvector([1, 2, 3, 4, 5])
    result = pv[1:3]
    assert list(result) == [2, 3]


def test_pvector_getitem_index_error():
    pv = python_pvector([1, 2, 3])
    with pytest.raises(IndexError):
        _ = pv[10]


# ---------------------------------------------------------------------------
# __add__
# ---------------------------------------------------------------------------

def test_pvector_add():
    v1 = python_pvector([1, 2])
    v2 = python_pvector([3, 4])
    result = v1 + v2
    assert list(result) == [1, 2, 3, 4]


# ---------------------------------------------------------------------------
# __repr__ / __str__
# ---------------------------------------------------------------------------

def test_pvector_repr():
    pv = python_pvector([1, 2, 3])
    assert repr(pv) == 'pvector([1, 2, 3])'


def test_pvector_repr_empty():
    pv = python_pvector([])
    assert repr(pv) == 'pvector([])'


def test_pvector_str():
    pv = python_pvector([1, 2, 3])
    assert str(pv) == 'pvector([1, 2, 3])'


# ---------------------------------------------------------------------------
# __iter__
# ---------------------------------------------------------------------------

def test_pvector_iter():
    pv = python_pvector([1, 2, 3])
    assert list(pv) == [1, 2, 3]


def test_pvector_iter_empty():
    pv = python_pvector([])
    assert list(pv) == []


# ---------------------------------------------------------------------------
# __ne__ / __eq__
# ---------------------------------------------------------------------------

def test_pvector_ne_equal():
    v1 = python_pvector([1, 2, 3])
    v2 = python_pvector([1, 2, 3])
    assert not (v1 != v2)


def test_pvector_ne_different():
    v1 = python_pvector([1, 2, 3])
    v2 = python_pvector([1, 2, 4])
    assert v1 != v2


def test_pvector_eq_same_object():
    pv = python_pvector([1, 2, 3])
    assert pv == pv


def test_pvector_eq_equal_vectors():
    v1 = python_pvector([1, 2, 3])
    v2 = python_pvector([1, 2, 3])
    assert v1 == v2


def test_pvector_eq_different_vectors():
    v1 = python_pvector([1, 2, 3])
    v2 = python_pvector([1, 2, 4])
    assert not (v1 == v2)


def test_pvector_eq_with_list():
    pv = python_pvector([1, 2, 3])
    assert pv == [1, 2, 3]


def test_pvector_eq_different_length():
    v1 = python_pvector([1, 2, 3])
    v2 = python_pvector([1, 2])
    assert not (v1 == v2)


# ---------------------------------------------------------------------------
# __gt__ / __lt__ / __ge__ / __le__
# ---------------------------------------------------------------------------

def test_pvector_gt():
    v1 = python_pvector([2, 3])
    v2 = python_pvector([1, 3])
    assert v1 > v2


def test_pvector_gt_false():
    v1 = python_pvector([1, 3])
    v2 = python_pvector([2, 3])
    assert not (v1 > v2)


def test_pvector_lt():
    v1 = python_pvector([1, 2])
    v2 = python_pvector([1, 3])
    assert v1 < v2


def test_pvector_ge_equal():
    v1 = python_pvector([1, 2, 3])
    v2 = python_pvector([1, 2, 3])
    assert v1 >= v2


def test_pvector_ge_greater():
    v1 = python_pvector([2, 3])
    v2 = python_pvector([1, 3])
    assert v1 >= v2


def test_pvector_le_equal():
    v1 = python_pvector([1, 2, 3])
    v2 = python_pvector([1, 2, 3])
    assert v1 <= v2


def test_pvector_le_less():
    v1 = python_pvector([1, 2])
    v2 = python_pvector([1, 3])
    assert v1 <= v2


# ---------------------------------------------------------------------------
# __mul__
# ---------------------------------------------------------------------------

def test_pvector_mul_zero():
    pv = python_pvector([1, 2, 3])
    result = pv * 0
    assert len(result) == 0


def test_pvector_mul_negative():
    pv = python_pvector([1, 2, 3])
    result = pv * -1
    assert len(result) == 0


def test_pvector_mul_one():
    pv = python_pvector([1, 2, 3])
    result = pv * 1
    assert result is pv


def test_pvector_mul_many():
    pv = python_pvector([1, 2])
    result = pv * 3
    assert list(result) == [1, 2, 1, 2, 1, 2]


def test_pvector_rmul():
    pv = python_pvector([1, 2])
    result = 3 * pv
    assert list(result) == [1, 2, 1, 2, 1, 2]


def test_pvector_mul_empty():
    pv = python_pvector([])
    result = pv * 5
    assert len(result) == 0


# ---------------------------------------------------------------------------
# tolist / _totuple
# ---------------------------------------------------------------------------

def test_pvector_tolist_empty():
    pv = python_pvector([])
    assert pv.tolist() == []


def test_pvector_tolist():
    pv = python_pvector([1, 2, 3])
    assert pv.tolist() == [1, 2, 3]


def test_pvector_tolist_large():
    data = list(range(100))
    pv = python_pvector(data)
    assert pv.tolist() == data


def test_pvector_totuple():
    pv = python_pvector([1, 2, 3])
    assert pv._totuple() == (1, 2, 3)


# ---------------------------------------------------------------------------
# __hash__
# ---------------------------------------------------------------------------

def test_pvector_hash_equal_vectors():
    v1 = python_pvector([1, 2, 3])
    v2 = python_pvector([1, 2, 3])
    assert hash(v1) == hash(v2)


def test_pvector_hash_different_vectors():
    v1 = python_pvector([1, 2, 3])
    v2 = python_pvector([1, 2, 4])
    assert hash(v1) != hash(v2)


# ---------------------------------------------------------------------------
# transform
# ---------------------------------------------------------------------------

def test_pvector_transform():
    pv = python_pvector([1, 2, 3])
    result = pv.transform([1], lambda x: x * 10)
    assert result[1] == 20


# ---------------------------------------------------------------------------
# __reduce__ / pickling
# ---------------------------------------------------------------------------

def test_pvector_pickle_roundtrip():
    pv = python_pvector([1, 2, 3])
    data = pickle.dumps(pv)
    restored = pickle.loads(data)
    assert list(restored) == [1, 2, 3]


# ---------------------------------------------------------------------------
# mset
# ---------------------------------------------------------------------------

def test_pvector_mset():
    pv = python_pvector([1, 2, 3])
    result = pv.mset(0, 10, 2, 30)
    assert list(result) == [10, 2, 30]


def test_pvector_mset_odd_args_raises():
    pv = python_pvector([1, 2, 3])
    with pytest.raises(TypeError):
        pv.mset(0, 10, 2)


# ---------------------------------------------------------------------------
# Evolver
# ---------------------------------------------------------------------------

def test_pvector_evolver_returns_evolver_instance():
    pv = python_pvector([1, 2, 3])
    e = pv.evolver()
    assert isinstance(e, PythonPVector.Evolver)


def test_pvector_evolver_getitem_positive():
    pv = python_pvector([1, 2, 3])
    e = pv.evolver()
    assert e[0] == 1
    assert e[1] == 2
    assert e[2] == 3


def test_pvector_evolver_getitem_negative():
    pv = python_pvector([1, 2, 3])
    e = pv.evolver()
    assert e[-1] == 3


def test_pvector_evolver_getitem_invalid_type():
    pv = python_pvector([1, 2, 3])
    e = pv.evolver()
    with pytest.raises(TypeError):
        _ = e['key']


def test_pvector_evolver_getitem_extra_tail():
    pv = python_pvector([1, 2, 3])
    e = pv.evolver()
    e.append(4)
    assert e[3] == 4


def test_pvector_evolver_append():
    pv = python_pvector([1, 2, 3])
    e = pv.evolver()
    e.append(4)
    result = e.persistent()
    assert list(result) == [1, 2, 3, 4]


def test_pvector_evolver_extend():
    pv = python_pvector([1, 2])
    e = pv.evolver()
    e.extend([3, 4, 5])
    result = e.persistent()
    assert list(result) == [1, 2, 3, 4, 5]


def test_pvector_evolver_set():
    pv = python_pvector([1, 2, 3])
    e = pv.evolver()
    e.set(1, 20)
    result = e.persistent()
    assert result[1] == 20


def test_pvector_evolver_setitem_basic():
    pv = python_pvector([1, 2, 3])
    e = pv.evolver()
    e[0] = 100
    result = e.persistent()
    assert result[0] == 100


def test_pvector_evolver_setitem_negative_index():
    pv = python_pvector([1, 2, 3])
    e = pv.evolver()
    e[-1] = 99
    result = e.persistent()
    assert result[2] == 99


def test_pvector_evolver_setitem_extra_tail():
    pv = python_pvector([1, 2, 3])
    e = pv.evolver()
    e.append(4)
    e[3] = 40
    result = e.persistent()
    assert result[3] == 40


def test_pvector_evolver_setitem_append_at_end():
    pv = python_pvector([1, 2, 3])
    e = pv.evolver()
    e[3] = 4
    result = e.persistent()
    assert list(result) == [1, 2, 3, 4]


def test_pvector_evolver_setitem_invalid_type():
    pv = python_pvector([1, 2, 3])
    e = pv.evolver()
    with pytest.raises(TypeError):
        e['key'] = 10


def test_pvector_evolver_setitem_out_of_range():
    pv = python_pvector([1, 2, 3])
    e = pv.evolver()
    with pytest.raises(IndexError):
        e[10] = 100


def test_pvector_evolver_setitem_tail_region():
    # vector with tree: first BRANCH_FACTOR in tree, rest in tail
    data = list(range(35))
    pv = python_pvector(data)
    e = pv.evolver()
    e[33] = 99
    result = e.persistent()
    assert result[33] == 99


def test_pvector_evolver_setitem_tail_region_twice():
    # Second set in the same tail region uses the already-dirty tail
    data = list(range(35))
    pv = python_pvector(data)
    e = pv.evolver()
    e[33] = 99
    e[34] = 100
    result = e.persistent()
    assert result[33] == 99
    assert result[34] == 100


def test_pvector_evolver_setitem_cached_leaf():
    # Setting the same position twice should reuse the cached leaf node
    data = list(range(100))
    pv = python_pvector(data)
    e = pv.evolver()
    e[0] = 500
    e[0] = 600
    result = e.persistent()
    assert result[0] == 600


def test_pvector_evolver_set_in_trie():
    data = list(range(100))
    pv = python_pvector(data)
    e = pv.evolver()
    e[50] = 500
    result = e.persistent()
    assert result[50] == 500
    assert result[49] == 49


def test_pvector_evolver_delete():
    pv = python_pvector([1, 2, 3])
    e = pv.evolver()
    e.delete(1)
    result = e.persistent()
    assert list(result) == [1, 3]


def test_pvector_evolver_delitem():
    pv = python_pvector([1, 2, 3])
    e = pv.evolver()
    del e[1]
    result = e.persistent()
    assert list(result) == [1, 3]


def test_pvector_evolver_persistent_not_dirty():
    pv = python_pvector([1, 2, 3])
    e = pv.evolver()
    result = e.persistent()
    assert result is pv


def test_pvector_evolver_persistent_dirty():
    pv = python_pvector([1, 2, 3])
    e = pv.evolver()
    e.append(4)
    result = e.persistent()
    assert list(result) == [1, 2, 3, 4]


def test_pvector_evolver_len():
    pv = python_pvector([1, 2, 3])
    e = pv.evolver()
    assert len(e) == 3
    e.append(4)
    assert len(e) == 4


def test_pvector_evolver_is_dirty_false():
    pv = python_pvector([1, 2, 3])
    e = pv.evolver()
    assert not e.is_dirty()


def test_pvector_evolver_is_dirty_true_after_append():
    pv = python_pvector([1, 2, 3])
    e = pv.evolver()
    e.append(10)
    assert e.is_dirty()


def test_pvector_evolver_is_dirty_true_after_set():
    pv = python_pvector([1, 2, 3])
    e = pv.evolver()
    e[0] = 99
    assert e.is_dirty()


def test_pvector_evolver_negative_index_extra_tail():
    pv = python_pvector([1, 2, 3])
    e = pv.evolver()
    e.append(4)
    e.append(5)
    assert e[-1] == 5
    assert e[-2] == 4


# ---------------------------------------------------------------------------
# set
# ---------------------------------------------------------------------------

def test_pvector_set_positive_index():
    pv = python_pvector([1, 2, 3])
    result = pv.set(1, 20)
    assert list(result) == [1, 20, 3]


def test_pvector_set_negative_index():
    pv = python_pvector([1, 2, 3])
    result = pv.set(-1, 30)
    assert list(result) == [1, 2, 30]


def test_pvector_set_append_at_end():
    pv = python_pvector([1, 2, 3])
    result = pv.set(3, 4)
    assert list(result) == [1, 2, 3, 4]


def test_pvector_set_invalid_type():
    pv = python_pvector([1, 2, 3])
    with pytest.raises(TypeError):
        pv.set('key', 10)


def test_pvector_set_out_of_range():
    pv = python_pvector([1, 2, 3])
    with pytest.raises(IndexError):
        pv.set(10, 100)


def test_pvector_set_tail_element():
    pv = python_pvector([1, 2, 3])
    result = pv.set(2, 30)
    assert result[2] == 30


def test_pvector_set_in_trie():
    data = list(range(100))
    pv = python_pvector(data)
    result = pv.set(50, 500)
    assert result[50] == 500
    assert result[49] == 49
    assert result[51] == 51


# ---------------------------------------------------------------------------
# append
# ---------------------------------------------------------------------------

def test_pvector_append():
    pv = python_pvector([1, 2, 3])
    result = pv.append(4)
    assert list(result) == [1, 2, 3, 4]


def test_pvector_append_empty():
    pv = python_pvector([])
    result = pv.append(1)
    assert list(result) == [1]


def test_pvector_append_many():
    pv = python_pvector([])
    for i in range(100):
        pv = pv.append(i)
    assert list(pv) == list(range(100))


# ---------------------------------------------------------------------------
# extend
# ---------------------------------------------------------------------------

def test_pvector_extend():
    pv = python_pvector([1, 2, 3])
    result = pv.extend([4, 5, 6])
    assert list(result) == [1, 2, 3, 4, 5, 6]


def test_pvector_extend_empty_returns_self():
    pv = python_pvector([1, 2, 3])
    result = pv.extend([])
    assert result is pv


def test_pvector_extend_another_pvector():
    v1 = python_pvector([1, 2, 3])
    v2 = python_pvector([4, 5, 6])
    result = v1.extend(v2)
    assert list(result) == [1, 2, 3, 4, 5, 6]


def test_pvector_extend_large():
    pv = python_pvector([])
    data = list(range(200))
    result = pv.extend(data)
    assert list(result) == data


# ---------------------------------------------------------------------------
# index
# ---------------------------------------------------------------------------

def test_pvector_index():
    pv = python_pvector([1, 2, 3, 2])
    assert pv.index(2) == 1


def test_pvector_index_with_range():
    pv = python_pvector([1, 2, 3, 2])
    assert pv.index(2, 2) == 3


def test_pvector_index_not_found():
    pv = python_pvector([1, 2, 3])
    with pytest.raises(ValueError):
        pv.index(10)


# ---------------------------------------------------------------------------
# count
# ---------------------------------------------------------------------------

def test_pvector_count():
    pv = python_pvector([1, 2, 3, 2, 1])
    assert pv.count(1) == 2
    assert pv.count(2) == 2
    assert pv.count(3) == 1


def test_pvector_count_not_present():
    pv = python_pvector([1, 2, 3])
    assert pv.count(10) == 0


# ---------------------------------------------------------------------------
# delete
# ---------------------------------------------------------------------------

def test_pvector_delete_single():
    pv = python_pvector([1, 2, 3, 4, 5])
    result = pv.delete(1)
    assert list(result) == [1, 3, 4, 5]


def test_pvector_delete_range():
    pv = python_pvector([1, 2, 3, 4, 5])
    result = pv.delete(1, 3)
    assert list(result) == [1, 4, 5]


# ---------------------------------------------------------------------------
# remove
# ---------------------------------------------------------------------------

def test_pvector_remove():
    pv = python_pvector([1, 2, 3, 2, 1])
    result = pv.remove(2)
    assert list(result) == [1, 3, 2, 1]


def test_pvector_remove_not_found():
    pv = python_pvector([1, 2, 3])
    with pytest.raises(ValueError):
        pv.remove(10)


# ---------------------------------------------------------------------------
# python_pvector factory
# ---------------------------------------------------------------------------

def test_python_pvector_no_args():
    pv = python_pvector()
    assert len(pv) == 0


def test_python_pvector_from_list():
    pv = python_pvector([1, 2, 3])
    assert list(pv) == [1, 2, 3]


# ---------------------------------------------------------------------------
# v factory
# ---------------------------------------------------------------------------

def test_v_empty():
    result = v()
    assert len(result) == 0


def test_v_with_elements():
    result = v(1, 2, 3)
    assert list(result) == [1, 2, 3]


# ---------------------------------------------------------------------------
# Large vector / trie tests
# ---------------------------------------------------------------------------

def test_pvector_large_trie_access():
    data = list(range(1000))
    pv = python_pvector(data)
    assert len(pv) == 1000
    for i in range(1000):
        assert pv[i] == i


def test_pvector_overflow_root():
    # More than 32*32 = 1024 elements forces a root overflow (new level in trie)
    data = list(range(1100))
    pv = python_pvector(data)
    assert len(pv) == 1100
    assert pv[0] == 0
    assert pv[500] == 500
    assert pv[1099] == 1099


def test_pvector_set_in_deep_trie():
    # set() on element stored in multi-level trie
    data = list(range(1100))
    pv = python_pvector(data)
    result = pv.set(500, 9999)
    assert result[500] == 9999
    assert result[499] == 499
    assert result[501] == 501


def test_pvector_evolver_set_in_deep_trie():
    data = list(range(1100))
    pv = python_pvector(data)
    e = pv.evolver()
    e[500] = 9999
    result = e.persistent()
    assert result[500] == 9999
