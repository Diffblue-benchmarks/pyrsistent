import pickle
import pytest
from pyrsistent._pdeque import pdeque, dq, PDeque


# --- Construction ---

def test_pdeque_empty():
    d = pdeque()
    assert len(d) == 0


def test_pdeque_from_iterable():
    d = pdeque([1, 2, 3])
    assert len(d) == 3
    assert list(d) == [1, 2, 3]


def test_pdeque_with_maxlen_truncates():
    d = pdeque([1, 2, 3, 4], maxlen=2)
    assert list(d) == [3, 4]
    assert len(d) == 2


def test_pdeque_maxlen_exact():
    d = pdeque([1, 2, 3], maxlen=3)
    assert list(d) == [1, 2, 3]
    assert d.maxlen == 3


def test_pdeque_maxlen_none():
    d = pdeque([1, 2])
    assert d.maxlen is None


def test_pdeque_invalid_maxlen_type_raises():
    with pytest.raises(TypeError):
        pdeque([1, 2], maxlen=1.5)


def test_pdeque_negative_maxlen_raises():
    with pytest.raises(ValueError):
        pdeque([1, 2], maxlen=-1)


def test_pdeque_maxlen_zero():
    d = pdeque([], maxlen=0)
    assert len(d) == 0


# --- dq factory ---

def test_dq_creates_deque():
    d = dq(1, 2, 3)
    assert list(d) == [1, 2, 3]


def test_dq_empty():
    d = dq()
    assert len(d) == 0


# --- left / right properties ---

def test_left_property():
    d = pdeque([1, 2, 3])
    assert d.left == 1


def test_right_property():
    d = pdeque([1, 2, 3])
    assert d.right == 3


def test_left_single_element():
    d = pdeque([42])
    assert d.left == 42


def test_right_single_element():
    d = pdeque([42])
    assert d.right == 42


def test_left_empty_raises():
    d = pdeque()
    with pytest.raises(IndexError):
        _ = d.left


def test_right_empty_raises():
    d = pdeque()
    with pytest.raises(IndexError):
        _ = d.right


# --- __iter__ ---

def test_iter_basic():
    d = pdeque([1, 2, 3])
    assert list(d) == [1, 2, 3]


def test_iter_empty():
    d = pdeque()
    assert list(d) == []


# --- __repr__ ---

def test_repr_without_maxlen():
    d = pdeque([1, 2, 3])
    assert repr(d) == "pdeque([1, 2, 3])"


def test_repr_with_maxlen():
    d = pdeque([1, 2, 3], maxlen=5)
    assert repr(d) == "pdeque([1, 2, 3], maxlen=5)"


def test_repr_empty():
    d = pdeque()
    assert repr(d) == "pdeque([])"


# --- __len__ ---

def test_len_nonempty():
    d = pdeque([1, 2, 3, 4])
    assert len(d) == 4


def test_len_empty():
    d = pdeque()
    assert len(d) == 0


# --- pop / popleft ---

def test_pop_removes_rightmost():
    d = pdeque([1, 2, 3])
    assert list(d.pop()) == [1, 2]


def test_pop_count():
    d = pdeque([1, 2, 3, 4])
    assert list(d.pop(2)) == [1, 2]


def test_pop_negative_delegates_to_popleft():
    d = pdeque([1, 2, 3])
    assert list(d.pop(-1)) == [2, 3]


def test_pop_empty_returns_empty():
    d = pdeque()
    assert list(d.pop()) == []


def test_popleft_removes_leftmost():
    d = pdeque([1, 2, 3])
    assert list(d.popleft()) == [2, 3]


def test_popleft_count():
    d = pdeque([1, 2, 3, 4])
    assert list(d.popleft(2)) == [3, 4]


def test_popleft_negative_delegates_to_pop():
    d = pdeque([1, 2, 3])
    assert list(d.popleft(-1)) == [1, 2]


def test_popleft_empty_returns_empty():
    d = pdeque()
    assert list(d.popleft()) == []


# --- _is_empty ---

def test_is_empty_true():
    d = pdeque()
    assert d._is_empty()


def test_is_empty_false():
    d = pdeque([1])
    assert not d._is_empty()


# --- __lt__ ---

def test_lt_less():
    assert pdeque([1, 2]) < pdeque([1, 3])


def test_lt_greater():
    assert not (pdeque([1, 3]) < pdeque([1, 2]))


def test_lt_equal():
    assert not (pdeque([1, 2]) < pdeque([1, 2]))


def test_lt_non_pdeque_returns_not_implemented():
    result = pdeque([1, 2]).__lt__([1, 2])
    assert result is NotImplemented


# --- __eq__ ---

def test_eq_equal():
    assert pdeque([1, 2, 3]) == pdeque([1, 2, 3])


def test_eq_not_equal():
    assert not (pdeque([1, 2]) == pdeque([1, 3]))


def test_eq_different_type_returns_not_implemented():
    result = pdeque([1, 2]).__eq__([1, 2])
    assert result is NotImplemented


def test_eq_empty():
    assert pdeque() == pdeque()


# --- __hash__ ---

def test_hash_consistent():
    d = pdeque([1, 2, 3])
    assert hash(d) == hash(d)


def test_hash_equal_objects():
    assert hash(pdeque([1, 2, 3])) == hash(pdeque([1, 2, 3]))


def test_hash_empty():
    assert hash(pdeque()) == hash(tuple())


# --- append / appendleft ---

def test_append_adds_right():
    d = pdeque([1, 2]).append(3)
    assert list(d) == [1, 2, 3]


