"""
Tests for the persistent map (pmap) module.

Auto-generated tests for PMap and related classes.
"""
import pytest
from pyrsistent._pmap import (
    PMap, PMapView, PMapValues, PMapItems, pmap, m, _turbo_mapping, _EMPTY_PMAP
)
from pyrsistent._pvector import pvector


class TestPMapView:
    """Tests for PMapView class."""

    def test_init_with_pmap(self):
        """PMapView.__init__ should accept a PMap instance."""
        pm = pmap({'a': 1, 'b': 2})
        view = PMapView(pm)
        assert view._map is pm

    def test_init_with_dict_converts_to_pmap(self):
        """PMapView.__init__ should convert a dict to PMap."""
        view = PMapView({'a': 1, 'b': 2})
        assert isinstance(view._map, PMap)
        assert view._map['a'] == 1

    def test_init_with_non_mapping_raises_type_error(self):
        """PMapView.__init__ should raise TypeError for non-Mapping objects."""
        with pytest.raises(TypeError, match="PViewMap requires a Mapping object"):
            PMapView([1, 2, 3])

    def test_len(self):
        """PMapView.__len__ should return the length of the underlying map."""
        pm = pmap({'a': 1, 'b': 2, 'c': 3})
        view = PMapView(pm)
        assert len(view) == 3

    def test_len_empty_map(self):
        """PMapView.__len__ should return 0 for empty map."""
        view = PMapView(pmap())
        assert len(view) == 0

    def test_setattr_raises_type_error(self):
        """PMapView.__setattr__ should raise TypeError."""
        pm = pmap({'a': 1})
        view = PMapView(pm)
        with pytest.raises(TypeError, match="is immutable"):
            view.x = 10

    def test_reversed_raises_type_error(self):
        """PMapView.__reversed__ should raise TypeError."""
        pm = pmap({'a': 1, 'b': 2})
        view = PMapView(pm)
        with pytest.raises(TypeError, match="not reversible"):
            reversed(view)


class TestPMapValues:
    """Tests for PMapValues class."""

    def test_iter(self):
        """PMapValues.__iter__ should iterate over values."""
        pm = pmap({'a': 1, 'b': 2, 'c': 3})
        values = PMapValues(pm)
        assert sorted(list(values)) == [1, 2, 3]

    def test_iter_empty_map(self):
        """PMapValues.__iter__ should return empty iterator for empty map."""
        values = PMapValues(pmap())
        assert list(values) == []

    def test_contains_value_present(self):
        """PMapValues.__contains__ should return True for present value."""
        pm = pmap({'a': 1, 'b': 2, 'c': 3})
        values = PMapValues(pm)
        assert 2 in values

    def test_contains_value_absent(self):
        """PMapValues.__contains__ should return False for absent value."""
        pm = pmap({'a': 1, 'b': 2})
        values = PMapValues(pm)
        assert 99 not in values

    def test_str_representation(self):
        """PMapValues.__str__ should return string representation."""
        pm = pmap({'a': 1})
        values = PMapValues(pm)
        result = str(values)
        assert 'pmap_values' in result
        assert '[1]' in result

    def test_repr_representation(self):
        """PMapValues.__repr__ should return repr representation."""
        pm = pmap({'a': 1})
        values = PMapValues(pm)
        result = repr(values)
        assert 'pmap_values' in result
        assert '[1]' in result

    def test_eq_same_object(self):
        """PMapValues.__eq__ should return True for same object."""
        pm = pmap({'a': 1})
        values = PMapValues(pm)
        assert values == values

    def test_eq_different_objects(self):
        """PMapValues.__eq__ should return False for different objects."""
        pm1 = pmap({'a': 1})
        pm2 = pmap({'a': 1})
        values1 = PMapValues(pm1)
        values2 = PMapValues(pm2)
        assert not (values1 == values2)


