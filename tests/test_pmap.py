import pickle
import pytest
from pyrsistent import pmap, m, PMap
from pyrsistent._pmap import PMapView, PMapValues, PMapItems


# --- PMapView tests ---

class TestPMapViewInit:
    def test_init_with_pmap(self):
        pm = m(a=1, b=2)
        view = PMapValues(pm)
        assert len(view) == 2

    def test_init_with_dict_converts_to_pmap(self):
        view = PMapValues({"x": 10, "y": 20})
        assert len(view) == 2

    def test_init_with_non_mapping_raises_type_error(self):
        with pytest.raises(TypeError, match="PViewMap requires a Mapping object"):
            PMapValues(42)

    def test_init_with_non_mapping_list_raises_type_error(self):
        with pytest.raises(TypeError, match="PViewMap requires a Mapping object"):
            PMapValues([1, 2, 3])


class TestPMapViewLen:
    def test_len_empty(self):
        pm = pmap()
        view = PMapValues(pm)
        assert len(view) == 0

    def test_len_nonempty(self):
        pm = m(a=1, b=2, c=3)
        view = PMapValues(pm)
        assert len(view) == 3


class TestPMapViewSetattr:
    def test_setattr_raises_type_error(self):
        pm = m(a=1)
        view = PMapValues(pm)
        with pytest.raises(TypeError, match="is immutable"):
            view.foo = "bar"


class TestPMapViewReversed:
    def test_reversed_raises_type_error(self):
        pm = m(a=1)
        view = PMapValues(pm)
        with pytest.raises(TypeError, match="Persistent maps are not reversible"):
            reversed(view)


# --- PMapValues tests ---

class TestPMapValuesIter:
    def test_iter_values(self):
        pm = m(a=1, b=2)
        vals = PMapValues(pm)
        assert sorted(vals) == [1, 2]


class TestPMapValuesContains:
    def test_contains_present(self):
        pm = m(a=1, b=2)
        vals = PMapValues(pm)
        assert 1 in vals

    def test_contains_absent(self):
        pm = m(a=1, b=2)
        vals = PMapValues(pm)
        assert 99 not in vals


class TestPMapValuesStr:
    def test_str_empty(self):
        vals = PMapValues(pmap())
        assert str(vals) == "pmap_values([])"

    def test_str_nonempty(self):
        vals = PMapValues(m(a=1))
        assert str(vals) == "pmap_values([1])"


class TestPMapValuesRepr:
    def test_repr_empty(self):
        vals = PMapValues(pmap())
        assert repr(vals) == "pmap_values([])"

    def test_repr_nonempty(self):
        vals = PMapValues(m(a=1))
        assert repr(vals) == "pmap_values([1])"


class TestPMapValuesEq:
    def test_eq_same_object(self):
        vals = PMapValues(m(a=1))
        assert vals == vals

    def test_eq_different_object(self):
        vals1 = PMapValues(m(a=1))
        vals2 = PMapValues(m(a=1))
        assert not (vals1 == vals2)


# --- PMapItems tests ---

class TestPMapItemsIter:
    def test_iter_items(self):
        pm = m(a=1, b=2)
        items = PMapItems(pm)
        result = sorted(items)
        assert result == [('a', 1), ('b', 2)]


class TestPMapItemsContains:
    def test_contains_present(self):
        pm = m(a=1, b=2)
        items = PMapItems(pm)
        assert ('a', 1) in items

    def test_contains_absent_key(self):
        pm = m(a=1, b=2)
        items = PMapItems(pm)
        assert ('z', 1) not in items

    def test_contains_wrong_value(self):
        pm = m(a=1, b=2)
        items = PMapItems(pm)
        assert ('a', 99) not in items

    def test_contains_non_tuple(self):
        pm = m(a=1, b=2)
        items = PMapItems(pm)
        assert "not_a_tuple" not in items

    def test_contains_single_element(self):
        pm = m(a=1)
        items = PMapItems(pm)
        assert (42,) not in items


class TestPMapItemsStr:
    def test_str(self):
        pm = m(a=1)
        items = PMapItems(pm)
        assert str(items) == "pmap_items([('a', 1)])"


