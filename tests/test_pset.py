"""Tests for pyrsistent._pset module."""
import pickle
import pytest
from pyrsistent import pset, s, PSet


class TestPSetCreation:
    """Tests for PSet creation via pset() and s() functions."""

    def test_pset_empty(self):
        """Test creating an empty pset."""
        ps = pset()

        assert len(ps) == 0
        assert list(ps) == []

    def test_pset_from_list(self):
        """Test creating pset from a list."""
        ps = pset([1, 2, 3])

        assert len(ps) == 3
        assert 1 in ps
        assert 2 in ps
        assert 3 in ps

    def test_pset_from_list_with_duplicates(self):
        """Test that duplicates are removed."""
        ps = pset([1, 2, 2, 3, 3, 3])

        assert len(ps) == 3
        assert 1 in ps
        assert 2 in ps
        assert 3 in ps

    def test_pset_with_pre_size(self):
        """Test creating pset with custom pre_size."""
        ps = pset([1, 2, 3], pre_size=16)

        assert len(ps) == 3
        assert 1 in ps

    def test_s_function_creates_pset(self):
        """Test the s() shorthand function."""
        ps = s(1, 2, 3)

        assert len(ps) == 3
        assert 1 in ps
        assert 2 in ps
        assert 3 in ps

    def test_s_function_with_duplicates(self):
        """Test s() removes duplicates."""
        ps = s(1, 2, 2, 3)

        assert len(ps) == 3

    def test_s_function_empty(self):
        """Test s() with no arguments."""
        ps = s()

        assert len(ps) == 0


class TestPSetBasicOperations:
    """Tests for basic PSet operations."""

    def test_contains_existing_element(self):
        """Test __contains__ with existing element."""
        ps = pset([1, 2, 3])

        assert 1 in ps
        assert 2 in ps
        assert 3 in ps

    def test_contains_missing_element(self):
        """Test __contains__ with missing element."""
        ps = pset([1, 2, 3])

        assert 4 not in ps
        assert 'a' not in ps

    def test_iter(self):
        """Test __iter__ returns all elements."""
        ps = pset([1, 2, 3])
        elements = set(ps)

        assert elements == {1, 2, 3}

    def test_iter_empty(self):
        """Test __iter__ on empty pset."""
        ps = pset()
        elements = list(ps)

        assert elements == []

    def test_len_empty(self):
        """Test __len__ on empty pset."""
        ps = pset()

        assert len(ps) == 0

    def test_len_with_elements(self):
        """Test __len__ with elements."""
        ps = pset([1, 2, 3, 4, 5])

        assert len(ps) == 5


class TestPSetRepr:
    """Tests for PSet repr and str methods."""

    def test_repr_empty(self):
        """Test __repr__ on empty pset."""
        ps = pset()

        assert repr(ps) == 'pset()'

    def test_repr_with_elements(self):
        """Test __repr__ with elements."""
        ps = pset([1])
        result = repr(ps)

        assert result == 'pset([1])'

    def test_str_empty(self):
        """Test __str__ on empty pset."""
        ps = pset()

        assert str(ps) == 'pset()'

    def test_str_with_elements(self):
        """Test __str__ with elements."""
        ps = pset([1])

        assert str(ps) == 'pset([1])'


class TestPSetHash:
    """Tests for PSet hashing."""

    def test_hash_returns_integer(self):
        """Test that __hash__ returns an integer."""
        ps = pset([1, 2, 3])

        assert isinstance(hash(ps), int)

    def test_hash_same_for_equal_psets(self):
        """Test that equal psets have the same hash."""
        ps1 = pset([1, 2, 3])
        ps2 = pset([1, 2, 3])

        assert hash(ps1) == hash(ps2)

    def test_hash_allows_use_in_dict(self):
        """Test that pset can be used as a dict key."""
        ps = pset([1, 2, 3])
        d = {ps: 'value'}

        assert d[ps] == 'value'

    def test_hash_allows_use_in_set(self):
        """Test that pset can be used in a set."""
        ps1 = pset([1, 2])
        ps2 = pset([3, 4])
        container = {ps1, ps2}

        assert len(container) == 2


