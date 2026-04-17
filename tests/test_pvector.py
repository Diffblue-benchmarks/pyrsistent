import operator
import os
import pickle
import pytest

# Force Python implementation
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


# --- _bitcount ---

def test_bitcount_zero():
    assert _bitcount(0) == 0


def test_bitcount_one():
    assert _bitcount(1) == 1


def test_bitcount_five():
    # 5 == 0b101 -> 2 ones
    assert _bitcount(5) == 2


def test_bitcount_seven():
    # 7 == 0b111 -> 3 ones
    assert _bitcount(7) == 3


# --- compare_pvector ---

def test_compare_pvector_eq_equal():
    v1 = python_pvector([1, 2, 3])
    v2 = python_pvector([1, 2, 3])
    assert compare_pvector(v1, v2, operator.eq) is True


def test_compare_pvector_eq_not_equal():
    v1 = python_pvector([1, 2, 3])
    v2 = python_pvector([1, 2, 4])
    assert compare_pvector(v1, v2, operator.eq) is False


def test_compare_pvector_with_plain_list():
    v1 = python_pvector([1, 2, 3])
    assert compare_pvector(v1, [1, 2, 3], operator.eq) is True


def test_compare_pvector_lt():
    v1 = python_pvector([1, 2])
    v2 = python_pvector([1, 3])
    assert compare_pvector(v1, v2, operator.lt) is True


def test_compare_pvector_gt():
    v1 = python_pvector([1, 3])
    v2 = python_pvector([1, 2])
    assert compare_pvector(v1, v2, operator.gt) is True


# --- _index_or_slice ---

def test_index_or_slice_no_stop():
    assert _index_or_slice(3, None) == 3


def test_index_or_slice_with_stop():
    result = _index_or_slice(1, 4)
    assert result == slice(1, 4)


def test_index_or_slice_with_stop_zero():
    result = _index_or_slice(0, 2)
    assert result == slice(0, 2)


# --- PythonPVector construction and basic ops ---

def test_pvector_empty():
    pv = python_pvector()
    assert len(pv) == 0


def test_pvector_from_list():
    pv = python_pvector([1, 2, 3])
    assert len(pv) == 3


def test_pvector_getitem():
    pv = python_pvector([10, 20, 30])
    assert pv[0] == 10
    assert pv[1] == 20
    assert pv[2] == 30


def test_pvector_getitem_negative():
    pv = python_pvector([10, 20, 30])
    assert pv[-1] == 30
    assert pv[-2] == 20


def test_pvector_getitem_slice_full():
    pv = python_pvector([1, 2, 3])
    result = pv[:]
    assert result is pv


def test_pvector_getitem_slice_partial():
    pv = python_pvector([1, 2, 3, 4, 5])
    result = pv[1:3]
    assert result.tolist() == [2, 3]


def test_pvector_add():
    v1 = python_pvector([1, 2])
    v2 = python_pvector([3, 4])
    result = v1 + v2
    assert result.tolist() == [1, 2, 3, 4]


def test_pvector_repr():
    pv = python_pvector([1, 2, 3])
    assert repr(pv) == 'pvector([1, 2, 3])'


def test_pvector_str():
    pv = python_pvector([1, 2, 3])
    assert str(pv) == 'pvector([1, 2, 3])'


def test_pvector_iter():
    pv = python_pvector([1, 2, 3])
    assert list(pv) == [1, 2, 3]


def test_pvector_ne_equal():
    v1 = python_pvector([1, 2])
    v2 = python_pvector([1, 2])
    assert not (v1 != v2)


def test_pvector_ne_different():
    v1 = python_pvector([1, 2])
    v2 = python_pvector([1, 3])
    assert v1 != v2


def test_pvector_eq_same_object():
    pv = python_pvector([1, 2])
    assert pv == pv


def test_pvector_eq_different_object_same_values():
    v1 = python_pvector([1, 2, 3])
    v2 = python_pvector([1, 2, 3])
    assert v1 == v2


def test_pvector_eq_different_length():
    v1 = python_pvector([1, 2])
    v2 = python_pvector([1, 2, 3])
    assert v1 != v2


def test_pvector_gt():
    v1 = python_pvector([1, 3])
    v2 = python_pvector([1, 2])
    assert v1 > v2


def test_pvector_lt():
    v1 = python_pvector([1, 2])
    v2 = python_pvector([1, 3])
    assert v1 < v2


def test_pvector_ge_equal():
    v1 = python_pvector([1, 2])
    v2 = python_pvector([1, 2])
    assert v1 >= v2


def test_pvector_ge_greater():
    v1 = python_pvector([1, 3])
    v2 = python_pvector([1, 2])
    assert v1 >= v2


def test_pvector_le_equal():
    v1 = python_pvector([1, 2])
    v2 = python_pvector([1, 2])
    assert v1 <= v2


def test_pvector_le_less():
    v1 = python_pvector([1, 2])
    v2 = python_pvector([1, 3])
    assert v1 <= v2


