"""Tests for pyrsistent._plist module."""

import pickle
import pytest
from hypothesis import given, strategies as st

from pyrsistent._plist import (
    plist,
    l,
    PList,
    _EmptyPList,
    _PListBuilder,
    _EMPTY_PLIST,
)


class TestPlistFactoryFunction:
    """Tests for the plist() factory function."""

    def test_plist_empty(self):
        """Creating an empty plist."""
        result = plist()
        assert len(result) == 0
        assert list(result) == []

    def test_plist_from_list(self):
        """Creating a plist from a list."""
        result = plist([1, 2, 3])
        assert list(result) == [1, 2, 3]

    def test_plist_from_tuple(self):
        """Creating a plist from a tuple."""
        result = plist((1, 2, 3))
        assert list(result) == [1, 2, 3]

    def test_plist_reverse_false(self):
        """Creating a plist with reverse=False (default)."""
        result = plist([1, 2, 3], reverse=False)
        assert list(result) == [1, 2, 3]

    def test_plist_reverse_true(self):
        """Creating a plist with reverse=True."""
        result = plist([1, 2, 3], reverse=True)
        assert list(result) == [3, 2, 1]


class TestLFactoryFunction:
    """Tests for the l() factory function."""

    def test_l_empty(self):
        """Creating an empty plist with l()."""
        result = l()
        assert len(result) == 0

    def test_l_with_elements(self):
        """Creating a plist with multiple elements using l()."""
        result = l(1, 2, 3)
        assert list(result) == [1, 2, 3]

    def test_l_single_element(self):
        """Creating a plist with a single element using l()."""
        result = l(42)
        assert list(result) == [42]


class TestPListBasicOperations:
    """Tests for basic PList operations."""

    def test_plist_bool_true(self):
        """Non-empty plist is truthy."""
        pl = plist([1, 2, 3])
        assert bool(pl) is True

    def test_plist_bool_false(self):
        """Empty plist is falsy."""
        pl = plist()
        assert bool(pl) is False

    def test_plist_len_empty(self):
        """Length of empty plist is 0."""
        pl = plist()
        assert len(pl) == 0

    def test_plist_len_nonempty(self):
        """Length of non-empty plist."""
        pl = plist([1, 2, 3, 4, 5])
        assert len(pl) == 5

    def test_plist_repr(self):
        """String representation of plist."""
        pl = plist([1, 2, 3])
        assert repr(pl) == "plist([1, 2, 3])"

    def test_plist_repr_empty(self):
        """String representation of empty plist."""
        pl = plist()
        assert repr(pl) == "plist([])"


class TestPListCons:
    """Tests for cons operation."""

    def test_cons_to_empty(self):
        """Cons element to empty plist."""
        pl = plist().cons(1)
        assert list(pl) == [1]

    def test_cons_to_nonempty(self):
        """Cons element to non-empty plist."""
        pl = plist([1, 2]).cons(3)
        assert list(pl) == [3, 1, 2]

    def test_cons_preserves_original(self):
        """Cons does not modify the original list."""
        original = plist([1, 2])
        new_list = original.cons(3)
        assert list(original) == [1, 2]
        assert list(new_list) == [3, 1, 2]


class TestPListMcons:
    """Tests for mcons operation."""

    def test_mcons_to_empty(self):
        """Mcons iterable to empty plist."""
        pl = plist().mcons([1, 2, 3])
        assert list(pl) == [3, 2, 1]

    def test_mcons_to_nonempty(self):
        """Mcons iterable to non-empty plist."""
        pl = plist([1, 2]).mcons([3, 4])
        assert list(pl) == [4, 3, 1, 2]

    def test_mcons_empty_iterable(self):
        """Mcons empty iterable."""
        pl = plist([1, 2]).mcons([])
        assert list(pl) == [1, 2]


class TestPListReverse:
    """Tests for reverse operation."""

    def test_reverse_empty(self):
        """Reverse empty plist."""
        pl = plist().reverse()
        assert list(pl) == []

    def test_reverse_single(self):
        """Reverse single-element plist."""
        pl = plist([1]).reverse()
        assert list(pl) == [1]

    def test_reverse_multiple(self):
        """Reverse multi-element plist."""
        pl = plist([1, 2, 3]).reverse()
        assert list(pl) == [3, 2, 1]

    def test_reversed_builtin(self):
        """Using built-in reversed() function."""
        pl = plist([1, 2, 3])
        result = reversed(pl)
        assert list(result) == [3, 2, 1]


class TestPListSplit:
    """Tests for split operation."""

    def test_split_at_zero(self):
        """Split at index 0."""
        pl = plist([1, 2, 3, 4])
        left, right = pl.split(0)
        assert list(left) == []
        assert list(right) == [1, 2, 3, 4]

    def test_split_at_middle(self):
        """Split at middle index."""
        pl = plist([1, 2, 3, 4])
        left, right = pl.split(2)
        assert list(left) == [1, 2]
        assert list(right) == [3, 4]

    def test_split_at_end(self):
        """Split at end returns original and empty."""
        pl = plist([1, 2, 3, 4])
        left, right = pl.split(4)
        assert list(left) == [1, 2, 3, 4]
        assert list(right) == []

    def test_split_beyond_length(self):
        """Split beyond length returns original and empty."""
        pl = plist([1, 2, 3])
        left, right = pl.split(10)
        assert list(left) == [1, 2, 3]
        assert list(right) == []

    def test_split_empty_list(self):
        """Split empty plist."""
        pl = plist()
        left, right = pl.split(0)
        assert list(left) == []
        assert list(right) == []


