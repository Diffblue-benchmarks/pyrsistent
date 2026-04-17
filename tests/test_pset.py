"""Tests for the PSet class and related functions."""

import pytest
from pyrsistent._pset import PSet, pset, s, _EMPTY_PSET
from pyrsistent._pmap import pmap


class TestPSetNew:
    """Tests for PSet.__new__ initialization."""

    def test_pset_new_creates_instance_with_map(self):
        """Test PSet.__new__ creates instance with internal map."""
        m = pmap({1: True, 2: True})
        ps = PSet(m)
        assert ps._map is m

    def test_pset_new_with_empty_map(self):
        """Test PSet.__new__ with empty map."""
        m = pmap()
        ps = PSet(m)
        assert ps._map is m

    def test_pset_new_returns_pset_instance(self):
        """Test PSet.__new__ returns PSet instance."""
        m = pmap({1: True})
        ps = PSet(m)
        assert isinstance(ps, PSet)


class TestPSetContains:
    """Tests for PSet.__contains__ membership testing."""

    def test_contains_with_present_element(self):
        """Test __contains__ with present element."""
        ps = pset([1, 2, 3])
        assert 1 in ps

    def test_contains_with_absent_element(self):
        """Test __contains__ with absent element."""
        ps = pset([1, 2, 3])
        assert 4 not in ps

    def test_contains_with_empty_pset(self):
        """Test __contains__ with empty pset."""
        ps = pset()
        assert 1 not in ps


class TestPSetIter:
    """Tests for PSet.__iter__ iteration."""

    def test_iter_returns_all_elements(self):
        """Test __iter__ returns all elements."""
        ps = pset([1, 2, 3])
        elements = list(ps)
        assert set(elements) == {1, 2, 3}

    def test_iter_empty_pset(self):
        """Test __iter__ on empty pset."""
        ps = pset()
        elements = list(ps)
        assert elements == []

    def test_iter_with_single_element(self):
        """Test __iter__ with single element."""
        ps = pset([42])
        elements = list(ps)
        assert elements == [42]


class TestPSetLen:
    """Tests for PSet.__len__ length."""

    def test_len_non_empty_pset(self):
        """Test __len__ on non-empty pset."""
        ps = pset([1, 2, 3])
        assert len(ps) == 3

    def test_len_empty_pset(self):
        """Test __len__ on empty pset."""
        ps = pset()
        assert len(ps) == 0

    def test_len_with_duplicates(self):
        """Test __len__ ignores duplicates."""
        ps = pset([1, 1, 2, 2, 3])
        assert len(ps) == 3


class TestPSetRepr:
    """Tests for PSet.__repr__ string representation."""

    def test_repr_non_empty_pset(self):
        """Test __repr__ on non-empty pset."""
        ps = pset([1, 2, 3])
        repr_str = repr(ps)
        assert repr_str.startswith('pset([')
        assert repr_str.endswith('])')

    def test_repr_empty_pset(self):
        """Test __repr__ on empty pset."""
        ps = pset()
        repr_str = repr(ps)
        assert repr_str == 'pset()'

    def test_repr_with_single_element(self):
        """Test __repr__ with single element."""
        ps = pset([1])
        repr_str = repr(ps)
        assert '1' in repr_str
        assert repr_str.startswith('pset(')


class TestPSetStr:
    """Tests for PSet.__str__ string conversion."""

    def test_str_non_empty_pset(self):
        """Test __str__ on non-empty pset."""
        ps = pset([1, 2, 3])
        str_repr = str(ps)
        assert str_repr.startswith('pset([')
        assert str_repr.endswith('])')

    def test_str_empty_pset(self):
        """Test __str__ on empty pset."""
        ps = pset()
        str_repr = str(ps)
        assert str_repr == 'pset()'

    def test_str_equals_repr(self):
        """Test __str__ equals __repr__."""
        ps = pset([1, 2, 3])
        assert str(ps) == repr(ps)


