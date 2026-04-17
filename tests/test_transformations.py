"""Tests for the _transformations module transformation functions."""
import pytest
from pyrsistent import pmap, pvector, m, v
from pyrsistent._transformations import (
    inc, dec, discard, rex, ny, transform, _chunks,
    _do_to_path, _items, _get, _get_keys_and_values, _get_arity, _update_structure,
    _EMPTY_SENTINEL
)


class TestInc:
    """Tests for the inc transformation function."""

    def test_inc_integer(self):
        """Test incrementing an integer."""
        assert inc(5) == 6

    def test_inc_zero(self):
        """Test incrementing zero."""
        assert inc(0) == 1

    def test_inc_negative(self):
        """Test incrementing a negative number."""
        assert inc(-3) == -2


class TestDec:
    """Tests for the dec transformation function."""

    def test_dec_integer(self):
        """Test decrementing an integer."""
        assert dec(5) == 4

    def test_dec_zero(self):
        """Test decrementing zero."""
        assert dec(0) == -1

    def test_dec_negative(self):
        """Test decrementing a negative number."""
        assert dec(-3) == -4


class TestDiscard:
    """Tests for the discard function."""

    def test_discard_existing_key(self):
        """Test discarding an existing key from an evolver."""
        pmap_obj = pmap({'a': 1, 'b': 2})
        evolver = pmap_obj.evolver()
        discard(evolver, 'a')
        result = evolver.persistent()
        assert 'a' not in result
        assert result['b'] == 2

    def test_discard_nonexistent_key(self):
        """Test discarding a nonexistent key does not raise."""
        pmap_obj = pmap({'a': 1})
        evolver = pmap_obj.evolver()
        discard(evolver, 'nonexistent')
        result = evolver.persistent()
        assert result['a'] == 1

    def test_discard_from_sequence(self):
        """Test discarding from a sequence using index."""
        vec = pvector([1, 2, 3])
        evolver = vec.evolver()
        discard(evolver, 1)
        result = evolver.persistent()
        assert result == pvector([1, 3])


class TestRex:
    """Tests for the rex regular expression matcher."""

    def test_rex_matches_pattern(self):
        """Test rex matcher matches strings."""
        matcher = rex(r'^a.*')
        assert matcher('abc')  # rex returns match object (truthy)
        assert matcher('aaa')

    def test_rex_non_matching(self):
        """Test rex matcher rejects non-matching strings."""
        matcher = rex(r'^a.*')
        assert not matcher('bbc')  # rex returns None (falsy)

    def test_rex_non_string_returns_false(self):
        """Test rex matcher returns False for non-strings."""
        matcher = rex(r'^a.*')
        assert not matcher(123)
        assert not matcher(None)

    def test_rex_complex_pattern(self):
        """Test rex with complex regex pattern."""
        matcher = rex(r'\d+')
        assert matcher('123')
        assert not matcher('abc')


class TestNy:
    """Tests for the ny matcher function."""

    def test_ny_matches_any_value(self):
        """Test ny matcher returns True for any input."""
        assert ny('string') is True
        assert ny(123) is True
        assert ny(None) is True
        assert ny([]) is True
        assert ny({}) is True


class TestChunks:
    """Tests for the _chunks utility function."""

    def test_chunks_divides_evenly(self):
        """Test chunks with list that divides evenly."""
        result = list(_chunks([1, 2, 3, 4, 5, 6], 2))
        assert result == [[1, 2], [3, 4], [5, 6]]

    def test_chunks_uneven_division(self):
        """Test chunks with list that doesn't divide evenly."""
        result = list(_chunks([1, 2, 3, 4, 5], 2))
        assert result == [[1, 2], [3, 4], [5]]

    def test_chunks_single_chunk(self):
        """Test chunks with size larger than list."""
        result = list(_chunks([1, 2, 3], 5))
        assert result == [[1, 2, 3]]

    def test_chunks_size_one(self):
        """Test chunks with size 1."""
        result = list(_chunks([1, 2, 3], 1))
        assert result == [[1], [2], [3]]


class TestTransform:
    """Tests for the transform function."""

    def test_transform_single_path(self):
        """Test transform with single path and command."""
        structure = pmap({'a': 1})
        result = transform(structure, [['a'], inc])
        assert result['a'] == 2

    def test_transform_nested_path(self):
        """Test transform with nested path."""
        structure = pmap({'a': pmap({'b': 1})})
        result = transform(structure, [['a', 'b'], inc])
        assert result['a']['b'] == 2

    def test_transform_multiple_commands(self):
        """Test transform with multiple transformations."""
        structure = pmap({'a': 1, 'b': 2})
        result = transform(structure, [['a'], inc, ['b'], dec])
        assert result['a'] == 2
        assert result['b'] == 1

    def test_transform_empty_path_with_callable(self):
        """Test transform with empty path applies command directly."""
        result = transform(5, [[], inc])
        assert result == 6

    def test_transform_empty_path_with_value(self):
        """Test transform with empty path replaces value."""
        result = transform(5, [[], 42])
        assert result == 42


