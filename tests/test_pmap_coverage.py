import pickle
import pytest
from pyrsistent._pmap import PMap, PMapView, PMapValues, PMapItems, pmap, m


# --- PMapView tests ---

def test_pmapview_init_with_pmap():
    p = pmap({'a': 1})
    view = PMapView(p)
    assert view._map is p


def test_pmapview_init_with_mapping():
    view = PMapView({'a': 1, 'b': 2})
    assert isinstance(view._map, PMap)
    assert view._map['a'] == 1


def test_pmapview_init_with_non_mapping_raises():
    with pytest.raises(TypeError):
        PMapView([1, 2, 3])


def test_pmapview_len():
    view = PMapView(pmap({'a': 1, 'b': 2}))
    assert len(view) == 2


def test_pmapview_setattr_raises():
    view = PMapView(pmap({'a': 1}))
    with pytest.raises(TypeError):
        view.foo = 'bar'


def test_pmapview_reversed_raises():
    view = PMapView(pmap({'a': 1}))
    with pytest.raises(TypeError):
        reversed(view)


# --- PMapValues tests ---

def test_pmapvalues_iter():
    p = pmap({'a': 1, 'b': 2})
    vals = PMapValues(p)
    assert set(vals) == {1, 2}


def test_pmapvalues_contains_true():
    p = pmap({'a': 1, 'b': 2})
    vals = PMapValues(p)
    assert 1 in vals


def test_pmapvalues_contains_false():
    p = pmap({'a': 1, 'b': 2})
    vals = PMapValues(p)
    assert 99 not in vals


def test_pmapvalues_str():
    p = pmap({'a': 1})
    vals = PMapValues(p)
    assert str(vals) == "pmap_values([1])"


def test_pmapvalues_repr():
    p = pmap({'a': 1})
    vals = PMapValues(p)
    assert repr(vals) == "pmap_values([1])"


def test_pmapvalues_eq_self():
    p = pmap({'a': 1})
    vals = PMapValues(p)
    assert vals == vals


def test_pmapvalues_eq_other_false():
    p = pmap({'a': 1})
    vals = PMapValues(p)
    assert not (vals == PMapValues(p))


# --- PMapItems tests ---

def test_pmapitems_iter():
    p = pmap({'a': 1, 'b': 2})
    items = PMapItems(p)
    assert set(items) == {('a', 1), ('b', 2)}


def test_pmapitems_contains_true():
    p = pmap({'a': 1})
    items = PMapItems(p)
    assert ('a', 1) in items


def test_pmapitems_contains_false_wrong_val():
    p = pmap({'a': 1})
    items = PMapItems(p)
    assert ('a', 99) not in items


def test_pmapitems_contains_invalid_arg():
    p = pmap({'a': 1})
    items = PMapItems(p)
    assert 'not_a_tuple' not in items


def test_pmapitems_contains_missing_key():
    p = pmap({'a': 1})
    items = PMapItems(p)
    assert ('z', 1) not in items


def test_pmapitems_str():
    p = pmap({'a': 1})
    items = PMapItems(p)
    assert str(items) == "pmap_items([('a', 1)])"


def test_pmapitems_repr():
    p = pmap({'a': 1})
    items = PMapItems(p)
    assert repr(items) == "pmap_items([('a', 1)])"


def test_pmapitems_eq_self():
    p = pmap({'a': 1})
    items = PMapItems(p)
    assert items == items


def test_pmapitems_eq_different_type():
    p = pmap({'a': 1})
    items = PMapItems(p)
    assert not (items == [('a', 1)])


def test_pmapitems_eq_same_map():
    p = pmap({'a': 1})
    items1 = PMapItems(p)
    items2 = PMapItems(p)
    assert items1 == items2


def test_pmapitems_eq_different_map():
    items1 = PMapItems(pmap({'a': 1}))
    items2 = PMapItems(pmap({'a': 2}))
    assert not (items1 == items2)


# --- PMap basic tests ---

def test_pmap_new():
    from pyrsistent._pvector import pvector
    buckets = pvector().extend([None, None])
    p = PMap.__new__(PMap, 0, buckets)
    assert p._size == 0


def test_pmap_getitem():
    p = pmap({'a': 1, 'b': 2})
    assert p['a'] == 1
    assert p['b'] == 2


def test_pmap_getitem_missing():
    p = pmap({'a': 1})
    with pytest.raises(KeyError):
        _ = p['z']


def test_pmap_contains_true():
    p = pmap({'a': 1})
    assert 'a' in p


def test_pmap_contains_false():
    p = pmap({'a': 1})
    assert 'z' not in p


def test_pmap_iter():
    p = pmap({'a': 1, 'b': 2})
    assert set(p) == {'a', 'b'}


def test_pmap_reversed_raises():
    p = pmap({'a': 1})
    with pytest.raises(TypeError):
        reversed(p)


def test_pmap_getattr_success():
    p = pmap({'a': 1})
    assert p.a == 1


def test_pmap_getattr_missing():
    p = pmap({'a': 1})
    with pytest.raises(AttributeError):
        _ = p.z


