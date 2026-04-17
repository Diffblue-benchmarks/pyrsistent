"""Tests for PDeque implementation."""

import pytest
from pyrsistent._pdeque import PDeque, pdeque, dq
from pyrsistent._plist import plist


class TestPDequeCreation:
    """Tests for PDeque creation and initialization."""

    def test_pdeque_from_list(self):
        """Test pdeque creation from a list."""
        result = pdeque([1, 2, 3])

        assert list(result) == [1, 2, 3]
        assert len(result) == 3

    def test_pdeque_from_empty_list(self):
        """Test pdeque creation from an empty list."""
        result = pdeque([])

        assert list(result) == []
        assert len(result) == 0

    def test_pdeque_with_maxlen(self):
        """Test pdeque with maxlen specified."""
        result = pdeque([1, 2, 3, 4], maxlen=2)

        assert list(result) == [3, 4]
        assert result.maxlen == 2

    def test_pdeque_with_maxlen_zero(self):
        """Test pdeque with maxlen of 0."""
        result = pdeque([], maxlen=0)

        assert list(result) == []
        assert result.maxlen == 0

    def test_dq_function(self):
        """Test dq factory function."""
        result = dq(1, 2, 3)

        assert list(result) == [1, 2, 3]

    def test_pdeque_new_with_invalid_maxlen_type(self):
        """Test PDeque.__new__ with non-integer maxlen."""
        left = plist([1])
        right = plist([], reverse=True)

        with pytest.raises(TypeError):
            PDeque(left, right, 1, maxlen="invalid")

    def test_pdeque_new_with_negative_maxlen(self):
        """Test PDeque.__new__ with negative maxlen."""
        left = plist([1])
        right = plist([], reverse=True)

        with pytest.raises(ValueError):
            PDeque(left, right, 1, maxlen=-1)


class TestPDequeProperties:
    """Tests for PDeque properties."""

    def test_left_property(self):
        """Test left property returns leftmost element."""
        dq = pdeque([1, 2, 3])

        assert dq.left == 1

    def test_right_property(self):
        """Test right property returns rightmost element."""
        dq = pdeque([1, 2, 3])

        assert dq.right == 3

    def test_left_property_from_right_list(self):
        """Test left property when left list is empty."""
        # Create deque with only right list
        dq = pdeque([1])

        assert dq.left == 1

    def test_right_property_from_left_list(self):
        """Test right property when right list is empty."""
        dq = pdeque([1])

        assert dq.right == 1

    def test_left_empty_deque_raises(self):
        """Test left property on empty deque raises IndexError."""
        dq = pdeque([])

        with pytest.raises(IndexError):
            _ = dq.left

    def test_right_empty_deque_raises(self):
        """Test right property on empty deque raises IndexError."""
        dq = pdeque([])

        with pytest.raises(IndexError):
            _ = dq.right

    def test_maxlen_property(self):
        """Test maxlen property."""
        dq = pdeque([1, 2, 3], maxlen=5)

        assert dq.maxlen == 5

    def test_maxlen_none_by_default(self):
        """Test maxlen is None when not specified."""
        dq = pdeque([1, 2, 3])

        assert dq.maxlen is None


class TestPDequeIteration:
    """Tests for PDeque iteration."""

    def test_iter(self):
        """Test __iter__ returns elements in order."""
        dq = pdeque([1, 2, 3])

        assert list(dq) == [1, 2, 3]

    def test_iter_empty(self):
        """Test __iter__ on empty deque."""
        dq = pdeque([])

        assert list(dq) == []

    def test_len(self):
        """Test __len__ returns correct length."""
        dq = pdeque([1, 2, 3, 4])

        assert len(dq) == 4

    def test_len_empty(self):
        """Test __len__ on empty deque."""
        dq = pdeque([])

        assert len(dq) == 0

    def test_repr(self):
        """Test __repr__ representation."""
        dq = pdeque([1, 2, 3])

        assert repr(dq) == "pdeque([1, 2, 3])"

    def test_repr_with_maxlen(self):
        """Test __repr__ with maxlen."""
        dq = pdeque([1, 2], maxlen=5)

        assert repr(dq) == "pdeque([1, 2], maxlen=5)"

    def test_str(self):
        """Test __str__ representation."""
        dq = pdeque([1, 2, 3])

        assert str(dq) == "pdeque([1, 2, 3])"


