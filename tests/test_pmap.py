import pickle
import pytest
from collections.abc import Mapping

from pyrsistent._pmap import PMap, PMapView, PMapValues, PMapItems, pmap, m, _turbo_mapping


# ---------------------------------------------------------------------------
# Helper
# ---------------------------------------------------------------------------

def make_pmap(**kwargs):
    return pmap(kwargs)


# ---------------------------------------------------------------------------
# pmap / m factory functions
# ---------------------------------------------------------------------------

def test_pmap_empty():
    p = pmap()
    assert len(p) == 0

def test_pmap_from_dict():
    p = pmap({'a': 1, 'b': 2})
    assert p['a'] == 1
    assert p['b'] == 2
    assert len(p) == 2

def test_pmap_returns_empty_singleton():
    assert pmap() is pmap()

def test_pmap_with_pre_size():
    p = pmap({'x': 10}, pre_size=16)
    assert p['x'] == 10

def test_m_function():
    p = m(a=1, b=2)
    assert p['a'] == 1
    assert p['b'] == 2

def test_m_empty():
    p = m()
    assert len(p) == 0


# ---------------------------------------------------------------------------
# PMap basic operations
# ---------------------------------------------------------------------------

def test_pmap_getitem():
    p = pmap({'a': 1})
    assert p['a'] == 1

def test_pmap_getitem_missing():
    p = pmap({'a': 1})
    with pytest.raises(KeyError):
        _ = p['missing']

def test_pmap_contains_true():
    p = pmap({'a': 1})
    assert 'a' in p

def test_pmap_contains_false():
    p = pmap({'a': 1})
    assert 'b' not in p

def test_pmap_len():
    p = pmap({'a': 1, 'b': 2, 'c': 3})
    assert len(p) == 3

def test_pmap_iter():
    p = pmap({'a': 1, 'b': 2})
    keys = set(p)
    assert keys == {'a', 'b'}

def test_pmap_reversed_raises():
    p = pmap({'a': 1})
    with pytest.raises(TypeError):
        reversed(p)

def test_pmap_getattr():
    p = m(x=42)
    assert p.x == 42

def test_pmap_getattr_missing():
    p = m(x=42)
    with pytest.raises(AttributeError):
        _ = p.y

def test_pmap_repr():
    p = pmap({'a': 1})
    r = repr(p)
    assert r.startswith('pmap(')

def test_pmap_str():
    p = pmap({'a': 1})
    assert str(p) == repr(p)

def test_pmap_hash():
    p = pmap({'a': 1, 'b': 2})
    h = hash(p)
    assert isinstance(h, int)
    # calling again returns cached value
    assert hash(p) == h

def test_pmap_copy():
    p = pmap({'a': 1})
    assert p.copy() is p


# ---------------------------------------------------------------------------
# PMap equality
# ---------------------------------------------------------------------------

def test_pmap_eq_self():
    p = pmap({'a': 1})
    assert p == p

def test_pmap_eq_other_pmap():
    p1 = pmap({'a': 1, 'b': 2})
    p2 = pmap({'a': 1, 'b': 2})
    assert p1 == p2

def test_pmap_eq_dict():
    p = pmap({'a': 1, 'b': 2})
    assert p == {'a': 1, 'b': 2}

def test_pmap_ne_dict():
    p = pmap({'a': 1})
    assert p != {'a': 2}

def test_pmap_eq_different_length():
    p1 = pmap({'a': 1})
    p2 = pmap({'a': 1, 'b': 2})
    assert p1 != p2

def test_pmap_eq_non_mapping():
    p = pmap({'a': 1})
    result = p.__eq__(42)
    assert result is NotImplemented

def test_pmap_eq_custom_mapping():
    class MyMapping(Mapping):
        def __init__(self, d):
            self._d = d
        def __getitem__(self, k):
            return self._d[k]
        def __iter__(self):
            return iter(self._d)
        def __len__(self):
            return len(self._d)

    p = pmap({'a': 1})
    mm = MyMapping({'a': 1})
    assert p == mm

def test_pmap_lt_raises():
    p = pmap({'a': 1})
    with pytest.raises(TypeError):
        _ = p < pmap({'b': 2})

