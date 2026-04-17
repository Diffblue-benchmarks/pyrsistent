"""
Tests for the persistent list (plist) module.
"""
import pytest
from pyrsistent._plist import (
    _PListBuilder, _PListBase, PList, _EmptyPList, plist, l, _EMPTY_PLIST
)


class TestPListBuilder:
    """Tests for the _PListBuilder helper class."""

    def test_builder_init_creates_empty_plist(self):
        """Test that __init__ creates a builder with empty plists."""
        builder = _PListBuilder()
        assert builder._head is _EMPTY_PLIST
        assert builder._tail is _EMPTY_PLIST

    def test_builder_append_elem_single(self):
        """Test appending a single element to builder."""
        builder = _PListBuilder()
        result = builder.append_elem(1)
        assert result is builder._head
        assert result.first == 1
        assert result.rest is _EMPTY_PLIST

    def test_builder_append_elem_multiple(self):
        """Test appending multiple elements to builder."""
        builder = _PListBuilder()
        builder.append_elem(1)
        builder.append_elem(2)
        head = builder.build()
        assert list(head) == [1, 2]

    def test_builder_append_plist_single(self):
        """Test appending a plist to builder."""
        builder = _PListBuilder()
        pl = plist([10, 20])
        result = builder.append_plist(pl)
        assert result is builder._head

    def test_builder_append_plist_multiple(self):
        """Test appending multiple plists to builder."""
        builder = _PListBuilder()
        builder.append_plist(plist([1, 2]))
        builder.append_plist(plist([3, 4]))
        head = builder.build()
        # append_plist chains the plists, so we get the first list then the second
        assert head.first == 1
        assert list(head) == [1, 3, 4]

    def test_builder_build_empty(self):
        """Test building with no appended elements."""
        builder = _PListBuilder()
        result = builder.build()
        assert result is _EMPTY_PLIST

    def test_builder_build_returns_head(self):
        """Test that build returns the head of the list."""
        builder = _PListBuilder()
        builder.append_elem(5)
        result = builder.build()
        assert result.first == 5


class TestPListReduce:
    """Tests for pickling support (__reduce__)."""

    def test_reduce_empty_plist(self):
        """Test __reduce__ for empty plist."""
        empty = plist()
        func, args = empty.__reduce__()
        assert func is plist
        assert args == (list(empty),)

    def test_reduce_non_empty_plist(self):
        """Test __reduce__ for non-empty plist."""
        pl = plist([1, 2, 3])
        func, args = pl.__reduce__()
        assert func is plist
        assert args == ([1, 2, 3],)


class TestPListLen:
    """Tests for __len__ method."""

    def test_len_empty(self):
        """Test length of empty plist."""
        assert len(plist()) == 0

    def test_len_single(self):
        """Test length of plist with one element."""
        assert len(plist([1])) == 1

    def test_len_multiple(self):
        """Test length of plist with multiple elements."""
        assert len(plist([1, 2, 3, 4, 5])) == 5


class TestPListRepr:
    """Tests for __repr__ method."""

    def test_repr_empty(self):
        """Test string representation of empty plist."""
        assert repr(plist()) == "plist([])"

    def test_repr_single(self):
        """Test string representation with one element."""
        assert repr(plist([1])) == "plist([1])"

    def test_repr_multiple(self):
        """Test string representation with multiple elements."""
        assert repr(plist([1, 2, 3])) == "plist([1, 2, 3])"


class TestPListCons:
    """Tests for cons (construct) method."""

    def test_cons_to_empty(self):
        """Test adding element to head of empty list."""
        result = plist().cons(1)
        assert list(result) == [1]

    def test_cons_to_non_empty(self):
        """Test adding element to head of non-empty list."""
        result = plist([2, 3]).cons(1)
        assert list(result) == [1, 2, 3]

    def test_cons_maintains_original(self):
        """Test that cons doesn't modify original list."""
        original = plist([1, 2])
        result = original.cons(0)
        assert list(original) == [1, 2]
        assert list(result) == [0, 1, 2]


class TestPListMcons:
    """Tests for mcons (multiple cons) method."""

    def test_mcons_to_empty(self):
        """Test adding multiple elements to empty list."""
        result = plist().mcons([1, 2, 3])
        assert list(result) == [3, 2, 1]

    def test_mcons_to_non_empty(self):
        """Test adding multiple elements to non-empty list."""
        result = plist([1, 2]).mcons([3, 4])
        assert list(result) == [4, 3, 1, 2]

    def test_mcons_empty_iterable(self):
        """Test mcons with empty iterable."""
        original = plist([1, 2])
        result = original.mcons([])
        assert list(result) == [1, 2]

    def test_mcons_preserves_original(self):
        """Test that mcons doesn't modify original."""
        original = plist([1, 2])
        result = original.mcons([3, 4])
        assert list(original) == [1, 2]