class TestDoToPath:
    """Tests for the _do_to_path function."""

    def test_do_to_path_empty_path_callable(self):
        """Test applying callable when path is empty."""
        result = _do_to_path(5, [], inc)
        assert result == 6

    def test_do_to_path_empty_path_value(self):
        """Test applying value replacement when path is empty."""
        result = _do_to_path(5, [], 42)
        assert result == 42

    def test_do_to_path_single_key(self):
        """Test applying transformation through single key."""
        structure = pmap({'a': 1})
        result = _do_to_path(structure, ['a'], inc)
        assert result['a'] == 2

    def test_do_to_path_nested(self):
        """Test applying transformation through nested path."""
        structure = pmap({'a': pmap({'b': 1})})
        result = _do_to_path(structure, ['a', 'b'], inc)
        assert result['a']['b'] == 2


class TestItems:
    """Tests for the _items function."""

    def test_items_with_pmap(self):
        """Test items on pmap returns items."""
        pmap_obj = pmap({'a': 1, 'b': 2})
        items = sorted(_items(pmap_obj))
        assert items == [('a', 1), ('b', 2)]

    def test_items_with_sequence(self):
        """Test items on sequence returns enumerated indices."""
        vec = pvector([10, 20, 30])
        items = list(_items(vec))
        assert items == [(0, 10), (1, 20), (2, 30)]

    def test_items_with_list(self):
        """Test items on list returns enumerated indices."""
        lst = [10, 20]
        items = list(_items(lst))
        assert items == [(0, 10), (1, 20)]


class TestGet:
    """Tests for the _get function."""

    def test_get_from_pmap(self):
        """Test getting value from pmap."""
        pmap_obj = pmap({'a': 1})
        result = _get(pmap_obj, 'a', _EMPTY_SENTINEL)
        assert result == 1

    def test_get_missing_key_returns_default(self):
        """Test getting missing key returns default."""
        pmap_obj = pmap({'a': 1})
        result = _get(pmap_obj, 'b', _EMPTY_SENTINEL)
        assert result is _EMPTY_SENTINEL

    def test_get_from_sequence_by_index(self):
        """Test getting from sequence by index."""
        vec = pvector([10, 20, 30])
        result = _get(vec, 1, _EMPTY_SENTINEL)
        assert result == 20

    def test_get_from_sequence_out_of_range_returns_default(self):
        """Test getting out of range index returns default."""
        vec = pvector([10, 20])
        result = _get(vec, 5, _EMPTY_SENTINEL)
        assert result is _EMPTY_SENTINEL

    def test_get_attribute_from_object(self):
        """Test getting attribute from object."""
        class TestObj:
            attr = 42
        obj = TestObj()
        result = _get(obj, 'attr', _EMPTY_SENTINEL)
        assert result == 42


class TestGetKeysAndValues:
    """Tests for the _get_keys_and_values function."""

    def test_get_keys_and_values_with_string_key(self):
        """Test with simple string key."""
        structure = pmap({'a': 1, 'b': 2})
        result = _get_keys_and_values(structure, 'a')
        assert result == [('a', 1)]

    def test_get_keys_and_values_with_missing_key(self):
        """Test with missing string key returns sentinel."""
        structure = pmap({'a': 1})
        result = _get_keys_and_values(structure, 'missing')
        assert result == [('missing', _EMPTY_SENTINEL)]

    def test_get_keys_and_values_unary_predicate(self):
        """Test with unary predicate."""
        structure = pmap({'a': 1, 'b': 2, 'c': 3})
        predicate = lambda k: k in ('a', 'c')
        result = _get_keys_and_values(structure, predicate)
        assert sorted(result) == [('a', 1), ('c', 3)]

    def test_get_keys_and_values_binary_predicate(self):
        """Test with binary predicate."""
        structure = pmap({'a': 1, 'b': 2, 'c': 3})
        predicate = lambda k, v: v > 1
        result = _get_keys_and_values(structure, predicate)
        assert sorted(result) == [('b', 2), ('c', 3)]

    def test_get_keys_and_values_invalid_arity_raises(self):
        """Test that predicate with invalid arity raises ValueError."""
        structure = pmap({'a': 1})
        predicate = lambda k, v, x: True
        with pytest.raises(ValueError):
            _get_keys_and_values(structure, predicate)


