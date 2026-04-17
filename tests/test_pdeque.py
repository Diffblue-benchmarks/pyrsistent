import pytest
import pickle
from pyrsistent._pdeque import PDeque, pdeque, dq


# Tests for PDeque.__new__
def test_pdeque_create_basic():
    d = pdeque([1, 2, 3])
    assert len(d) == 3

def test_pdeque_create_with_maxlen():
    d = pdeque([1, 2, 3], maxlen=5)
    assert d.maxlen == 5

def test_pdeque_create_maxlen_not_integer_raises():
    with pytest.raises(TypeError):
        pdeque([1, 2, 3], maxlen=1.5)

def test_pdeque_create_maxlen_negative_raises():
    with pytest.raises(ValueError):
        pdeque([1, 2, 3], maxlen=-1)

def test_pdeque_create_maxlen_zero():
    # maxlen=0 with pdeque([]) should give empty deque
    d = pdeque([], maxlen=0)
    assert len(d) == 0

def test_pdeque_create_maxlen_none():
    d = pdeque([1, 2, 3])
    assert d.maxlen is None


# Tests for PDeque.right
def test_right_basic():
    d = pdeque([1, 2, 3])
    assert d.right == 3

def test_right_single_element():
    d = pdeque([42])
    assert d.right == 42

def test_right_empty_raises():
    d = pdeque([])
    with pytest.raises(IndexError):
        _ = d.right


# Tests for PDeque.left
def test_left_basic():
    d = pdeque([1, 2, 3])
    assert d.left == 1

def test_left_single_element():
    d = pdeque([42])
    assert d.left == 42

def test_left_empty_raises():
    d = pdeque([])
    with pytest.raises(IndexError):
        _ = d.left


# Tests for PDeque._tip_from_lists (via left/right)
def test_tip_from_right_when_left_empty():
    # When left list is empty, it falls back to secondary (right) list
    d = pdeque([1, 2, 3])
    assert d.right == 3

def test_tip_from_lists_empty_raises():
    d = pdeque([])
    with pytest.raises(IndexError):
        _ = d.left


# Tests for PDeque.__iter__
def test_iter_basic():
    d = pdeque([1, 2, 3])
    assert list(d) == [1, 2, 3]

def test_iter_empty():
    d = pdeque([])
    assert list(d) == []


# Tests for PDeque.__repr__
def test_repr_basic():
    d = pdeque([1, 2, 3])
    assert repr(d) == "pdeque([1, 2, 3])"

def test_repr_with_maxlen():
    d = pdeque([1, 2, 3], maxlen=5)
    assert repr(d) == "pdeque([1, 2, 3], maxlen=5)"

def test_str_equals_repr():
    d = pdeque([1, 2, 3])
    assert str(d) == repr(d)


# Tests for PDeque.maxlen
def test_maxlen_none():
    d = pdeque([1, 2, 3])
    assert d.maxlen is None

def test_maxlen_set():
    d = pdeque([1, 2, 3], maxlen=10)
    assert d.maxlen == 10


# Tests for PDeque.pop
def test_pop_basic():
    d = pdeque([1, 2, 3])
    result = d.pop()
    assert list(result) == [1, 2]

def test_pop_negative_count():
    d = pdeque([1, 2, 3])
    result = d.pop(-1)
    assert list(result) == [2, 3]

def test_pop_multiple():
    d = pdeque([1, 2, 3])
    result = d.pop(2)
    assert list(result) == [1]

def test_pop_empty():
    d = pdeque([])
    result = d.pop()
    assert list(result) == []


# Tests for PDeque.popleft
def test_popleft_basic():
    d = pdeque([1, 2, 3])
    result = d.popleft()
    assert list(result) == [2, 3]

def test_popleft_negative_count():
    d = pdeque([1, 2, 3])
    result = d.popleft(-1)
    assert list(result) == [1, 2]

def test_popleft_multiple():
    d = pdeque([1, 2, 3])
    result = d.popleft(2)
    assert list(result) == [3]

def test_popleft_empty():
    d = pdeque([])
    result = d.popleft()
    assert list(result) == []


# Tests for PDeque._pop_lists (via pop/popleft)
def test_pop_lists_triggers_reverse():
    # Tests the case where primary_list is exhausted and secondary_list needs reversing
    d = pdeque([1, 2, 3, 4, 5])
    result = d.pop(4)
    assert list(result) == [1]

def test_pop_lists_when_primary_empty():
    d = pdeque([1])
    result = d.pop()
    assert list(result) == []


# Tests for PDeque._is_empty
def test_is_empty_true():
    d = pdeque([])
    assert d._is_empty() is True

