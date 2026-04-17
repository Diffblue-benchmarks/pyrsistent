import pickle
import pytest
from pyrsistent._pmap import PMap, PMapView, PMapValues, PMapItems, pmap, m


# ---- pmap / m factory functions ----

def test_pmap_empty():
    p = pmap()
    assert len(p) == 0

def test_pmap_from_dict():
    p = pmap({'a': 1, 'b': 2})
    assert p['a'] == 1
    assert p['b'] == 2
    assert len(p) == 2

def test_pmap_pre_size():
    p = pmap({'a': 1}, pre_size=16)
    assert p['a'] == 1

def test_pmap_returns_empty_singleton():
    p1 = pmap()
    p2 = pmap()
    assert p1 is p2

def test_m_factory():
    p = m(x=10, y=20)
    assert p['x'] == 10
    assert p['y'] == 20

def test_m_empty():
    p = m()
    assert len(p) == 0


# ---- PMap.__new__ / basic construction ----

def test_pmap_new():
    from pyrsistent._pvector import pvector
    buckets = pvector([None, [('a', 1)], None])
    p = PMap.__new__(PMap, 1, buckets)
    assert p._size == 1
    assert p._buckets is buckets


# ---- PMap.__getitem__ / _getitem / _get_bucket ----

def test_getitem_existing_key():
    p = pmap({'hello': 42})
    assert p['hello'] == 42

def test_getitem_missing_key_raises():
    p = pmap({'a': 1})
    with pytest.raises(KeyError):
        _ = p['missing']

def test_getitem_multiple_keys():
    p = pmap({'a': 1, 'b': 2, 'c': 3})
    assert p['a'] == 1
    assert p['b'] == 2
    assert p['c'] == 3


# ---- PMap.__contains__ / _contains ----

def test_contains_present():
    p = pmap({'x': 1})
    assert 'x' in p

def test_contains_absent():
    p = pmap({'x': 1})
    assert 'y' not in p

def test_contains_empty():
    p = pmap()
    assert 'anything' not in p


# ---- PMap.__iter__ / iterkeys / itervalues / iteritems ----

def test_iter_keys():
    p = pmap({'a': 1, 'b': 2})
    assert set(p) == {'a', 'b'}

def test_iterkeys():
    p = pmap({'a': 1, 'b': 2})
    assert set(p.iterkeys()) == {'a', 'b'}

def test_itervalues():
    p = pmap({'a': 1, 'b': 2})
    assert set(p.itervalues()) == {1, 2}

def test_iteritems():
    p = pmap({'a': 1, 'b': 2})
    assert set(p.iteritems()) == {('a', 1), ('b', 2)}


# ---- PMap.__reversed__ ----

def test_reversed_raises():
    p = pmap({'a': 1})
    with pytest.raises(TypeError):
        reversed(p)


# ---- PMap.__getattr__ ----

def test_getattr_existing():
    p = pmap({'foo': 99})
    assert p.foo == 99

def test_getattr_missing_raises_attribute_error():
    p = pmap({'foo': 99})
    with pytest.raises(AttributeError):
        _ = p.bar


# ---- PMap.values / keys / items ----

def test_values_returns_pmap_values():
    p = pmap({'a': 1, 'b': 2})
    v = p.values()
    assert isinstance(v, PMapValues)
    assert set(v) == {1, 2}

def test_keys_returns_pset():
    p = pmap({'a': 1, 'b': 2})
    k = p.keys()
    assert 'a' in k
    assert 'b' in k

def test_items_returns_pmap_items():
    p = pmap({'a': 1})
    it = p.items()
    assert isinstance(it, PMapItems)
    assert set(it) == {('a', 1)}


# ---- PMap.__len__ ----

def test_len_empty():
    assert len(pmap()) == 0

def test_len_nonempty():
    assert len(pmap({'a': 1, 'b': 2})) == 2


# ---- PMap.__repr__ / __str__ ----

def test_repr():
    p = pmap({'a': 1})
    r = repr(p)
    assert r.startswith('pmap(')
    assert 'a' in r

def test_str():
    p = pmap({'a': 1})
    assert str(p) == repr(p)


# ---- PMap.__eq__ ----

def test_eq_self():
    p = pmap({'a': 1})
    assert p == p

def test_eq_dict():
    p = pmap({'a': 1, 'b': 2})
    assert p == {'a': 1, 'b': 2}

def test_eq_another_pmap():
    p1 = pmap({'a': 1})
    p2 = pmap({'a': 1})
    assert p1 == p2

def test_eq_different_len():
    p1 = pmap({'a': 1})
    p2 = pmap({'a': 1, 'b': 2})
    assert p1 != p2

def test_eq_non_mapping_returns_not_implemented():
    p = pmap({'a': 1})
    result = p.__eq__(42)
    assert result is NotImplemented

def test_eq_pmap_cached_hash_differs():
    p1 = pmap({'a': 1})
    p2 = pmap({'b': 2})
    # compute hashes to populate _cached_hash
    hash(p1)
    hash(p2)
    assert p1 != p2