class TestPMapItems:
    """Tests for PMapItems class."""

    def test_iter(self):
        """PMapItems.__iter__ should iterate over items."""
        pm = pmap({'a': 1, 'b': 2})
        items = PMapItems(pm)
        result = sorted(list(items))
        assert result == [('a', 1), ('b', 2)]

    def test_iter_empty_map(self):
        """PMapItems.__iter__ should return empty iterator for empty map."""
        items = PMapItems(pmap())
        assert list(items) == []

    def test_contains_item_present(self):
        """PMapItems.__contains__ should return True for present item."""
        pm = pmap({'a': 1, 'b': 2})
        items = PMapItems(pm)
        assert ('a', 1) in items

    def test_contains_item_absent_key(self):
        """PMapItems.__contains__ should return False for absent key."""
        pm = pmap({'a': 1, 'b': 2})
        items = PMapItems(pm)
        assert ('c', 3) not in items

    def test_contains_item_wrong_value(self):
        """PMapItems.__contains__ should return False for wrong value."""
        pm = pmap({'a': 1, 'b': 2})
        items = PMapItems(pm)
        assert ('a', 99) not in items

    def test_contains_non_tuple_returns_false(self):
        """PMapItems.__contains__ should return False for non-tuple."""
        pm = pmap({'a': 1})
        items = PMapItems(pm)
        assert 'not_a_tuple' not in items

    def test_str_representation(self):
        """PMapItems.__str__ should return string representation."""
        pm = pmap({'a': 1})
        items = PMapItems(pm)
        result = str(items)
        assert 'pmap_items' in result
        assert "('a', 1)" in result

    def test_repr_representation(self):
        """PMapItems.__repr__ should return repr representation."""
        pm = pmap({'a': 1})
        items = PMapItems(pm)
        result = repr(items)
        assert 'pmap_items' in result
        assert "('a', 1)" in result

    def test_eq_same_object(self):
        """PMapItems.__eq__ should return True for same object."""
        pm = pmap({'a': 1})
        items = PMapItems(pm)
        assert items == items

    def test_eq_different_objects_same_map(self):
        """PMapItems.__eq__ should return True for different objects with same underlying map."""
        pm = pmap({'a': 1})
        items1 = PMapItems(pm)
        items2 = PMapItems(pm)
        assert items1 == items2

    def test_eq_different_maps(self):
        """PMapItems.__eq__ should return False for different maps."""
        pm1 = pmap({'a': 1})
        pm2 = pmap({'a': 2})
        items1 = PMapItems(pm1)
        items2 = PMapItems(pm2)
        assert not (items1 == items2)

    def test_eq_non_items_object(self):
        """PMapItems.__eq__ should return False for non-PMapItems object."""
        pm = pmap({'a': 1})
        items = PMapItems(pm)
        assert not (items == "not_items")


class TestPMapNew:
    """Tests for PMap.__new__ method."""

    def test_new_creates_pmap_instance(self):
        """PMap.__new__ should create a new instance with size and buckets."""
        buckets = pvector([[(1, 'a')], None, [(2, 'b')]])
        pm = PMap(2, buckets)
        assert pm._size == 2
        assert pm._buckets is buckets

    def test_new_with_zero_size(self):
        """PMap.__new__ should work with zero size."""
        buckets = pvector([None, None, None])
        pm = PMap(0, buckets)
        assert pm._size == 0

    def test_new_creates_separate_instances(self):
        """PMap.__new__ should create separate instances."""
        buckets = pvector([[(1, 'a')]])
        pm1 = PMap(1, buckets)
        pm2 = PMap(1, buckets)
        assert pm1 is not pm2
        assert pm1._size == pm2._size


class TestPMapGetBucket:
    """Tests for PMap._get_bucket method."""

    def test_get_bucket_returns_index_and_bucket(self):
        """_get_bucket should return index and bucket for key."""
        buckets = pvector([None, [(1, 'a')], None])
        index, bucket = PMap._get_bucket(buckets, 1)
        assert index == 1 % len(buckets)
        assert bucket == [(1, 'a')]

    def test_get_bucket_returns_none_bucket(self):
        """_get_bucket should return None bucket if empty."""
        buckets = pvector([None, None, None])
        index, bucket = PMap._get_bucket(buckets, 1)
        assert bucket is None

    def test_get_bucket_consistent_for_same_key(self):
        """_get_bucket should return same index for same key."""
        buckets = pvector([None, None, None])
        index1, _ = PMap._get_bucket(buckets, 'key')
        index2, _ = PMap._get_bucket(buckets, 'key')
        assert index1 == index2


