import pytest
from pyrsistent._transformations import (
    inc, dec, discard, rex, ny, _chunks, transform,
    _do_to_path, _items, _get, _get_keys_and_values, _get_arity,
    _update_structure, _EMPTY_SENTINEL
)
from pyrsistent import pmap, pvector, freeze


# inc tests

def test_inc_integer():
    assert inc(5) == 6


def test_inc_zero():
    assert inc(0) == 1


def test_inc_negative():
    assert inc(-3) == -2


# dec tests

def test_dec_integer():
    assert dec(5) == 4


def test_dec_zero():
    assert dec(0) == -1


def test_dec_negative():
    assert dec(-3) == -4


# discard tests

def test_discard_existing_key():
    m = pmap({'a': 1, 'b': 2})
    e = m.evolver()
    discard(e, 'a')
    result = e.persistent()
    assert 'a' not in result


def test_discard_missing_key():
    m = pmap({'a': 1})
    e = m.evolver()
    discard(e, 'missing')
    result = e.persistent()
    assert result == pmap({'a': 1})


def test_discard_does_not_raise_on_missing():
    m = pmap({})
    e = m.evolver()
    discard(e, 'nonexistent')  # Should not raise


# rex tests

def test_rex_matches_string():
    matcher = rex(r'^foo')
    assert matcher('foobar') is not None


def test_rex_does_not_match():
    matcher = rex(r'^foo')
    assert not matcher('barfoo')


def test_rex_non_string_returns_false():
    matcher = rex(r'^foo')
    assert not matcher(123)


def test_rex_exact_match():
    matcher = rex(r'^test$')
    assert matcher('test')
    assert not matcher('testing')


# ny tests

def test_ny_with_string():
    assert ny('anything') is True


def test_ny_with_number():
    assert ny(42) is True


def test_ny_with_none():
    assert ny(None) is True


# _chunks tests

def test_chunks_even():
    result = list(_chunks([1, 2, 3, 4], 2))
    assert result == [[1, 2], [3, 4]]


def test_chunks_single():
    result = list(_chunks([1, 2, 3], 3))
    assert result == [[1, 2, 3]]


def test_chunks_remainder():
    result = list(_chunks([1, 2, 3], 2))
    assert result == [[1, 2], [3]]


# transform tests

def test_transform_simple_update():
    m = pmap({'a': 1})
    result = transform(m, [['a'], inc])
    assert result['a'] == 2


def test_transform_nested():
    m = freeze({'a': {'b': 1}})
    result = transform(m, [['a', 'b'], inc])
    assert result['a']['b'] == 2


def test_transform_multiple_paths():
    m = pmap({'a': 1, 'b': 2})
    result = transform(m, [['a'], inc, ['b'], dec])
    assert result['a'] == 2
    assert result['b'] == 1


def test_transform_set_value():
    m = pmap({'a': 1})
    result = transform(m, [['a'], 99])
    assert result['a'] == 99


# _do_to_path tests

def test_do_to_path_empty_path_callable():
    result = _do_to_path(5, [], inc)
    assert result == 6


def test_do_to_path_empty_path_value():
    result = _do_to_path(5, [], 42)
    assert result == 42


def test_do_to_path_with_path():
    m = pmap({'a': 1})
    result = _do_to_path(m, ['a'], inc)
    assert result['a'] == 2


# _items tests

def test_items_with_mapping():
    m = pmap({'x': 1, 'y': 2})
    items = list(_items(m))
    assert ('x', 1) in items
    assert ('y', 2) in items


def test_items_with_sequence():
    v = pvector([10, 20, 30])
    items = list(_items(v))
    assert items == [(0, 10), (1, 20), (2, 30)]


def test_items_with_plain_list():
    result = list(_items([5, 6, 7]))
    assert result == [(0, 5), (1, 6), (2, 7)]


# _get tests

def test_get_from_mapping():
    m = pmap({'a': 1})
    assert _get(m, 'a', None) == 1


def test_get_missing_key_returns_default():
    m = pmap({'a': 1})
    assert _get(m, 'b', 'default') == 'default'


def test_get_from_sequence():
    v = pvector([10, 20, 30])
    assert _get(v, 1, None) == 20


def test_get_out_of_range_returns_default():
    v = pvector([10, 20])
    assert _get(v, 5, 'fallback') == 'fallback'


def test_get_attribute_access():
    class Obj:
        x = 42
    assert _get(Obj(), 'x', None) == 42


# _get_keys_and_values tests

def test_get_keys_and_values_non_callable():
    m = pmap({'a': 1, 'b': 2})
    result = _get_keys_and_values(m, 'a')
    assert result == [('a', 1)]


def test_get_keys_and_values_callable_unary():
    m = pmap({'foo': 1, 'bar': 2, 'baz': 3})
    result = _get_keys_and_values(m, rex(r'^ba'))
    keys = [k for k, v in result]
    assert 'bar' in keys
    assert 'baz' in keys
    assert 'foo' not in keys


def test_get_keys_and_values_callable_binary():
    m = pmap({'a': 1, 'b': 2, 'c': 3})
    result = _get_keys_and_values(m, lambda k, v: v > 1)
    keys = [k for k, v in result]
    assert 'b' in keys
    assert 'c' in keys
    assert 'a' not in keys


def test_get_keys_and_values_callable_wrong_arity():
    m = pmap({'a': 1})
    with pytest.raises(ValueError):
        _get_keys_and_values(m, lambda k, v, extra: True)


def test_get_keys_and_values_missing_key():
    m = pmap({'a': 1})
    result = _get_keys_and_values(m, 'missing')
    assert result == [('missing', _EMPTY_SENTINEL)]


def test_get_keys_and_values_ny_matcher():
    m = pmap({'a': 1, 'b': 2})
    result = _get_keys_and_values(m, ny)
    assert len(result) == 2


# _get_arity tests

def test_get_arity_one():
    assert _get_arity(lambda x: x) == 1


def test_get_arity_two():
    assert _get_arity(lambda x, y: x) == 2


def test_get_arity_with_default():
    def f(x, y=10):
        return x
    assert _get_arity(f) == 1


# _update_structure tests

def test_update_structure_simple():
    m = pmap({'a': 1})
    kvs = [('a', 1)]
    result = _update_structure(m, kvs, [], inc)
    assert result['a'] == 2


def test_update_structure_discard():
    m = pmap({'a': 1, 'b': 2})
    kvs = [('a', 1)]
    result = _update_structure(m, kvs, [], discard)
    assert 'a' not in result
    assert result['b'] == 2


def test_update_structure_discard_multiple():
    m = pmap({'a': 1, 'b': 2, 'c': 3})
    kvs = [('a', 1), ('b', 2)]
    result = _update_structure(m, kvs, [], discard)
    assert 'a' not in result
    assert 'b' not in result
    assert result['c'] == 3


def test_update_structure_missing_key_discard():
    m = pmap({'a': 1})
    kvs = [('missing', _EMPTY_SENTINEL)]
    result = _update_structure(m, kvs, [], discard)
    assert result == m


def test_update_structure_expands_empty():
    m = pmap({})
    kvs = [('new_key', _EMPTY_SENTINEL)]
    result = _update_structure(m, kvs, [], 42)
    assert result['new_key'] == 42


def test_update_structure_nested_path():
    m = freeze({'a': {'b': 5}})
    kvs = [('a', m['a'])]
    result = _update_structure(m, kvs, ['b'], inc)
    assert result['a']['b'] == 6