def test_eq_other_mapping():
    from collections import OrderedDict
    p = pmap({'a': 1, 'b': 2})
    od = OrderedDict([('a', 1), ('b', 2)])
    assert p == od


# ---- PMap.__lt__ (ordering raises) ----

def test_lt_raises():
    p = pmap({'a': 1})
    with pytest.raises(TypeError):
        _ = p < pmap({'b': 2})

def test_le_raises():
    p = pmap({'a': 1})
    with pytest.raises(TypeError):
        _ = p <= pmap({'b': 2})

def test_gt_raises():
    p = pmap({'a': 1})
    with pytest.raises(TypeError):
        _ = p > pmap({'b': 2})

def test_ge_raises():
    p = pmap({'a': 1})
    with pytest.raises(TypeError):
        _ = p >= pmap({'b': 2})


# ---- PMap.__hash__ ----

def test_hash_consistent():
    p = pmap({'a': 1, 'b': 2})
    h1 = hash(p)
    h2 = hash(p)
    assert h1 == h2

def test_hash_cached():
    p = pmap({'a': 1})
    _ = hash(p)
    assert hasattr(p, '_cached_hash')


# ---- PMap.set ----

def test_set_new_key():
    p = pmap({'a': 1})
    p2 = p.set('b', 2)
    assert p2['b'] == 2
    assert 'b' not in p

def test_set_existing_key():
    p = pmap({'a': 1})
    p2 = p.set('a', 99)
    assert p2['a'] == 99
    assert p['a'] == 1


# ---- PMap.remove ----

def test_remove_existing():
    p = pmap({'a': 1, 'b': 2})
    p2 = p.remove('a')
    assert 'a' not in p2
    assert 'b' in p2

def test_remove_missing_raises():
    p = pmap({'a': 1})
    with pytest.raises(KeyError):
        p.remove('missing')


# ---- PMap.discard ----

def test_discard_existing():
    p = pmap({'a': 1, 'b': 2})
    p2 = p.discard('a')
    assert 'a' not in p2

def test_discard_missing_returns_self():
    p = pmap({'a': 1})
    p2 = p.discard('missing')
    assert p2 is p


# ---- PMap.update ----

def test_update_single_map():
    p = pmap({'a': 1})
    p2 = p.update({'b': 2})
    assert p2 == {'a': 1, 'b': 2}

def test_update_multiple_maps():
    p = pmap({'a': 1})
    p2 = p.update({'b': 2}, {'c': 3})
    assert p2 == {'a': 1, 'b': 2, 'c': 3}

def test_update_override():
    p = pmap({'a': 1})
    p2 = p.update({'a': 99})
    assert p2['a'] == 99


# ---- PMap.update_with ----

def test_update_with_merge_fn():
    p = pmap({'a': 1, 'b': 2})
    p2 = p.update_with(lambda l, r: l + r, {'a': 10, 'c': 5})
    assert p2['a'] == 11
    assert p2['b'] == 2
    assert p2['c'] == 5

def test_update_with_keep_left():
    p = pmap({'a': 1})
    p2 = p.update_with(lambda l, r: l, m(a=2), {'a': 3})
    assert p2['a'] == 1


# ---- PMap.__add__ ----

def test_add_pmaps():
    p1 = pmap({'a': 1})
    p2 = pmap({'b': 2})
    p3 = p1 + p2
    assert p3 == {'a': 1, 'b': 2}

def test_or_pmaps():
    p1 = pmap({'a': 1})
    p2 = pmap({'b': 2})
    p3 = p1 | p2
    assert p3 == {'a': 1, 'b': 2}


# ---- PMap.__reduce__ (pickling) ----

def test_pickle_roundtrip():
    p = pmap({'a': 1, 'b': 2})
    data = pickle.dumps(p)
    p2 = pickle.loads(data)
    assert p == p2


# ---- PMap.transform ----

def test_transform_nested():
    from pyrsistent import freeze
    p = freeze({'a': {'b': 1}})
    p2 = p.transform(['a', 'b'], lambda x: x + 10)
    assert p2['a']['b'] == 11

def test_transform_no_change_returns_same():
    from pyrsistent import freeze, ny
    p = freeze({'a': 1})
    p2 = p.transform(['a'], lambda x: x)
    assert p2 is p


# ---- PMap.copy ----

def test_copy_returns_self():
    p = pmap({'a': 1})
    assert p.copy() is p


# ---- PMap._Evolver ----

def test_evolver_getitem():
    p = pmap({'a': 1})
    e = p.evolver()
    assert e['a'] == 1

def test_evolver_setitem():
    p = pmap({'a': 1})
    e = p.evolver()
    e['b'] = 2
    assert e['b'] == 2

def test_evolver_len():
    p = pmap({'a': 1, 'b': 2})
    e = p.evolver()
    assert len(e) == 2

def test_evolver_contains():
    p = pmap({'a': 1})
    e = p.evolver()
    assert 'a' in e
    assert 'z' not in e