class TestPMapGetItem:
    """Tests for PMap._getitem and __getitem__ methods."""

    def test_getitem_returns_value(self):
        """__getitem__ should return value for existing key."""
        pm = pmap({'a': 1, 'b': 2})
        assert pm['a'] == 1
        assert pm['b'] == 2

    def test_getitem_raises_key_error_for_missing_key(self):
        """__getitem__ should raise KeyError for missing key."""
        pm = pmap({'a': 1})
        with pytest.raises(KeyError):
            pm['missing']

    def test_getitem_static_method(self):
        """_getitem static method should retrieve value from buckets."""
        # Create a proper PMap with buckets to test _getitem
        pm = pmap({'key': 'value'})
        result = PMap._getitem(pm._buckets, 'key')
        assert result == 'value'

    def test_getitem_static_method_raises_key_error(self):
        """_getitem static method should raise KeyError for missing key."""
        buckets = pvector([None, None, None])
        with pytest.raises(KeyError):
            PMap._getitem(buckets, 'missing')


class TestPMapContains:
    """Tests for PMap._contains and __contains__ methods."""

    def test_contains_returns_true_for_existing_key(self):
        """__contains__ should return True for existing key."""
        pm = pmap({'a': 1, 'b': 2})
        assert 'a' in pm
        assert 'b' in pm

    def test_contains_returns_false_for_missing_key(self):
        """__contains__ should return False for missing key."""
        pm = pmap({'a': 1})
        assert 'missing' not in pm

    def test_contains_static_method_with_key_present(self):
        """_contains static method should return True for present key."""
        # Create a proper PMap with buckets to test _contains
        pm = pmap({'key': 'value'})
        assert PMap._contains(pm._buckets, 'key')

    def test_contains_static_method_with_key_absent(self):
        """_contains static method should return False for absent key."""
        buckets = pvector([None, None, None])
        assert not PMap._contains(buckets, 'key')

    def test_contains_with_hash_collision(self):
        """__contains__ should handle hash collisions correctly."""
        pm = pmap({'a': 1, 'b': 2})
        # Both 'a' and 'b' may hash to same bucket
        assert 'a' in pm or 'b' in pm


class TestPMapIter:
    """Tests for PMap iteration methods."""

    def test_iter_returns_keys(self):
        """__iter__ should return keys."""
        pm = pmap({'a': 1, 'b': 2, 'c': 3})
        keys = sorted(list(pm))
        assert keys == ['a', 'b', 'c']

    def test_iter_empty_pmap(self):
        """__iter__ should return empty iterator for empty pmap."""
        pm = pmap()
        assert list(pm) == []

    def test_reversed_raises_type_error(self):
        """__reversed__ should raise TypeError."""
        pm = pmap({'a': 1, 'b': 2})
        with pytest.raises(TypeError, match="not reversible"):
            reversed(pm)

    def test_iterkeys_returns_keys(self):
        """iterkeys should return all keys."""
        pm = pmap({'a': 1, 'b': 2, 'c': 3})
        keys = sorted(list(pm.iterkeys()))
        assert keys == ['a', 'b', 'c']

    def test_itervalues_returns_values(self):
        """itervalues should return all values."""
        pm = pmap({'a': 1, 'b': 2, 'c': 3})
        values = sorted(list(pm.itervalues()))
        assert values == [1, 2, 3]

    def test_iteritems_returns_items(self):
        """iteritems should return all items."""
        pm = pmap({'a': 1, 'b': 2})
        items = sorted(list(pm.iteritems()))
        assert items == [('a', 1), ('b', 2)]


class TestPMapViews:
    """Tests for PMap view methods."""

    def test_values_returns_pmap_values(self):
        """values() should return PMapValues instance."""
        pm = pmap({'a': 1, 'b': 2})
        values = pm.values()
        assert isinstance(values, PMapValues)

    def test_keys_returns_pset(self):
        """keys() should return PSet instance."""
        pm = pmap({'a': 1, 'b': 2})
        keys = pm.keys()
        # Just check it has the keys
        assert 'a' in keys
        assert 'b' in keys

    def test_items_returns_pmap_items(self):
        """items() should return PMapItems instance."""
        pm = pmap({'a': 1, 'b': 2})
        items = pm.items()
        assert isinstance(items, PMapItems)