class TestPListIteration:
    """Tests for iteration."""

    def test_iter_empty(self):
        """Iterate over empty plist."""
        pl = plist()
        assert list(pl) == []

    def test_iter_nonempty(self):
        """Iterate over non-empty plist."""
        pl = plist([1, 2, 3])
        result = []
        for item in pl:
            result.append(item)
        assert result == [1, 2, 3]


class TestPListComparison:
    """Tests for comparison operations."""

    def test_eq_same(self):
        """Equal plists are equal."""
        pl1 = plist([1, 2, 3])
        pl2 = plist([1, 2, 3])
        assert pl1 == pl2

    def test_eq_different_length(self):
        """Plists with different lengths are not equal."""
        pl1 = plist([1, 2, 3])
        pl2 = plist([1, 2])
        assert not (pl1 == pl2)

    def test_eq_different_elements(self):
        """Plists with different elements are not equal."""
        pl1 = plist([1, 2, 3])
        pl2 = plist([1, 2, 4])
        assert not (pl1 == pl2)

    def test_eq_empty(self):
        """Empty plists are equal."""
        pl1 = plist()
        pl2 = plist()
        assert pl1 == pl2

    def test_eq_non_plist(self):
        """Comparing plist to non-plist returns NotImplemented."""
        pl = plist([1, 2, 3])
        result = pl.__eq__([1, 2, 3])
        assert result is NotImplemented

    def test_lt_less(self):
        """Less than comparison."""
        pl1 = plist([1, 2])
        pl2 = plist([1, 3])
        assert pl1 < pl2

    def test_lt_greater(self):
        """Greater than when compared with lt."""
        pl1 = plist([1, 3])
        pl2 = plist([1, 2])
        assert not (pl1 < pl2)

    def test_lt_equal(self):
        """Equal lists are not less than."""
        pl1 = plist([1, 2])
        pl2 = plist([1, 2])
        assert not (pl1 < pl2)

    def test_lt_non_plist(self):
        """Comparing plist to non-plist returns NotImplemented."""
        pl = plist([1, 2])
        result = pl.__lt__([1, 2])
        assert result is NotImplemented


class TestPListIndexing:
    """Tests for indexing operations."""

    def test_getitem_positive(self):
        """Get item at positive index."""
        pl = plist([1, 2, 3, 4])
        assert pl[0] == 1
        assert pl[2] == 3

    def test_getitem_negative(self):
        """Get item at negative index."""
        pl = plist([1, 2, 3, 4])
        assert pl[-1] == 4
        assert pl[-2] == 3

    def test_getitem_out_of_range(self):
        """Index out of range raises IndexError."""
        pl = plist([1, 2, 3])
        with pytest.raises(IndexError, match="PList index out of range"):
            pl[10]

    def test_getitem_negative_out_of_range(self):
        """Negative index out of range raises IndexError."""
        pl = plist([1, 2, 3])
        with pytest.raises(IndexError, match="PList index out of range"):
            pl[-10]

    def test_getitem_invalid_type(self):
        """Non-integer index raises TypeError."""
        pl = plist([1, 2, 3])
        with pytest.raises(TypeError):
            pl["a"]

    def test_slice_start_only(self):
        """Slice with start only."""
        pl = plist([1, 2, 3, 4, 5])
        result = pl[2:]
        assert list(result) == [3, 4, 5]

    def test_slice_start_and_stop(self):
        """Slice with start and stop."""
        pl = plist([1, 2, 3, 4, 5])
        result = pl[1:4]
        assert list(result) == [2, 3, 4]

    def test_slice_with_step(self):
        """Slice with step."""
        pl = plist([1, 2, 3, 4, 5])
        result = pl[::2]
        assert list(result) == [1, 3, 5]


class TestPListHash:
    """Tests for hash operation."""

    def test_hash_consistent(self):
        """Same plist has same hash."""
        pl1 = plist([1, 2, 3])
        pl2 = plist([1, 2, 3])
        assert hash(pl1) == hash(pl2)

    def test_hash_different(self):
        """Different plists may have different hashes."""
        pl1 = plist([1, 2, 3])
        pl2 = plist([4, 5, 6])
        assert hash(pl1) != hash(pl2)

    def test_hash_in_set(self):
        """Plist can be used in a set."""
        pl = plist([1, 2, 3])
        s = {pl}
        assert pl in s


