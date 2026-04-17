import pickle
import pytest
from pyrsistent._pset import PSet, pset, s


def test_pset_empty_returns_empty_set():
    result = pset()
    assert len(result) == 0


def test_pset_from_iterable():
    result = pset([1, 2, 3])
    assert len(result) == 3


def test_pset_deduplicates():
    result = pset([1, 2, 2, 3])
    assert len(result) == 3


def test_pset_with_pre_size():
    result = pset([1, 2, 3], pre_size=16)
    assert len(result) == 3


def test_s_creates_pset():
    result = s(1, 2, 3)
    assert len(result) == 3


def test_s_empty():
    result = s()
    assert len(result) == 0


def test_s_deduplicates():
    result = s(1, 2, 2, 3)
    assert len(result) == 3


def test_pset_contains_element():
    ps = pset([1, 2, 3])
    assert 1 in ps
    assert 4 not in ps


def test_pset_iter():
    ps = pset([1, 2, 3])
    assert set(ps) == {1, 2, 3}


def test_pset_len():
    ps = pset([1, 2, 3])
    assert len(ps) == 3


def test_pset_repr_non_empty():
    ps = pset([1])
    r = repr(ps)
    assert r.startswith('pset([')
    assert r.endswith('])')


def test_pset_repr_empty():
    ps = pset()
    assert repr(ps) == 'pset()'


def test_pset_str():
    ps = pset([1])
    assert str(ps) == repr(ps)


def test_pset_hash():
    ps = pset([1, 2, 3])
    assert isinstance(hash(ps), int)


def test_pset_hash_equal_sets_same_hash():
    ps1 = pset([1, 2, 3])
    ps2 = pset([3, 2, 1])
    assert hash(ps1) == hash(ps2)


def test_pset_reduce_pickling():
    ps = pset([1, 2, 3])
    pickled = pickle.dumps(ps)
    restored = pickle.loads(pickled)
    assert restored == ps


def test_pset_from_iterable_classmethod():
    ps = PSet._from_iterable([1, 2, 3])
    assert len(ps) == 3
    assert 1 in ps


def test_pset_add():
    ps = pset([1, 2])
    ps2 = ps.add(3)
    assert 3 in ps2
    assert 3 not in ps


def test_pset_add_existing_element():
    ps = pset([1, 2])
    ps2 = ps.add(1)
    assert len(ps2) == 2


def test_pset_update():
    ps = pset([1, 2])
    ps2 = ps.update([3, 4])
    assert 3 in ps2
    assert 4 in ps2
    assert len(ps2) == 4


def test_pset_update_with_duplicates():
    ps = pset([1, 2])
    ps2 = ps.update([2, 3, 3])
    assert len(ps2) == 3


def test_pset_update_empty_iterable():
    ps = pset([1, 2])
    ps2 = ps.update([])
    assert ps2 == ps


def test_pset_remove():
    ps = pset([1, 2, 3])
    ps2 = ps.remove(2)
    assert 2 not in ps2
    assert len(ps2) == 2


def test_pset_remove_raises_key_error():
    ps = pset([1, 2, 3])
    with pytest.raises(KeyError):
        ps.remove(4)


def test_pset_discard_existing():
    ps = pset([1, 2, 3])
    ps2 = ps.discard(2)
    assert 2 not in ps2
    assert len(ps2) == 2


def test_pset_discard_nonexistent_returns_self():
    ps = pset([1, 2, 3])
    ps2 = ps.discard(4)
    assert ps2 is ps


def test_pset_copy_returns_self():
    ps = pset([1, 2, 3])
    assert ps.copy() is ps


def test_pset_evolver_returns_evolver():
    ps = pset([1, 2, 3])
    e = ps.evolver()
    assert e is not None


def test_pset_evolver_add():
    ps = pset([1, 2, 3])
    e = ps.evolver()
    e.add(4)
    assert len(e) == 4


def test_pset_evolver_remove():
    ps = pset([1, 2, 3])
    e = ps.evolver()
    e.remove(1)
    assert len(e) == 2


def test_pset_evolver_is_dirty_initially_false():
    ps = pset([1, 2, 3])
    e = ps.evolver()
    assert not e.is_dirty()


def test_pset_evolver_is_dirty_after_add():
    ps = pset([1, 2, 3])
    e = ps.evolver()
    e.add(4)
    assert e.is_dirty()


def test_pset_evolver_persistent_not_dirty_returns_original():
    ps = pset([1, 2, 3])
    e = ps.evolver()
    result = e.persistent()
    assert result is ps


def test_pset_evolver_persistent_dirty_returns_new_pset():
    ps = pset([1, 2, 3])
    e = ps.evolver()
    e.add(4)
    result = e.persistent()
    assert 4 in result
    assert len(result) == 4


def test_pset_evolver_len():
    ps = pset([1, 2, 3])
    e = ps.evolver()
    assert len(e) == 3


def test_pset_original_unchanged_after_evolver():
    ps = pset([1, 2, 3])
    e = ps.evolver()
    e.add(4)
    e.remove(1)
    assert len(ps) == 3
    assert 1 in ps
    assert 4 not in ps