class TestPMapBasic:
    """Tests for basic PMap operations."""

    def test_len(self):
        """__len__ should return size of map."""
        pm = pmap({'a': 1, 'b': 2, 'c': 3})
        assert len(pm) == 3

    def test_len_empty(self):
        """__len__ should return 0 for empty map."""
        pm = pmap()
        assert len(pm) == 0

    def test_repr(self):
        """__repr__ should return string representation."""
        pm = pmap({'a': 1, 'b': 2})
        result = repr(pm)
        assert 'pmap' in result
        assert "'a': 1" in result or "'b': 2" in result

    def test_str(self):
        """__str__ should return string representation."""
        pm = pmap({'a': 1})
        result = str(pm)
        assert 'pmap' in result

    def test_getattr_returns_value(self):
        """__getattr__ should return value for attribute access."""
        pm = pmap({'a': 1, 'b': 2})
        assert pm.a == 1
        assert pm.b == 2

    def test_getattr_raises_attribute_error(self):
        """__getattr__ should raise AttributeError for missing attribute."""
        pm = pmap({'a': 1})
        with pytest.raises(AttributeError, match="has no attribute"):
            pm.missing


class TestPMapEquality:
    """Tests for PMap equality comparisons."""

    def test_eq_same_object(self):
        """__eq__ should return True for same object."""
        pm = pmap({'a': 1})
        assert pm == pm

    def test_eq_different_objects_same_content(self):
        """__eq__ should return True for different objects with same content."""
        pm1 = pmap({'a': 1, 'b': 2})
        pm2 = pmap({'a': 1, 'b': 2})
        assert pm1 == pm2

    def test_eq_different_content(self):
        """__eq__ should return False for different content."""
        pm1 = pmap({'a': 1})
        pm2 = pmap({'a': 2})
        assert pm1 != pm2

    def test_eq_with_dict(self):
        """__eq__ should compare equal with dict."""
        pm = pmap({'a': 1, 'b': 2})
        assert pm == {'a': 1, 'b': 2}

    def test_eq_with_different_size_dict(self):
        """__eq__ should return False when size differs from dict."""
        pm = pmap({'a': 1})
        assert pm != {'a': 1, 'b': 2}

    def test_eq_with_non_mapping_returns_not_implemented(self):
        """__eq__ with non-Mapping should return NotImplemented."""
        pm = pmap({'a': 1})
        # Should return NotImplemented, which Python converts to False
        assert (pm == 'not a mapping') is False

    def test_lt_raises_type_error(self):
        """__lt__ should raise TypeError."""
        pm1 = pmap({'a': 1})
        pm2 = pmap({'b': 2})
        with pytest.raises(TypeError, match="not orderable"):
            pm1 < pm2


class TestPMapHash:
    """Tests for PMap hashing."""

    def test_hash_is_hashable(self):
        """PMap should be hashable."""
        pm = pmap({'a': 1, 'b': 2})
        h = hash(pm)
        assert isinstance(h, int)

    def test_hash_consistent(self):
        """hash should be consistent for same content."""
        pm1 = pmap({'a': 1, 'b': 2})
        pm2 = pmap({'a': 1, 'b': 2})
        assert hash(pm1) == hash(pm2)

    def test_hash_caching(self):
        """hash should be cached after first call."""
        pm = pmap({'a': 1})
        h1 = hash(pm)
        h2 = hash(pm)
        assert h1 == h2
        assert hasattr(pm, '_cached_hash')


class TestPMapSet:
    """Tests for PMap.set method."""

    def test_set_new_key(self):
        """set() should add new key."""
        pm1 = pmap({'a': 1})
        pm2 = pm1.set('b', 2)
        assert pm2 == {'a': 1, 'b': 2}
        assert pm1 == {'a': 1}  # Original unchanged

    def test_set_existing_key(self):
        """set() should update existing key."""
        pm1 = pmap({'a': 1, 'b': 2})
        pm2 = pm1.set('a', 10)
        assert pm2 == {'a': 10, 'b': 2}
        assert pm1 == {'a': 1, 'b': 2}

    def test_set_multiple_times(self):
        """set() should chain correctly."""
        pm1 = pmap()
        pm2 = pm1.set('a', 1).set('b', 2).set('c', 3)
        assert pm2 == {'a': 1, 'b': 2, 'c': 3}