class TestPSetHash:
    """Tests for PSet.__hash__ hashability."""

    def test_hash_equal_psets_have_equal_hash(self):
        """Test equal psets have equal hash."""
        ps1 = pset([1, 2, 3])
        ps2 = pset([3, 2, 1])
        assert hash(ps1) == hash(ps2)

    def test_hash_different_psets_usually_different(self):
        """Test hash is consistent."""
        ps = pset([1, 2, 3])
        h1 = hash(ps)
        h2 = hash(ps)
        assert h1 == h2

    def test_hash_empty_pset(self):
        """Test hash of empty pset."""
        ps = pset()
        h = hash(ps)
        assert isinstance(h, int)

    def test_pset_hashable(self):
        """Test pset can be added to set."""
        ps1 = pset([1, 2, 3])
        ps2 = pset([4, 5])
        s = {ps1, ps2}
        assert len(s) == 2


class TestPSetReduce:
    """Tests for PSet.__reduce__ pickling support."""

    def test_reduce_returns_pset_function_and_tuple(self):
        """Test __reduce__ returns pset function and tuple of list."""
        ps = pset([1, 2, 3])
        func, args = ps.__reduce__()
        assert func is pset
        assert isinstance(args, tuple)
        assert len(args) == 1

    def test_reduce_preserves_elements(self):
        """Test __reduce__ preserves elements."""
        ps = pset([1, 2, 3])
        func, args = ps.__reduce__()
        reconstructed = func(*args)
        assert set(reconstructed) == {1, 2, 3}

    def test_reduce_empty_pset(self):
        """Test __reduce__ on empty pset."""
        ps = pset()
        func, args = ps.__reduce__()
        reconstructed = func(*args)
        assert len(reconstructed) == 0


class TestPSetFromIterable:
    """Tests for PSet._from_iterable class method."""

    def test_from_iterable_with_list(self):
        """Test _from_iterable with list."""
        ps = PSet._from_iterable([1, 2, 3])
        assert set(ps) == {1, 2, 3}

    def test_from_iterable_with_tuple(self):
        """Test _from_iterable with tuple."""
        ps = PSet._from_iterable((1, 2, 3))
        assert set(ps) == {1, 2, 3}

    def test_from_iterable_deduplicates(self):
        """Test _from_iterable deduplicates."""
        ps = PSet._from_iterable([1, 1, 2, 2, 3])
        assert len(ps) == 3

    def test_from_iterable_with_pre_size(self):
        """Test _from_iterable with pre_size parameter."""
        ps = PSet._from_iterable([1, 2, 3], pre_size=16)
        assert set(ps) == {1, 2, 3}


class TestPSetAdd:
    """Tests for PSet.add method."""

    def test_add_element_to_pset(self):
        """Test add element to pset."""
        ps1 = pset([1, 2])
        ps2 = ps1.add(3)
        assert set(ps1) == {1, 2}
        assert set(ps2) == {1, 2, 3}

    def test_add_duplicate_element(self):
        """Test add duplicate element returns original."""
        ps1 = pset([1, 2, 3])
        ps2 = ps1.add(2)
        assert set(ps1) == {1, 2, 3}
        assert set(ps2) == {1, 2, 3}

    def test_add_returns_new_pset(self):
        """Test add returns new pset."""
        ps1 = pset([1, 2])
        ps2 = ps1.add(3)
        assert ps1 is not ps2


class TestPSetUpdate:
    """Tests for PSet.update method."""

    def test_update_with_list(self):
        """Test update with list of elements."""
        ps1 = pset([1, 2])
        ps2 = ps1.update([3, 4])
        assert set(ps1) == {1, 2}
        assert set(ps2) == {1, 2, 3, 4}

    def test_update_with_duplicates(self):
        """Test update deduplicates."""
        ps1 = pset([1, 2])
        ps2 = ps1.update([2, 3, 3])
        assert set(ps2) == {1, 2, 3}

    def test_update_empty_iterable(self):
        """Test update with empty iterable."""
        ps1 = pset([1, 2])
        ps2 = ps1.update([])
        assert set(ps2) == {1, 2}

    def test_update_returns_new_pset(self):
        """Test update returns new pset."""
        ps1 = pset([1])
        ps2 = ps1.update([2])
        assert ps1 is not ps2


class TestPSetRemove:
    """Tests for PSet.remove method."""

    def test_remove_present_element(self):
        """Test remove present element."""
        ps1 = pset([1, 2, 3])
        ps2 = ps1.remove(2)
        assert set(ps1) == {1, 2, 3}
        assert set(ps2) == {1, 3}

    def test_remove_absent_element_raises_keyerror(self):
        """Test remove absent element raises KeyError."""
        ps = pset([1, 2, 3])
        with pytest.raises(KeyError, match="not present in PSet"):
            ps.remove(4)

    def test_remove_returns_new_pset(self):
        """Test remove returns new pset."""
        ps1 = pset([1, 2])
        ps2 = ps1.remove(1)
        assert ps1 is not ps2