def test_evolver_delitem():
    p = pmap({'a': 1, 'b': 2})
    e = p.evolver()
    del e['a']
    assert 'a' not in e

def test_evolver_is_dirty_after_set():
    p = pmap({'a': 1})
    e = p.evolver()
    e.set('b', 2)
    assert e.is_dirty()

def test_evolver_is_not_dirty_initially():
    p = pmap({'a': 1})
    e = p.evolver()
    assert not e.is_dirty()

def test_evolver_persistent():
    p = pmap({'a': 1})
    e = p.evolver()
    e['b'] = 2
    p2 = e.persistent()
    assert p2['a'] == 1
    assert p2['b'] == 2

def test_evolver_persistent_no_changes():
    p = pmap({'a': 1})
    e = p.evolver()
    p2 = e.persistent()
    assert p2 is p

def test_evolver_remove_existing():
    p = pmap({'a': 1, 'b': 2})
    e = p.evolver()
    e.remove('a')
    p2 = e.persistent()
    assert 'a' not in p2

def test_evolver_remove_missing_raises():
    p = pmap({'a': 1})
    e = p.evolver()
    with pytest.raises(KeyError):
        e.remove('missing')

def test_evolver_set_same_value():
    p = pmap({'a': 1})
    e = p.evolver()
    e.set('a', 1)  # same value, no change
    assert not e.is_dirty()

def test_evolver_set_new_value():
    p = pmap({'a': 1})
    e = p.evolver()
    e.set('a', 99)
    p2 = e.persistent()
    assert p2['a'] == 99

def test_evolver_large_insert_triggers_reallocation():
    # Insert enough items to trigger reallocation
    p = pmap()
    e = p.evolver()
    for i in range(50):
        e.set(i, i)
    p2 = e.persistent()
    assert len(p2) == 50
    for i in range(50):
        assert p2[i] == i


# ---- PMapView ----

def test_pmapview_init_with_pmap():
    p = pmap({'a': 1})
    v = PMapValues(p)
    assert len(v) == 1

def test_pmapview_init_with_plain_dict():
    v = PMapValues({'a': 1, 'b': 2})
    assert len(v) == 2

def test_pmapview_init_non_mapping_raises():
    with pytest.raises(TypeError):
        PMapValues(42)

def test_pmapview_setattr_raises():
    p = pmap({'a': 1})
    v = PMapValues(p)
    with pytest.raises(TypeError):
        v.something = 1

def test_pmapview_reversed_raises():
    p = pmap({'a': 1})
    v = PMapValues(p)
    with pytest.raises(TypeError):
        reversed(v)


# ---- PMapValues ----

def test_pmap_values_iter():
    p = pmap({'a': 1, 'b': 2})
    v = p.values()
    assert set(v) == {1, 2}

def test_pmap_values_contains_true():
    p = pmap({'a': 42})
    v = p.values()
    assert 42 in v

def test_pmap_values_contains_false():
    p = pmap({'a': 42})
    v = p.values()
    assert 99 not in v

def test_pmap_values_str():
    p = pmap({'a': 1})
    v = p.values()
    s = str(v)
    assert s.startswith('pmap_values(')

def test_pmap_values_repr():
    p = pmap({'a': 1})
    v = p.values()
    assert repr(v).startswith('pmap_values(')

def test_pmap_values_eq_self():
    p = pmap({'a': 1})
    v = p.values()
    assert v == v

def test_pmap_values_eq_other_false():
    p = pmap({'a': 1})
    v = p.values()
    assert not (v == p.values())


# ---- PMapItems ----

def test_pmap_items_iter():
    p = pmap({'a': 1, 'b': 2})
    it = p.items()
    assert set(it) == {('a', 1), ('b', 2)}

def test_pmap_items_contains_true():
    p = pmap({'a': 1})
    it = p.items()
    assert ('a', 1) in it

def test_pmap_items_contains_false():
    p = pmap({'a': 1})
    it = p.items()
    assert ('a', 99) not in it

def test_pmap_items_contains_wrong_key():
    p = pmap({'a': 1})
    it = p.items()
    assert ('z', 1) not in it

def test_pmap_items_contains_non_tuple():
    p = pmap({'a': 1})
    it = p.items()
    assert 42 not in it

def test_pmap_items_str():
    p = pmap({'a': 1})
    it = p.items()
    assert str(it).startswith('pmap_items(')

def test_pmap_items_repr():
    p = pmap({'a': 1})
    it = p.items()
    assert repr(it).startswith('pmap_items(')

def test_pmap_items_eq_self():
    p = pmap({'a': 1})
    it = p.items()
    assert it == it

def test_pmap_items_eq_equal_pmap_items():
    p1 = pmap({'a': 1})
    p2 = pmap({'a': 1})
    assert p1.items() == p2.items()

def test_pmap_items_eq_different_pmap_items():
    p1 = pmap({'a': 1})
    p2 = pmap({'a': 2})
    assert p1.items() != p2.items()

def test_pmap_items_eq_non_pmap_items():
    p = pmap({'a': 1})
    assert not (p.items() == [('a', 1)])