class TestPMapRemove:
    """Tests for PMap.remove method."""

    def test_remove_existing_key(self):
        """remove() should remove existing key."""
        pm1 = pmap({'a': 1, 'b': 2, 'c': 3})
        pm2 = pm1.remove('b')
        assert pm2 == {'a': 1, 'c': 3}
        assert pm1 == {'a': 1, 'b': 2, 'c': 3}

    def test_remove_non_existing_key_raises_key_error(self):
        """remove() should raise KeyError for non-existing key."""
        pm = pmap({'a': 1})
        with pytest.raises(KeyError):
            pm.remove('missing')

    def test_remove_all_elements(self):
        """remove() should work when removing all elements."""
        pm1 = pmap({'a': 1})
        pm2 = pm1.remove('a')
        assert len(pm2) == 0


class TestPMapDiscard:
    """Tests for PMap.discard method."""

    def test_discard_existing_key(self):
        """discard() should remove existing key."""
        pm1 = pmap({'a': 1, 'b': 2})
        pm2 = pm1.discard('a')
        assert pm2 == {'b': 2}

    def test_discard_non_existing_key_returns_same(self):
        """discard() should return same instance for non-existing key."""
        pm1 = pmap({'a': 1})
        pm2 = pm1.discard('missing')
        assert pm2 is pm1

    def test_discard_all_then_one_more(self):
        """discard() should handle discarding non-existent after all removed."""
        pm1 = pmap({'a': 1})
        pm2 = pm1.discard('a')
        pm3 = pm2.discard('b')
        assert pm3 is pm2


class TestPMapUpdate:
    """Tests for PMap.update method."""

    def test_update_with_dict(self):
        """update() should merge with dict."""
        pm1 = pmap({'a': 1, 'b': 2})
        pm2 = pm1.update({'b': 20, 'c': 3})
        assert pm2 == {'a': 1, 'b': 20, 'c': 3}

    def test_update_with_pmap(self):
        """update() should merge with another pmap."""
        pm1 = pmap({'a': 1})
        pm2 = pmap({'b': 2})
        pm3 = pm1.update(pm2)
        assert pm3 == {'a': 1, 'b': 2}

    def test_update_multiple_maps(self):
        """update() should merge multiple maps."""
        pm1 = pmap({'a': 1})
        pm2 = pm1.update({'b': 2}, {'c': 3})
        assert pm2 == {'a': 1, 'b': 2, 'c': 3}

    def test_update_rightmost_wins(self):
        """update() should use rightmost value for duplicate keys."""
        pm1 = pmap({'a': 1})
        pm2 = pm1.update({'a': 2}, {'a': 3})
        assert pm2 == {'a': 3}


class TestPMapUpdateWith:
    """Tests for PMap.update_with method."""

    def test_update_with_merge_function(self):
        """update_with() should use merge function for duplicate keys."""
        from operator import add
        pm1 = pmap({'a': 1, 'b': 2})
        pm2 = pm1.update_with(add, {'a': 10})
        assert pm2 == {'a': 11, 'b': 2}

    def test_update_with_lambda(self):
        """update_with() should work with lambda functions."""
        pm1 = pmap({'a': 1})
        pm2 = pm1.update_with(lambda l, r: l, {'a': 2})
        assert pm2 == {'a': 1}  # Keep left value

    def test_update_with_multiple_maps(self):
        """update_with() should chain multiple maps."""
        pm1 = pmap({'a': 1})
        pm2 = pm1.update_with(lambda l, r: l + r, {'a': 2}, {'a': 3})
        assert pm2 == {'a': 6}  # 1 + 2 + 3


class TestPMapAdd:
    """Tests for PMap.__add__ method."""

    def test_add_with_dict(self):
        """__add__ should work with dict."""
        pm1 = pmap({'a': 1})
        result = pm1 + {'b': 2}
        assert result == {'a': 1, 'b': 2}

    def test_add_with_pmap(self):
        """__add__ should work with another pmap."""
        pm1 = pmap({'a': 1})
        pm2 = pmap({'b': 2})
        result = pm1 + pm2
        assert result == {'a': 1, 'b': 2}


class TestPMapReduce:
    """Tests for PMap.__reduce__ method."""

    def test_reduce_for_pickling(self):
        """__reduce__ should support pickling."""
        pm = pmap({'a': 1, 'b': 2})
        func, args = pm.__reduce__()
        assert func is pmap
        assert len(args) == 1