class TestPSetDiscard:
    """Tests for PSet.discard method."""

    def test_discard_present_element(self):
        """Test discard present element."""
        ps1 = pset([1, 2, 3])
        ps2 = ps1.discard(2)
        assert set(ps1) == {1, 2, 3}
        assert set(ps2) == {1, 3}

    def test_discard_absent_element_returns_self(self):
        """Test discard absent element returns self."""
        ps1 = pset([1, 2, 3])
        ps2 = ps1.discard(4)
        assert ps2 is ps1

    def test_discard_returns_new_pset_when_element_present(self):
        """Test discard returns new pset when element present."""
        ps1 = pset([1, 2])
        ps2 = ps1.discard(1)
        assert ps1 is not ps2


class TestPSetEvolverInit:
    """Tests for PSet._Evolver.__init__ initialization."""

    def test_evolver_init_stores_original_pset(self):
        """Test evolver stores original pset."""
        ps = pset([1, 2, 3])
        e = ps.evolver()
        assert e._original_pset is ps

    def test_evolver_init_creates_pmap_evolver(self):
        """Test evolver creates pmap evolver."""
        ps = pset([1, 2, 3])
        e = ps.evolver()
        assert e._pmap_evolver is not None

    def test_evolver_init_with_empty_pset(self):
        """Test evolver init with empty pset."""
        ps = pset()
        e = ps.evolver()
        assert e._original_pset is ps


class TestPSetEvolverAdd:
    """Tests for PSet._Evolver.add method."""

    def test_evolver_add_element(self):
        """Test evolver add element."""
        ps = pset([1, 2])
        e = ps.evolver()
        result = e.add(3)
        assert result is e
        assert len(e) == 3

    def test_evolver_add_returns_self(self):
        """Test evolver add returns self for chaining."""
        ps = pset([1])
        e = ps.evolver()
        result = e.add(2)
        assert result is e

    def test_evolver_add_duplicate(self):
        """Test evolver add duplicate."""
        ps = pset([1, 2])
        e = ps.evolver()
        e.add(2)
        assert len(e) == 2


class TestPSetEvolverRemove:
    """Tests for PSet._Evolver.remove method."""

    def test_evolver_remove_element(self):
        """Test evolver remove element."""
        ps = pset([1, 2, 3])
        e = ps.evolver()
        result = e.remove(2)
        assert result is e
        assert len(e) == 2

    def test_evolver_remove_returns_self(self):
        """Test evolver remove returns self for chaining."""
        ps = pset([1, 2])
        e = ps.evolver()
        result = e.remove(1)
        assert result is e

    def test_evolver_remove_absent_raises_keyerror(self):
        """Test evolver remove absent element raises KeyError."""
        ps = pset([1, 2])
        e = ps.evolver()
        with pytest.raises(KeyError):
            e.remove(3)


class TestPSetEvolverIsDirty:
    """Tests for PSet._Evolver.is_dirty method."""

    def test_evolver_is_dirty_after_add(self):
        """Test evolver is dirty after add."""
        ps = pset([1, 2])
        e = ps.evolver()
        e.add(3)
        assert e.is_dirty()

    def test_evolver_is_dirty_after_remove(self):
        """Test evolver is dirty after remove."""
        ps = pset([1, 2, 3])
        e = ps.evolver()
        e.remove(1)
        assert e.is_dirty()


class TestPSetEvolverPersistent:
    """Tests for PSet._Evolver.persistent method."""

    def test_evolver_persistent_returns_new_pset(self):
        """Test persistent returns new pset."""
        ps1 = pset([1, 2])
        e = ps1.evolver()
        e.add(3)
        ps2 = e.persistent()
        assert isinstance(ps2, PSet)
        assert set(ps2) == {1, 2, 3}

    def test_evolver_persistent_not_dirty_returns_original(self):
        """Test persistent returns original when not dirty."""
        ps = pset([1, 2, 3])
        e = ps.evolver()
        ps_result = e.persistent()
        assert ps_result is ps

    def test_evolver_persistent_with_changes(self):
        """Test persistent with changes."""
        ps1 = pset([1, 2])
        e = ps1.evolver()
        e.add(3)
        e.remove(1)
        ps2 = e.persistent()
        assert set(ps2) == {2, 3}