def test_pmap_le_raises():
    p = pmap({'a': 1})
    with pytest.raises(TypeError):
        _ = p <= pmap({'b': 2})

def test_pmap_gt_raises():
    p = pmap({'a': 1})
    with pytest.raises(TypeError):
        _ = p > pmap({'b': 2})

def test_pmap_ge_raises():
    p = pmap({'a': 1})
    with pytest.raises(TypeError):
        _ = p >= pmap({'b': 2})


# ---------------------------------------------------------------------------
# PMap iteration methods
# ---------------------------------------------------------------------------

def test_pmap_iterkeys():
    p = pmap({'a': 1, 'b': 2})
    keys = list(p.iterkeys())
    assert set(keys) == {'a', 'b'}

def test_pmap_itervalues():
    p = pmap({'a': 1, 'b': 2})
    values = list(p.itervalues())
    assert set(values) == {1, 2}

def test_pmap_iteritems():
    p = pmap({'a': 1, 'b': 2})
    items = list(p.iteritems())
    assert set(items) == {('a', 1), ('b', 2)}

def test_pmap_keys():
    p = pmap({'a': 1, 'b': 2})
    keys = p.keys()
    assert 'a' in keys
    assert 'b' in keys

def test_pmap_values():
    p = pmap({'a': 1, 'b': 2})
    vals = p.values()
    assert isinstance(vals, PMapValues)

def test_pmap_items():
    p = pmap({'a': 1, 'b': 2})
    items = p.items()
    assert isinstance(items, PMapItems)


# ---------------------------------------------------------------------------
# PMap mutation operations
# ---------------------------------------------------------------------------

def test_pmap_set():
    p = pmap({'a': 1})
    p2 = p.set('b', 2)
    assert p2['b'] == 2
    assert 'b' not in p

def test_pmap_set_existing():
    p = pmap({'a': 1})
    p2 = p.set('a', 99)
    assert p2['a'] == 99
    assert p['a'] == 1

def test_pmap_remove():
    p = pmap({'a': 1, 'b': 2})
    p2 = p.remove('a')
    assert 'a' not in p2
    assert 'b' in p2

def test_pmap_remove_missing():
    p = pmap({'a': 1})
    with pytest.raises(KeyError):
        p.remove('missing')

def test_pmap_discard_existing():
    p = pmap({'a': 1, 'b': 2})
    p2 = p.discard('a')
    assert 'a' not in p2

def test_pmap_discard_missing():
    p = pmap({'a': 1})
    p2 = p.discard('missing')
    assert p2 is p

def test_pmap_update():
    p = pmap({'a': 1, 'b': 2})
    p2 = p.update({'b': 99, 'c': 3})
    assert p2['a'] == 1
    assert p2['b'] == 99
    assert p2['c'] == 3

def test_pmap_update_with():
    from operator import add
    p = pmap({'a': 1, 'b': 2})
    p2 = p.update_with(add, {'a': 10})
    assert p2['a'] == 11
    assert p2['b'] == 2

def test_pmap_update_with_new_key():
    p = pmap({'a': 1})
    p2 = p.update_with(lambda l, r: r, {'b': 2})
    assert p2['b'] == 2

def test_pmap_add():
    p1 = pmap({'a': 1})
    p2 = pmap({'b': 2})
    p3 = p1 + p2
    assert p3['a'] == 1
    assert p3['b'] == 2

def test_pmap_or():
    p1 = pmap({'a': 1})
    p2 = pmap({'b': 2})
    p3 = p1 | p2
    assert p3['a'] == 1
    assert p3['b'] == 2

def test_pmap_reduce_pickle():
    p = pmap({'a': 1, 'b': 2})
    data = pickle.dumps(p)
    p2 = pickle.loads(data)
    assert p2 == p

def test_pmap_transform():
    from pyrsistent import freeze
    p = pmap({'a': 1, 'b': 2})
    p2 = p.transform(['a'], lambda x: x + 10)
    assert p2['a'] == 11
    assert p2['b'] == 2


# ---------------------------------------------------------------------------
# PMap equality with cached hash
# ---------------------------------------------------------------------------