class TestPSetAdd:
    """Tests for PSet add method."""

    def test_add_new_element(self):
        """Test adding a new element."""
        ps1 = pset([1, 2])
        ps2 = ps1.add(3)

        assert 3 in ps2
        assert len(ps2) == 3
        assert 3 not in ps1

    def test_add_existing_element(self):
        """Test adding an existing element."""
        ps1 = pset([1, 2, 3])
        ps2 = ps1.add(2)

        assert len(ps2) == 3

    def test_add_to_empty(self):
        """Test adding to empty pset."""
        ps1 = pset()
        ps2 = ps1.add(1)

        assert 1 in ps2
        assert len(ps2) == 1


class TestPSetUpdate:
    """Tests for PSet update method."""

    def test_update_with_list(self):
        """Test update with a list."""
        ps1 = pset([1, 2])
        ps2 = ps1.update([3, 4, 5])

        assert 3 in ps2
        assert 4 in ps2
        assert 5 in ps2
        assert len(ps2) == 5

    def test_update_with_duplicates(self):
        """Test update with duplicates in iterable."""
        ps1 = pset([1, 2])
        ps2 = ps1.update([3, 3, 4, 4])

        assert len(ps2) == 4

    def test_update_with_existing_elements(self):
        """Test update with some existing elements."""
        ps1 = pset([1, 2, 3])
        ps2 = ps1.update([2, 3, 4])

        assert len(ps2) == 4

    def test_update_with_empty_iterable(self):
        """Test update with empty iterable."""
        ps1 = pset([1, 2])
        ps2 = ps1.update([])

        assert len(ps2) == 2

    def test_update_empty_pset(self):
        """Test update on empty pset."""
        ps1 = pset()
        ps2 = ps1.update([1, 2, 3])

        assert len(ps2) == 3


class TestPSetRemove:
    """Tests for PSet remove method."""

    def test_remove_existing_element(self):
        """Test removing an existing element."""
        ps1 = pset([1, 2, 3])
        ps2 = ps1.remove(2)

        assert 2 not in ps2
        assert len(ps2) == 2
        assert 2 in ps1

    def test_remove_raises_key_error(self):
        """Test removing non-existing element raises KeyError."""
        ps = pset([1, 2, 3])

        with pytest.raises(KeyError):
            ps.remove(4)

    def test_remove_last_element(self):
        """Test removing the last element."""
        ps1 = pset([1])
        ps2 = ps1.remove(1)

        assert len(ps2) == 0


class TestPSetDiscard:
    """Tests for PSet discard method."""

    def test_discard_existing_element(self):
        """Test discarding an existing element."""
        ps1 = pset([1, 2, 3])
        ps2 = ps1.discard(2)

        assert 2 not in ps2
        assert len(ps2) == 2

    def test_discard_non_existing_element(self):
        """Test discarding non-existing element returns self."""
        ps1 = pset([1, 2, 3])
        ps2 = ps1.discard(4)

        assert ps1 is ps2

    def test_discard_from_empty(self):
        """Test discarding from empty pset."""
        ps1 = pset()
        ps2 = ps1.discard(1)

        assert ps1 is ps2


class TestPSetCopy:
    """Tests for PSet copy method."""

    def test_copy_returns_self(self):
        """Test that copy returns the same instance (immutable)."""
        ps1 = pset([1, 2, 3])
        ps2 = ps1.copy()

        assert ps1 is ps2


class TestPSetEvolver:
    """Tests for PSet evolver functionality."""

    def test_evolver_add(self):
        """Test evolver add method."""
        ps1 = pset([1, 2])
        e = ps1.evolver()
        e.add(3)
        ps2 = e.persistent()

        assert 3 in ps2
        assert 3 not in ps1

    def test_evolver_remove(self):
        """Test evolver remove method."""
        ps1 = pset([1, 2, 3])
        e = ps1.evolver()
        e.remove(2)
        ps2 = e.persistent()

        assert 2 not in ps2
        assert 2 in ps1

    def test_evolver_chaining(self):
        """Test evolver method chaining."""
        ps1 = pset([1, 2, 3])
        e = ps1.evolver()
        ps2 = e.add(4).remove(1).persistent()

        assert 4 in ps2
        assert 1 not in ps2
        assert len(ps2) == 3

    def test_evolver_len(self):
        """Test evolver __len__ method."""
        ps1 = pset([1, 2, 3])
        e = ps1.evolver()
        e.add(4)
        e.remove(1)

        assert len(e) == 3

    def test_evolver_is_dirty_after_add(self):
        """Test evolver is_dirty after add."""
        ps1 = pset([1, 2])
        e = ps1.evolver()

        assert not e.is_dirty()
        e.add(3)
        assert e.is_dirty()

    def test_evolver_not_dirty_returns_original(self):
        """Test evolver persistent returns original when not dirty."""
        ps1 = pset([1, 2, 3])
        e = ps1.evolver()
        ps2 = e.persistent()

        assert ps1 is ps2