class TestPMapItemsRepr:
    def test_repr(self):
        pm = m(a=1)
        items = PMapItems(pm)
        assert repr(items) == "pmap_items([('a', 1)])"


class TestPMapItemsEq:
    def test_eq_same_object(self):
        items = PMapItems(m(a=1))
        assert items == items

    def test_eq_same_map(self):
        pm = m(a=1, b=2)
        items1 = PMapItems(pm)
        items2 = PMapItems(pm)
        assert items1 == items2

    def test_eq_different_type(self):
        items = PMapItems(m(a=1))
        assert not (items == "something")

    def test_eq_different_map(self):
        items1 = PMapItems(m(a=1))
        items2 = PMapItems(m(a=2))
        assert not (items1 == items2)


# --- PMap tests ---

class TestPMapNew:
    def test_new_creates_pmap(self):
        pm = pmap({"a": 1})
        assert isinstance(pm, PMap)

    def test_new_empty(self):
        pm = pmap()
        assert len(pm) == 0


class TestPMapGetBucket:
    def test_get_bucket_returns_index_and_bucket(self):
        pm = pmap({"a": 1, "b": 2})
        index, bucket = PMap._get_bucket(pm._buckets, "a")
        assert isinstance(index, int)


class TestPMapGetitem:
    def test_getitem_existing_key(self):
        pm = m(a=1, b=2)
        assert pm['a'] == 1

    def test_getitem_missing_key_raises(self):
        pm = m(a=1)
        with pytest.raises(KeyError):
            pm['z']

    def test_getitem_static(self):
        pm = m(x=42)
        assert PMap._getitem(pm._buckets, 'x') == 42

    def test_getitem_static_missing(self):
        pm = m(x=42)
        with pytest.raises(KeyError):
            PMap._getitem(pm._buckets, 'missing')


class TestPMapContains:
    def test_contains_present(self):
        pm = m(a=1, b=2)
        assert 'a' in pm

    def test_contains_absent(self):
        pm = m(a=1, b=2)
        assert 'z' not in pm

    def test_contains_empty(self):
        pm = pmap()
        assert 'a' not in pm


class TestPMapIter:
    def test_iter_keys(self):
        pm = m(a=1, b=2, c=3)
        assert sorted(pm) == ['a', 'b', 'c']


class TestPMapReversed:
    def test_reversed_raises(self):
        pm = m(a=1)
        with pytest.raises(TypeError, match="Persistent maps are not reversible"):
            reversed(pm)


class TestPMapGetattr:
    def test_getattr_existing(self):
        pm = m(foo=42)
        assert pm.foo == 42

    def test_getattr_missing_raises_attribute_error(self):
        pm = m(a=1)
        with pytest.raises(AttributeError, match="PMap has no attribute 'missing'"):
            pm.missing


class TestPMapIterkeys:
    def test_iterkeys(self):
        pm = m(a=1, b=2)
        assert sorted(pm.iterkeys()) == ['a', 'b']


class TestPMapItervalues:
    def test_itervalues(self):
        pm = m(a=1, b=2)
        assert sorted(pm.itervalues()) == [1, 2]


class TestPMapIteritems:
    def test_iteritems(self):
        pm = m(a=1, b=2)
        assert sorted(pm.iteritems()) == [('a', 1), ('b', 2)]

    def test_iteritems_empty(self):
        pm = pmap()
        assert list(pm.iteritems()) == []


class TestPMapValues:
    def test_values_returns_pmap_values(self):
        pm = m(a=1, b=2)
        vals = pm.values()
        assert isinstance(vals, PMapValues)
        assert sorted(vals) == [1, 2]


class TestPMapKeys:
    def test_keys_returns_pset(self):
        pm = m(a=1, b=2)
        keys = pm.keys()
        assert sorted(keys) == ['a', 'b']


class TestPMapItemsMethod:
    def test_items_returns_pmap_items(self):
        pm = m(a=1, b=2)
        items = pm.items()
        assert isinstance(items, PMapItems)
        assert sorted(items) == [('a', 1), ('b', 2)]


class TestPMapLen:
    def test_len_empty(self):
        assert len(pmap()) == 0

    def test_len_nonempty(self):
        assert len(m(a=1, b=2)) == 2


