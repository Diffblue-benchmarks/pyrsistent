"""Tests for the PDeque (persistent double-ended queue) implementation."""
import pickle
import pytest
from hypothesis import given, strategies as st

from pyrsistent import pdeque, dq


class TestPDequeCreation:
    """Tests for PDeque creation and __new__."""

    def test_pdeque_empty(self):
        d = pdeque()
        assert len(d) == 0
        assert list(d) == []

    def test_pdeque_from_list(self):
        d = pdeque([1, 2, 3])
        assert len(d) == 3
        assert list(d) == [1, 2, 3]

    def test_pdeque_with_maxlen(self):
        d = pdeque([1, 2, 3, 4, 5], maxlen=3)
        assert len(d) == 3
        assert list(d) == [3, 4, 5]
        assert d.maxlen == 3

    def test_pdeque_maxlen_none(self):
        d = pdeque([1, 2, 3])
        assert d.maxlen is None

    def test_pdeque_invalid_maxlen_type(self):
        with pytest.raises(TypeError):
            pdeque([1, 2, 3], maxlen="3")

    def test_pdeque_negative_maxlen(self):
        with pytest.raises(ValueError, match="maxlen must be non-negative"):
            pdeque([1, 2, 3], maxlen=-1)

    def test_pdeque_maxlen_zero(self):
        # Note: When maxlen=0, the deque gets created with elements but
        # append/appendleft operations will maintain empty state
        d = pdeque([], maxlen=0)
        assert len(d) == 0
        assert list(d) == []
        # Appending to zero maxlen should keep it empty
        assert len(d.append(1)) == 0


class TestDq:
    """Tests for the dq factory function."""

    def test_dq_empty(self):
        d = dq()
        assert len(d) == 0

    def test_dq_with_elements(self):
        d = dq(1, 2, 3)
        assert list(d) == [1, 2, 3]

    def test_dq_single_element(self):
        d = dq(42)
        assert list(d) == [42]


class TestLeftRight:
    """Tests for left and right property access."""

    def test_right_single_element(self):
        d = pdeque([1])
        assert d.right == 1

    def test_left_single_element(self):
        d = pdeque([1])
        assert d.left == 1

    def test_right_multiple_elements(self):
        d = pdeque([1, 2, 3])
        assert d.right == 3

    def test_left_multiple_elements(self):
        d = pdeque([1, 2, 3])
        assert d.left == 1

    def test_right_empty_raises(self):
        d = pdeque()
        with pytest.raises(IndexError, match="No elements in empty deque"):
            _ = d.right

    def test_left_empty_raises(self):
        d = pdeque()
        with pytest.raises(IndexError, match="No elements in empty deque"):
            _ = d.left


class TestIter:
    """Tests for iteration."""

    def test_iter_empty(self):
        d = pdeque()
        assert list(d) == []

    def test_iter_elements(self):
        d = pdeque([1, 2, 3, 4, 5])
        assert list(d) == [1, 2, 3, 4, 5]


class TestRepr:
    """Tests for __repr__."""

    def test_repr_empty(self):
        d = pdeque()
        assert repr(d) == "pdeque([])"

    def test_repr_with_elements(self):
        d = pdeque([1, 2, 3])
        assert repr(d) == "pdeque([1, 2, 3])"

    def test_repr_with_maxlen(self):
        d = pdeque([1, 2, 3], maxlen=5)
        assert repr(d) == "pdeque([1, 2, 3], maxlen=5)"

    def test_str_same_as_repr(self):
        d = pdeque([1, 2])
        assert str(d) == repr(d)


class TestPop:
    """Tests for pop and popleft."""

    def test_pop_single(self):
        d = pdeque([1, 2, 3])
        result = d.pop()
        assert list(result) == [1, 2]

    def test_pop_count(self):
        d = pdeque([1, 2, 3, 4, 5])
        result = d.pop(3)
        assert list(result) == [1, 2]

    def test_pop_negative_delegates_to_popleft(self):
        d = pdeque([1, 2, 3])
        result = d.pop(-1)
        assert list(result) == [2, 3]

    def test_pop_empty(self):
        d = pdeque()
        result = d.pop()
        assert list(result) == []

    def test_popleft_single(self):
        d = pdeque([1, 2, 3])
        result = d.popleft()
        assert list(result) == [2, 3]

    def test_popleft_count(self):
        d = pdeque([1, 2, 3, 4, 5])
        result = d.popleft(3)
        assert list(result) == [4, 5]

    def test_popleft_negative_delegates_to_pop(self):
        d = pdeque([1, 2, 3])
        result = d.popleft(-1)
        assert list(result) == [1, 2]

    def test_popleft_empty(self):
        d = pdeque()
        result = d.popleft()
        assert list(result) == []

    def test_pop_all_elements(self):
        d = pdeque([1, 2, 3])
        result = d.pop(3)
        assert len(result) == 0

    def test_popleft_all_elements(self):
        d = pdeque([1, 2, 3])
        result = d.popleft(3)
        assert len(result) == 0