class TestPDequeAppend:
    """Tests for PDeque append operations."""

    def test_append(self):
        """Test append adds element to the right."""
        dq = pdeque([1, 2, 3])
        result = dq.append(4)

        assert list(result) == [1, 2, 3, 4]
        assert list(dq) == [1, 2, 3]  # Original unchanged

    def test_append_to_empty(self):
        """Test append to empty deque."""
        dq = pdeque([])
        result = dq.append(1)

        assert list(result) == [1]

    def test_append_with_maxlen(self):
        """Test append with maxlen removes from left."""
        dq = pdeque([1, 2, 3], maxlen=3)
        result = dq.append(4)

        assert list(result) == [2, 3, 4]

    def test_append_with_maxlen_zero(self):
        """Test append with maxlen=0 keeps empty."""
        dq = pdeque([], maxlen=0)
        result = dq.append(1)

        assert list(result) == []
        assert len(result) == 0

    def test_appendleft(self):
        """Test appendleft adds element to the left."""
        dq = pdeque([1, 2, 3])
        result = dq.appendleft(0)

        assert list(result) == [0, 1, 2, 3]

    def test_appendleft_to_empty(self):
        """Test appendleft to empty deque."""
        dq = pdeque([])
        result = dq.appendleft(1)

        assert list(result) == [1]

    def test_appendleft_with_maxlen(self):
        """Test appendleft with maxlen removes from right."""
        dq = pdeque([1, 2, 3], maxlen=3)
        result = dq.appendleft(0)

        assert list(result) == [0, 1, 2]


class TestPDequeExtend:
    """Tests for PDeque extend operations."""

    def test_extend(self):
        """Test extend adds elements to the right."""
        dq = pdeque([1, 2])
        result = dq.extend([3, 4])

        assert list(result) == [1, 2, 3, 4]

    def test_extend_empty(self):
        """Test extend empty iterable."""
        dq = pdeque([1, 2, 3])
        result = dq.extend([])

        assert list(result) == [1, 2, 3]

    def test_extend_with_maxlen(self):
        """Test extend with maxlen."""
        dq = pdeque([1, 2], maxlen=3)
        result = dq.extend([3, 4, 5])

        assert list(result) == [3, 4, 5]

    def test_extendleft(self):
        """Test extendleft adds elements to the left in reverse order."""
        dq = pdeque([1, 2])
        result = dq.extendleft([3, 4])

        assert list(result) == [4, 3, 1, 2]

    def test_extendleft_empty(self):
        """Test extendleft empty iterable."""
        dq = pdeque([1, 2, 3])
        result = dq.extendleft([])

        assert list(result) == [1, 2, 3]

    def test_extendleft_with_maxlen(self):
        """Test extendleft with maxlen."""
        dq = pdeque([1, 2], maxlen=3)
        result = dq.extendleft([3, 4])

        assert list(result) == [4, 3, 1]