def test_pmap_iterkeys():
    p = pmap({'a': 1, 'b': 2})
    assert set(p.iterkeys()) == {'a', 'b'}


def test_pmap_itervalues():
    p = pmap({'a': 1, 'b': 2})
    assert set(p.itervalues()) == {1, 2}


def test_pmap_iteritems():
    p = pmap({'a': 1, 'b': 2})
    assert set(p.iteritems()) == {('a', 1), ('b', 2)}


def test_pmap_values():
    p = pmap({'a': 1})
    vals = p.values()
    assert isinstance(vals, PMapValues)


def test_pmap_keys():
    p = pmap({'a': 1, 'b': 2})
    keys = p.keys()
    assert 'a' in keys
    assert 'b' in keys


def test_pmap_items():
    p = pmap({'a': 1})
    items = p.items()
    assert isinstance(items, PMapItems)


def test_pmap_len():
    p = pmap({'a': 1, 'b': 2})
    assert len(p) == 2


def test_pmap_repr():
    p = pmap({'a': 1})
    assert repr(p) == "pmap({'a': 1})"


def test_pmap_str():
    p = pmap({'a': 1})
    assert str(p) == "pmap({'a': 1})"


def test_pmap_eq_self():
    p = pmap({'a': 1})
    assert p == p


def test_pmap_eq_pmap():
    p1 = pmap({'a': 1})
    p2 = pmap({'a': 1})
    assert p1 == p2


def test_pmap_eq_dict():
    p = pmap({'a': 1})
    assert p == {'a': 1}


def test_pmap_eq_different_len():
    p1 = pmap({'a': 1})
    p2 = pmap({'a': 1, 'b': 2})
    assert not (p1 == p2)


def test_pmap_eq_non_mapping():
    p = pmap({'a': 1})
    assert not (p == 42)


def test_pmap_eq_other_mapping():
    from collections import OrderedDict
    p = pmap({'a': 1})
    assert p == OrderedDict({'a': 1})


def test_pmap_lt_raises():
    p1 = pmap({'a': 1})
    p2 = pmap({'a': 1})
    with pytest.raises(TypeError):
        _ = p1 < p2


def test_pmap_hash():
    p = pmap({'a': 1, 'b': 2})
    h = hash(p)
    assert isinstance(h, int)
    # Second call uses cached hash
    assert hash(p) == h


def test_pmap_set():
    p = pmap({'a': 1})
    p2 = p.set('b', 2)
    assert p2['b'] == 2
    assert 'b' not in p


def test_pmap_remove():
    p = pmap({'a': 1, 'b': 2})
    p2 = p.remove('a')
    assert 'a' not in p2
    assert 'a' in p


def test_pmap_discard_existing():
    p = pmap({'a': 1, 'b': 2})
    p2 = p.discard('a')
    assert 'a' not in p2


def test_pmap_discard_missing():
    p = pmap({'a': 1})
    p2 = p.discard('z')
    assert p2 is p


def test_pmap_update():
    p = pmap({'a': 1})
    p2 = p.update({'b': 2})
    assert p2 == {'a': 1, 'b': 2}


def test_pmap_update_with():
    from operator import add
    p = pmap({'a': 1})
    p2 = p.update_with(add, {'a': 2})
    assert p2['a'] == 3


def test_pmap_add():
    p1 = pmap({'a': 1})
    p2 = pmap({'b': 2})
    p3 = p1 + p2
    assert p3 == {'a': 1, 'b': 2}


def test_pmap_reduce_pickle():
    p = pmap({'a': 1, 'b': 2})
    p2 = pickle.loads(pickle.dumps(p))
    assert p2 == p


def test_pmap_transform():
    p = pmap({'a': 1})
    p2 = p.transform(['a'], lambda x: x + 10)
    assert p2['a'] == 11


def test_pmap_copy():
    p = pmap({'a': 1})
    assert p.copy() is p


# --- Evolver tests ---

def test_evolver_init():
    p = pmap({'a': 1})
    e = p.evolver()
    assert len(e) == 1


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
    assert p2 == {'a': 1, 'b': 2}


def test_evolver_set_existing_key():
    p = pmap({'a': 1})
    e = p.evolver()
    e.set('a', 99)
    p2 = e.persistent()
    assert p2['a'] == 99


def test_evolver_set_same_value():
    p = pmap({'a': 1})
    e = p.evolver()
    # Setting same value by identity should not modify bucket
    val = [1, 2]
    p2 = pmap({'a': val})
    e2 = p2.evolver()
    e2.set('a', val)
    assert e2.persistent()['a'] is val


def test_evolver_is_dirty_false():
    p = pmap({'a': 1})
    e = p.evolver()
    assert not e.is_dirty()


def test_evolver_is_dirty_true():
    p = pmap({'a': 1})
    e = p.evolver()
    e.set('b', 2)
    assert e.is_dirty()


def test_evolver_persistent():
    p = pmap({'a': 1})
    e = p.evolver()
    e['b'] = 2
    p2 = e.persistent()
    assert p2 == {'a': 1, 'b': 2}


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
    assert 'a' not in e.persistent()


