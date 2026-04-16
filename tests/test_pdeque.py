import pytest
from pyrsistent._pdeque import PDeque, pdeque, dq


def test_pdeque_creation_basic():
    d = pdeque([1, 2, 3])
    assert len(d) == 3


def test_pdeque_creation_empty():
    d = pdeque()
    assert len(d) == 0


def test_pdeque_creation_with_maxlen():
    d = pdeque([1, 2, 3, 4], maxlen=2)
    assert list(d) == [3, 4]
    assert d.maxlen == 2


def test_pdeque_new_invalid_maxlen_type():
    with pytest.raises(TypeError):
        pdeque([1, 2], maxlen=1.5)


def test_pdeque_new_negative_maxlen():
    with pytest.raises(ValueError):
        pdeque([1, 2], maxlen=-1)


def test_pdeque_right():
    d = pdeque([1, 2, 3])
    assert d.right == 3


def test_pdeque_left():
    d = pdeque([1, 2, 3])
    assert d.left == 1


def test_pdeque_right_single():
    d = pdeque([42])
    assert d.right == 42
    assert d.left == 42


def test_pdeque_tip_from_lists_empty():
    d = pdeque()
    with pytest.raises(IndexError):
        _ = d.left


def test_pdeque_iter():
    d = pdeque([1, 2, 3])
    assert list(d) == [1, 2, 3]


def test_pdeque_repr():
    d = pdeque([1, 2, 3])
    assert repr(d) == 'pdeque([1, 2, 3])'


def test_pdeque_repr_with_maxlen():
    d = pdeque([1, 2, 3], maxlen=5)
    assert repr(d) == 'pdeque([1, 2, 3], maxlen=5)'


def test_pdeque_maxlen_property():
    d = pdeque([1, 2], maxlen=5)
    assert d.maxlen == 5


def test_pdeque_maxlen_none():
    d = pdeque([1, 2])
    assert d.maxlen is None


def test_pdeque_pop():
    d = pdeque([1, 2, 3])
    assert list(d.pop()) == [1, 2]


def test_pdeque_pop_count():
    d = pdeque([1, 2, 3])
    assert list(d.pop(2)) == [1]


def test_pdeque_pop_negative():
    d = pdeque([1, 2, 3])
    assert list(d.pop(-1)) == [2, 3]


def test_pdeque_pop_empty():
    d = pdeque([])
    assert list(d.pop()) == []


def test_pdeque_popleft():
    d = pdeque([1, 2, 3])
    assert list(d.popleft()) == [2, 3]


def test_pdeque_popleft_negative():
    d = pdeque([1, 2, 3])
    assert list(d.popleft(-1)) == [1, 2]


def test_pdeque_popleft_empty():
    d = pdeque([])
    assert list(d.popleft()) == []


def test_pdeque_is_empty():
    d = pdeque([])
    assert d._is_empty()


def test_pdeque_is_not_empty():
    d = pdeque([1])
    assert not d._is_empty()


def test_pdeque_lt():
    d1 = pdeque([1, 2, 3])
    d2 = pdeque([1, 2, 4])
    assert d1 < d2


def test_pdeque_lt_not_implemented():
    d = pdeque([1, 2])
    assert d.__lt__([1, 2]) is NotImplemented


def test_pdeque_eq():
    d1 = pdeque([1, 2, 3])
    d2 = pdeque([1, 2, 3])
    assert d1 == d2


def test_pdeque_eq_not_equal():
    d1 = pdeque([1, 2, 3])
    d2 = pdeque([1, 2, 4])
    assert d1 != d2


def test_pdeque_eq_not_implemented():
    d = pdeque([1, 2])
    assert d.__eq__([1, 2]) is NotImplemented


def test_pdeque_hash():
    d = pdeque([1, 2, 3])
    assert hash(d) == hash((1, 2, 3))


def test_pdeque_len():
    d = pdeque([1, 2, 3, 4])
    assert len(d) == 4


def test_pdeque_append():
    d = pdeque([1, 2])
    assert list(d.append(3)) == [1, 2, 3]


def test_pdeque_append_with_maxlen():
    d = pdeque([1, 2, 3], maxlen=3)
    assert list(d.append(4)) == [2, 3, 4]


def test_pdeque_append_maxlen_zero():
    d = pdeque([], maxlen=0)
    assert list(d.append(1)) == []


def test_pdeque_appendleft():
    d = pdeque([1, 2])
    assert list(d.appendleft(3)) == [3, 1, 2]


def test_pdeque_appendleft_with_maxlen():
    d = pdeque([1, 2, 3], maxlen=3)
    assert list(d.appendleft(4)) == [4, 1, 2]