class TestPMapRepr:
    def test_repr(self):
        pm = m(a=1)
        r = repr(pm)
        assert r.startswith("pmap(")
        assert "'a': 1" in r


class TestPMapEq:
    def test_eq_same_object(self):
        pm = m(a=1)
        assert pm == pm

    def test_eq_same_content(self):
        pm1 = m(a=1, b=2)
        pm2 = m(a=1, b=2)
        assert pm1 == pm2

    def test_eq_different_content(self):
        pm1 = m(a=1)
        pm2 = m(a=2)
        assert not (pm1 == pm2)

    def test_eq_different_len(self):
        pm1 = m(a=1)
        pm2 = m(a=1, b=2)
        assert pm1 != pm2

    def test_eq_with_dict(self):
        pm = m(a=1, b=2)
        assert pm == {'a': 1, 'b': 2}

    def test_eq_with_non_mapping(self):
        pm = m(a=1)
        result = pm.__eq__(42)
        assert result is NotImplemented

    def test_eq_with_other_mapping(self):
        from collections import OrderedDict
        pm = m(a=1, b=2)
        od = OrderedDict([('a', 1), ('b', 2)])
        assert pm == od

    def test_eq_cached_hash_differs(self):
        pm1 = m(a=1)
        pm2 = m(b=2)
        hash(pm1)
        hash(pm2)
        assert pm1 != pm2


class TestPMapLt:
    def test_lt_raises(self):
        pm = m(a=1)
        with pytest.raises(TypeError, match="PMaps are not orderable"):
            pm < m(b=2)


class TestPMapStr:
    def test_str(self):
        pm = m(a=1)
        assert str(pm) == repr(pm)


class TestPMapHash:
    def test_hash_consistent(self):
        pm = m(a=1, b=2)
        h1 = hash(pm)
        h2 = hash(pm)
        assert h1 == h2

    def test_hash_equal_maps_same_hash(self):
        pm1 = m(a=1, b=2)
        pm2 = m(a=1, b=2)
        assert hash(pm1) == hash(pm2)


class TestPMapSet:
    def test_set_new_key(self):
        pm = m(a=1)
        pm2 = pm.set('b', 2)
        assert pm2 == {'a': 1, 'b': 2}

    def test_set_existing_key(self):
        pm = m(a=1)
        pm2 = pm.set('a', 99)
        assert pm2 == {'a': 99}


class TestPMapRemove:
    def test_remove_existing(self):
        pm = m(a=1, b=2)
        pm2 = pm.remove('a')
        assert pm2 == {'b': 2}

    def test_remove_missing_raises(self):
        pm = m(a=1)
        with pytest.raises(KeyError):
            pm.remove('z')


class TestPMapDiscard:
    def test_discard_existing(self):
        pm = m(a=1, b=2)
        pm2 = pm.discard('a')
        assert pm2 == {'b': 2}

    def test_discard_missing_returns_self(self):
        pm = m(a=1, b=2)
        pm2 = pm.discard('z')
        assert pm2 is pm


class TestPMapUpdate:
    def test_update_with_pmap(self):
        pm = m(a=1, b=2)
        pm2 = pm.update(m(a=10, c=3))
        assert pm2 == {'a': 10, 'b': 2, 'c': 3}

    def test_update_with_dict(self):
        pm = m(a=1)
        pm2 = pm.update({'b': 2})
        assert pm2 == {'a': 1, 'b': 2}


class TestPMapUpdateWith:
    def test_update_with_fn(self):
        from operator import add
        pm = m(a=1, b=2)
        pm2 = pm.update_with(add, m(a=10))
        assert pm2 == {'a': 11, 'b': 2}

    def test_update_with_keep_left(self):
        pm = m(a=1)
        pm2 = pm.update_with(lambda l, r: l, m(a=2), {'a': 3})
        assert pm2['a'] == 1

    def test_update_with_new_key(self):
        pm = m(a=1)
        pm2 = pm.update_with(lambda l, r: r, {'b': 2})
        assert pm2 == {'a': 1, 'b': 2}


class TestPMapAdd:
    def test_add(self):
        pm = m(a=1) + m(b=2)
        assert pm == {'a': 1, 'b': 2}

    def test_or(self):
        pm = m(a=1) | m(b=2)
        assert pm == {'a': 1, 'b': 2}


