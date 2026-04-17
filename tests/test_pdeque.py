import pickle
import pytest
from pyrsistent import pdeque
from pyrsistent._pdeque import PDeque, dq


class TestPdequeFactory:
    def test_pdeque_empty(self):
        d = pdeque()
        assert len(d) == 0
        assert list(d) == []

    def test_pdeque_from_list(self):
        d = pdeque([1, 2, 3])
        assert list(d) == [1, 2, 3]
        assert len(d) == 3

    def test_pdeque_with_maxlen(self):
        d = pdeque([1, 2, 3, 4], maxlen=2)
        assert list(d) == [3, 4]
        assert len(d) == 2
        assert d.maxlen == 2

    def test_pdeque_maxlen_none(self):
        d = pdeque([1, 2, 3])
        assert d.maxlen is None

    def test_pdeque_maxlen_larger_than_iterable(self):
        d = pdeque([1, 2], maxlen=5)
        assert list(d) == [1, 2]
        assert d.maxlen == 5


class TestDqFactory:
    def test_dq_basic(self):
        d = dq(1, 2, 3)
        assert list(d) == [1, 2, 3]
        assert len(d) == 3

    def test_dq_empty(self):
        d = dq()
        assert len(d) == 0
        assert list(d) == []


class TestPDequeNew:
    def test_maxlen_non_integer_raises_type_error(self):
        with pytest.raises(TypeError):
            pdeque([], maxlen="abc")

    def test_maxlen_negative_raises_value_error(self):
        with pytest.raises(ValueError, match="maxlen must be non-negative"):
            pdeque([], maxlen=-1)

    def test_maxlen_zero(self):
        d = pdeque([], maxlen=0)
        assert len(d) == 0
        assert list(d) == []
        assert d.maxlen == 0


class TestLeftRight:
    def test_right_single_element(self):
        d = pdeque([1])
        assert d.right == 1

    def test_right_multiple_elements(self):
        d = pdeque([1, 2, 3])
        assert d.right == 3

    def test_left_single_element(self):
        d = pdeque([1])
        assert d.left == 1

    def test_left_multiple_elements(self):
        d = pdeque([1, 2, 3])
        assert d.left == 1

    def test_right_empty_raises_index_error(self):
        d = pdeque()
        with pytest.raises(IndexError, match='No elements in empty deque'):
            _ = d.right

    def test_left_empty_raises_index_error(self):
        d = pdeque()
        with pytest.raises(IndexError, match='No elements in empty deque'):
            _ = d.left


class TestIter:
    def test_iter_basic(self):
        d = pdeque([1, 2, 3])
        assert list(d) == [1, 2, 3]

    def test_iter_empty(self):
        d = pdeque()
        assert list(d) == []

    def test_iter_single(self):
        d = pdeque([42])
        assert list(d) == [42]


class TestRepr:
    def test_repr_basic(self):
        d = pdeque([1, 2, 3])
        assert repr(d) == "pdeque([1, 2, 3])"

    def test_repr_with_maxlen(self):
        d = pdeque([1, 2], maxlen=3)
        assert repr(d) == "pdeque([1, 2], maxlen=3)"

    def test_repr_empty(self):
        d = pdeque()
        assert repr(d) == "pdeque([])"

    def test_str_same_as_repr(self):
        d = pdeque([1, 2])
        assert str(d) == repr(d)


class TestPop:
    def test_pop_basic(self):
        d = pdeque([1, 2, 3])
        result = d.pop()
        assert list(result) == [1, 2]

    def test_pop_count(self):
        d = pdeque([1, 2, 3])
        result = d.pop(2)
        assert list(result) == [1]

    def test_pop_negative_delegates_to_popleft(self):
        d = pdeque([1, 2, 3])
        result = d.pop(-1)
        assert list(result) == [2, 3]

    def test_pop_empty(self):
        d = pdeque()
        result = d.pop()
        assert list(result) == []

    def test_pop_all(self):
        d = pdeque([1, 2, 3])
        result = d.pop(3)
        assert list(result) == []

    def test_pop_more_than_length(self):
        d = pdeque([1, 2])
        result = d.pop(5)
        assert list(result) == []