class TestAppend:
    """Tests for append and appendleft."""

    def test_append(self):
        d = pdeque([1, 2])
        result = d.append(3)
        assert list(result) == [1, 2, 3]

    def test_append_to_empty(self):
        d = pdeque()
        result = d.append(1)
        assert list(result) == [1]

    def test_appendleft(self):
        d = pdeque([1, 2])
        result = d.appendleft(3)
        assert list(result) == [3, 1, 2]

    def test_appendleft_to_empty(self):
        d = pdeque()
        result = d.appendleft(1)
        assert list(result) == [1]

    def test_append_with_maxlen(self):
        d = pdeque([1, 2, 3], maxlen=3)
        result = d.append(4)
        assert list(result) == [2, 3, 4]
        assert result.maxlen == 3

    def test_appendleft_with_maxlen(self):
        d = pdeque([1, 2, 3], maxlen=3)
        result = d.appendleft(0)
        assert list(result) == [0, 1, 2]
        assert result.maxlen == 3

    def test_append_to_zero_maxlen(self):
        d = pdeque(maxlen=0)
        result = d.append(1)
        assert len(result) == 0
        assert list(result) == []

    def test_appendleft_to_zero_maxlen(self):
        d = pdeque(maxlen=0)
        result = d.appendleft(1)
        assert len(result) == 0
        assert list(result) == []


class TestExtend:
    """Tests for extend and extendleft."""

    def test_extend(self):
        d = pdeque([1, 2])
        result = d.extend([3, 4])
        assert list(result) == [1, 2, 3, 4]

    def test_extend_empty(self):
        d = pdeque()
        result = d.extend([1, 2, 3])
        assert list(result) == [1, 2, 3]

    def test_extendleft(self):
        d = pdeque([1, 2])
        result = d.extendleft([3, 4])
        # Elements are inserted in reverse order
        assert list(result) == [4, 3, 1, 2]

    def test_extendleft_empty(self):
        d = pdeque()
        result = d.extendleft([1, 2, 3])
        assert list(result) == [3, 2, 1]

    def test_extend_with_maxlen(self):
        d = pdeque([1, 2], maxlen=3)
        result = d.extend([3, 4, 5])
        assert list(result) == [3, 4, 5]
        assert len(result) == 3

    def test_extendleft_with_maxlen(self):
        d = pdeque([1, 2], maxlen=3)
        result = d.extendleft([3, 4, 5])
        assert len(result) == 3


class TestCount:
    """Tests for count method."""

    def test_count_present(self):
        d = pdeque([1, 2, 1, 3, 1])
        assert d.count(1) == 3

    def test_count_not_present(self):
        d = pdeque([1, 2, 3])
        assert d.count(4) == 0

    def test_count_empty(self):
        d = pdeque()
        assert d.count(1) == 0


class TestRemove:
    """Tests for remove method."""

    def test_remove_first_occurrence(self):
        d = pdeque([2, 1, 2])
        result = d.remove(2)
        assert list(result) == [1, 2]

    def test_remove_only_element(self):
        d = pdeque([1])
        result = d.remove(1)
        assert list(result) == []

    def test_remove_not_found(self):
        d = pdeque([1, 2, 3])
        with pytest.raises(ValueError, match="4 not found in PDeque"):
            d.remove(4)

    def test_remove_from_right_list(self):
        # Create a deque where the element is in the right list
        d = pdeque([1, 2, 3, 4, 5])
        # Remove element that's likely in the right list portion
        result = d.remove(4)
        assert 4 not in list(result)
        assert len(result) == 4


class TestReverse:
    """Tests for reverse method."""

    def test_reverse(self):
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
    """Tests for rotate method."""

    def test_rotate_positive(self):
        d = pdeque([1, 2, 3])
        result = d.rotate(1)
        assert list(result) == [3, 1, 2]

    def test_rotate_negative(self):
        d = pdeque([1, 2, 3])
        result = d.rotate(-1)
        assert list(result) == [2, 3, 1]

    def test_rotate_by_length(self):
        d = pdeque([1, 2, 3])
        result = d.rotate(3)
        assert list(result) == [1, 2, 3]

    def test_rotate_zero(self):
        d = pdeque([1, 2, 3])
        result = d.rotate(0)
        assert list(result) == [1, 2, 3]