class TestPMapReduce:
    def test_pickle_roundtrip(self):
        pm = m(a=1, b=2)
        data = pickle.dumps(pm)
        pm2 = pickle.loads(data)
        assert pm == pm2


class TestPMapTransform:
    def test_transform_simple(self):
        pm = m(a=1, b=2)
        pm2 = pm.transform(['a'], lambda x: x + 10)
        assert pm2 == {'a': 11, 'b': 2}


class TestPMapCopy:
    def test_copy_returns_self(self):
        pm = m(a=1, b=2)
        assert pm.copy() is pm


# --- PMap._Evolver tests ---

class TestPMapEvolver:
    def test_evolver_getitem(self):
        pm = m(a=1, b=2)
        e = pm.evolver()
        assert e['a'] == 1

    def test_evolver_setitem(self):
        pm = m(a=1)
        e = pm.evolver()
        e['b'] = 2
        assert e['b'] == 2

    def test_evolver_set_new_key(self):
        pm = m(a=1)
        e = pm.evolver()
        e.set('c', 3)
        assert e['c'] == 3

    def test_evolver_set_replace_same_val(self):
        pm = m(a=1)
        e = pm.evolver()
        result = e.set('a', 1)
        assert result is e

    def test_evolver_set_replace_different_val(self):
        pm = m(a=1)
        e = pm.evolver()
        e.set('a', 99)
        assert e['a'] == 99

    def test_evolver_len(self):
        pm = m(a=1, b=2)
        e = pm.evolver()
        assert len(e) == 2
        e['c'] = 3
        assert len(e) == 3

    def test_evolver_contains(self):
        pm = m(a=1)
        e = pm.evolver()
        assert 'a' in e
        assert 'z' not in e

    def test_evolver_delitem(self):
        pm = m(a=1, b=2)
        e = pm.evolver()
        del e['a']
        assert 'a' not in e
        assert len(e) == 1

    def test_evolver_remove(self):
        pm = m(a=1, b=2)
        e = pm.evolver()
        e.remove('a')
        pm2 = e.persistent()
        assert pm2 == {'b': 2}

    def test_evolver_remove_missing_raises(self):
        pm = m(a=1)
        e = pm.evolver()
        with pytest.raises(KeyError):
            e.remove('z')

    def test_evolver_is_dirty(self):
        pm = m(a=1)
        e = pm.evolver()
        assert not e.is_dirty()
        e['b'] = 2
        assert e.is_dirty()

    def test_evolver_persistent_not_dirty_returns_original(self):
        pm = m(a=1)
        e = pm.evolver()
        assert e.persistent() is pm

    def test_evolver_persistent_dirty_returns_new(self):
        pm = m(a=1)
        e = pm.evolver()
        e['b'] = 2
        pm2 = e.persistent()
        assert pm2 is not pm
        assert pm2 == {'a': 1, 'b': 2}

    def test_evolver_reallocation(self):
        pm = pmap()
        e = pm.evolver()
        for i in range(100):
            e.set(str(i), i)
        pm2 = e.persistent()
        assert len(pm2) == 100
        for i in range(100):
            assert pm2[str(i)] == i

    def test_evolver_remove_from_empty_bucket_raises(self):
        pm = pmap()
        e = pm.evolver()
        with pytest.raises(KeyError):
            e.remove('nonexistent')


# --- pmap factory tests ---

class TestPmapFactory:
    def test_pmap_empty(self):
        pm = pmap()
        assert len(pm) == 0

    def test_pmap_from_dict(self):
        pm = pmap({'a': 1, 'b': 2})
        assert pm == {'a': 1, 'b': 2}

    def test_pmap_with_pre_size(self):
        pm = pmap({'a': 1}, pre_size=100)
        assert pm == {'a': 1}

    def test_pmap_from_list_of_tuples(self):
        pm = pmap([('a', 1), ('b', 2)])
        assert pm == {'a': 1, 'b': 2}


class TestMFactory:
    def test_m_kwargs(self):
        pm = m(x=10, y=20)
        assert pm == {'x': 10, 'y': 20}

    def test_m_empty(self):
        pm = m()
        assert len(pm) == 0
