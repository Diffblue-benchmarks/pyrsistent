import pytest
from pyrsistent._transformations import (
    inc, dec, discard, rex, ny,
    _chunks, transform, _do_to_path,
    _items, _get, _get_keys_and_values, _get_arity, _update_structure,
)
from pyrsistent import pmap, pvector, freeze


class TestInc:
    def test_inc_integer(self):
        assert inc(0) == 1

    def test_inc_negative(self):
        assert inc(-5) == -4

    def test_inc_float(self):
        assert inc(1.5) == 2.5


class TestDec:
    def test_dec_integer(self):
        assert dec(1) == 0

    def test_dec_negative(self):
        assert dec(-3) == -4

    def test_dec_float(self):
        assert dec(2.5) == 1.5


class TestDiscard:
    def test_discard_existing_key(self):
        m = pmap({'a': 1, 'b': 2})
        e = m.evolver()
        discard(e, 'a')
        result = e.persistent()
        assert 'a' not in result
        assert result['b'] == 2

    def test_discard_missing_key(self):
        m = pmap({'a': 1})
        e = m.evolver()
        discard(e, 'missing')
        result = e.persistent()
        assert result == m


class TestRex:
    def test_rex_matches(self):
        matcher = rex(r'^foo')
        assert matcher('foobar')

    def test_rex_no_match(self):
        matcher = rex(r'^foo')
        assert not matcher('barfoo')

    def test_rex_non_string_key(self):
        matcher = rex(r'^foo')
        assert matcher(123) is False


class TestNy:
    def test_ny_any_value(self):
        assert ny('anything') is True
        assert ny(42) is True
        assert ny(None) is True


class TestChunks:
    def test_chunks_even(self):
        result = list(_chunks([1, 2, 3, 4], 2))
        assert result == [[1, 2], [3, 4]]

    def test_chunks_odd(self):
        result = list(_chunks([1, 2, 3], 2))
        assert result == [[1, 2], [3]]

    def test_chunks_empty(self):
        result = list(_chunks([], 2))
        assert result == []


class TestItems:
    def test_items_mapping(self):
        m = pmap({'a': 1, 'b': 2})
        result = dict(_items(m))
        assert result == {'a': 1, 'b': 2}

    def test_items_sequence(self):
        v = pvector([10, 20, 30])
        result = _items(v)
        assert result == [(0, 10), (1, 20), (2, 30)]

    def test_items_list(self):
        result = _items([5, 6])
        assert result == [(0, 5), (1, 6)]


class TestGet:
    def test_get_mapping_key(self):
        m = pmap({'a': 1})
        assert _get(m, 'a', None) == 1

    def test_get_mapping_missing_key(self):
        m = pmap({'a': 1})
        assert _get(m, 'b', 'default') == 'default'

    def test_get_sequence_index(self):
        v = pvector([10, 20, 30])
        assert _get(v, 1, None) == 20

    def test_get_sequence_out_of_range(self):
        v = pvector([10])
        assert _get(v, 5, 'default') == 'default'

    def test_get_attribute(self):
        class Obj:
            x = 42
        assert _get(Obj(), 'x', None) == 42


class TestGetArity:
    def test_arity_unary(self):
        def f(x):
            return x
        assert _get_arity(f) == 1

    def test_arity_binary(self):
        def f(x, y):
            return x + y
        assert _get_arity(f) == 2

    def test_arity_with_default(self):
        def f(x, y=10):
            return x + y
        assert _get_arity(f) == 1


class TestGetKeysAndValues:
    def test_non_callable_key(self):
        m = pmap({'a': 1, 'b': 2})
        result = _get_keys_and_values(m, 'a')
        assert result == [('a', 1)]

    def test_unary_predicate(self):
        m = pmap({'a': 1, 'bb': 2, 'a2': 3})
        result = _get_keys_and_values(m, lambda k: k.startswith('a'))
        keys = {k for k, v in result}
        assert 'a' in keys
        assert 'a2' in keys
        assert 'bb' not in keys

    def test_binary_predicate(self):
        m = pmap({'a': 1, 'b': 10, 'c': 5})
        result = _get_keys_and_values(m, lambda k, v: v > 3)
        keys = {k for k, v in result}
        assert 'b' in keys
        assert 'c' in keys
        assert 'a' not in keys

    def test_invalid_arity_predicate(self):
        m = pmap({'a': 1})
        with pytest.raises(ValueError, match="callable in transform path must take 1 or 2 arguments"):
            _get_keys_and_values(m, lambda a, b, c: True)

    def test_non_callable_missing_key(self):
        m = pmap({'a': 1})
        result = _get_keys_and_values(m, 'missing')
        assert len(result) == 1
        assert result[0][0] == 'missing'


