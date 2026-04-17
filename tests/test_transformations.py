"""Tests for pyrsistent._transformations module."""

import re
import pytest
from hypothesis import given, strategies as st

from pyrsistent._transformations import (
    inc,
    dec,
    discard,
    rex,
    ny,
    _chunks,
    transform,
    _do_to_path,
    _items,
    _get,
    _get_keys_and_values,
    _get_arity,
    _update_structure,
    _EMPTY_SENTINEL,
)
from pyrsistent import pmap, pvector, m, v


class TestInc:
    """Tests for the inc() function."""

    def test_inc_positive_integer(self):
        """inc() adds one to a positive integer."""
        assert inc(5) == 6

    def test_inc_zero(self):
        """inc() adds one to zero."""
        assert inc(0) == 1

    def test_inc_negative_integer(self):
        """inc() adds one to a negative integer."""
        assert inc(-5) == -4

    def test_inc_float(self):
        """inc() adds one to a float."""
        assert inc(3.5) == 4.5

    @given(st.integers())
    def test_inc_always_increments_by_one(self, x):
        """inc() always returns x + 1 for any integer."""
        assert inc(x) == x + 1


class TestDec:
    """Tests for the dec() function."""

    def test_dec_positive_integer(self):
        """dec() subtracts one from a positive integer."""
        assert dec(5) == 4

    def test_dec_zero(self):
        """dec() subtracts one from zero."""
        assert dec(0) == -1

    def test_dec_negative_integer(self):
        """dec() subtracts one from a negative integer."""
        assert dec(-5) == -6

    def test_dec_float(self):
        """dec() subtracts one from a float."""
        assert dec(3.5) == 2.5

    @given(st.integers())
    def test_dec_always_decrements_by_one(self, x):
        """dec() always returns x - 1 for any integer."""
        assert dec(x) == x - 1


class TestDiscard:
    """Tests for the discard() function."""

    def test_discard_existing_key(self):
        """discard() removes an existing key from evolver."""
        d = {'a': 1, 'b': 2, 'c': 3}
        discard(d, 'b')
        assert d == {'a': 1, 'c': 3}

    def test_discard_missing_key(self):
        """discard() silently does nothing if key doesn't exist."""
        d = {'a': 1, 'b': 2}
        discard(d, 'nonexistent')
        assert d == {'a': 1, 'b': 2}

    def test_discard_from_list(self):
        """discard() removes an element by index from a list."""
        lst = [1, 2, 3, 4]
        discard(lst, 1)
        assert lst == [1, 3, 4]

    def test_discard_invalid_index(self):
        """discard() raises IndexError for invalid index on list (only catches KeyError)."""
        lst = [1, 2, 3]
        with pytest.raises(IndexError):
            discard(lst, 10)


class TestRex:
    """Tests for the rex() function (regex matcher)."""

    def test_rex_matches_string(self):
        """rex() creates a matcher that returns truthy for matching strings."""
        matcher = rex(r"foo.*")
        assert matcher("foobar")  # Returns match object (truthy)

    def test_rex_no_match(self):
        """rex() matcher returns falsy for non-matching strings."""
        matcher = rex(r"foo.*")
        assert not matcher("barfoo")  # Returns None (falsy)

    def test_rex_non_string_input(self):
        """rex() matcher returns False for non-string input."""
        matcher = rex(r"foo.*")
        assert matcher(123) is False
        assert matcher(None) is False

    def test_rex_anchor_behavior(self):
        """rex() uses re.match (anchored at start)."""
        matcher = rex(r"bar")
        assert matcher("bar")  # Match at start
        assert not matcher("foobar")  # No match - doesn't start with bar
        assert matcher("barbaz")  # Match at start

    def test_rex_with_complex_pattern(self):
        """rex() works with complex regex patterns."""
        matcher = rex(r"item_\d+")
        assert matcher("item_123")  # Match
        assert not matcher("item_")  # No match - needs digits
        assert not matcher("item_abc")  # No match - needs digits


class TestNy:
    """Tests for the ny() function (matches any)."""

    def test_ny_with_string(self):
        """ny() returns True for string input."""
        assert ny("anything") is True

    def test_ny_with_integer(self):
        """ny() returns True for integer input."""
        assert ny(42) is True

    def test_ny_with_none(self):
        """ny() returns True for None input."""
        assert ny(None) is True

    def test_ny_with_complex_object(self):
        """ny() returns True for complex object input."""
        assert ny({'key': 'value'}) is True

    @given(st.text() | st.integers() | st.floats(allow_nan=False) | st.booleans())
    def test_ny_always_returns_true(self, x):
        """ny() always returns True regardless of input."""
        assert ny(x) is True