class TestPSetEvolverLen:
    """Tests for PSet._Evolver.__len__ method."""

    def test_evolver_len(self):
        """Test evolver length."""
        ps = pset([1, 2, 3])
        e = ps.evolver()
        assert len(e) == 3

    def test_evolver_len_after_add(self):
        """Test evolver length after add."""
        ps = pset([1, 2])
        e = ps.evolver()
        e.add(3)
        assert len(e) == 3

    def test_evolver_len_after_remove(self):
        """Test evolver length after remove."""
        ps = pset([1, 2, 3])
        e = ps.evolver()
        e.remove(1)
        assert len(e) == 2


class TestPSetCopy:
    """Tests for PSet.copy method."""

    def test_copy_returns_self(self):
        """Test copy returns self."""
        ps = pset([1, 2, 3])
        ps_copy = ps.copy()
        assert ps_copy is ps

    def test_copy_empty_pset(self):
        """Test copy of empty pset."""
        ps = pset()
        ps_copy = ps.copy()
        assert ps_copy is ps


class TestPSetEvolver:
    """Tests for PSet.evolver method."""

    def test_evolver_creates_evolver(self):
        """Test evolver creates _Evolver instance."""
        ps = pset([1, 2, 3])
        e = ps.evolver()
        assert isinstance(e, PSet._Evolver)

    def test_evolver_multiple_calls_create_separate_instances(self):
        """Test multiple evolver calls create separate instances."""
        ps = pset([1, 2])
        e1 = ps.evolver()
        e2 = ps.evolver()
        assert e1 is not e2

    def test_evolver_with_empty_pset(self):
        """Test evolver with empty pset."""
        ps = pset()
        e = ps.evolver()
        assert isinstance(e, PSet._Evolver)
        assert len(e) == 0


class TestPsetFactory:
    """Tests for pset factory function."""

    def test_pset_creates_pset(self):
        """Test pset creates PSet."""
        ps = pset([1, 2, 3])
        assert isinstance(ps, PSet)

    def test_pset_with_list(self):
        """Test pset with list."""
        ps = pset([1, 2, 3])
        assert set(ps) == {1, 2, 3}

    def test_pset_with_tuple(self):
        """Test pset with tuple."""
        ps = pset((1, 2, 3))
        assert set(ps) == {1, 2, 3}

    def test_pset_empty_iterable_returns_empty_pset(self):
        """Test pset with empty iterable returns empty pset."""
        ps = pset([])
        assert len(ps) == 0
        assert ps is _EMPTY_PSET

    def test_pset_no_args_returns_empty_pset(self):
        """Test pset with no args returns empty pset."""
        ps = pset()
        assert len(ps) == 0
        assert ps is _EMPTY_PSET

    def test_pset_with_pre_size(self):
        """Test pset with pre_size parameter."""
        ps = pset([1, 2, 3], pre_size=16)
        assert set(ps) == {1, 2, 3}

    def test_pset_deduplicates(self):
        """Test pset deduplicates."""
        ps = pset([1, 1, 2, 2, 3, 3])
        assert len(ps) == 3
        assert set(ps) == {1, 2, 3}


class TestSFactory:
    """Tests for s factory function."""

    def test_s_creates_pset(self):
        """Test s creates PSet."""
        ps = s(1, 2, 3)
        assert isinstance(ps, PSet)

    def test_s_with_multiple_args(self):
        """Test s with multiple arguments."""
        ps = s(1, 2, 3)
        assert set(ps) == {1, 2, 3}

    def test_s_with_single_arg(self):
        """Test s with single argument."""
        ps = s(1)
        assert set(ps) == {1}

    def test_s_with_duplicates(self):
        """Test s deduplicates."""
        ps = s(1, 1, 2, 2, 3)
        assert len(ps) == 3

    def test_s_no_args_returns_empty_pset(self):
        """Test s with no args returns empty pset."""
        ps = s()
        assert len(ps) == 0
        assert ps is _EMPTY_PSET