def test_pdeque_extend():
    d = pdeque([1, 2])
    assert list(d.extend([3, 4])) == [1, 2, 3, 4]


def test_pdeque_extend_with_maxlen():
    d = pdeque([1, 2], maxlen=4)
    assert list(d.extend([3, 4, 5])) == [2, 3, 4, 5]


def test_pdeque_extendleft():
    d = pdeque([1, 2])
    assert list(d.extendleft([3, 4])) == [4, 3, 1, 2]


def test_pdeque_extendleft_with_maxlen():
    d = pdeque([1, 2], maxlen=4)
    assert list(d.extendleft([3, 4, 5])) == [5, 4, 3, 1]


def test_pdeque_count():
    d = pdeque([1, 2, 1, 3, 1])
    assert d.count(1) == 3


def test_pdeque_count_not_present():
    d = pdeque([1, 2, 3])
    assert d.count(5) == 0


def test_pdeque_remove():
    d = pdeque([1, 2, 3])
    assert list(d.remove(2)) == [1, 3]


def test_pdeque_remove_from_right():
    d = pdeque([1, 2, 3])
    assert list(d.remove(3)) == [1, 2]


def test_pdeque_remove_first_occurrence():
    d = pdeque([1, 2, 1])
    assert list(d.remove(1)) == [2, 1]


def test_pdeque_remove_not_found():
    d = pdeque([1, 2, 3])
    with pytest.raises(ValueError):
        d.remove(5)


def test_pdeque_reverse():
    d = pdeque([1, 2, 3])
    assert list(d.reverse()) == [3, 2, 1]


def test_pdeque_reversed_builtin():
    d = pdeque([1, 2, 3])
    assert list(reversed(d)) == [3, 2, 1]


def test_pdeque_rotate_positive():
    d = pdeque([1, 2, 3])
    assert list(d.rotate(1)) == [3, 1, 2]


def test_pdeque_rotate_negative():
    d = pdeque([1, 2, 3])
    assert list(d.rotate(-1)) == [2, 3, 1]


def test_pdeque_rotate_zero():
    d = pdeque([1, 2, 3])
    assert list(d.rotate(0)) == [1, 2, 3]


def test_pdeque_reduce_pickle():
    import pickle
    d = pdeque([1, 2, 3])
    d2 = pickle.loads(pickle.dumps(d))
    assert list(d2) == [1, 2, 3]


def test_pdeque_reduce_pickle_maxlen():
    import pickle
    d = pdeque([1, 2, 3], maxlen=5)
    d2 = pickle.loads(pickle.dumps(d))
    assert list(d2) == [1, 2, 3]
    assert d2.maxlen == 5


def test_pdeque_getitem_positive_index():
    d = pdeque([1, 2, 3])
    assert d[0] == 1
    assert d[2] == 3


def test_pdeque_getitem_negative_index():
    d = pdeque([1, 2, 3])
    assert d[-1] == 3
    assert d[-2] == 2


def test_pdeque_getitem_out_of_range():
    d = pdeque([1, 2, 3])
    with pytest.raises(IndexError):
        _ = d[-10]


def test_pdeque_getitem_invalid_type():
    d = pdeque([1, 2, 3])
    with pytest.raises(TypeError):
        _ = d['a']


def test_pdeque_getitem_slice_basic():
    d = pdeque([1, 2, 3, 4])
    assert list(d[1:3]) == [2, 3]


def test_pdeque_getitem_slice_with_step():
    d = pdeque([1, 2, 3, 4])
    result = d[::2]
    assert list(result) == [1, 3]


def test_pdeque_getitem_slice_start_only():
    d = pdeque([1, 2, 3, 4])
    assert list(d[2:]) == [3, 4]


def test_pdeque_getitem_slice_stop_only():
    d = pdeque([1, 2, 3, 4])
    assert list(d[:2]) == [1, 2]


def test_dq_factory():
    d = dq(1, 2, 3)
    assert list(d) == [1, 2, 3]


def test_dq_empty():
    d = dq()
    assert list(d) == []


def test_pdeque_in_set():
    d1 = pdeque([1, 2, 3])
    d2 = pdeque([1, 2, 3])
    s = {d1, d2}
    assert len(s) == 1


def test_pdeque_pop_more_than_length():
    d = pdeque([1, 2])
    result = d.pop(5)
    assert list(result) == []


def test_pdeque_extend_empty():
    d = pdeque([1, 2])
    assert list(d.extend([])) == [1, 2]


def test_pdeque_extendleft_empty():
    d = pdeque([1, 2])
    assert list(d.extendleft([])) == [1, 2]