class TestChunks:
    """Tests for the _chunks() function."""

    def test_chunks_even_split(self):
        """_chunks() splits list evenly."""
        result = list(_chunks([1, 2, 3, 4], 2))
        assert result == [[1, 2], [3, 4]]

    def test_chunks_uneven_split(self):
        """_chunks() handles uneven splits correctly."""
        result = list(_chunks([1, 2, 3, 4, 5], 2))
        assert result == [[1, 2], [3, 4], [5]]

    def test_chunks_single_element_chunks(self):
        """_chunks() can create single-element chunks."""
        result = list(_chunks([1, 2, 3], 1))
        assert result == [[1], [2], [3]]

    def test_chunks_empty_list(self):
        """_chunks() returns empty for empty input."""
        result = list(_chunks([], 2))
        assert result == []

    def test_chunks_chunk_size_larger_than_list(self):
        """_chunks() returns one chunk when size exceeds list length."""
        result = list(_chunks([1, 2, 3], 10))
        assert result == [[1, 2, 3]]


class TestTransform:
    """Tests for the transform() function."""

    def test_transform_simple_value_replacement(self):
        """transform() can replace a value at a path."""
        data = pmap({'a': 1, 'b': 2})
        result = transform(data, ['a', 10])
        assert result == pmap({'a': 10, 'b': 2})

    def test_transform_with_function(self):
        """transform() applies a function to the value at path."""
        data = pmap({'a': 1, 'b': 2})
        result = transform(data, ['a', inc])
        assert result == pmap({'a': 2, 'b': 2})

    def test_transform_nested_path(self):
        """transform() works with nested paths."""
        data = pmap({'a': pmap({'b': 1})})
        result = transform(data, [('a', 'b'), 10])
        assert result == pmap({'a': pmap({'b': 10})})

    def test_transform_multiple_transformations(self):
        """transform() applies multiple transformations."""
        data = pmap({'a': 1, 'b': 2})
        result = transform(data, ['a', inc, 'b', dec])
        assert result == pmap({'a': 2, 'b': 1})

    def test_transform_vector(self):
        """transform() works with pvector."""
        data = pvector([1, 2, 3])
        result = transform(data, [(1,), 10])  # path must be a tuple/list
        assert result == pvector([1, 10, 3])


class TestDoToPath:
    """Tests for the _do_to_path() function."""

    def test_do_to_path_empty_path_with_value(self):
        """_do_to_path() returns command directly for empty path."""
        result = _do_to_path(pmap({'a': 1}), [], 99)
        assert result == 99

    def test_do_to_path_empty_path_with_callable(self):
        """_do_to_path() applies callable for empty path."""
        result = _do_to_path(5, [], inc)
        assert result == 6

    def test_do_to_path_single_key(self):
        """_do_to_path() transforms value at single key."""
        data = pmap({'a': 1, 'b': 2})
        result = _do_to_path(data, ['a'], 10)
        assert result == pmap({'a': 10, 'b': 2})

    def test_do_to_path_nested_path(self):
        """_do_to_path() transforms value at nested path."""
        data = pmap({'a': pmap({'b': 1})})
        result = _do_to_path(data, ['a', 'b'], 10)
        assert result == pmap({'a': pmap({'b': 10})})


class TestItems:
    """Tests for the _items() function."""

    def test_items_from_dict(self):
        """_items() returns items from a dictionary."""
        result = list(_items({'a': 1, 'b': 2}))
        assert set(result) == {('a', 1), ('b', 2)}

    def test_items_from_pmap(self):
        """_items() returns items from a pmap."""
        result = list(_items(pmap({'a': 1, 'b': 2})))
        assert set(result) == {('a', 1), ('b', 2)}

    def test_items_from_list(self):
        """_items() returns enumerated items from a list."""
        result = list(_items(['a', 'b', 'c']))
        assert result == [(0, 'a'), (1, 'b'), (2, 'c')]

    def test_items_from_pvector(self):
        """_items() returns enumerated items from a pvector."""
        result = list(_items(pvector(['a', 'b', 'c'])))
        assert result == [(0, 'a'), (1, 'b'), (2, 'c')]

    def test_items_from_tuple(self):
        """_items() returns enumerated items from a tuple."""
        result = list(_items(('a', 'b', 'c')))
        assert result == [(0, 'a'), (1, 'b'), (2, 'c')]