def test_pvector_mul_zero():
    pv = python_pvector([1, 2, 3])
    result = pv * 0
    assert result is _EMPTY_PVECTOR


def test_pvector_mul_negative():
    pv = python_pvector([1, 2, 3])
    result = pv * -1
    assert result is _EMPTY_PVECTOR


def test_pvector_mul_one():
    pv = python_pvector([1, 2, 3])
    result = pv * 1
    assert result is pv


def test_pvector_mul_many():
    pv = python_pvector([1, 2])
    result = pv * 3
    assert result.tolist() == [1, 2, 1, 2, 1, 2]


def test_pvector_rmul():
    pv = python_pvector([1, 2])
    result = 3 * pv
    assert result.tolist() == [1, 2, 1, 2, 1, 2]


def test_pvector_mul_empty():
    result = _EMPTY_PVECTOR * 5
    assert result is _EMPTY_PVECTOR


def test_pvector_tolist():
    pv = python_pvector([1, 2, 3])
    assert pv.tolist() == [1, 2, 3]


def test_pvector_totuple():
    pv = python_pvector([1, 2, 3])
    assert pv._totuple() == (1, 2, 3)


def test_pvector_hash():
    v1 = python_pvector([1, 2, 3])
    v2 = python_pvector([1, 2, 3])
    assert hash(v1) == hash(v2)


def test_pvector_hash_different():
    v1 = python_pvector([1, 2, 3])
    v2 = python_pvector([1, 2, 4])
    assert hash(v1) != hash(v2)


def test_pvector_transform():
    pv = python_pvector([1, 2, 3])
    result = pv.transform([1], lambda x: x * 10)
    assert result[1] == 20


def test_pvector_reduce_pickle():
    pv = python_pvector([1, 2, 3])
    data = pickle.dumps(pv)
    restored = pickle.loads(data)
    assert restored.tolist() == [1, 2, 3]


def test_pvector_mset():
    pv = python_pvector([1, 2, 3])
    result = pv.mset(0, 10, 2, 30)
    assert result.tolist() == [10, 2, 30]


def test_pvector_mset_odd_args_raises():
    pv = python_pvector([1, 2, 3])
    with pytest.raises(TypeError):
        pv.mset(0, 10, 2)


def test_pvector_set_in_tail():
    pv = python_pvector([1, 2, 3])
    result = pv.set(1, 99)
    assert result.tolist() == [1, 99, 3]


def test_pvector_set_negative_index():
    pv = python_pvector([1, 2, 3])
    result = pv.set(-1, 99)
    assert result.tolist() == [1, 2, 99]


def test_pvector_set_append():
    pv = python_pvector([1, 2, 3])
    result = pv.set(3, 4)
    assert result.tolist() == [1, 2, 3, 4]


def test_pvector_set_out_of_range():
    pv = python_pvector([1, 2, 3])
    with pytest.raises(IndexError):
        pv.set(5, 99)


def test_pvector_set_non_integral_raises():
    pv = python_pvector([1, 2, 3])
    with pytest.raises(TypeError):
        pv.set('a', 99)


def test_pvector_append():
    pv = python_pvector([1, 2])
    result = pv.append(3)
    assert result.tolist() == [1, 2, 3]


def test_pvector_extend():
    pv = python_pvector([1, 2])
    result = pv.extend([3, 4, 5])
    assert result.tolist() == [1, 2, 3, 4, 5]


def test_pvector_extend_empty():
    pv = python_pvector([1, 2])
    result = pv.extend([])
    assert result is pv


def test_pvector_extend_from_pvector():
    v1 = python_pvector([1, 2])
    v2 = python_pvector([3, 4])
    result = v1.extend(v2)
    assert result.tolist() == [1, 2, 3, 4]


def test_pvector_index():
    pv = python_pvector([1, 2, 3, 2])
    assert pv.index(2) == 1


def test_pvector_index_with_range():
    pv = python_pvector([1, 2, 3, 2])
    assert pv.index(2, 2) == 3


def test_pvector_count():
    pv = python_pvector([1, 2, 2, 3])
    assert pv.count(2) == 2


def test_pvector_count_absent():
    pv = python_pvector([1, 2, 3])
    assert pv.count(9) == 0


def test_pvector_delete_single():
    pv = python_pvector([1, 2, 3, 4])
    result = pv.delete(1)
    assert result.tolist() == [1, 3, 4]


def test_pvector_delete_range():
    pv = python_pvector([1, 2, 3, 4, 5])
    result = pv.delete(1, 3)
    assert result.tolist() == [1, 4, 5]


def test_pvector_remove():
    pv = python_pvector([1, 2, 3, 2])
    result = pv.remove(2)
    assert result.tolist() == [1, 3, 2]


def test_pvector_remove_first_occurrence():
    pv = python_pvector([1, 1, 1])
    result = pv.remove(1)
    assert result.tolist() == [1, 1]


