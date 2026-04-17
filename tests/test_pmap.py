"""Tests for pyrsistent._pmap module."""
import pickle
import pytest
from collections.abc import Mapping

from pyrsistent import pmap, m, PMap, freeze


class TestPMapView:
    """Tests for PMapView, PMapValues, and PMapItems classes."""

    def test_pmapview_init_with_pmap(self):
        pm = m(a=1, b=2)
        values = pm.values()
        assert len(values) == 2

    def test_pmapview_init_with_regular_mapping(self):
        from pyrsistent._pmap import PMapValues
        regular_dict = {'a': 1, 'b': 2}
        values = PMapValues(regular_dict)
        assert len(values) == 2

    def test_pmapview_init_with_non_mapping_raises_typeerror(self):
        from pyrsistent._pmap import PMapValues
        with pytest.raises(TypeError, match="PViewMap requires a Mapping object"):
            PMapValues([1, 2, 3])

    def test_pmapview_len(self):
        pm = m(a=1, b=2, c=3)
        assert len(pm.values()) == 3
        assert len(pm.items()) == 3

    def test_pmapview_setattr_raises_typeerror(self):
        pm = m(a=1)
        values = pm.values()
        with pytest.raises(TypeError, match="is immutable"):
            values._map = pm

    def test_pmapview_reversed_raises_typeerror(self):
        pm = m(a=1)
        values = pm.values()
        with pytest.raises(TypeError, match="Persistent maps are not reversible"):
            reversed(values)


class TestPMapValues:
    """Tests for PMapValues class."""

    def test_iter(self):
        pm = m(a=1, b=2)
        values = list(pm.values())
        assert sorted(values) == [1, 2]

    def test_contains_true(self):
        pm = m(a=1, b=2)
        values = pm.values()
        assert 1 in values
        assert 2 in values

    def test_contains_false(self):
        pm = m(a=1, b=2)
        values = pm.values()
        assert 3 not in values

    def test_str(self):
        pm = m(a=1)
        values = pm.values()
        result = str(values)
        assert result.startswith("pmap_values(")
        assert result.endswith(")")

    def test_repr(self):
        pm = m(a=1)
        values = pm.values()
        result = repr(values)
        assert result.startswith("pmap_values(")
        assert result.endswith(")")

    def test_eq_same_object(self):
        pm = m(a=1)
        values = pm.values()
        assert values == values

    def test_eq_different_object_returns_false(self):
        pm1 = m(a=1)
        pm2 = m(a=1)
        values1 = pm1.values()
        values2 = pm2.values()
        assert not (values1 == values2)


class TestPMapItems:
    """Tests for PMapItems class."""

    def test_iter(self):
        pm = m(a=1, b=2)
        items = list(pm.items())
        assert len(items) == 2
        assert ('a', 1) in items
        assert ('b', 2) in items

    def test_contains_true(self):
        pm = m(a=1, b=2)
        items = pm.items()
        assert ('a', 1) in items
        assert ('b', 2) in items

    def test_contains_false_key_not_present(self):
        pm = m(a=1)
        items = pm.items()
        assert ('c', 1) not in items

    def test_contains_false_value_mismatch(self):
        pm = m(a=1)
        items = pm.items()
        assert ('a', 2) not in items

    def test_contains_false_invalid_tuple(self):
        pm = m(a=1)
        items = pm.items()
        assert 'a' not in items
        assert (1, 2, 3) not in items

    def test_str(self):
        pm = m(a=1)
        items = pm.items()
        result = str(items)
        assert result.startswith("pmap_items(")
        assert result.endswith(")")

    def test_repr(self):
        pm = m(a=1)
        items = pm.items()
        result = repr(items)
        assert result.startswith("pmap_items(")
        assert result.endswith(")")

    def test_eq_same_object(self):
        pm = m(a=1)
        items = pm.items()
        assert items == items

    def test_eq_different_type_returns_false(self):
        pm = m(a=1)
        items = pm.items()
        assert not (items == "not an items view")

    def test_eq_same_pmap_different_items_views(self):
        pm = m(a=1, b=2)
        items1 = pm.items()
        items2 = pm.items()
        assert items1 == items2


