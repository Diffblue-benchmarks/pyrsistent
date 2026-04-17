import pickle
import pytest
from pyrsistent._pset import PSet, pset, s


# PSet.__new__ and basic construction

def test_pset_empty():
    result = pset()
    assert isinstance(result, PSet)
    assert len(result) == 0


def test_pset_from_iterable():
    result = pset([1, 2, 3])
    assert isinstance(result, PSet)
    assert len(result) == 3


def test_s_factory():
    result = s(1, 2, 3)
    assert isinstance(result, PSet)
    assert len(result) == 3


def test_s_factory_empty():
    result = s()
    assert isinstance(result, PSet)
    assert len(result) == 0


# PSet.__contains__

def test_contains_existing_element():
    ps = pset([1, 2, 3])
    assert 1 in ps
    assert 2 in ps


def test_contains_missing_element():
    ps = pset([1, 2, 3])
    assert 4 not in ps


# PSet.__iter__

def test_iter():
    ps = pset([1, 2, 3])
    assert set(ps) == {1, 2, 3}


def test_iter_empty():
    ps = pset()
    assert list(ps) == []


# PSet.__len__

def test_len_empty():
    ps = pset()
    assert len(ps) == 0


def test_len_nonempty():
    ps = pset([1, 2, 3])
    assert len(ps) == 3


def test_len_deduplication():
    ps = pset([1, 1, 2])
    assert len(ps) == 2


# PSet.__repr__

def test_repr_nonempty():
    ps = pset([1])
    assert repr(ps) == 'pset([1])'


def test_repr_empty():
    ps = pset()
    assert repr(ps) == 'pset()'


def test_repr_multiple():
    ps = pset([1, 2, 3])
    r = repr(ps)
    assert r.startswith('pset([')
    assert r.endswith('])')


# PSet.__str__

def test_str_nonempty():
    ps = pset([1])
    assert str(ps) == repr(ps)


def test_str_empty():
    ps = pset()
    assert str(ps) == repr(ps)


# PSet.__hash__

def test_hash():
    ps = pset([1, 2, 3])
    h = hash(ps)
    assert isinstance(h, int)


def test_hash_equal_sets():
    ps1 = pset([1, 2, 3])
    ps2 = pset([3, 2, 1])
    assert hash(ps1) == hash(ps2)


def test_hash_usable_as_dict_key():
    ps = pset([1, 2])
    d = {ps: 'value'}
    assert d[ps] == 'value'


# PSet.__reduce__ (pickling)

def test_pickle_roundtrip():
    ps = pset([1, 2, 3])
    pickled = pickle.dumps(ps)
    restored = pickle.loads(pickled)
    assert restored == ps


def test_pickle_empty():
    ps = pset()
    pickled = pickle.dumps(ps)
    restored = pickle.loads(pickled)
    assert restored == ps


# PSet._from_iterable

def test_from_iterable():
    ps = PSet._from_iterable([1, 2, 3])
    assert isinstance(ps, PSet)
    assert set(ps) == {1, 2, 3}


# PSet.add

def test_add_new_element():
    ps = pset([1, 2])
    ps2 = ps.add(3)
    assert 3 in ps2
    assert len(ps2) == 3


def test_add_existing_element():
    ps = pset([1, 2])
    ps2 = ps.add(1)
    assert len(ps2) == 2


def test_add_immutability():
    ps = pset([1, 2])
    ps.add(3)
    assert len(ps) == 2


# PSet.update

def test_update_new_elements():
    ps = pset([1, 2])
    ps2 = ps.update([3, 4])
    assert set(ps2) == {1, 2, 3, 4}


def test_update_with_duplicates():
    ps = pset([1, 2])
    ps2 = ps.update([2, 3, 3])
    assert set(ps2) == {1, 2, 3}


def test_update_empty_iterable():
    ps = pset([1, 2])
    ps2 = ps.update([])
    assert ps2 == ps


def test_update_immutability():
    ps = pset([1, 2])
    ps.update([3, 4])
    assert len(ps) == 2


# PSet.remove

def test_remove_existing_element():
    ps = pset([1, 2, 3])
    ps2 = ps.remove(2)
    assert 2 not in ps2
    assert len(ps2) == 2


def test_remove_missing_element_raises():
    ps = pset([1, 2])
    with pytest.raises(KeyError):
        ps.remove(99)


def test_remove_immutability():
    ps = pset([1, 2, 3])
    ps.remove(1)
    assert len(ps) == 3


# PSet.discard

def test_discard_existing_element():
    ps = pset([1, 2, 3])
    ps2 = ps.discard(2)
    assert 2 not in ps2
    assert len(ps2) == 2


def test_discard_missing_element_no_error():
    ps = pset([1, 2])
    ps2 = ps.discard(99)
    assert ps2 == ps


def test_discard_returns_self_when_missing():
    ps = pset([1, 2])
    ps2 = ps.discard(99)
    assert ps2 is ps


# PSet._Evolver

def test_evolver_add():
    ps = pset([1, 2])
    e = ps.evolver()
    e.add(3)
    ps2 = e.persistent()
    assert 3 in ps2


def test_evolver_remove():
    ps = pset([1, 2, 3])
    e = ps.evolver()
    e.remove(2)
    ps2 = e.persistent()
    assert 2 not in ps2


def test_evolver_is_dirty_initially_false():
    ps = pset([1, 2])
    e = ps.evolver()
    assert not e.is_dirty()


def test_evolver_is_dirty_after_add():
    ps = pset([1, 2])
    e = ps.evolver()
    e.add(99)
    assert e.is_dirty()


def test_evolver_persistent_no_change_returns_original():
    ps = pset([1, 2])
    e = ps.evolver()
    ps2 = e.persistent()
    assert ps2 is ps


def test_evolver_persistent_with_change():
    ps = pset([1, 2])
    e = ps.evolver()
    e.add(3)
    ps2 = e.persistent()
    assert isinstance(ps2, PSet)
    assert 3 in ps2


def test_evolver_len():
    ps = pset([1, 2, 3])
    e = ps.evolver()
    assert len(e) == 3


def test_evolver_len_after_add():
    ps = pset([1, 2])
    e = ps.evolver()
    e.add(3)
    assert len(e) == 3


# PSet.copy

def test_copy_returns_self():
    ps = pset([1, 2, 3])
    assert ps.copy() is ps


# PSet.evolver

def test_evolver_returns_evolver_instance():
    ps = pset([1, 2])
    e = ps.evolver()
    assert isinstance(e, PSet._Evolver)


# pset factory

def test_pset_deduplicates():
    ps = pset([1, 1, 2, 2, 3])
    assert len(ps) == 3


def test_pset_empty_returns_singleton():
    ps1 = pset()
    ps2 = pset()
    assert ps1 is ps2


def test_pset_with_pre_size():
    ps = pset([1, 2, 3], pre_size=16)
    assert set(ps) == {1, 2, 3}


# s factory

def test_s_deduplicates():
    ps = s(1, 1, 2, 2)
    assert len(ps) == 2


def test_s_multiple_args():
    ps = s(10, 20, 30)
    assert 10 in ps
    assert 20 in ps
    assert 30 in ps