class TestGetArity:
    """Tests for the _get_arity function."""

    def test_get_arity_no_args(self):
        """Test arity of function with no arguments."""
        def func():
            pass
        assert _get_arity(func) == 0

    def test_get_arity_one_arg(self):
        """Test arity of function with one argument."""
        def func(a):
            pass
        assert _get_arity(func) == 1

    def test_get_arity_two_args(self):
        """Test arity of function with two arguments."""
        def func(a, b):
            pass
        assert _get_arity(func) == 2

    def test_get_arity_with_defaults(self):
        """Test arity counts only required arguments."""
        def func(a, b=10):
            pass
        assert _get_arity(func) == 1

    def test_get_arity_with_lambda(self):
        """Test arity of lambda functions."""
        lambda_func = lambda x: x + 1
        assert _get_arity(lambda_func) == 1


class TestUpdateStructure:
    """Tests for the _update_structure function."""

    def test_update_structure_single_key(self):
        """Test updating a single key."""
        structure = pmap({'a': 1, 'b': 2})
        kvs = [('a', 1)]
        result = _update_structure(structure, kvs, [], inc)
        assert result['a'] == 2
        assert result['b'] == 2

    def test_update_structure_discard_command(self):
        """Test discarding with discard command."""
        structure = pmap({'a': 1, 'b': 2})
        kvs = [('a', 1)]
        result = _update_structure(structure, kvs, [], discard)
        assert 'a' not in result
        assert result['b'] == 2

    def test_update_structure_multiple_keys(self):
        """Test updating multiple keys."""
        structure = pmap({'a': 1, 'b': 2})
        kvs = [('a', 1), ('b', 2)]
        result = _update_structure(structure, kvs, [], inc)
        assert result['a'] == 2
        assert result['b'] == 3

    def test_update_structure_nested_path(self):
        """Test with nested path."""
        structure = pmap({'a': pmap({'x': 1})})
        kvs = [('a', pmap({'x': 1}))]
        result = _update_structure(structure, kvs, ['x'], inc)
        assert result['a']['x'] == 2

    def test_update_structure_empty_sentinel_expansion(self):
        """Test expanding structure with empty sentinel."""
        structure = pmap({'a': 1})
        kvs = [('b', _EMPTY_SENTINEL)]
        # When expanding with empty sentinel, it creates an empty pmap and doesn't apply inc
        result = _update_structure(structure, kvs, [], lambda x: x)
        assert 'b' in result

    def test_update_structure_reversed_discard_for_vector(self):
        """Test that discard with vector is reversed."""
        vec = pvector([1, 2, 3])
        kvs = [(0, 1), (1, 2)]
        result = _update_structure(vec, kvs, [], discard)
        # Should discard in reverse order to avoid index problems
        assert len(result) == 1

    def test_update_structure_no_change_when_value_unchanged(self):
        """Test no update when result equals original value."""
        structure = pmap({'a': 1})
        kvs = [('a', 1)]
        # Using identity function should not change value
        result = _update_structure(structure, kvs, [], lambda x: x)
        assert result is structure

    def test_update_structure_discard_command_with_path(self):
        """Test discard command with nested path."""
        structure = pmap({'a': pmap({'b': 1, 'c': 2})})
        kvs = [('a', pmap({'b': 1, 'c': 2}))]
        result = _update_structure(structure, kvs, ['b'], discard)
        assert 'b' not in result['a']
        assert result['a']['c'] == 2


class TestTransformIntegration:
    """Integration tests for transformation functions."""

    def test_transform_dict_with_inc(self):
        """Test transforming nested dict structure."""
        data = pmap({'x': pmap({'y': 5})})
        result = transform(data, [['x', 'y'], inc])
        assert result['x']['y'] == 6

    def test_transform_with_matcher(self):
        """Test transform using regex matcher."""
        data = pmap({'key1': 1, 'key2': 2, 'foo': 3})
        matcher = rex(r'^key.*')
        result = transform(data, [[matcher], inc])
        assert result['key1'] == 2
        assert result['key2'] == 3
        assert result['foo'] == 3

    def test_transform_with_ny_matcher(self):
        """Test transform using ny matcher to match all."""
        data = pmap({'a': 1, 'b': 2, 'c': 3})
        result = transform(data, [[ny], inc])
        assert result['a'] == 2
        assert result['b'] == 3
        assert result['c'] == 4

    def test_transform_with_vector(self):
        """Test transform on vector structure."""
        data = pvector([1, 2, 3])
        result = transform(data, [[0], inc])
        assert result[0] == 2
        assert result[1] == 2
        assert result[2] == 3

    def test_transform_simple_operation(self):
        """Test simple increment operation."""
        data = pmap({'count': 5})
        result = transform(data, [['count'], inc])
        assert result['count'] == 6