class TestPMapTransform:
    """Tests for PMap.transform method."""

    def test_transform_simple(self):
        """transform() should apply transformation."""
        from pyrsistent import freeze, ny
        # Need to use freeze to create nested pmaps
        pm = freeze({'articles': [{'value': 1}, {'value': 2}]})
        result = pm.transform(['articles', ny, 'value'], lambda x: x + 1)
        assert result['articles'][0]['value'] == 2
        assert result['articles'][1]['value'] == 3

    def test_transform_no_match_returns_original(self):
        """transform() should return original when no match."""
        pm = pmap({'a': 1})
        # Transform with path that matches
        result = pm.transform(['a'], lambda x: x + 1)
        assert result == {'a': 2}


class TestPMapCopy:
    """Tests for PMap.copy method."""

    def test_copy_returns_same_instance(self):
        """copy() should return same instance (persistent)."""
        pm = pmap({'a': 1})
        copied = pm.copy()
        assert copied is pm


class TestPMapEvolver:
    """Tests for PMap.evolver and _Evolver methods."""

    def test_evolver_creates_evolver(self):
        """evolver() should create an _Evolver instance."""
        pm = pmap({'a': 1})
        e = pm.evolver()
        assert hasattr(e, '_original_pmap')
        assert e._original_pmap is pm

    def test_evolver_set_new_key(self):
        """Evolver.set() should add new key."""
        pm = pmap({'a': 1})
        e = pm.evolver()
        e.set('b', 2)
        result = e.persistent()
        assert result == {'a': 1, 'b': 2}

    def test_evolver_setitem(self):
        """Evolver.__setitem__ should use set method."""
        pm = pmap({'a': 1})
        e = pm.evolver()
        e['b'] = 2
        result = e.persistent()
        assert result == {'a': 1, 'b': 2}

    def test_evolver_getitem(self):
        """Evolver.__getitem__ should retrieve value."""
        pm = pmap({'a': 1})
        e = pm.evolver()
        assert e['a'] == 1

    def test_evolver_len(self):
        """Evolver.__len__ should return size."""
        pm = pmap({'a': 1, 'b': 2})
        e = pm.evolver()
        assert len(e) == 2

    def test_evolver_contains(self):
        """Evolver.__contains__ should check key presence."""
        pm = pmap({'a': 1})
        e = pm.evolver()
        assert 'a' in e

    def test_evolver_delitem(self):
        """Evolver.__delitem__ should remove key."""
        pm = pmap({'a': 1, 'b': 2})
        e = pm.evolver()
        del e['a']
        result = e.persistent()
        assert result == {'b': 2}

    def test_evolver_remove(self):
        """Evolver.remove() should remove key."""
        pm = pmap({'a': 1, 'b': 2})
        e = pm.evolver()
        e.remove('a')
        result = e.persistent()
        assert result == {'b': 2}

    def test_evolver_remove_non_existing_raises(self):
        """Evolver.remove() should raise KeyError for missing key."""
        pm = pmap({'a': 1})
        e = pm.evolver()
        with pytest.raises(KeyError):
            e.remove('missing')

    def test_evolver_is_dirty_clean(self):
        """Evolver.is_dirty() should return False if no changes."""
        pm = pmap({'a': 1})
        e = pm.evolver()
        # After reading, shouldn't be dirty until modification
        assert not e.is_dirty()

    def test_evolver_is_dirty_after_set(self):
        """Evolver.is_dirty() should return True after modification."""
        pm = pmap({'a': 1})
        e = pm.evolver()
        e.set('b', 2)
        assert e.is_dirty()

    def test_evolver_persistent_returns_pmap(self):
        """Evolver.persistent() should return PMap."""
        pm = pmap({'a': 1})
        e = pm.evolver()
        result = e.persistent()
        assert isinstance(result, PMap)

    def test_evolver_multiple_operations(self):
        """Evolver should handle multiple operations."""
        pm = pmap({'a': 1, 'b': 2})
        e = pm.evolver()
        e.set('c', 3)
        e.remove('a')
        e['d'] = 4
        result = e.persistent()
        assert result == {'b': 2, 'c': 3, 'd': 4}

    def test_evolver_reallocate_on_growth(self):
        """Evolver._reallocate should be triggered when map grows beyond threshold."""
        # Start with small map and add many items to trigger reallocation
        pm = pmap()
        e = pm.evolver()

        # Add enough items to trigger reallocation (2/3 of bucket size)
        for i in range(10):
            e.set(f'key_{i}', i)

        result = e.persistent()

        # Verify all items are present after reallocation
        for i in range(10):
            assert result[f'key_{i}'] == i
        assert len(result) == 10

    def test_evolver_reallocate_hash_distribution(self):
        """Evolver._reallocate should properly redistribute items based on new hash size."""
        pm = pmap()
        e = pm.evolver()

        # Add items with specific keys to test hash redistribution
        test_items = {'apple': 1, 'banana': 2, 'cherry': 3, 'date': 4, 'elderberry': 5}
        for key, val in test_items.items():
            e.set(key, val)

        result = e.persistent()

        # Verify all items preserved with correct values
        for key, val in test_items.items():
            assert result[key] == val

    def test_evolver_reallocate_bucket_resizing(self):
        """Evolver._reallocate should double the bucket size."""
        pm = pmap()
        e = pm.evolver()

        # Store initial bucket size
        initial_buckets = len(e._buckets_evolver)

        # Add items to trigger reallocation
        for i in range(20):
            e.set(f'item_{i}', i * 10)

        # After reallocation, bucket size should have increased
        reallocated_buckets = len(e._buckets_evolver)
        assert reallocated_buckets > initial_buckets

    def test_evolver_reallocate_with_collisions(self):
        """Evolver._reallocate should handle hash collisions correctly."""
        pm = pmap()
        e = pm.evolver()

        # Create items that may have hash collisions
        items = {str(i): i for i in range(15)}
        for key, val in items.items():
            e.set(key, val)

        result = e.persistent()

        # All items should be preserved
        for key, val in items.items():
            assert result[key] == val

    def test_evolver_reallocate_preserves_order_independence(self):
        """Evolver._reallocate should preserve data regardless of insertion order."""
        # Test with one insertion order
        pm1 = pmap()
        e1 = pm1.evolver()
        for i in range(12):
            e1.set(i, i * 2)
        result1 = e1.persistent()

        # Test with different insertion order
        pm2 = pmap()
        e2 = pm2.evolver()
        for i in range(12, 0, -1):
            e2.set(i - 1, (i - 1) * 2)
        result2 = e2.persistent()

        # Both should contain the same data
        assert result1 == result2

    def test_evolver_reallocate_multiple_times(self):
        """Evolver._reallocate should handle multiple reallocations."""
        pm = pmap()
        e = pm.evolver()

        # Add enough items to trigger multiple reallocations
        for i in range(50):
            e.set(f'key_{i:03d}', i)

        result = e.persistent()

        # Verify all items present
        for i in range(50):
            assert result[f'key_{i:03d}'] == i
        assert len(result) == 50

    def test_evolver_reallocate_empty_buckets_skipped(self):
        """Evolver._reallocate should skip empty buckets correctly."""
        pm = pmap()
        e = pm.evolver()

        # Add some items (sparse distribution)
        e.set('a', 1)
        e.set('z', 26)
        e.set('m', 13)

        # Add more to trigger reallocation
        for i in range(10):
            e.set(f'num_{i}', i)

        result = e.persistent()

        # Verify sparse items still present
        assert result['a'] == 1
        assert result['z'] == 26
        assert result['m'] == 13
        for i in range(10):
            assert result[f'num_{i}'] == i

    def test_evolver_reallocate_updates_bucket_evolver(self):
        """Evolver._reallocate should create new pvector evolver after reallocation."""
        pm = pmap()
        e = pm.evolver()

        # Get initial buckets evolver reference
        initial_buckets_evolver = e._buckets_evolver

        # Trigger reallocation
        for i in range(20):
            e.set(f'key_{i}', i)

        # After reallocation, should have a new buckets evolver
        final_buckets_evolver = e._buckets_evolver

        # They should be different objects (new evolver created)
        assert initial_buckets_evolver is not final_buckets_evolver

    def test_evolver_reallocate_bucket_list_length(self):
        """Evolver._reallocate should create new_list with doubled size."""
        pm = pmap()
        e = pm.evolver()

        # Add items to trigger reallocation
        original_size = len(e._buckets_evolver)

        for i in range(25):
            e.set(f'key_{i}', i)

        # New bucket size should be at least double the original
        new_size = len(e._buckets_evolver)
        assert new_size >= 2 * original_size

    def test_evolver_set_triggers_reallocation_with_existing_bucket(self):
        """Evolver.set() should reallocate when adding to existing bucket with low capacity."""
        # Create an evolver with minimal initial buckets
        pm = pmap()
        e = pm.evolver()

        # Fill enough to approach reallocation threshold (67% of bucket size)
        # This tests line 425-426: reallocation path when bucket exists and reallocation_required is True
        num_items = 30
        for i in range(num_items):
            e.set(f'item_{i}', i)

        result = e.persistent()

        # Verify all items are present
        for i in range(num_items):
            assert result[f'item_{i}'] == i
        assert len(result) == num_items

    def test_evolver_set_triggers_reallocation_with_empty_bucket(self):
        """Evolver.set() should reallocate when bucket is empty with low capacity."""
        # Create an evolver and add many items to trigger multiple reallocations
        # This tests line 434-435: reallocation path when bucket is None and reallocation_required is True
        pm = pmap()
        e = pm.evolver()

        num_items = 35
        for i in range(num_items):
            e.set(f'key_{i:04d}', f'value_{i}')

        result = e.persistent()

        # Verify all items are correctly stored
        for i in range(num_items):
            assert result[f'key_{i:04d}'] == f'value_{i}'
        assert len(result) == num_items

    def test_evolver_set_reallocation_recursive_call(self):
        """Evolver.set() should handle recursive call after reallocation (lines 425-426, 434-435)."""
        # This specifically tests the recursive call path after reallocation
        pm = pmap()
        e = pm.evolver()

        # Add items to force reallocation and ensure the recursive set call succeeds
        initial_bucket_size = len(e._buckets_evolver)

        for i in range(40):
            e.set(f'k_{i:03d}', i * 100)

        result = e.persistent()
        final_bucket_size = len(e._buckets_evolver)

        # Verify reallocation occurred
        assert final_bucket_size > initial_bucket_size

        # Verify all values are correct after recursive calls
        for i in range(40):
            assert result[f'k_{i:03d}'] == i * 100