class TestPMap:
    """Tests for PMap class."""

    def test_new(self):
        pm = pmap({'a': 1, 'b': 2})
        assert len(pm) == 2

    def test_getitem(self):
        pm = m(a=1, b=2)
        assert pm['a'] == 1
        assert pm['b'] == 2

    def test_getitem_keyerror(self):
        pm = m(a=1)
        with pytest.raises(KeyError):
            pm['nonexistent']

    def test_contains_true(self):
        pm = m(a=1, b=2)
        assert 'a' in pm
        assert 'b' in pm

    def test_contains_false(self):
        pm = m(a=1)
        assert 'c' not in pm

    def test_iter(self):
        pm = m(a=1, b=2)
        keys = list(pm)
        assert sorted(keys) == ['a', 'b']

    def test_reversed_raises_typeerror(self):
        pm = m(a=1)
        with pytest.raises(TypeError, match="Persistent maps are not reversible"):
            reversed(pm)

    def test_getattr_existing(self):
        pm = m(a=1, b=2)
        assert pm.a == 1
        assert pm.b == 2

    def test_getattr_nonexistent_raises_attributeerror(self):
        pm = m(a=1)
        with pytest.raises(AttributeError, match="has no attribute 'nonexistent'"):
            pm.nonexistent

    def test_iterkeys(self):
        pm = m(a=1, b=2)
        keys = list(pm.iterkeys())
        assert sorted(keys) == ['a', 'b']

    def test_itervalues(self):
        pm = m(a=1, b=2)
        values = list(pm.itervalues())
        assert sorted(values) == [1, 2]

    def test_iteritems(self):
        pm = m(a=1, b=2)
        items = list(pm.iteritems())
        assert len(items) == 2
        assert ('a', 1) in items
        assert ('b', 2) in items

    def test_values(self):
        pm = m(a=1, b=2)
        values = pm.values()
        assert 1 in values
        assert 2 in values

    def test_keys(self):
        pm = m(a=1, b=2)
        keys = pm.keys()
        assert 'a' in keys
        assert 'b' in keys

    def test_items(self):
        pm = m(a=1, b=2)
        items = pm.items()
        assert ('a', 1) in items
        assert ('b', 2) in items

    def test_len(self):
        assert len(m()) == 0
        assert len(m(a=1)) == 1
        assert len(m(a=1, b=2, c=3)) == 3

    def test_repr(self):
        pm = m(a=1)
        result = repr(pm)
        assert result.startswith('pmap(')
        assert result.endswith(')')

    def test_str(self):
        pm = m(a=1)
        result = str(pm)
        assert result.startswith('pmap(')
        assert result.endswith(')')

    def test_eq_same_object(self):
        pm = m(a=1)
        assert pm == pm

    def test_eq_same_pmap(self):
        pm1 = m(a=1, b=2)
        pm2 = m(a=1, b=2)
        assert pm1 == pm2

    def test_eq_different_pmap(self):
        pm1 = m(a=1)
        pm2 = m(a=2)
        assert not (pm1 == pm2)

    def test_eq_different_length(self):
        pm1 = m(a=1)
        pm2 = m(a=1, b=2)
        assert not (pm1 == pm2)

    def test_eq_with_dict(self):
        pm = m(a=1, b=2)
        assert pm == {'a': 1, 'b': 2}

    def test_eq_with_other_mapping(self):
        from collections import OrderedDict
        pm = m(a=1, b=2)
        od = OrderedDict([('a', 1), ('b', 2)])
        assert pm == od

    def test_eq_non_mapping_returns_notimplemented(self):
        pm = m(a=1)
        result = pm.__eq__("not a mapping")
        assert result is NotImplemented

    def test_eq_cached_hash_mismatch(self):
        pm1 = m(a=1)
        pm2 = m(b=2)
        hash(pm1)
        hash(pm2)
        assert not (pm1 == pm2)

    def test_lt_raises_typeerror(self):
        pm1 = m(a=1)
        pm2 = m(a=2)
        with pytest.raises(TypeError, match="PMaps are not orderable"):
            pm1 < pm2

    def test_hash(self):
        pm = m(a=1, b=2)
        h = hash(pm)
        assert isinstance(h, int)
        assert hash(pm) == h

    def test_hash_cached(self):
        pm = m(a=1)
        h1 = hash(pm)
        h2 = hash(pm)
        assert h1 == h2

    def test_set(self):
        pm1 = m(a=1)
        pm2 = pm1.set('b', 2)
        assert pm1 == {'a': 1}
        assert pm2 == {'a': 1, 'b': 2}

    def test_set_update_existing_key(self):
        pm1 = m(a=1)
        pm2 = pm1.set('a', 2)
        assert pm1 == {'a': 1}
        assert pm2 == {'a': 2}

    def test_remove(self):
        pm1 = m(a=1, b=2)
        pm2 = pm1.remove('a')
        assert pm1 == {'a': 1, 'b': 2}
        assert pm2 == {'b': 2}

    def test_remove_keyerror(self):
        pm = m(a=1)
        with pytest.raises(KeyError):
            pm.remove('nonexistent')

    def test_discard_existing_key(self):
        pm1 = m(a=1, b=2)
        pm2 = pm1.discard('a')
        assert pm2 == {'b': 2}

    def test_discard_nonexistent_key(self):
        pm = m(a=1)
        pm2 = pm.discard('nonexistent')
        assert pm is pm2

    def test_update(self):
        pm1 = m(a=1)
        pm2 = pm1.update({'b': 2}, {'c': 3})
        assert pm2 == {'a': 1, 'b': 2, 'c': 3}

    def test_update_overwrites_rightmost(self):
        pm1 = m(a=1)
        pm2 = pm1.update({'a': 2}, {'a': 3})
        assert pm2 == {'a': 3}

    def test_update_with(self):
        from operator import add
        pm1 = m(a=1, b=2)
        pm2 = pm1.update_with(add, {'a': 10})
        assert pm2 == {'a': 11, 'b': 2}

    def test_update_with_new_key(self):
        from operator import add
        pm1 = m(a=1)
        pm2 = pm1.update_with(add, {'b': 2})
        assert pm2 == {'a': 1, 'b': 2}

    def test_add(self):
        pm1 = m(a=1)
        pm2 = pm1 + {'b': 2}
        assert pm2 == {'a': 1, 'b': 2}

    def test_reduce_pickle(self):
        pm = m(a=1, b=2)
        pickled = pickle.dumps(pm)
        unpickled = pickle.loads(pickled)
        assert pm == unpickled

    def test_transform(self):
        pm = freeze({'a': {'b': 1}})
        pm2 = pm.transform(['a', 'b'], lambda x: x + 1)
        assert pm2.a.b == 2

    def test_copy(self):
        pm = m(a=1, b=2)
        pm_copy = pm.copy()
        assert pm is pm_copy