class TestPDequePopOperations:
    """Tests for PDeque pop operations."""

    def test_pop(self):
        """Test pop removes rightmost element."""
        dq = pdeque([1, 2, 3])
        result = dq.pop()

        assert list(result) == [1, 2]

    def test_pop_empty(self):
        """Test pop on empty deque returns empty."""
        dq = pdeque([])
        result = dq.pop()

        assert list(result) == []

    def test_pop_multiple(self):
        """Test pop with count > 1."""
        dq = pdeque([1, 2, 3, 4, 5])
        result = dq.pop(2)

        assert list(result) == [1, 2, 3]

    def test_pop_negative_count(self):
        """Test pop with negative count calls popleft."""
        dq = pdeque([1, 2, 3, 4])
        result = dq.pop(-2)

        assert list(result) == [3, 4]

    def test_popleft(self):
        """Test popleft removes leftmost element."""
        dq = pdeque([1, 2, 3])
        result = dq.popleft()

        assert list(result) == [2, 3]

    def test_popleft_empty(self):
        """Test popleft on empty deque returns empty."""
        dq = pdeque([])
        result = dq.popleft()

        assert list(result) == []

    def test_popleft_multiple(self):
        """Test popleft with count > 1."""
        dq = pdeque([1, 2, 3, 4, 5])
        result = dq.popleft(2)

        assert list(result) == [3, 4, 5]

    def test_popleft_negative_count(self):
        """Test popleft with negative count calls pop."""
        dq = pdeque([1, 2, 3, 4])
        result = dq.popleft(-2)

        assert list(result) == [1, 2]


class TestPDequeComparison:
    """Tests for PDeque comparison operations."""

    def test_eq_same_elements(self):
        """Test equality for deques with same elements."""
        dq1 = pdeque([1, 2, 3])
        dq2 = pdeque([1, 2, 3])

        assert dq1 == dq2

    def test_eq_different_elements(self):
        """Test inequality for deques with different elements."""
        dq1 = pdeque([1, 2, 3])
        dq2 = pdeque([1, 2, 4])

        assert dq1 != dq2

    def test_eq_different_length(self):
        """Test inequality for deques with different lengths."""
        dq1 = pdeque([1, 2])
        dq2 = pdeque([1, 2, 3])

        assert dq1 != dq2

    def test_eq_with_non_pdeque(self):
        """Test equality comparison with non-PDeque returns NotImplemented."""
        dq = pdeque([1, 2, 3])

        assert (dq == [1, 2, 3]) is False

    def test_lt(self):
        """Test less than comparison."""
        dq1 = pdeque([1, 2])
        dq2 = pdeque([1, 2, 3])

        assert dq1 < dq2

    def test_lt_equal_not_less(self):
        """Test less than returns False for equal deques."""
        dq1 = pdeque([1, 2, 3])
        dq2 = pdeque([1, 2, 3])

        assert not (dq1 < dq2)

    def test_lt_with_non_pdeque(self):
        """Test less than comparison with non-PDeque returns NotImplemented."""
        dq = pdeque([1, 2, 3])

        with pytest.raises(TypeError):
            _ = dq < [1, 2, 4]

    def test_hash(self):
        """Test hash is consistent."""
        dq1 = pdeque([1, 2, 3])
        dq2 = pdeque([1, 2, 3])

        assert hash(dq1) == hash(dq2)

    def test_hash_different_deques(self):
        """Test hash differs for different deques."""
        dq1 = pdeque([1, 2, 3])
        dq2 = pdeque([1, 2, 4])

        # Hashes may coincide, but very unlikely
        # Just verify both are hashable
        hash(dq1)
        hash(dq2)


class TestPDequeCount:
    """Tests for PDeque count operation."""

    def test_count_existing_element(self):
        """Test count returns correct number of occurrences."""
        dq = pdeque([1, 2, 1, 3, 1])

        assert dq.count(1) == 3

    def test_count_nonexistent_element(self):
        """Test count returns 0 for nonexistent element."""
        dq = pdeque([1, 2, 3])

        assert dq.count(4) == 0

    def test_count_empty_deque(self):
        """Test count on empty deque returns 0."""
        dq = pdeque([])

        assert dq.count(1) == 0


