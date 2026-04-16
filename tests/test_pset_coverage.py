import pickle
import pytest
from pyrsistent._pset import PSet, pset, s
from pyrsistent._pmap import pmap


def test_pset_new():
    m = pmap({1: True, 2: True})
    ps = PSet(m)
    assert ps._map == m


def test_pset_contains_true():
    ps = pset([1, 2, 3])
    assert 1 in ps


def test_pset_contains_false():
    ps = pset([1, 2, 3])
    assert 4 not in ps


def test_pset_iter():
    ps = pset([1, 2, 3])
    assert set(ps) == {1, 2, 3}


def test_pset_len():
    ps = pset([1, 2, 3])
    assert len(ps) == 3


def test_pset_len_empty():
    ps = pset()
    assert len(ps) == 0


def test_pset_repr_empty():
    ps = pset()
    assert repr(ps) == 'pset()'


def test_pset_repr_nonempty():
    ps = pset([1])
    r = repr(ps)
    assert r.startswith('pset([')
    assert '1' in r


def test_pset_str():
    ps = pset([1])
    assert str(ps) == repr(ps)


def test_pset_hash():
    ps = pset([1, 2, 3])
    h = hash(ps)
    assert isinstance(h, int)


def test_pset_hash_consistent():
    ps = pset([1, 2, 3])
    assert hash(ps) == hash(ps)


def test_pset_reduce_pickle():
    ps = pset([1, 2, 3])
    ps2 = pickle.loads(pickle.dumps(ps))
    assert ps == ps2


def test_pset_from_iterable():
    ps = PSet._from_iterable([1, 2, 3])
    assert set(ps) == {1, 2, 3}


def test_pset_from_iterable_pre_size():
    ps = PSet._from_iterable([1, 2, 3], pre_size=4)
    assert set(ps) == {1, 2, 3}


def test_pset_add():
    ps = pset([1, 2])
    ps2 = ps.add(3)
    assert 3 in ps2
    assert 3 not in ps


def test_pset_add_existing():
    ps = pset([1, 2])
    ps2 = ps.add(1)
    assert ps2 == ps


def test_pset_update():
    ps = pset([1, 2])
    ps2 = ps.update([3, 4, 4])
    assert set(ps2) == {1, 2, 3, 4}


def test_pset_update_empty():
    ps = pset([1, 2])
    ps2 = ps.update([])
    assert ps2 == ps


def test_pset_remove():
    ps = pset([1, 2, 3])
    ps2 = ps.remove(2)
    assert 2 not in ps2
    assert 2 in ps


def test_pset_remove_missing():
    ps = pset([1, 2, 3])
    with pytest.raises(KeyError):
        ps.remove(99)


def test_pset_discard_present():
    ps = pset([1, 2, 3])
    ps2 = ps.discard(2)
    assert 2 not in ps2


def test_pset_discard_missing():
    ps = pset([1, 2, 3])
    ps2 = ps.discard(99)
    assert ps2 is ps


def test_evolver_init():
    ps = pset([1, 2, 3])
    e = ps.evolver()
    assert len(e) == 3


def test_evolver_add():
    ps = pset([1, 2])
    e = ps.evolver()
    result = e.add(3)
    assert result is e
    assert 3 in e._pmap_evolver


def test_evolver_remove():
    ps = pset([1, 2, 3])
    e = ps.evolver()
    result = e.remove(1)
    assert result is e


def test_evolver_is_dirty_false():
    ps = pset([1, 2])
    e = ps.evolver()
    assert not e.is_dirty()


def test_evolver_is_dirty_true():
    ps = pset([1, 2])
    e = ps.evolver()
    e.add(99)
    assert e.is_dirty()


def test_evolver_persistent_not_dirty():
    ps = pset([1, 2])
    e = ps.evolver()
    result = e.persistent()
    assert result is ps


def test_evolver_persistent_dirty():
    ps = pset([1, 2])
    e = ps.evolver()
    e.add(3)
    result = e.persistent()
    assert isinstance(result, PSet)
    assert 3 in result


def test_evolver_len():
    ps = pset([1, 2, 3])
    e = ps.evolver()
    assert len(e) == 3


def test_pset_copy():
    ps = pset([1, 2, 3])
    assert ps.copy() is ps


def test_pset_evolver():
    ps = pset([1, 2, 3])
    e = ps.evolver()
    assert isinstance(e, PSet._Evolver)


def test_pset_function_empty():
    ps = pset()
    assert len(ps) == 0


def test_pset_function_with_iterable():
    ps = pset([1, 2, 3, 2])
    assert set(ps) == {1, 2, 3}


def test_pset_function_pre_size():
    ps = pset([1, 2, 3], pre_size=16)
    assert set(ps) == {1, 2, 3}


def test_s_function_empty():
    ps = s()
    assert len(ps) == 0


def test_s_function():
    ps = s(1, 2, 3, 2)
    assert set(ps) == {1, 2, 3}