def test_pmap_eq_different_cached_hash():
    p1 = pmap({'a': 1})
    p2 = pmap({'b': 2})
    # Trigger hash caching
    hash(p1)
    hash(p2)
    assert p1 != p2


# ---------------------------------------------------------------------------
# PMapView
# ---------------------------------------------------------------------------

def test_pmapview_init_with_pmap():
    p = pmap({'a': 1})
    v = PMapValues(p)
    assert len(v) == 1

def test_pmapview_init_with_plain_dict():
    v = PMapValues({'a': 1, 'b': 2})
    assert len(v) == 2

def test_pmapview_init_with_non_mapping():
    with pytest.raises(TypeError):
        PMapValues(42)

def test_pmapview_setattr_raises():
    p = pmap({'a': 1})
    v = PMapValues(p)
    with pytest.raises(TypeError):
        v.something = 'value'

def test_pmapview_reversed_raises():
    p = pmap({'a': 1})
    v = PMapValues(p)
    with pytest.raises(TypeError):
        reversed(v)


# ---------------------------------------------------------------------------
# PMapValues
# ---------------------------------------------------------------------------

def test_pmapvalues_iter():
    p = pmap({'a': 1, 'b': 2})
    v = p.values()
    assert set(v) == {1, 2}

def test_pmapvalues_contains_true():
    p = pmap({'a': 1, 'b': 2})
    v = p.values()
    assert 1 in v

def test_pmapvalues_contains_false():
    p = pmap({'a': 1})
    v = p.values()
    assert 99 not in v

def test_pmapvalues_str():
    p = pmap({'a': 1})
    v = p.values()
    s = str(v)
    assert s.startswith('pmap_values(')

def test_pmapvalues_repr():
    p = pmap({'a': 1})
    v = p.values()
    r = repr(v)
    assert r.startswith('pmap_values(')

def test_pmapvalues_eq_self():
    p = pmap({'a': 1})
    v = p.values()
    assert v == v

def test_pmapvalues_eq_other_returns_false():
    p = pmap({'a': 1})
    v = p.values()
    assert not (v == p.values())

def test_pmapvalues_eq_non_self():
    p = pmap({'a': 1})
    v = p.values()
    assert v.__eq__([1]) is False


# ---------------------------------------------------------------------------
# PMapItems
# ---------------------------------------------------------------------------

def test_pmapitems_iter():
    p = pmap({'a': 1, 'b': 2})
    items = p.items()
    assert set(items) == {('a', 1), ('b', 2)}

def test_pmapitems_contains_true():
    p = pmap({'a': 1})
    items = p.items()
    assert ('a', 1) in items

def test_pmapitems_contains_false_wrong_value():
    p = pmap({'a': 1})
    items = p.items()
    assert ('a', 99) not in items

def test_pmapitems_contains_false_missing_key():
    p = pmap({'a': 1})
    items = p.items()
    assert ('b', 1) not in items

def test_pmapitems_contains_invalid_arg():
    p = pmap({'a': 1})
    items = p.items()
    assert 'not_a_tuple' not in items

def test_pmapitems_str():
    p = pmap({'a': 1})
    items = p.items()
    s = str(items)
    assert s.startswith('pmap_items(')

def test_pmapitems_repr():
    p = pmap({'a': 1})
    items = p.items()
    r = repr(items)
    assert r.startswith('pmap_items(')

def test_pmapitems_eq_self():
    p = pmap({'a': 1})
    items = p.items()
    assert items == items

def test_pmapitems_eq_same_map():
    p = pmap({'a': 1})
    items1 = p.items()
    items2 = p.items()
    assert items1 == items2

def test_pmapitems_eq_different_map():
    p1 = pmap({'a': 1})
    p2 = pmap({'a': 2})
    assert not (p1.items() == p2.items())

def test_pmapitems_eq_non_pmapitems():
    p = pmap({'a': 1})
    items = p.items()
    assert items.__eq__([('a', 1)]) is False


# ---------------------------------------------------------------------------
# PMap._Evolver
# ---------------------------------------------------------------------------

def test_evolver_init():
    p = pmap({'a': 1, 'b': 2})
    e = p.evolver()
    assert len(e) == 2