class TestPopleft:
    def test_popleft_basic(self):
        d = pdeque([1, 2, 3])
        result = d.popleft()
        assert list(result) == [2, 3]

    def test_popleft_count(self):
        d = pdeque([1, 2, 3])
        result = d.popleft(2)
        assert list(result) == [3]

    def test_popleft_negative_delegates_to_pop(self):
        d = pdeque([1, 2, 3])
        result = d.popleft(-1)
        assert list(result) == [1, 2]

    def test_popleft_empty(self):
        d = pdeque()
        result = d.popleft()
        assert list(result) == []


class TestLen:
    def test_len_empty(self):
        assert len(pdeque()) == 0

    def test_len_nonempty(self):
        assert len(pdeque([1, 2, 3])) == 3


class TestAppend:
    def test_append_basic(self):
        d = pdeque([1, 2])
        result = d.append(3)
        assert list(result) == [1, 2, 3]

    def test_append_to_empty(self):
        d = pdeque()
        result = d.append(1)
        assert list(result) == [1]

    def test_append_with_maxlen(self):
        d = pdeque([1, 2, 3], maxlen=3)
        result = d.append(4)
        assert list(result) == [2, 3, 4]

    def test_append_with_maxlen_zero(self):
        d = pdeque([], maxlen=0)
        result = d.append(1)
        assert list(result) == []
        assert len(result) == 0


class TestAppendleft:
    def test_appendleft_basic(self):
        d = pdeque([1, 2])
        result = d.appendleft(3)
        assert list(result) == [3, 1, 2]

    def test_appendleft_to_empty(self):
        d = pdeque()
        result = d.appendleft(1)
        assert list(result) == [1]

    def test_appendleft_with_maxlen(self):
        d = pdeque([1, 2, 3], maxlen=3)
        result = d.appendleft(4)
        assert list(result) == [4, 1, 2]


class TestExtend:
    def test_extend_basic(self):
        d = pdeque([1, 2])
        result = d.extend([3, 4])
        assert list(result) == [1, 2, 3, 4]

    def test_extend_empty_iterable(self):
        d = pdeque([1, 2])
        result = d.extend([])
        assert list(result) == [1, 2]

    def test_extend_with_maxlen(self):
        d = pdeque([1, 2], maxlen=3)
        result = d.extend([3, 4])
        assert list(result) == [2, 3, 4]


class TestExtendleft:
    def test_extendleft_basic(self):
        d = pdeque([1, 2])
        result = d.extendleft([3, 4])
        assert list(result) == [4, 3, 1, 2]

    def test_extendleft_empty_iterable(self):
        d = pdeque([1, 2])
        result = d.extendleft([])
        assert list(result) == [1, 2]

    def test_extendleft_with_maxlen(self):
        d = pdeque([1, 2], maxlen=3)
        result = d.extendleft([3, 4])
        assert list(result) == [4, 3, 1]


class TestCount:
    def test_count_present(self):
        d = pdeque([1, 2, 1, 3, 1])
        assert d.count(1) == 3

    def test_count_absent(self):
        d = pdeque([1, 2, 3])
        assert d.count(4) == 0

    def test_count_empty(self):
        d = pdeque()
        assert d.count(1) == 0


class TestRemove:
    def test_remove_from_left(self):
        d = pdeque([2, 1, 2])
        result = d.remove(2)
        assert list(result) == [1, 2]

    def test_remove_from_right(self):
        d = pdeque([1, 2, 3])
        result = d.remove(3)
        assert list(result) == [1, 2]

    def test_remove_not_found(self):
        d = pdeque([1, 2, 3])
        with pytest.raises(ValueError, match='not found in PDeque'):
            d.remove(4)

    def test_remove_single(self):
        d = pdeque([1])
        result = d.remove(1)
        assert list(result) == []


class TestReverse:
    def test_reverse_basic(self):
        d = pdeque([1, 2, 3])
        result = d.reverse()
        assert list(result) == [3, 2, 1]

    def test_reverse_empty(self):
        d = pdeque()
        result = d.reverse()
        assert list(result) == []

    def test_reversed_builtin(self):
        d = pdeque([1, 2, 3])
        result = reversed(d)
        assert list(result) == [3, 2, 1]


