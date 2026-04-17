import pickle
import pytest
from pyrsistent import pset, s, PSet


class TestPSetCreation:
    def test_pset_empty(self):
        ps = pset()
        assert len(ps) == 0
        assert isinstance(ps, PSet)

    def test_pset_from_iterable(self):
        ps = pset([1, 2, 3])
        assert len(ps) == 3
        assert 1 in ps
        assert 2 in ps
        assert 3 in ps

    def test_pset_deduplicates(self):
        ps = pset([1, 2, 2, 3, 3, 3])
        assert len(ps) == 3

    def test_s_factory(self):
        ps = s(1, 2, 3)
        assert len(ps) == 3
        assert 1 in ps
        assert 2 in ps
        assert 3 in ps

    def test_s_empty(self):
        ps = s()
        assert len(ps) == 0
        assert isinstance(ps, PSet)

    def test_s_deduplicates(self):
        ps = s(1, 1, 2)
        assert len(ps) == 2


class TestPSetContains:
    def test_contains_present_element(self):
        ps = pset([1, 2, 3])
        assert 1 in ps
        assert 2 in ps

    def test_contains_missing_element(self):
        ps = pset([1, 2, 3])
        assert 4 not in ps
        assert "a" not in ps


class TestPSetIter:
    def test_iter(self):
        ps = pset([1, 2, 3])
        result = set(ps)
        assert result == {1, 2, 3}

    def test_iter_empty(self):
        ps = pset()
        assert list(ps) == []


class TestPSetLen:
    def test_len(self):
        assert len(pset([1, 2, 3])) == 3

    def test_len_empty(self):
        assert len(pset()) == 0


class TestPSetRepr:
    def test_repr_empty(self):
        ps = pset()
        assert repr(ps) == "pset()"

    def test_repr_nonempty(self):
        ps = pset([1])
        r = repr(ps)
        assert r.startswith("pset([")
        assert r.endswith("])")

    def test_str_equals_repr(self):
        ps = pset([1, 2])
        assert str(ps) == repr(ps)


class TestPSetHash:
    def test_hash_equal_sets(self):
        ps1 = pset([1, 2, 3])
        ps2 = pset([3, 2, 1])
        assert hash(ps1) == hash(ps2)

    def test_hash_usable_in_dict(self):
        ps = pset([1, 2])
        d = {ps: "value"}
        assert d[ps] == "value"


class TestPSetReduce:
    def test_pickle_roundtrip(self):
        ps = pset([1, 2, 3])
        ps2 = pickle.loads(pickle.dumps(ps))
        assert ps == ps2
        assert isinstance(ps2, PSet)

    def test_pickle_empty(self):
        ps = pset()
        ps2 = pickle.loads(pickle.dumps(ps))
        assert ps == ps2


class TestPSetAdd:
    def test_add_new_element(self):
        ps = pset([1, 2])
        ps2 = ps.add(3)
        assert 3 in ps2
        assert 3 not in ps

    def test_add_existing_element(self):
        ps = pset([1, 2])
        ps2 = ps.add(1)
        assert len(ps2) == 2


class TestPSetUpdate:
    def test_update_with_new_elements(self):
        ps = pset([1, 2])
        ps2 = ps.update([3, 4])
        assert set(ps2) == {1, 2, 3, 4}

    def test_update_with_duplicates(self):
        ps = pset([1, 2])
        ps2 = ps.update([2, 3, 3])
        assert set(ps2) == {1, 2, 3}

    def test_update_with_empty(self):
        ps = pset([1, 2])
        ps2 = ps.update([])
        assert ps2 == ps


class TestPSetRemove:
    def test_remove_existing(self):
        ps = pset([1, 2, 3])
        ps2 = ps.remove(2)
        assert 2 not in ps2
        assert len(ps2) == 2

    def test_remove_missing_raises(self):
        ps = pset([1, 2])
        with pytest.raises(KeyError):
            ps.remove(99)


class TestPSetDiscard:
    def test_discard_existing(self):
        ps = pset([1, 2, 3])
        ps2 = ps.discard(2)
        assert 2 not in ps2
        assert len(ps2) == 2

    def test_discard_missing_returns_self(self):
        ps = pset([1, 2])
        ps2 = ps.discard(99)
        assert ps2 is ps


class TestPSetEvolver:
    def test_evolver_add(self):
        ps = pset([1, 2])
        e = ps.evolver()
        e.add(3)
        ps2 = e.persistent()
        assert 3 in ps2
        assert 3 not in ps

    def test_evolver_remove(self):
        ps = pset([1, 2, 3])
        e = ps.evolver()
        e.remove(2)
        ps2 = e.persistent()
        assert 2 not in ps2

    def test_evolver_len(self):
        ps = pset([1, 2, 3])
        e = ps.evolver()
        assert len(e) == 3
        e.add(4)
        assert len(e) == 4

    def test_evolver_is_dirty(self):
        ps = pset([1, 2])
        e = ps.evolver()
        assert not e.is_dirty()
        e.add(3)
        assert e.is_dirty()

    def test_evolver_persistent_not_dirty_returns_original(self):
        ps = pset([1, 2])
        e = ps.evolver()
        ps2 = e.persistent()
        assert ps2 is ps

    def test_evolver_persistent_dirty_returns_new(self):
        ps = pset([1, 2])
        e = ps.evolver()
        e.add(3)
        ps2 = e.persistent()
        assert ps2 is not ps
        assert 3 in ps2


class TestPSetCopy:
    def test_copy_returns_self(self):
        ps = pset([1, 2, 3])
        assert ps.copy() is ps


class TestPSetFromIterable:
    def test_from_iterable(self):
        ps = PSet._from_iterable([1, 2, 3])
        assert isinstance(ps, PSet)
        assert set(ps) == {1, 2, 3}