# --- Large vector (to exercise tree structure) ---

def test_pvector_large():
    n = 1000
    pv = python_pvector(range(n))
    assert len(pv) == n
    for i in range(n):
        assert pv[i] == i


def test_pvector_set_in_root_tree():
    # build large enough to have a root tree
    pv = python_pvector(range(64))
    result = pv.set(0, 999)
    assert result[0] == 999
    assert result[1] == 1


def test_pvector_append_overflow_tail():
    # Build vector exactly at tail boundary (32 elements)
    pv = python_pvector(range(32))
    result = pv.append(32)
    assert len(result) == 33
    assert result[32] == 32


# --- Evolver ---

def test_evolver_basic_getitem():
    pv = python_pvector([1, 2, 3])
    e = pv.evolver()
    assert e[0] == 1
    assert e[2] == 3


def test_evolver_getitem_negative():
    pv = python_pvector([1, 2, 3])
    e = pv.evolver()
    assert e[-1] == 3


def test_evolver_getitem_extra_tail():
    pv = python_pvector([1, 2, 3])
    e = pv.evolver()
    e.append(4)
    assert e[3] == 4


def test_evolver_getitem_non_integral_raises():
    pv = python_pvector([1, 2, 3])
    e = pv.evolver()
    with pytest.raises(TypeError):
        _ = e['a']


def test_evolver_setitem_in_tail():
    pv = python_pvector([1, 2, 3])
    e = pv.evolver()
    e[1] = 99
    result = e.persistent()
    assert result.tolist() == [1, 99, 3]


def test_evolver_setitem_non_integral_raises():
    pv = python_pvector([1, 2, 3])
    e = pv.evolver()
    with pytest.raises(TypeError):
        e['a'] = 99


def test_evolver_setitem_extra_tail():
    pv = python_pvector([1, 2])
    e = pv.evolver()
    e.append(3)
    e[2] = 99
    assert e[2] == 99


def test_evolver_setitem_append_via_index():
    pv = python_pvector([1, 2])
    e = pv.evolver()
    e[2] = 99
    assert e[2] == 99


def test_evolver_setitem_out_of_range():
    pv = python_pvector([1, 2])
    e = pv.evolver()
    with pytest.raises(IndexError):
        e[10] = 99


def test_evolver_append():
    pv = python_pvector([1, 2])
    e = pv.evolver()
    e.append(3)
    result = e.persistent()
    assert result.tolist() == [1, 2, 3]


def test_evolver_extend():
    pv = python_pvector([1, 2])
    e = pv.evolver()
    e.extend([3, 4])
    result = e.persistent()
    assert result.tolist() == [1, 2, 3, 4]


def test_evolver_set():
    pv = python_pvector([1, 2, 3])
    e = pv.evolver()
    e.set(0, 10)
    result = e.persistent()
    assert result[0] == 10


def test_evolver_delete():
    pv = python_pvector([1, 2, 3])
    e = pv.evolver()
    e.delete(1)
    result = e.persistent()
    assert result.tolist() == [1, 3]


def test_evolver_delitem():
    pv = python_pvector([1, 2, 3])
    e = pv.evolver()
    del e[1]
    result = e.persistent()
    assert result.tolist() == [1, 3]


def test_evolver_persistent_not_dirty():
    pv = python_pvector([1, 2, 3])
    e = pv.evolver()
    result = e.persistent()
    assert result is pv


def test_evolver_persistent_dirty():
    pv = python_pvector([1, 2, 3])
    e = pv.evolver()
    e.append(4)
    result = e.persistent()
    assert result.tolist() == [1, 2, 3, 4]


def test_evolver_len():
    pv = python_pvector([1, 2, 3])
    e = pv.evolver()
    assert len(e) == 3
    e.append(4)
    assert len(e) == 4


def test_evolver_is_dirty_false():
    pv = python_pvector([1, 2, 3])
    e = pv.evolver()
    assert not e.is_dirty()


def test_evolver_is_dirty_true_via_append():
    pv = python_pvector([1, 2, 3])
    e = pv.evolver()
    e.append(4)
    assert e.is_dirty()


def test_evolver_is_dirty_true_via_set():
    pv = python_pvector([1, 2, 3])
    e = pv.evolver()
    e[0] = 99
    assert e.is_dirty()


def test_evolver_setitem_in_root():
    # build large enough for a root tree
    pv = python_pvector(range(64))
    e = pv.evolver()
    e[0] = 999
    result = e.persistent()
    assert result[0] == 999


# --- python_pvector factory ---

def test_python_pvector_empty():
    pv = python_pvector()
    assert len(pv) == 0


def test_python_pvector_with_iterable():
    pv = python_pvector([1, 2, 3])
    assert pv.tolist() == [1, 2, 3]


# --- v factory ---

def test_v_factory():
    pv = v(1, 2, 3)
    assert pv.tolist() == [1, 2, 3]


def test_v_factory_empty():
    pv = v()
    assert len(pv) == 0