def test_is_empty_false():
    d = pdeque([1])
    assert d._is_empty() is False


# Tests for PDeque.__lt__
def test_lt_less():
    d1 = pdeque([1, 2])
    d2 = pdeque([1, 3])
    assert d1 < d2

def test_lt_not_less():
    d1 = pdeque([1, 3])
    d2 = pdeque([1, 2])
    assert not (d1 < d2)

def test_lt_non_pdeque_returns_not_implemented():
    d = pdeque([1, 2])
    result = d.__lt__([1, 2])
    assert result is NotImplemented


# Tests for PDeque.__eq__
def test_eq_equal():
    d1 = pdeque([1, 2, 3])
    d2 = pdeque([1, 2, 3])
    assert d1 == d2

def test_eq_not_equal():
    d1 = pdeque([1, 2, 3])
    d2 = pdeque([1, 2, 4])
    assert d1 != d2

def test_eq_non_pdeque_returns_not_implemented():
    d = pdeque([1, 2])
    result = d.__eq__([1, 2])
    assert result is NotImplemented

def test_eq_empty():
    assert pdeque([]) == pdeque([])


# Tests for PDeque.__hash__
def test_hash_basic():
    d = pdeque([1, 2, 3])
    assert hash(d) == hash((1, 2, 3))

def test_hash_equal_objects_same_hash():
    d1 = pdeque([1, 2, 3])
    d2 = pdeque([1, 2, 3])
    assert hash(d1) == hash(d2)


# Tests for PDeque.__len__
def test_len_empty():
    assert len(pdeque([])) == 0

def test_len_nonempty():
    assert len(pdeque([1, 2, 3])) == 3


# Tests for PDeque.append
def test_append_basic():
    d = pdeque([1, 2])
    result = d.append(3)
    assert list(result) == [1, 2, 3]

def test_append_with_maxlen():
    d = pdeque([1, 2, 3], maxlen=3)
    result = d.append(4)
    assert list(result) == [2, 3, 4]

def test_append_with_maxlen_zero():
    d = pdeque([], maxlen=0)
    result = d.append(1)
    assert list(result) == []


# Tests for PDeque.appendleft
def test_appendleft_basic():
    d = pdeque([1, 2])
    result = d.appendleft(0)
    assert list(result) == [0, 1, 2]

def test_appendleft_with_maxlen():
    d = pdeque([1, 2, 3], maxlen=3)
    result = d.appendleft(0)
    assert list(result) == [0, 1, 2]

def test_appendleft_with_maxlen_zero():
    d = pdeque([], maxlen=0)
    result = d.appendleft(1)
    assert list(result) == []


# Tests for PDeque._extend_list (via extend/extendleft)
def test_extend_list_via_extend():
    d = pdeque([1, 2])
    result = d.extend([3, 4, 5])
    assert list(result) == [1, 2, 3, 4, 5]

def test_extend_list_empty():
    d = pdeque([1, 2])
    result = d.extend([])
    assert list(result) == [1, 2]


# Tests for PDeque._extend (via extend/extendleft)
def test_extend_with_maxlen():
    d = pdeque([1, 2], maxlen=3)
    result = d.extend([3, 4])
    assert list(result) == [2, 3, 4]

def test_extend_within_maxlen():
    d = pdeque([1], maxlen=5)
    result = d.extend([2, 3])
    assert list(result) == [1, 2, 3]


# Tests for PDeque.extend
def test_extend_basic():
    d = pdeque([1, 2])
    result = d.extend([3, 4])
    assert list(result) == [1, 2, 3, 4]

def test_extend_empty():
    d = pdeque([])
    result = d.extend([1, 2, 3])
    assert list(result) == [1, 2, 3]


# Tests for PDeque.extendleft
def test_extendleft_basic():
    d = pdeque([1, 2])
    result = d.extendleft([3, 4])
    assert list(result) == [4, 3, 1, 2]

def test_extendleft_empty():
    d = pdeque([])
    result = d.extendleft([1, 2])
    assert list(result) == [2, 1]

def test_extendleft_with_maxlen():
    d = pdeque([1, 2], maxlen=3)
    result = d.extendleft([3, 4])
    assert len(result) == 3


# Tests for PDeque.count
def test_count_basic():
    d = pdeque([1, 2, 1, 3, 1])
    assert d.count(1) == 3

def test_count_not_found():
    d = pdeque([1, 2, 3])
    assert d.count(5) == 0

def test_count_in_right_list():
    d = pdeque([1, 2, 3])
    assert d.count(3) == 1


# Tests for PDeque.remove
def test_remove_from_left():
    d = pdeque([1, 2, 3])
    result = d.remove(1)
    assert list(result) == [2, 3]