class TestPListRemove:
    """Tests for remove operation."""

    def test_remove_first_occurrence(self):
        """Remove first occurrence of element."""
        pl = plist([1, 2, 1, 3])
        result = pl.remove(1)
        assert list(result) == [2, 1, 3]

    def test_remove_middle(self):
        """Remove element from middle."""
        pl = plist([1, 2, 3])
        result = pl.remove(2)
        assert list(result) == [1, 3]

    def test_remove_last(self):
        """Remove last element."""
        pl = plist([1, 2, 3])
        result = pl.remove(3)
        assert list(result) == [1, 2]

    def test_remove_only_element(self):
        """Remove the only element."""
        pl = plist([1])
        result = pl.remove(1)
        assert list(result) == []

    def test_remove_not_found(self):
        """Removing non-existent element raises ValueError."""
        pl = plist([1, 2, 3])
        with pytest.raises(ValueError, match="not found in PList"):
            pl.remove(4)


class TestPListPickle:
    """Tests for pickling support."""

    def test_pickle_roundtrip(self):
        """Plist can be pickled and unpickled."""
        pl = plist([1, 2, 3])
        pickled = pickle.dumps(pl)
        unpickled = pickle.loads(pickled)
        assert list(unpickled) == [1, 2, 3]

    def test_pickle_empty(self):
        """Empty plist can be pickled and unpickled."""
        pl = plist()
        pickled = pickle.dumps(pl)
        unpickled = pickle.loads(pickled)
        assert list(unpickled) == []

    def test_reduce(self):
        """__reduce__ returns correct value."""
        pl = plist([1, 2, 3])
        func, args = pl.__reduce__()
        assert func is plist
        assert args == ([1, 2, 3],)


class TestEmptyPList:
    """Tests for _EmptyPList."""

    def test_empty_plist_bool(self):
        """Empty plist is falsy."""
        assert bool(_EMPTY_PLIST) is False

    def test_empty_plist_first_raises(self):
        """Accessing first on empty plist raises AttributeError."""
        with pytest.raises(AttributeError, match="Empty PList has no first"):
            _ = _EMPTY_PLIST.first

    def test_empty_plist_rest(self):
        """Rest of empty plist is itself."""
        assert _EMPTY_PLIST.rest is _EMPTY_PLIST


class TestPListBuilder:
    """Tests for _PListBuilder."""

    def test_builder_build_empty(self):
        """Building without appending returns empty list."""
        builder = _PListBuilder()
        result = builder.build()
        assert list(result) == []

    def test_builder_append_elem_single(self):
        """Append single element."""
        builder = _PListBuilder()
        builder.append_elem(1)
        result = builder.build()
        assert list(result) == [1]

    def test_builder_append_elem_multiple(self):
        """Append multiple elements."""
        builder = _PListBuilder()
        builder.append_elem(1)
        builder.append_elem(2)
        builder.append_elem(3)
        result = builder.build()
        assert list(result) == [1, 2, 3]

    def test_builder_append_plist(self):
        """Append plist to builder."""
        builder = _PListBuilder()
        builder.append_elem(1)
        sub_list = plist([2, 3])
        builder.append_plist(sub_list)
        result = builder.build()
        assert list(result) == [1, 2, 3]


class TestPListDrop:
    """Tests for _drop operation."""

    def test_drop_zero(self):
        """Drop zero elements."""
        pl = plist([1, 2, 3])
        result = pl._drop(0)
        assert list(result) == [1, 2, 3]

    def test_drop_some(self):
        """Drop some elements."""
        pl = plist([1, 2, 3, 4])
        result = pl._drop(2)
        assert list(result) == [3, 4]

    def test_drop_all(self):
        """Drop all elements."""
        pl = plist([1, 2, 3])
        result = pl._drop(3)
        assert list(result) == []

    def test_drop_negative_raises(self):
        """Drop negative count raises IndexError."""
        pl = plist([1, 2, 3])
        with pytest.raises(IndexError, match="PList index out of range"):
            pl._drop(-1)


class TestPListNew:
    """Tests for PList.__new__."""

    def test_plist_new_creates_instance(self):
        """PList.__new__ creates proper instance."""
        pl = PList(1, _EMPTY_PLIST)
        assert pl.first == 1
        assert pl.rest is _EMPTY_PLIST

    def test_plist_new_chain(self):
        """PList.__new__ creates proper chain."""
        inner = PList(2, _EMPTY_PLIST)
        outer = PList(1, inner)
        assert outer.first == 1
        assert outer.rest.first == 2


class TestPListHypothesis:
    """Property-based tests using Hypothesis."""

    @given(st.lists(st.integers()))
    def test_plist_preserves_elements(self, elements):
        """plist preserves all elements."""
        pl = plist(elements)
        assert list(pl) == elements

    @given(st.lists(st.integers()))
    def test_reverse_twice_identity(self, elements):
        """Reversing twice gives original list."""
        pl = plist(elements)
        assert list(pl.reverse().reverse()) == elements

    @given(st.lists(st.integers()), st.integers())
    def test_cons_increases_length(self, elements, elem):
        """Cons increases length by 1."""
        pl = plist(elements)
        assert len(pl.cons(elem)) == len(pl) + 1

    @given(st.lists(st.integers(), min_size=1))
    def test_first_rest_decomposition(self, elements):
        """List can be decomposed into first and rest."""
        pl = plist(elements)
        assert pl.first == elements[0]
        assert list(pl.rest) == elements[1:]