class TestGet:
    """Tests for the _get() function."""

    def test_get_existing_key_from_dict(self):
        """_get() returns value for existing key in dict."""
        result = _get({'a': 1, 'b': 2}, 'a', None)
        assert result == 1

    def test_get_missing_key_from_dict(self):
        """_get() returns default for missing key in dict."""
        result = _get({'a': 1}, 'nonexistent', 'default')
        assert result == 'default'

    def test_get_existing_index_from_list(self):
        """_get() returns value for existing index in list."""
        result = _get([1, 2, 3], 1, None)
        assert result == 2

    def test_get_out_of_bounds_index(self):
        """_get() returns default for out of bounds index."""
        result = _get([1, 2, 3], 10, 'default')
        assert result == 'default'

    def test_get_from_object_attribute(self):
        """_get() can get attribute from object without __getitem__."""
        class Obj:
            x = 10
        result = _get(Obj(), 'x', None)
        assert result == 10

    def test_get_from_pmap(self):
        """_get() returns value from pmap."""
        result = _get(pmap({'a': 1}), 'a', None)
        assert result == 1

    def test_get_from_pvector(self):
        """_get() returns value from pvector."""
        result = _get(pvector([1, 2, 3]), 1, None)
        assert result == 2


class TestGetKeysAndValues:
    """Tests for the _get_keys_and_values() function."""

    def test_get_keys_and_values_non_callable_key(self):
        """_get_keys_and_values() returns single key-value pair for non-callable."""
        data = pmap({'a': 1, 'b': 2})
        result = _get_keys_and_values(data, 'a')
        assert result == [('a', 1)]

    def test_get_keys_and_values_missing_key(self):
        """_get_keys_and_values() returns sentinel for missing key."""
        data = pmap({'a': 1})
        result = _get_keys_and_values(data, 'missing')
        assert len(result) == 1
        assert result[0][0] == 'missing'
        assert result[0][1] is _EMPTY_SENTINEL

    def test_get_keys_and_values_unary_predicate(self):
        """_get_keys_and_values() filters by unary predicate."""
        data = pmap({'a': 1, 'b': 2, 'c': 3})
        result = _get_keys_and_values(data, lambda k: k in ('a', 'c'))
        assert set(result) == {('a', 1), ('c', 3)}

    def test_get_keys_and_values_binary_predicate(self):
        """_get_keys_and_values() filters by binary predicate."""
        data = pmap({'a': 1, 'b': 2, 'c': 3})
        result = _get_keys_and_values(data, lambda k, v: v > 1)
        assert set(result) == {('b', 2), ('c', 3)}

    def test_get_keys_and_values_with_rex_matcher(self):
        """_get_keys_and_values() works with rex matcher."""
        data = pmap({'foo_1': 1, 'foo_2': 2, 'bar': 3})
        result = _get_keys_and_values(data, rex(r'foo_\d+'))
        assert set(result) == {('foo_1', 1), ('foo_2', 2)}

    def test_get_keys_and_values_with_ny_matcher(self):
        """_get_keys_and_values() works with ny matcher (matches all)."""
        data = pmap({'a': 1, 'b': 2})
        result = _get_keys_and_values(data, ny)
        assert set(result) == {('a', 1), ('b', 2)}

    def test_get_keys_and_values_invalid_arity(self):
        """_get_keys_and_values() raises for invalid predicate arity."""
        data = pmap({'a': 1})
        with pytest.raises(ValueError, match="must take 1 or 2 arguments"):
            _get_keys_and_values(data, lambda a, b, c: True)


class TestGetArity:
    """Tests for the _get_arity() function."""

    def test_get_arity_no_args(self):
        """_get_arity() returns 0 for function with no required args."""
        def f():
            pass
        assert _get_arity(f) == 0

    def test_get_arity_one_arg(self):
        """_get_arity() returns 1 for function with one required arg."""
        def f(x):
            pass
        assert _get_arity(f) == 1

    def test_get_arity_two_args(self):
        """_get_arity() returns 2 for function with two required args."""
        def f(x, y):
            pass
        assert _get_arity(f) == 2

    def test_get_arity_with_defaults(self):
        """_get_arity() excludes arguments with defaults."""
        def f(x, y=10):
            pass
        assert _get_arity(f) == 1

    def test_get_arity_all_defaults(self):
        """_get_arity() returns 0 when all args have defaults."""
        def f(x=1, y=2):
            pass
        assert _get_arity(f) == 0

    def test_get_arity_lambda(self):
        """_get_arity() works with lambda functions."""
        assert _get_arity(lambda: None) == 0
        assert _get_arity(lambda x: x) == 1
        assert _get_arity(lambda x, y: x + y) == 2