class TestPListReverse:
    """Tests for reverse method."""

    def test_reverse_empty(self):
        """Test reversing empty plist."""
        result = plist().reverse()
        assert list(result) == []

    def test_reverse_single(self):
        """Test reversing single element."""
        result = plist([1]).reverse()
        assert list(result) == [1]

    def test_reverse_multiple(self):
        """Test reversing multiple elements."""
        result = plist([1, 2, 3]).reverse()
        assert list(result) == [3, 2, 1]

    def test_reverse_preserves_original(self):
        """Test that reverse doesn't modify original."""
        original = plist([1, 2, 3])
        result = original.reverse()
        assert list(original) == [1, 2, 3]

    def test_reversed_builtin(self):
        """Test using reversed builtin function."""
        result = reversed(plist([1, 2, 3]))
        assert list(result) == [3, 2, 1]


class TestPListSplit:
    """Tests for split method."""

    def test_split_at_beginning(self):
        """Test splitting at index 0."""
        left, right = plist([1, 2, 3, 4]).split(0)
        assert list(left) == []
        assert list(right) == [1, 2, 3, 4]

    def test_split_in_middle(self):
        """Test splitting in the middle."""
        left, right = plist([1, 2, 3, 4]).split(2)
        assert list(left) == [1, 2]
        assert list(right) == [3, 4]

    def test_split_at_end(self):
        """Test splitting at the end."""
        left, right = plist([1, 2, 3]).split(3)
        assert list(left) == [1, 2, 3]
        assert list(right) == []

    def test_split_beyond_length(self):
        """Test splitting beyond the list length."""
        left, right = plist([1, 2, 3]).split(10)
        assert list(left) == [1, 2, 3]
        assert list(right) == []

    def test_split_empty_list(self):
        """Test splitting empty list."""
        left, right = plist().split(0)
        assert list(left) == []
        assert list(right) == []


class TestPListIter:
    """Tests for __iter__ method."""

    def test_iter_empty(self):
        """Test iterating over empty plist."""
        result = list(plist())
        assert result == []

    def test_iter_single(self):
        """Test iterating over single element."""
        result = list(plist([1]))
        assert result == [1]

    def test_iter_multiple(self):
        """Test iterating over multiple elements."""
        result = list(plist([1, 2, 3, 4, 5]))
        assert result == [1, 2, 3, 4, 5]

    def test_iter_in_loop(self):
        """Test iteration in for loop."""
        items = []
        for item in plist([1, 2, 3]):
            items.append(item)
        assert items == [1, 2, 3]


class TestPListLt:
    """Tests for __lt__ (less than) comparison."""

    def test_lt_equal_lists(self):
        """Test less than with equal lists."""
        assert not (plist([1, 2]) < plist([1, 2]))

    def test_lt_first_is_less(self):
        """Test less than when first list is smaller."""
        assert plist([1, 2]) < plist([1, 3])

    def test_lt_first_is_greater(self):
        """Test less than when first list is larger."""
        assert not (plist([2, 1]) < plist([1, 3]))

    def test_lt_shorter_is_less(self):
        """Test less than with different lengths."""
        assert plist([1, 2]) < plist([1, 2, 3])

    def test_lt_non_plist_returns_not_implemented(self):
        """Test comparing with non-plist object."""
        result = plist([1, 2]).__lt__([1, 2])
        assert result == NotImplemented


class TestPListEq:
    """Tests for __eq__ (equality) method."""

    def test_eq_equal_empty_lists(self):
        """Test equality of two empty lists."""
        assert plist() == plist()

    def test_eq_equal_single_elements(self):
        """Test equality with single matching element."""
        assert plist([1]) == plist([1])

    def test_eq_equal_multiple_elements(self):
        """Test equality with multiple matching elements."""
        assert plist([1, 2, 3]) == plist([1, 2, 3])

    def test_eq_different_lengths(self):
        """Test inequality with different lengths."""
        assert not (plist([1, 2]) == plist([1, 2, 3]))

    def test_eq_different_elements(self):
        """Test inequality with different elements."""
        assert not (plist([1, 2]) == plist([1, 3]))

    def test_eq_non_plist_returns_not_implemented(self):
        """Test comparing with non-plist object."""
        result = plist([1, 2]).__eq__([1, 2])
        assert result == NotImplemented