def test_appendleft_adds_left():
    d = pdeque([1, 2]).appendleft(0)
    assert list(d) == [0, 1, 2]


def test_append_with_maxlen_drops_left():
    d = pdeque([1, 2, 3], maxlen=3).append(4)
    assert list(d) == [2, 3, 4]
    assert d.maxlen == 3


def test_appendleft_with_maxlen_drops_right():
    d = pdeque([1, 2, 3], maxlen=3).appendleft(0)
    assert list(d) == [0, 1, 2]
    assert d.maxlen == 3


def test_append_maxlen_zero_stays_empty():
    d = pdeque([], maxlen=0).append(1)
    assert list(d) == []
    assert len(d) == 0


def test_appendleft_maxlen_zero_stays_empty():
    d = pdeque([], maxlen=0).appendleft(1)
    assert list(d) == []
    assert len(d) == 0


# --- extend / extendleft ---

def test_extend_adds_right():
    d = pdeque([1, 2]).extend([3, 4])
    assert list(d) == [1, 2, 3, 4]


def test_extendleft_adds_left_reversed():
    d = pdeque([1, 2]).extendleft([3, 4])
    assert list(d) == [4, 3, 1, 2]


def test_extend_with_maxlen():
    d = pdeque([1, 2, 3], maxlen=3).extend([4, 5])
    assert list(d) == [3, 4, 5]
    assert d.maxlen == 3


def test_extendleft_with_maxlen():
    d = pdeque([1, 2, 3], maxlen=3).extendleft([4, 5])
    assert list(d) == [5, 4, 1]
    assert d.maxlen == 3


def test_extend_empty():
    d = pdeque([1, 2]).extend([])
    assert list(d) == [1, 2]


def test_extendleft_empty():
    d = pdeque([1, 2]).extendleft([])
    assert list(d) == [1, 2]


# --- count ---

def test_count_element_present():
    d = pdeque([1, 2, 1, 3, 1])
    assert d.count(1) == 3


def test_count_element_absent():
    d = pdeque([1, 2, 3])
    assert d.count(5) == 0


def test_count_empty():
    d = pdeque()
    assert d.count(1) == 0


# --- remove ---

def test_remove_from_left():
    d = pdeque([2, 1, 2]).remove(2)
    assert list(d) == [1, 2]


def test_remove_from_right():
    d = pdeque([1, 2, 3]).remove(3)
    assert list(d) == [1, 2]


def test_remove_not_found_raises():
    with pytest.raises(ValueError):
        pdeque([1, 2, 3]).remove(99)


def test_remove_single_element():
    d = pdeque([5]).remove(5)
    assert list(d) == []


# --- reverse ---

def test_reverse_basic():
    d = pdeque([1, 2, 3]).reverse()
    assert list(d) == [3, 2, 1]


def test_reverse_empty():
    d = pdeque().reverse()
    assert list(d) == []


def test_reversed_builtin():
    d = pdeque([1, 2, 3])
    assert list(reversed(d)) == [3, 2, 1]


# --- rotate ---

def test_rotate_positive():
    d = pdeque([1, 2, 3]).rotate(1)
    assert list(d) == [3, 1, 2]


def test_rotate_negative():
    d = pdeque([1, 2, 3]).rotate(-1)
    assert list(d) == [2, 3, 1]


def test_rotate_zero():
    d = pdeque([1, 2, 3]).rotate(0)
    assert list(d) == [1, 2, 3]


def test_rotate_full_cycle():
    d = pdeque([1, 2, 3]).rotate(3)
    assert list(d) == [1, 2, 3]


# --- __reduce__ (pickling) ---

def test_pickle_roundtrip():
    d = pdeque([1, 2, 3])
    d2 = pickle.loads(pickle.dumps(d))
    assert list(d2) == [1, 2, 3]


def test_pickle_with_maxlen():
    d = pdeque([1, 2, 3], maxlen=5)
    d2 = pickle.loads(pickle.dumps(d))
    assert list(d2) == [1, 2, 3]
    assert d2.maxlen == 5


# --- __getitem__ ---

def test_getitem_positive_index():
    d = pdeque([10, 20, 30])
    assert d[0] == 10
    assert d[1] == 20
    assert d[2] == 30


def test_getitem_negative_index():
    d = pdeque([10, 20, 30])
    assert d[-1] == 30
    assert d[-2] == 20
    assert d[-3] == 10


def test_getitem_out_of_range_negative():
    d = pdeque([1, 2, 3])
    with pytest.raises(IndexError):
        _ = d[-10]


def test_getitem_invalid_type_raises():
    d = pdeque([1, 2, 3])
    with pytest.raises(TypeError):
        _ = d["a"]


def test_getitem_slice_basic():
    d = pdeque([1, 2, 3, 4, 5])
    result = d[1:4]
    assert list(result) == [2, 3, 4]


def test_getitem_slice_with_step():
    d = pdeque([1, 2, 3, 4, 5])
    result = d[::2]
    assert list(result) == [1, 3, 5]


def test_getitem_slice_start_only():
    d = pdeque([1, 2, 3, 4])
    result = d[2:]
    assert list(result) == [3, 4]


def test_getitem_slice_stop_only():
    d = pdeque([1, 2, 3, 4])
    result = d[:2]
    assert list(result) == [1, 2]


def test_getitem_slice_no_bounds():
    d = pdeque([1, 2, 3])
    result = d[:]
    assert list(result) == [1, 2, 3]


# --- Sequence protocol ---

def test_index_method():
    d = pdeque([10, 20, 30])
    assert d.index(20) == 1


def test_contains():
    d = pdeque([1, 2, 3])
    assert 2 in d
    assert 99 not in d