class TestComparison:
    """Tests for comparison operations."""

    def test_eq_same(self):
        d1 = pdeque([1, 2, 3])
        d2 = pdeque([1, 2, 3])
        assert d1 == d2

    def test_eq_different(self):
        d1 = pdeque([1, 2, 3])
        d2 = pdeque([1, 2, 4])
        assert not (d1 == d2)

    def test_eq_different_type(self):
        d = pdeque([1, 2, 3])
        # __eq__ returns NotImplemented but Python falls back to id comparison
        # which returns False for different objects
        assert d != [1, 2, 3]

    def test_lt_true(self):
        d1 = pdeque([1, 2, 3])
        d2 = pdeque([1, 2, 4])
        assert d1 < d2

    def test_lt_false(self):
        d1 = pdeque([1, 2, 4])
        d2 = pdeque([1, 2, 3])
        assert not (d1 < d2)

    def test_lt_different_type(self):
        d = pdeque([1, 2, 3])
        result = d.__lt__([1, 2, 3])
        assert result == NotImplemented


class TestHash:
    """Tests for __hash__."""

    def test_hash_consistent(self):
        d1 = pdeque([1, 2, 3])
        d2 = pdeque([1, 2, 3])
        assert hash(d1) == hash(d2)

    def test_hash_in_set(self):
        d = pdeque([1, 2, 3])
        s = {d}
        assert pdeque([1, 2, 3]) in s


class TestLen:
    """Tests for __len__."""

    def test_len_empty(self):
        d = pdeque()
        assert len(d) == 0

    def test_len_with_elements(self):
        d = pdeque([1, 2, 3, 4, 5])
        assert len(d) == 5


class TestGetItem:
    """Tests for indexing and slicing."""

    def test_index_positive(self):
        d = pdeque([1, 2, 3, 4, 5])
        assert d[0] == 1
        assert d[2] == 3
        assert d[4] == 5

    def test_index_negative(self):
        d = pdeque([1, 2, 3, 4, 5])
        assert d[-1] == 5
        assert d[-3] == 3
        assert d[-5] == 1

    def test_index_out_of_range(self):
        d = pdeque([1, 2, 3])
        with pytest.raises(IndexError):
            _ = d[-10]

    def test_index_invalid_type(self):
        d = pdeque([1, 2, 3])
        with pytest.raises(TypeError, match="cannot be interpreted as an index"):
            _ = d["0"]

    def test_slice_basic(self):
        d = pdeque([1, 2, 3, 4, 5])
        result = d[1:4]
        assert list(result) == [2, 3, 4]

    def test_slice_with_step(self):
        d = pdeque([1, 2, 3, 4, 5])
        result = d[::2]
        assert list(result) == [1, 3, 5]

    def test_slice_start_only(self):
        d = pdeque([1, 2, 3, 4, 5])
        result = d[2:]
        assert list(result) == [3, 4, 5]

    def test_slice_stop_only(self):
        d = pdeque([1, 2, 3, 4, 5])
        result = d[:3]
        assert list(result) == [1, 2, 3]


class TestReduce:
    """Tests for pickle support."""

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


class TestIsEmpty:
    """Tests for _is_empty internal method."""

    def test_is_empty_true(self):
        d = pdeque()
        assert d._is_empty()

    def test_is_empty_false(self):
        d = pdeque([1])
        assert not d._is_empty()


class TestHypothesis:
    """Property-based tests using Hypothesis."""

    @given(st.lists(st.integers()))
    def test_pdeque_preserves_elements(self, elements):
        d = pdeque(elements)
        assert list(d) == elements

    @given(st.lists(st.integers(), min_size=1))
    def test_append_pop_identity(self, elements):
        d = pdeque(elements)
        appended = d.append(99)
        popped = appended.pop()
        assert list(popped) == elements

    @given(st.lists(st.integers(), min_size=1))
    def test_appendleft_popleft_identity(self, elements):
        d = pdeque(elements)
        appended = d.appendleft(99)
        popped = appended.popleft()
        assert list(popped) == elements

    @given(st.lists(st.integers()))
    def test_reverse_twice_identity(self, elements):
        d = pdeque(elements)
        assert list(d.reverse().reverse()) == elements

    @given(st.lists(st.integers()), st.lists(st.integers()))
    def test_extend_equivalent_to_multiple_appends(self, elements, to_extend):
        d = pdeque(elements)
        extended = d.extend(to_extend)

        manual = d
        for elem in to_extend:
            manual = manual.append(elem)

        assert list(extended) == list(manual)