class TestUpdateStructure:
    """Tests for the _update_structure() function."""

    def test_update_structure_simple_replacement(self):
        """_update_structure() replaces value at key."""
        data = pmap({'a': 1, 'b': 2})
        kvs = [('a', 1)]
        result = _update_structure(data, kvs, [], 10)
        assert result == pmap({'a': 10, 'b': 2})

    def test_update_structure_with_function(self):
        """_update_structure() applies function to value."""
        data = pmap({'a': 1, 'b': 2})
        kvs = [('a', 1)]
        result = _update_structure(data, kvs, [], inc)
        assert result == pmap({'a': 2, 'b': 2})

    def test_update_structure_with_discard(self):
        """_update_structure() removes key when command is discard."""
        data = pmap({'a': 1, 'b': 2, 'c': 3})
        kvs = [('b', 2)]
        result = _update_structure(data, kvs, [], discard)
        assert result == pmap({'a': 1, 'c': 3})

    def test_update_structure_discard_multiple_keys(self):
        """_update_structure() discards multiple keys in reverse order."""
        data = pmap({'a': 1, 'b': 2, 'c': 3})
        kvs = [('a', 1), ('c', 3)]
        result = _update_structure(data, kvs, [], discard)
        assert result == pmap({'b': 2})

    def test_update_structure_nested_path(self):
        """_update_structure() updates nested structures."""
        data = pmap({'a': pmap({'b': 1})})
        kvs = [('a', pmap({'b': 1}))]
        result = _update_structure(data, kvs, ['b'], 10)
        assert result == pmap({'a': pmap({'b': 10})})

    def test_update_structure_creates_path_if_empty(self):
        """_update_structure() creates path with empty pmap if needed."""
        data = pmap({'a': 1})
        kvs = [('new_key', _EMPTY_SENTINEL)]
        result = _update_structure(data, kvs, ['nested'], 'value')
        assert result['new_key'] == pmap({'nested': 'value'})

    def test_update_structure_discard_empty_sentinel_skips(self):
        """_update_structure() skips discard on non-existent keys."""
        data = pmap({'a': 1})
        kvs = [('nonexistent', _EMPTY_SENTINEL)]
        result = _update_structure(data, kvs, [], discard)
        assert result == pmap({'a': 1})

    def test_update_structure_vector_discard(self):
        """_update_structure() discards from vector in reverse order."""
        data = pvector([1, 2, 3, 4, 5])
        kvs = [(1, 2), (3, 4)]
        result = _update_structure(data, kvs, [], discard)
        assert list(result) == [1, 3, 5]


class TestTransformIntegration:
    """Integration tests for transformation operations."""

    def test_transform_with_rex_matcher(self):
        """transform() works with rex matcher for pattern-based updates."""
        data = pmap({'foo_1': 1, 'foo_2': 2, 'bar': 3})
        result = transform(data, [(rex(r'foo_\d+'),), inc])
        assert result == pmap({'foo_1': 2, 'foo_2': 3, 'bar': 3})

    def test_transform_with_ny_matcher(self):
        """transform() works with ny matcher to update all values."""
        data = pmap({'a': 1, 'b': 2})
        result = transform(data, [(ny,), inc])
        assert result == pmap({'a': 2, 'b': 3})

    def test_transform_deeply_nested(self):
        """transform() handles deeply nested structures."""
        data = pmap({
            'level1': pmap({
                'level2': pmap({
                    'value': 1
                })
            })
        })
        result = transform(data, [('level1', 'level2', 'value'), inc])
        assert result['level1']['level2']['value'] == 2

    def test_transform_discard_from_pmap(self):
        """transform() can discard keys from pmap."""
        data = pmap({'a': 1, 'b': 2, 'c': 3})
        result = transform(data, ['b', discard])
        assert result == pmap({'a': 1, 'c': 3})

    def test_transform_discard_from_vector(self):
        """transform() can discard elements from vector."""
        data = pvector([1, 2, 3, 4])
        result = transform(data, [(1,), discard])
        assert list(result) == [1, 3, 4]

    def test_transform_binary_predicate(self):
        """transform() works with binary predicate filtering by value."""
        data = pmap({'a': 1, 'b': 5, 'c': 10})
        result = transform(data, [(lambda k, v: v > 3,), inc])
        assert result == pmap({'a': 1, 'b': 6, 'c': 11})