class TestPDequeRemove:
    """Tests for PDeque remove operation."""

    def test_remove_from_left(self):
        """Test remove removes first occurrence from left."""
        dq = pdeque([2, 1, 2])
        result = dq.remove(2)

        assert list(result) == [1, 2]

    def test_remove_from_right(self):
        """Test remove removes from right if not in left."""
        dq = pdeque([1, 2, 3])
        result = dq.remove(3)

        assert list(result) == [1, 2]

    def test_remove_not_found(self):
        """Test remove raises ValueError when element not found."""
        dq = pdeque([1, 2, 3])

        with pytest.raises(ValueError):
            dq.remove(4)

    def test_remove_from_empty(self):
        """Test remove on empty deque raises ValueError."""
        dq = pdeque([])

        with pytest.raises(ValueError):
            dq.remove(1)


class TestPDequeReverse:
    """Tests for PDeque reverse operation."""

    def test_reverse(self):
        """Test reverse returns reversed deque."""
        dq = pdeque([1, 2, 3])
        result = dq.reverse()

        assert list(result) == [3, 2, 1]

    def test_reverse_single_element(self):
        """Test reverse on single element."""
        dq = pdeque([1])
        result = dq.reverse()

        assert list(result) == [1]

    def test_reverse_empty(self):
        """Test reverse on empty deque."""
        dq = pdeque([])
        result = dq.reverse()

        assert list(result) == []

    def test_reversed_builtin(self):
        """Test reversed() builtin works."""
        dq = pdeque([1, 2, 3])
        result = reversed(dq)

        assert list(result) == [3, 2, 1]


class TestPDequeRotate:
    """Tests for PDeque rotate operation."""

    def test_rotate_positive(self):
        """Test rotate with positive steps."""
        dq = pdeque([1, 2, 3])
        result = dq.rotate(1)

        assert list(result) == [3, 1, 2]

    def test_rotate_negative(self):
        """Test rotate with negative steps."""
        dq = pdeque([1, 2, 3])
        result = dq.rotate(-1)

        assert list(result) == [2, 3, 1]

    def test_rotate_zero(self):
        """Test rotate with zero steps."""
        dq = pdeque([1, 2, 3])
        result = dq.rotate(0)

        assert list(result) == [1, 2, 3]

    def test_rotate_full_cycle(self):
        """Test rotate full cycle returns same elements."""
        dq = pdeque([1, 2, 3])
        result = dq.rotate(3)

        assert list(result) == [1, 2, 3]


class TestPDequeGetItem:
    """Tests for PDeque indexing and slicing."""

    def test_getitem_positive_index(self):
        """Test indexing with positive index."""
        dq = pdeque([1, 2, 3, 4, 5])

        assert dq[0] == 1
        assert dq[2] == 3
        assert dq[4] == 5

    def test_getitem_negative_index(self):
        """Test indexing with negative index."""
        dq = pdeque([1, 2, 3, 4, 5])

        assert dq[-1] == 5
        assert dq[-2] == 4
        assert dq[-5] == 1

    def test_getitem_out_of_range(self):
        """Test indexing out of range raises IndexError."""
        dq = pdeque([1, 2, 3])

        with pytest.raises(IndexError):
            _ = dq[5]

    def test_getitem_negative_out_of_range(self):
        """Test negative indexing out of range raises IndexError."""
        dq = pdeque([1, 2, 3])

        with pytest.raises(IndexError):
            _ = dq[-5]

    def test_getitem_non_integer_raises(self):
        """Test indexing with non-integer raises TypeError."""
        dq = pdeque([1, 2, 3])

        with pytest.raises(TypeError):
            _ = dq["invalid"]

    def test_getitem_slice(self):
        """Test slicing."""
        dq = pdeque([1, 2, 3, 4, 5])
        result = dq[1:4]

        assert list(result) == [2, 3, 4]

    def test_getitem_slice_with_step(self):
        """Test slicing with step returns new pdeque."""
        dq = pdeque([1, 2, 3, 4, 5])
        result = dq[::2]

        assert list(result) == [1, 3, 5]

    def test_getitem_slice_negative_indices(self):
        """Test slicing with negative indices."""
        dq = pdeque([1, 2, 3, 4, 5])
        result = dq[-3:-1]

        assert list(result) == [3, 4]


