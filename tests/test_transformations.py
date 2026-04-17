import pytest
from pyrsistent._transformations import (
    inc, dec, discard, rex, ny, _chunks, transform,
    _do_to_path, _items, _get, _get_keys_and_values, _get_arity,
    _update_structure, _EMPTY_SENTINEL,
)
from pyrsistent import pmap, pvector


# --- inc ---

def test_inc_adds_one():
    assert inc(5) == 6


def test_inc_negative():
    assert inc(-1) == 0


# --- dec ---

def test_dec_subtracts_one():
    assert dec(5) == 4


def test_dec_to_negative():
    assert dec(0) == -1


# --- discard ---

def test_discard_existing_key():
    m = pmap({'a': 1, 'b': 2})
    e = m.evolver()
    discard(e, 'a')
    result = e.persistent()
    assert 'a' not in result
    assert result['b'] == 2


def test_discard_missing_key_no_error():
    m = pmap({'a': 1})
    e = m.evolver()
    discard(e, 'nonexistent')
    result = e.persistent()
    assert result == pmap({'a': 1})


# --- rex ---

def test_rex_matches_string():
    matcher = rex(r'^foo')
    assert matcher('foobar')


def test_rex_no_match():
    matcher = rex(r'^foo')
    assert not matcher('barfoo')


def test_rex_non_string_returns_false():
    matcher = rex(r'^foo')
    assert not matcher(42)


# --- ny ---

def test_ny_any_value():
    assert ny('hello') is True


def test_ny_none():
    assert ny(None) is True


# --- _chunks ---

def test_chunks_even_split():
    result = list(_chunks([1, 2, 3, 4], 2))
    assert result == [[1, 2], [3, 4]]


def test_chunks_odd_remainder():
    result = list(_chunks([1, 2, 3], 2))
    assert result == [[1, 2], [3]]


def test_chunks_empty_list():
    result = list(_chunks([], 2))
    assert result == []


# --- transform ---

def test_transform_increment_value():
    m = pmap({'a': 1})
    result = transform(m, [['a'], inc])
    assert result['a'] == 2


def test_transform_multiple_transformations():
    m = pmap({'a': 1, 'b': 10})
    result = transform(m, [['a'], inc, ['b'], dec])
    assert result['a'] == 2
    assert result['b'] == 9


def test_transform_set_value():
    m = pmap({'x': 0})
    result = transform(m, [['x'], 99])
    assert result['x'] == 99


# --- _do_to_path ---

def test_do_to_path_empty_path_callable():
    result = _do_to_path(5, [], inc)
    assert result == 6


def test_do_to_path_empty_path_non_callable():
    result = _do_to_path(5, [], 42)
    assert result == 42


def test_do_to_path_with_key():
    m = pmap({'a': 3})
    result = _do_to_path(m, ['a'], inc)
    assert result['a'] == 4


# --- _items ---

def test_items_mapping():
    m = pmap({'a': 1})
    items = list(_items(m))
    assert ('a', 1) in items


def test_items_sequence():
    v = [10, 20, 30]
    items = list(_items(v))
    assert items == [(0, 10), (1, 20), (2, 30)]


# --- _get ---

def test_get_mapping_existing_key():
    m = pmap({'a': 1})
    assert _get(m, 'a', None) == 1


def test_get_mapping_missing_key():
    m = pmap({'a': 1})
    assert _get(m, 'b', 'default') == 'default'


def test_get_attribute_access():
    class Obj:
        x = 42
    assert _get(Obj(), 'x', None) == 42


def test_get_index_error_returns_default():
    v = pvector([1, 2, 3])
    assert _get(v, 10, 'missing') == 'missing'


# --- _get_keys_and_values ---

def test_get_keys_and_values_non_callable_key():
    m = pmap({'a': 1, 'b': 2})
    result = _get_keys_and_values(m, 'a')
    assert result == [('a', 1)]


def test_get_keys_and_values_missing_key():
    m = pmap({'a': 1})
    result = _get_keys_and_values(m, 'missing')
    assert result == [('missing', _EMPTY_SENTINEL)]


def test_get_keys_and_values_unary_predicate():
    m = pmap({'foo': 1, 'bar': 2})
    result = _get_keys_and_values(m, rex(r'^foo'))
    keys = [k for k, v in result]
    assert 'foo' in keys
    assert 'bar' not in keys


def test_get_keys_and_values_binary_predicate():
    m = pmap({'a': 1, 'b': 3})
    result = _get_keys_and_values(m, lambda k, v: v > 2)
    keys = [k for k, v in result]
    assert 'b' in keys
    assert 'a' not in keys


def test_get_keys_and_values_invalid_arity():
    m = pmap({'a': 1})
    with pytest.raises(ValueError, match="callable in transform path must take 1 or 2 arguments"):
        _get_keys_and_values(m, lambda k, v, w: True)


# --- _get_arity ---

def test_get_arity_zero():
    assert _get_arity(lambda: None) == 0


def test_get_arity_one():
    assert _get_arity(lambda x: x) == 1


def test_get_arity_two():
    assert _get_arity(lambda x, y: x) == 2


# --- _update_structure ---

def test_update_structure_apply_command():
    m = pmap({'a': 1})
    kvs = [('a', 1)]
    result = _update_structure(m, kvs, [], inc)
    assert result['a'] == 2


def test_update_structure_discard_key():
    m = pmap({'a': 1, 'b': 2})
    kvs = [('a', 1)]
    result = _update_structure(m, kvs, [], discard)
    assert 'a' not in result


def test_update_structure_discard_missing_key_skips():
    m = pmap({'a': 1})
    kvs = [('missing', _EMPTY_SENTINEL)]
    result = _update_structure(m, kvs, [], discard)
    assert 'missing' not in result
    assert result == m


def test_update_structure_expand_empty_sentinel():
    m = pmap({'a': 1})
    kvs = [('new', _EMPTY_SENTINEL)]
    result = _update_structure(m, kvs, ['x'], lambda v: 42)
    assert 'new' in result


def test_update_structure_nested_path():
    m = pmap({'a': pmap({'b': 5})})
    kvs = [('a', pmap({'b': 5}))]
    result = _update_structure(m, kvs, ['b'], inc)
    assert result['a']['b'] == 6