class TestRotate:
    def test_rotate_positive(self):
        d = pdeque([1, 2, 3])
        result = d.rotate(1)
        assert list(result) == [3, 1, 2]

    def test_rotate_negative(self):
        d = pdeque([1, 2, 3])
        result = d.rotate(-1)
        assert list(result) == [2, 3, 1]

    def test_rotate_zero(self):
        d = pdeque([1, 2, 3])
        result = d.rotate(0)
        assert list(result) == [1, 2, 3]

    def test_rotate_negative_two(self):
        d = pdeque([1, 2, 3])
        result = d.rotate(-2)
        assert list(result) == [3, 1, 2]


class TestComparison:
    def test_lt_true(self):
        d1 = pdeque([1, 2])
        d2 = pdeque([1, 3])
        assert d1 < d2

    def test_lt_false(self):
        d1 = pdeque([1, 3])
        d2 = pdeque([1, 2])
        assert not (d1 < d2)

    def test_lt_non_pdeque(self):
        d = pdeque([1, 2])
        assert d.__lt__([1, 2]) is NotImplemented

    def test_eq_true(self):
        d1 = pdeque([1, 2, 3])
        d2 = pdeque([1, 2, 3])
        assert d1 == d2

    def test_eq_false(self):
        d1 = pdeque([1, 2, 3])
        d2 = pdeque([1, 2, 4])
        assert d1 != d2

    def test_eq_non_pdeque(self):
        d = pdeque([1, 2])
        assert d.__eq__([1, 2]) is NotImplemented


class TestHash:
    def test_hash_equal_deques(self):
        d1 = pdeque([1, 2, 3])
        d2 = pdeque([1, 2, 3])
        assert hash(d1) == hash(d2)

    def test_hash_different_deques(self):
        d1 = pdeque([1, 2, 3])
        d2 = pdeque([3, 2, 1])
        # Hash may or may not differ, but should not raise
        hash(d1)
        hash(d2)

    def test_hashable_in_set(self):
        d = pdeque([1, 2, 3])
        s = {d}
        assert d in s


class TestGetitem:
    def test_getitem_positive_index(self):
        d = pdeque([10, 20, 30])
        assert d[0] == 10
        assert d[1] == 20
        assert d[2] == 30

    def test_getitem_negative_index(self):
        d = pdeque([10, 20, 30])
        assert d[-1] == 30
        assert d[-2] == 20
        assert d[-3] == 10

    def test_getitem_out_of_range_negative(self):
        d = pdeque([10, 20])
        with pytest.raises(IndexError):
            d[-3]

    def test_getitem_non_integer_index(self):
        d = pdeque([1, 2, 3])
        with pytest.raises(TypeError, match="cannot be interpreted as an index"):
            d["a"]

    def test_getitem_slice_basic(self):
        d = pdeque([1, 2, 3, 4, 5])
        result = d[1:4]
        assert list(result) == [2, 3, 4]

    def test_getitem_slice_with_step(self):
        d = pdeque([1, 2, 3, 4, 5])
        result = d[::2]
        assert list(result) == [1, 3, 5]

    def test_getitem_slice_no_start(self):
        d = pdeque([1, 2, 3, 4])
        result = d[:2]
        assert list(result) == [1, 2]

    def test_getitem_slice_no_stop(self):
        d = pdeque([1, 2, 3, 4])
        result = d[2:]
        assert list(result) == [3, 4]


class TestReduce:
    def test_pickle_roundtrip(self):
        d = pdeque([1, 2, 3])
        pickled = pickle.dumps(d)
        restored = pickle.loads(pickled)
        assert list(restored) == [1, 2, 3]

    def test_pickle_with_maxlen(self):
        d = pdeque([1, 2, 3], maxlen=5)
        pickled = pickle.dumps(d)
        restored = pickle.loads(pickled)
        assert list(restored) == [1, 2, 3]
        assert restored.maxlen == 5

    def test_pickle_empty(self):
        d = pdeque()
        pickled = pickle.dumps(d)
        restored = pickle.loads(pickled)
        assert list(restored) == []


class TestIsEmpty:
    def test_is_empty_true(self):
        d = pdeque()
        assert d._is_empty()

    def test_is_empty_false(self):
        d = pdeque([1])
        assert not d._is_empty()