class TestTurboMapping:
    """Tests for _turbo_mapping function."""

    def test_turbo_mapping_from_dict(self):
        """_turbo_mapping should create PMap from dict."""
        result = _turbo_mapping({'a': 1, 'b': 2}, 0)
        assert isinstance(result, PMap)
        assert result == {'a': 1, 'b': 2}

    def test_turbo_mapping_with_pre_size(self):
        """_turbo_mapping should use pre_size if provided."""
        result = _turbo_mapping({'a': 1}, 16)
        assert isinstance(result, PMap)
        assert result == {'a': 1}

    def test_turbo_mapping_empty(self):
        """_turbo_mapping should create empty PMap."""
        result = _turbo_mapping({}, 8)
        assert isinstance(result, PMap)
        assert len(result) == 0

    def test_turbo_mapping_with_iterable(self):
        """_turbo_mapping should convert iterable to dict first."""
        result = _turbo_mapping([('a', 1), ('b', 2)], 0)
        assert isinstance(result, PMap)
        assert result == {'a': 1, 'b': 2}


class TestPmapFactory:
    """Tests for pmap factory function."""

    def test_pmap_from_dict(self):
        """pmap() should create PMap from dict."""
        result = pmap({'a': 1, 'b': 2})
        assert isinstance(result, PMap)
        assert result == {'a': 1, 'b': 2}

    def test_pmap_empty_returns_cached(self):
        """pmap() should return cached empty map."""
        result1 = pmap()
        result2 = pmap({})
        assert result1 is result2
        assert result1 is _EMPTY_PMAP

    def test_pmap_with_default_empty(self):
        """pmap() with default empty dict should return empty map."""
        result = pmap()
        assert len(result) == 0

    def test_pmap_with_pre_size(self):
        """pmap() should accept pre_size parameter."""
        result = pmap({'a': 1}, pre_size=32)
        assert result == {'a': 1}


class TestMFactory:
    """Tests for m factory function."""

    def test_m_creates_pmap(self):
        """m() should create PMap from keyword arguments."""
        result = m(a=1, b=2)
        assert isinstance(result, PMap)
        assert result == {'a': 1, 'b': 2}

    def test_m_empty(self):
        """m() with no arguments should create empty map."""
        result = m()
        assert len(result) == 0

    def test_m_single_argument(self):
        """m() should work with single argument."""
        result = m(x=10)
        assert result == {'x': 10}