def test_remove_from_right():
    d = pdeque([1, 2, 3])
    result = d.remove(3)
    assert list(result) == [1, 2]

def test_remove_middle():
    d = pdeque([2, 1, 2])
    result = d.remove(2)
    assert list(result) == [1, 2]

def test_remove_not_found_raises():
    d = pdeque([1, 2, 3])
    with pytest.raises(ValueError):
        d.remove(5)


# Tests for PDeque.reverse
def test_reverse_basic():
    d = pdeque([1, 2, 3])
    result = d.reverse()
    assert list(result) == [3, 2, 1]

def test_reverse_empty():
    d = pdeque([])
    result = d.reverse()
    assert list(result) == []

def test_reversed_builtin():
    d = pdeque([1, 2, 3])
    result = reversed(d)
    assert list(result) == [3, 2, 1]


# Tests for PDeque.rotate
def test_rotate_positive():
    d = pdeque([1, 2, 3])
    result = d.rotate(1)
    assert list(result) == [3, 1, 2]

def test_rotate_negative():
    d = pdeque([1, 2, 3])
    result = d.rotate(-1)
    assert list(result) == [2, 3, 1]

def test_rotate_zero():
    d = pdeque([1, 2, 3])
    result = d.rotate(0)
    assert list(result) == [1, 2, 3]

def test_rotate_full_cycle():
    d = pdeque([1, 2, 3])
    result = d.rotate(3)
    assert list(result) == list(d)


# Tests for PDeque.__reduce__ (pickling)
def test_pickle_basic():
    d = pdeque([1, 2, 3])
    pickled = pickle.dumps(d)
    restored = pickle.loads(pickled)
    assert list(restored) == [1, 2, 3]

def test_pickle_with_maxlen():
    d = pdeque([1, 2, 3], maxlen=5)
    pickled = pickle.dumps(d)
    restored = pickle.loads(pickled)
    assert list(restored) == [1, 2, 3]
    assert restored.maxlen == 5

def test_reduce_returns_tuple():
    d = pdeque([1, 2, 3])
    reduced = d.__reduce__()
    assert reduced[0] is pdeque
    assert reduced[1] == ([1, 2, 3], None)


# Tests for PDeque.__getitem__
def test_getitem_positive_index():
    d = pdeque([1, 2, 3, 4, 5])
    assert d[0] == 1
    assert d[2] == 3
    assert d[4] == 5

def test_getitem_negative_index():
    d = pdeque([1, 2, 3, 4, 5])
    assert d[-1] == 5
    assert d[-3] == 3

def test_getitem_negative_out_of_range():
    d = pdeque([1, 2, 3])
    with pytest.raises(IndexError):
        _ = d[-10]

def test_getitem_slice_basic():
    d = pdeque([1, 2, 3, 4, 5])
    result = d[1:3]
    assert list(result) == [2, 3]

def test_getitem_slice_with_step():
    d = pdeque([1, 2, 3, 4, 5])
    result = d[::2]
    assert list(result) == [1, 3, 5]

def test_getitem_slice_step_one():
    d = pdeque([1, 2, 3, 4, 5])
    result = d[1:4:1]
    assert list(result) == [2, 3, 4]

def test_getitem_type_error():
    d = pdeque([1, 2, 3])
    with pytest.raises(TypeError):
        _ = d["a"]

def test_getitem_slice_no_start():
    d = pdeque([1, 2, 3, 4])
    result = d[:2]
    assert list(result) == [1, 2]

def test_getitem_slice_no_stop():
    d = pdeque([1, 2, 3, 4])
    result = d[2:]
    assert list(result) == [3, 4]


# Tests for pdeque factory function
def test_pdeque_from_empty():
    d = pdeque()
    assert list(d) == []

def test_pdeque_from_list():
    d = pdeque([1, 2, 3])
    assert list(d) == [1, 2, 3]

def test_pdeque_maxlen_truncates():
    d = pdeque([1, 2, 3, 4], maxlen=2)
    assert list(d) == [3, 4]

def test_pdeque_maxlen_no_truncation():
    d = pdeque([1, 2], maxlen=5)
    assert list(d) == [1, 2]
    assert d.maxlen == 5

def test_pdeque_from_generator():
    d = pdeque(x for x in range(5))
    assert list(d) == [0, 1, 2, 3, 4]


# Tests for dq factory function
def test_dq_basic():
    d = dq(1, 2, 3)
    assert list(d) == [1, 2, 3]

def test_dq_empty():
    d = dq()
    assert list(d) == []

def test_dq_single():
    d = dq(42)
    assert list(d) == [42]