def test_evolver_getitem():
    p = pmap({'a': 1})
    e = p.evolver()
    assert e['a'] == 1

def test_evolver_setitem():
    p = pmap({'a': 1})
    e = p.evolver()
    e['b'] = 2
    assert e['b'] == 2

def test_evolver_set_new_key():
    p = pmap({'a': 1})
    e = p.evolver()
    e.set('b', 2)
    p2 = e.persistent()
    assert p2['b'] == 2
    assert p2['a'] == 1

def test_evolver_set_existing_key_same_value():
    p = pmap({'a': 1})
    e = p.evolver()
    e.set('a', 1)
    assert not e.is_dirty()

def test_evolver_set_existing_key_new_value():
    p = pmap({'a': 1})
    e = p.evolver()
    e.set('a', 99)
    p2 = e.persistent()
    assert p2['a'] == 99

def test_evolver_is_dirty_false_initially():
    p = pmap({'a': 1})
    e = p.evolver()
    assert not e.is_dirty()

def test_evolver_is_dirty_after_set():
    p = pmap({'a': 1})
    e = p.evolver()
    e.set('b', 2)
    assert e.is_dirty()

def test_evolver_persistent_clean():
    p = pmap({'a': 1})
    e = p.evolver()
    p2 = e.persistent()
    assert p2 is p

def test_evolver_persistent_dirty():
    p = pmap({'a': 1})
    e = p.evolver()
    e['b'] = 2
    p2 = e.persistent()
    assert p2['b'] == 2

def test_evolver_len():
    p = pmap({'a': 1, 'b': 2})
    e = p.evolver()
    assert len(e) == 2

def test_evolver_contains():
    p = pmap({'a': 1})
    e = p.evolver()
    assert 'a' in e
    assert 'b' not in e

def test_evolver_delitem():
    p = pmap({'a': 1, 'b': 2})
    e = p.evolver()
    del e['a']
    assert 'a' not in e

def test_evolver_remove():
    p = pmap({'a': 1, 'b': 2})
    e = p.evolver()
    e.remove('a')
    p2 = e.persistent()
    assert 'a' not in p2
    assert 'b' in p2

def test_evolver_remove_missing():
    p = pmap({'a': 1})
    e = p.evolver()
    with pytest.raises(KeyError):
        e.remove('missing')


# ---------------------------------------------------------------------------
# _turbo_mapping
# ---------------------------------------------------------------------------

def test_turbo_mapping_with_pre_size():
    p = _turbo_mapping({'a': 1, 'b': 2}, pre_size=16)
    assert p['a'] == 1
    assert p['b'] == 2

def test_turbo_mapping_zero_pre_size():
    p = _turbo_mapping({'a': 1}, pre_size=0)
    assert p['a'] == 1

def test_turbo_mapping_iterable():
    p = _turbo_mapping([('a', 1), ('b', 2)], pre_size=0)
    assert p['a'] == 1
    assert p['b'] == 2

def test_turbo_mapping_empty():
    p = _turbo_mapping({}, pre_size=0)
    assert len(p) == 0


# ---------------------------------------------------------------------------
# Large map to trigger reallocation
# ---------------------------------------------------------------------------

def test_pmap_large_insert_triggers_reallocation():
    p = pmap()
    for i in range(50):
        p = p.set(str(i), i)
    assert len(p) == 50
    for i in range(50):
        assert p[str(i)] == i


# ---------------------------------------------------------------------------
# PMap._contains edge cases (bucket collisions)
# ---------------------------------------------------------------------------

def test_pmap_contains_with_collision():
    # Two items that may share a bucket (hash collision possible)
    p = pmap({'a': 1, 'b': 2})
    assert 'a' in p
    assert 'b' in p
    assert 'c' not in p


# ---------------------------------------------------------------------------
# PMap evolver reallocation
# ---------------------------------------------------------------------------

def test_evolver_reallocate():
    # Insert many items to force reallocation
    p = pmap()
    e = p.evolver()
    for i in range(20):
        e.set(i, i * 10)
    p2 = e.persistent()
    assert len(p2) == 20
    for i in range(20):
        assert p2[i] == i * 10