def test_evolver_remove():
    p = pmap({'a': 1, 'b': 2})
    e = p.evolver()
    e.remove('a')
    assert 'a' not in e.persistent()


def test_evolver_remove_missing_raises():
    p = pmap({'a': 1})
    e = p.evolver()
    with pytest.raises(KeyError):
        e.remove('z')


def test_evolver_reallocate():
    # Create a large map to trigger reallocation
    data = {str(i): i for i in range(100)}
    p = pmap(data)
    assert len(p) == 100
    for i in range(100):
        assert p[str(i)] == i


# --- pmap factory function tests ---

def test_pmap_empty():
    p = pmap()
    assert len(p) == 0


def test_pmap_returns_empty_singleton():
    p1 = pmap()
    p2 = pmap()
    assert p1 is p2


def test_pmap_with_initial():
    p = pmap({'a': 1, 'b': 2})
    assert p == {'a': 1, 'b': 2}


def test_pmap_with_pre_size():
    p = pmap({'a': 1}, pre_size=10)
    assert p['a'] == 1


def test_pmap_with_iterable():
    p = pmap([('a', 1), ('b', 2)])
    assert p == {'a': 1, 'b': 2}


def test_pmap_size_exception_fallback():
    class NoLen:
        def __iter__(self):
            return iter([('a', 1)])
        def items(self):
            return [('a', 1)]
    # This exercises the except branch in _turbo_mapping
    from pyrsistent._pmap import _turbo_mapping
    p = _turbo_mapping(NoLen(), 0)
    assert p['a'] == 1


# --- m factory function tests ---

def test_m_empty():
    p = m()
    assert len(p) == 0


def test_m_with_kwargs():
    p = m(a=1, b=2)
    assert p == {'a': 1, 'b': 2}


# --- get_bucket tests ---

def test_get_bucket():
    p = pmap({'a': 1})
    index, bucket = PMap._get_bucket(p._buckets, 'a')
    assert bucket is not None
    assert any(k == 'a' for k, _ in bucket)


# --- _Evolver._reallocate tests ---

def test_evolver_reallocate_via_overflow():
    # Empty pmap has 8 buckets. Adding 12 items via evolver and then a 13th
    # triggers _reallocate (condition: 8 < 0.67 * 12 = 8.04).
    # Keys 0 and 16 both hash to index 0 in the new 16-bucket map, exercising
    # the collision branch (line 449) during reallocation.
    e = pmap().evolver()
    keys = list(range(11)) + [16]  # 12 items: 0-10 and 16
    for k in keys:
        e[k] = k
    # Adding key 12 triggers reallocation of the 8-bucket evolver -> 16 buckets
    e[12] = 12
    result = e.persistent()
    assert len(result) == 13
    for k in keys:
        assert result[k] == k
    assert result[12] == 12


def test_evolver_reallocate_preserves_all_entries():
    # Verify that after reallocation, all entries are accessible and correct.
    e = pmap().evolver()
    for k in range(20):
        e[k] = k * 2
    result = e.persistent()
    assert len(result) == 20
    for k in range(20):
        assert result[k] == k * 2


def test_evolver_reallocate_no_collision_branch():
    # With keys 0-12 (13 items) in an 8-bucket evolver, adding key 13 triggers
    # reallocation into 16 buckets where 0-12 all hash to distinct indices,
    # exercising the no-collision branch (line 451) exclusively.
    e = pmap().evolver()
    for k in range(13):
        e[k] = k
    e[13] = 13
    result = e.persistent()
    assert len(result) == 14
    for k in range(14):
        assert result[k] == k


def test_evolver_set_reallocation_with_existing_bucket():
    # Trigger lines 425-426: reallocation_required=True when bucket exists
    # but key not found. Use pre_size=2 and 4 even-keyed items so all land
    # in the same bucket (hash(even) % 2 == 0). With 2 buckets and _size=4,
    # reallocation_required = 2 < 0.67*4=2.68 is True. Adding key 8 (also
    # even) hits the non-empty bucket and triggers reallocation recursion.
    p = pmap({0: 'a', 2: 'b', 4: 'c', 6: 'd'}, pre_size=2)
    e = p.evolver()
    e.set(8, 'e')
    result = e.persistent()
    assert result[8] == 'e'
    assert len(result) == 5


def test_evolver_set_reallocation_with_empty_bucket():
    # Trigger lines 434-435: reallocation_required=True when bucket is None.
    # With pre_size=2 and 4 even-keyed items, bucket 1 (odd indices) is empty.
    # _size=4, len(buckets)=2, so reallocation_required = 2 < 2.68 is True.
    # Adding key 1 (odd) hits the empty bucket and triggers reallocation.
    p = pmap({0: 'a', 2: 'b', 4: 'c', 6: 'd'}, pre_size=2)
    e = p.evolver()
    e.set(1, 'odd')
    result = e.persistent()
    assert result[1] == 'odd'
    assert len(result) == 5