class TestPDequePickle:
    """Tests for PDeque pickling."""

    def test_reduce(self):
        """Test __reduce__ for pickling support."""
        dq = pdeque([1, 2, 3], maxlen=5)
        func, args = dq.__reduce__()

        assert func is pdeque
        assert args == ([1, 2, 3], 5)

    def test_reduce_no_maxlen(self):
        """Test __reduce__ without maxlen."""
        dq = pdeque([1, 2, 3])
        func, args = dq.__reduce__()

        assert func is pdeque
        assert args == ([1, 2, 3], None)


class TestPDequeEmptyCheck:
    """Tests for empty deque check."""

    def test_is_empty_true(self):
        """Test _is_empty returns True for empty deque."""
        dq = pdeque([])

        assert dq._is_empty()

    def test_is_empty_false(self):
        """Test _is_empty returns False for non-empty deque."""
        dq = pdeque([1, 2, 3])

        assert not dq._is_empty()


class TestPDequeSequenceProtocol:
    """Tests for Sequence protocol implementation."""

    def test_sequence_register(self):
        """Test PDeque is registered as Sequence."""
        dq = pdeque([1, 2, 3])

        from collections.abc import Sequence
        assert isinstance(dq, Sequence)

    def test_index_method(self):
        """Test index method for finding element."""
        dq = pdeque([1, 2, 3, 2, 1])

        assert dq.index(2) == 1
        assert dq.index(3) == 2

    def test_index_not_found(self):
        """Test index method raises ValueError when not found."""
        dq = pdeque([1, 2, 3])

        with pytest.raises(ValueError):
            dq.index(4)


class TestPDequeHashableProtocol:
    """Tests for Hashable protocol implementation."""

    def test_hashable_register(self):
        """Test PDeque is registered as Hashable."""
        dq = pdeque([1, 2, 3])

        from collections.abc import Hashable
        assert isinstance(dq, Hashable)

    def test_deque_in_set(self):
        """Test PDeque can be added to set."""
        dq1 = pdeque([1, 2, 3])
        dq2 = pdeque([1, 2, 3])
        dq3 = pdeque([4, 5, 6])

        s = {dq1, dq2, dq3}
        assert len(s) == 2

    def test_deque_as_dict_key(self):
        """Test PDeque can be used as dict key."""
        dq = pdeque([1, 2, 3])
        d = {dq: "value"}

        assert d[dq] == "value"


class TestPDequeEdgeCases:
    """Tests for edge cases and complex scenarios."""

    def test_single_element_operations(self):
        """Test operations on single element deque."""
        dq = pdeque([42])

        assert dq.left == 42
        assert dq.right == 42
        assert dq[0] == 42
        assert list(dq) == [42]

    def test_large_deque(self):
        """Test operations on large deque."""
        data = list(range(1000))
        dq = pdeque(data)

        assert len(dq) == 1000
        assert dq[0] == 0
        assert dq[-1] == 999
        assert dq.left == 0
        assert dq.right == 999

    def test_mixed_operations(self):
        """Test combination of operations."""
        dq = pdeque([1, 2, 3])
        dq = dq.append(4)  # [1, 2, 3, 4]
        dq = dq.appendleft(0)  # [0, 1, 2, 3, 4]
        dq = dq.pop()  # [0, 1, 2, 3]
        dq = dq.popleft()  # [1, 2, 3]

        assert list(dq) == [1, 2, 3]

    def test_append_with_maxlen_boundary(self):
        """Test append at maxlen boundary."""
        dq = pdeque([1, 2], maxlen=2)
        result = dq.append(3)

        assert list(result) == [2, 3]
        assert len(result) == 2

    def test_extend_exceeding_maxlen(self):
        """Test extend that exceeds maxlen significantly."""
        dq = pdeque([1], maxlen=2)
        result = dq.extend([2, 3, 4, 5])

        assert list(result) == [4, 5]
        assert len(result) == 2