class TestPSetPickle:
    """Tests for PSet pickling support."""

    def test_pickle_roundtrip(self):
        """Test that pset can be pickled and unpickled."""
        ps1 = pset([1, 2, 3])
        pickled = pickle.dumps(ps1)
        ps2 = pickle.loads(pickled)

        assert ps2 == ps1
        assert isinstance(ps2, PSet)

    def test_pickle_empty(self):
        """Test pickling empty pset."""
        ps1 = pset()
        pickled = pickle.dumps(ps1)
        ps2 = pickle.loads(pickled)

        assert len(ps2) == 0

    def test_reduce_returns_tuple(self):
        """Test __reduce__ returns proper format for pickle."""
        ps = pset([1, 2, 3])
        result = ps.__reduce__()

        assert result[0] is pset
        assert set(result[1][0]) == {1, 2, 3}


class TestPSetFromIterable:
    """Tests for PSet._from_iterable class method."""

    def test_from_iterable_list(self):
        """Test _from_iterable with a list."""
        ps = PSet._from_iterable([1, 2, 3])

        assert 1 in ps
        assert 2 in ps
        assert 3 in ps
        assert len(ps) == 3

    def test_from_iterable_generator(self):
        """Test _from_iterable with a generator."""
        ps = PSet._from_iterable(x for x in range(5))

        assert len(ps) == 5
        for i in range(5):
            assert i in ps

    def test_from_iterable_with_pre_size(self):
        """Test _from_iterable with custom pre_size."""
        ps = PSet._from_iterable([1, 2, 3], pre_size=16)

        assert len(ps) == 3


class TestPSetSetOperations:
    """Tests for set operations inherited from Set."""

    def test_union(self):
        """Test union operation."""
        ps1 = pset([1, 2])
        ps2 = pset([2, 3])
        result = ps1 | ps2

        assert set(result) == {1, 2, 3}

    def test_intersection(self):
        """Test intersection operation."""
        ps1 = pset([1, 2, 3])
        ps2 = pset([2, 3, 4])
        result = ps1 & ps2

        assert set(result) == {2, 3}

    def test_difference(self):
        """Test difference operation."""
        ps1 = pset([1, 2, 3])
        ps2 = pset([2, 3])
        result = ps1 - ps2

        assert set(result) == {1}

    def test_symmetric_difference(self):
        """Test symmetric difference operation."""
        ps1 = pset([1, 2, 3])
        ps2 = pset([2, 3, 4])
        result = ps1 ^ ps2

        assert set(result) == {1, 4}

    def test_issubset(self):
        """Test issubset."""
        ps1 = pset([1, 2])
        ps2 = pset([1, 2, 3])

        assert ps1.issubset(ps2)
        assert ps1 <= ps2

    def test_issuperset(self):
        """Test issuperset."""
        ps1 = pset([1, 2, 3])
        ps2 = pset([1, 2])

        assert ps1.issuperset(ps2)
        assert ps1 >= ps2

    def test_isdisjoint(self):
        """Test isdisjoint."""
        ps1 = pset([1, 2])
        ps2 = pset([3, 4])

        assert ps1.isdisjoint(ps2)

    def test_equality(self):
        """Test equality comparison."""
        ps1 = pset([1, 2, 3])
        ps2 = pset([1, 2, 3])
        ps3 = pset([1, 2])

        assert ps1 == ps2
        assert ps1 != ps3