class TestPListGetItem:
    """Tests for __getitem__ (indexing) method."""

    def test_getitem_positive_index(self):
        """Test positive index access."""
        pl = plist([10, 20, 30])
        assert pl[0] == 10
        assert pl[1] == 20
        assert pl[2] == 30

    def test_getitem_negative_index(self):
        """Test negative index access."""
        pl = plist([10, 20, 30])
        assert pl[-1] == 30
        assert pl[-2] == 20
        assert pl[-3] == 10

    def test_getitem_out_of_range(self):
        """Test index out of range raises IndexError."""
        pl = plist([1, 2, 3])
        with pytest.raises(IndexError):
            pl[10]

    def test_getitem_negative_out_of_range(self):
        """Test negative index out of range raises IndexError."""
        pl = plist([1, 2, 3])
        with pytest.raises(IndexError):
            pl[-10]

    def test_getitem_slice_simple(self):
        """Test simple slicing."""
        pl = plist([1, 2, 3, 4, 5])
        result = pl[1:3]
        assert list(result) == [2, 3]

    def test_getitem_slice_with_step(self):
        """Test slicing with step."""
        pl = plist([1, 2, 3, 4, 5])
        result = pl[::2]
        assert list(result) == [1, 3, 5]

    def test_getitem_slice_from_index_no_stop(self):
        """Test slice from index to end."""
        pl = plist([1, 2, 3, 4, 5])
        result = pl[2:]
        assert list(result) == [3, 4, 5]

    def test_getitem_invalid_type(self):
        """Test invalid index type raises TypeError."""
        pl = plist([1, 2, 3])
        with pytest.raises(TypeError):
            pl["invalid"]


class TestPListDrop:
    """Tests for _drop method."""

    def test_drop_zero(self):
        """Test dropping zero elements."""
        pl = plist([1, 2, 3])
        result = pl._drop(0)
        assert list(result) == [1, 2, 3]

    def test_drop_one(self):
        """Test dropping one element."""
        pl = plist([1, 2, 3])
        result = pl._drop(1)
        assert list(result) == [2, 3]

    def test_drop_multiple(self):
        """Test dropping multiple elements."""
        pl = plist([1, 2, 3, 4, 5])
        result = pl._drop(3)
        assert list(result) == [4, 5]

    def test_drop_all(self):
        """Test dropping all elements."""
        pl = plist([1, 2, 3])
        result = pl._drop(3)
        assert list(result) == []

    def test_drop_negative_raises(self):
        """Test dropping negative count raises IndexError."""
        pl = plist([1, 2, 3])
        with pytest.raises(IndexError):
            pl._drop(-1)


class TestPListHash:
    """Tests for __hash__ method."""

    def test_hash_empty(self):
        """Test hashing empty plist."""
        h = hash(plist())
        assert isinstance(h, int)

    def test_hash_single(self):
        """Test hashing single element plist."""
        h = hash(plist([1]))
        assert isinstance(h, int)

    def test_hash_multiple(self):
        """Test hashing multi-element plist."""
        h = hash(plist([1, 2, 3]))
        assert isinstance(h, int)

    def test_hash_equal_lists_same_hash(self):
        """Test equal lists have same hash."""
        h1 = hash(plist([1, 2, 3]))
        h2 = hash(plist([1, 2, 3]))
        assert h1 == h2

    def test_hash_usable_in_set(self):
        """Test plist can be used in set."""
        pl1 = plist([1, 2])
        pl2 = plist([3, 4])
        s = {pl1, pl2}
        assert len(s) == 2
        assert pl1 in s


class TestPListRemove:
    """Tests for remove method."""

    def test_remove_first_occurrence(self):
        """Test removing first occurrence of element."""
        pl = plist([1, 2, 1, 3])
        result = pl.remove(1)
        assert list(result) == [2, 1, 3]

    def test_remove_element_at_head(self):
        """Test removing element at head."""
        pl = plist([1, 2, 3])
        result = pl.remove(1)
        assert list(result) == [2, 3]

    def test_remove_element_in_middle(self):
        """Test removing element from middle."""
        pl = plist([1, 2, 3])
        result = pl.remove(2)
        assert list(result) == [1, 3]

    def test_remove_element_at_end(self):
        """Test removing element from end."""
        pl = plist([1, 2, 3])
        result = pl.remove(3)
        assert list(result) == [1, 2]

    def test_remove_nonexistent_raises(self):
        """Test removing nonexistent element raises ValueError."""
        pl = plist([1, 2, 3])
        with pytest.raises(ValueError):
            pl.remove(99)

    def test_remove_from_empty_raises(self):
        """Test removing from empty plist raises ValueError."""
        with pytest.raises(ValueError):
            plist().remove(1)

    def test_remove_preserves_original(self):
        """Test that remove doesn't modify original."""
        original = plist([1, 2, 3])
        result = original.remove(2)
        assert list(original) == [1, 2, 3]