class TestPMapEvolver:
    """Tests for PMap._Evolver class."""

    def test_evolver_init(self):
        pm = m(a=1)
        e = pm.evolver()
        assert len(e) == 1

    def test_evolver_getitem(self):
        pm = m(a=1, b=2)
        e = pm.evolver()
        assert e['a'] == 1
        assert e['b'] == 2

    def test_evolver_setitem(self):
        pm = m(a=1)
        e = pm.evolver()
        e['b'] = 2
        assert e['b'] == 2

    def test_evolver_set(self):
        pm = m(a=1)
        e = pm.evolver()
        e.set('b', 2)
        assert e['b'] == 2

    def test_evolver_set_update_existing(self):
        pm = m(a=1)
        e = pm.evolver()
        e.set('a', 2)
        assert e['a'] == 2

    def test_evolver_set_same_value(self):
        pm = m(a=1)
        e = pm.evolver()
        result = e.set('a', 1)
        assert result is e

    def test_evolver_is_dirty(self):
        pm = m(a=1)
        e = pm.evolver()
        assert not e.is_dirty()
        e['b'] = 2
        assert e.is_dirty()

    def test_evolver_persistent(self):
        pm = m(a=1)
        e = pm.evolver()
        e['b'] = 2
        pm2 = e.persistent()
        assert pm2 == {'a': 1, 'b': 2}

    def test_evolver_persistent_not_dirty(self):
        pm = m(a=1)
        e = pm.evolver()
        pm2 = e.persistent()
        assert pm is pm2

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
        assert 'b' not in e

    def test_evolver_delitem(self):
        pm = m(a=1, b=2)
        e = pm.evolver()
        del e['a']
        assert 'a' not in e

    def test_evolver_remove(self):
        pm = m(a=1, b=2)
        e = pm.evolver()
        e.remove('a')
        assert 'a' not in e
        assert len(e) == 1

    def test_evolver_remove_keyerror(self):
        pm = m(a=1)
        e = pm.evolver()
        with pytest.raises(KeyError):
            e.remove('nonexistent')

    def test_evolver_reallocation(self):
        pm = pmap({})
        e = pm.evolver()
        for i in range(100):
            e[f'key{i}'] = i
        pm2 = e.persistent()
        assert len(pm2) == 100
        for i in range(100):
            assert pm2[f'key{i}'] == i