class TestTransform:
    def test_transform_simple_set(self):
        m = pmap({'a': 1, 'b': 2})
        result = transform(m, [['a'], 10])
        assert result['a'] == 10
        assert result['b'] == 2

    def test_transform_with_callable(self):
        m = pmap({'a': 1, 'b': 2})
        result = transform(m, [['a'], inc])
        assert result['a'] == 2

    def test_transform_nested(self):
        m = pmap({'a': pmap({'x': 1})})
        result = transform(m, [['a', 'x'], 42])
        assert result['a']['x'] == 42

    def test_transform_multiple(self):
        m = pmap({'a': 1, 'b': 2})
        result = transform(m, [['a'], inc, ['b'], dec])
        assert result['a'] == 2
        assert result['b'] == 1


class TestDoToPath:
    def test_empty_path_callable(self):
        result = _do_to_path(5, [], inc)
        assert result == 6

    def test_empty_path_value(self):
        result = _do_to_path(5, [], 99)
        assert result == 99

    def test_single_path_element(self):
        m = pmap({'a': 1})
        result = _do_to_path(m, ['a'], inc)
        assert result['a'] == 2


class TestUpdateStructure:
    def test_discard_command(self):
        m = pmap({'a': 1, 'b': 2})
        kvs = [('a', 1)]
        result = _update_structure(m, kvs, [], discard)
        assert 'a' not in result
        assert result['b'] == 2

    def test_discard_reversed_order(self):
        v = pvector([10, 20, 30])
        kvs = [(1, 20), (2, 30)]
        result = _update_structure(v, kvs, [], discard)
        assert list(result) == [10]

    def test_update_with_path(self):
        m = pmap({'a': pmap({'x': 1})})
        kvs = [('a', pmap({'x': 1}))]
        result = _update_structure(m, kvs, ['x'], inc)
        assert result['a']['x'] == 2

    def test_discard_missing_key_no_expand(self):
        from pyrsistent._transformations import _EMPTY_SENTINEL
        m = pmap({'a': 1})
        kvs = [('missing', _EMPTY_SENTINEL)]
        result = _update_structure(m, kvs, ['x'], discard)
        assert result == m

    def test_expand_empty_sentinel(self):
        from pyrsistent._transformations import _EMPTY_SENTINEL
        m = pmap({'a': 1})
        kvs = [('b', _EMPTY_SENTINEL)]
        result = _update_structure(m, kvs, ['x'], 42)
        assert result['b'] == pmap({'x': 42})

    def test_no_change_keeps_original(self):
        inner = pmap({'x': 1})
        m = pmap({'a': inner})
        kvs = [('a', inner)]
        result = _update_structure(m, kvs, [], lambda s: s)
        assert result == m


class TestTransformIntegration:
    def test_transform_with_rex_matcher(self):
        m = pmap({'foo1': 1, 'foo2': 2, 'bar': 3})
        result = transform(m, [[rex(r'^foo')], inc])
        assert result['foo1'] == 2
        assert result['foo2'] == 3
        assert result['bar'] == 3

    def test_transform_with_ny_matcher(self):
        m = pmap({'a': 1, 'b': 2})
        result = transform(m, [[ny], inc])
        assert result['a'] == 2
        assert result['b'] == 3

    def test_transform_discard(self):
        m = pmap({'a': 1, 'b': 2, 'c': 3})
        result = transform(m, [['a'], discard])
        assert 'a' not in result
        assert result['b'] == 2

    def test_transform_vector(self):
        v = pvector([1, 2, 3])
        result = transform(v, [[1], inc])
        assert result[1] == 3