class TestPListNew:
    """Tests for PList.__new__ method."""

    def test_new_creates_plist(self):
        """Test __new__ creates a PList instance."""
        pl = PList(1, _EMPTY_PLIST)
        assert isinstance(pl, PList)
        assert pl.first == 1
        assert pl.rest is _EMPTY_PLIST

    def test_new_with_rest(self):
        """Test __new__ with another PList as rest."""
        rest = PList(2, _EMPTY_PLIST)
        pl = PList(1, rest)
        assert pl.first == 1
        assert pl.rest is rest

    def test_new_multiple_nodes(self):
        """Test creating multiple connected nodes."""
        node3 = PList(3, _EMPTY_PLIST)
        node2 = PList(2, node3)
        node1 = PList(1, node2)
        assert list(node1) == [1, 2, 3]


class TestPListBool:
    """Tests for __bool__ method of PList."""

    def test_bool_non_empty_true(self):
        """Test non-empty plist is truthy."""
        assert bool(plist([1])) is True

    def test_bool_non_empty_in_condition(self):
        """Test non-empty plist in if condition."""
        if plist([1, 2]):
            result = True
        else:
            result = False
        assert result is True


class TestEmptyPListBool:
    """Tests for __bool__ method of _EmptyPList."""

    def test_bool_empty_false(self):
        """Test empty plist is falsy."""
        assert bool(plist()) is False

    def test_bool_empty_in_condition(self):
        """Test empty plist in if condition."""
        if plist():
            result = True
        else:
            result = False
        assert result is False


class TestEmptyPListFirst:
    """Tests for first property of _EmptyPList."""

    def test_first_raises_attribute_error(self):
        """Test accessing first on empty plist raises AttributeError."""
        with pytest.raises(AttributeError):
            plist().first

    def test_first_error_message(self):
        """Test error message when accessing first on empty."""
        with pytest.raises(AttributeError, match="Empty PList has no first"):
            plist().first


class TestEmptyPListRest:
    """Tests for rest property of _EmptyPList."""

    def test_rest_returns_self(self):
        """Test rest of empty plist returns itself."""
        empty = plist()
        assert empty.rest is empty

    def test_rest_chain(self):
        """Test chaining rest on empty plist."""
        empty = plist()
        assert empty.rest.rest.rest is empty


class TestPListFunction:
    """Tests for plist factory function."""

    def test_plist_empty_default(self):
        """Test creating empty plist with default args."""
        result = plist()
        assert list(result) == []

    def test_plist_from_list(self):
        """Test creating plist from list."""
        result = plist([1, 2, 3])
        assert list(result) == [1, 2, 3]

    def test_plist_from_tuple(self):
        """Test creating plist from tuple."""
        result = plist((1, 2, 3))
        assert list(result) == [1, 2, 3]

    def test_plist_from_iterator(self):
        """Test creating plist from iterator."""
        result = plist(iter([1, 2, 3]))
        assert list(result) == [1, 2, 3]

    def test_plist_reverse_false(self):
        """Test plist with reverse=False."""
        result = plist([1, 2, 3], reverse=False)
        assert list(result) == [1, 2, 3]

    def test_plist_reverse_true(self):
        """Test plist with reverse=True."""
        result = plist([1, 2, 3], reverse=True)
        assert list(result) == [3, 2, 1]


class TestLFunction:
    """Tests for l (convenience) factory function."""

    def test_l_single_arg(self):
        """Test l with single argument."""
        result = l(1)
        assert list(result) == [1]

    def test_l_multiple_args(self):
        """Test l with multiple arguments."""
        result = l(1, 2, 3)
        assert list(result) == [1, 2, 3]

    def test_l_no_args(self):
        """Test l with no arguments."""
        result = l()
        assert list(result) == []

    def test_l_various_types(self):
        """Test l with various argument types."""
        result = l(1, "string", 3.14, None)
        assert list(result) == [1, "string", 3.14, None]