class TestTurboMappingAndFactories:
    """Tests for _turbo_mapping, pmap, and m factory functions."""

    def test_pmap_empty(self):
        pm = pmap()
        assert len(pm) == 0

    def test_pmap_from_dict(self):
        pm = pmap({'a': 1, 'b': 2})
        assert pm == {'a': 1, 'b': 2}

    def test_pmap_from_iterable(self):
        pm = pmap([('a', 1), ('b', 2)])
        assert pm == {'a': 1, 'b': 2}

    def test_pmap_with_pre_size(self):
        pm = pmap({'a': 1}, pre_size=16)
        assert pm == {'a': 1}

    def test_pmap_empty_returns_singleton(self):
        pm1 = pmap()
        pm2 = pmap({})
        assert pm1 is pm2

    def test_m_empty(self):
        pm = m()
        assert len(pm) == 0

    def test_m_with_kwargs(self):
        pm = m(a=1, b=2)
        assert pm == {'a': 1, 'b': 2}

    def test_turbo_mapping_with_hash_collision(self):
        class CollisionKey:
            def __init__(self, value):
                self.value = value

            def __hash__(self):
                return 1

            def __eq__(self, other):
                return isinstance(other, CollisionKey) and self.value == other.value

        k1, k2 = CollisionKey(1), CollisionKey(2)
        pm = pmap({k1: 'a', k2: 'b'})
        assert pm[k1] == 'a'
        assert pm[k2] == 'b'

    def test_turbo_mapping_from_generator(self):
        gen = ((str(i), i) for i in range(5))
        pm = pmap(gen)
        assert len(pm) == 5
        for i in range(5):
            assert pm[str(i)] == i


class TestPMapGetBucket:
    """Tests for PMap._get_bucket static method."""

    def test_get_bucket_returns_index_and_bucket(self):
        pm = m(a=1, b=2)
        index, bucket = PMap._get_bucket(pm._buckets, 'a')
        assert isinstance(index, int)
        assert bucket is not None


class TestPMapContains:
    """Tests for PMap._contains static method."""

    def test_contains_in_bucket(self):
        pm = m(a=1, b=2)
        assert PMap._contains(pm._buckets, 'a')
        assert PMap._contains(pm._buckets, 'b')

    def test_contains_not_in_bucket(self):
        pm = m(a=1)
        assert not PMap._contains(pm._buckets, 'c')

    def test_contains_empty_bucket(self):
        pm = pmap({})
        assert not PMap._contains(pm._buckets, 'a')
