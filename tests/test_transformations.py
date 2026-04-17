import pytest
from pyrsistent._transformations import (
    inc, dec, discard, rex, ny, _chunks, transform,
    _do_to_path, _items, _get, _get_keys_and_values, _get_arity,
    _update_structure, _EMPTY_SENTINEL
)
from pyrsistent._pmap import pmap
from pyrsistent._pvector import pvector


# inc

def test_inc_integer():
    assert inc(5) == 6


def test_inc_zero():
    assert inc(0) == 1


def test_inc_negative():
    assert inc(-3) == -2


# dec

def test_dec_integer():
    assert dec(5) == 4


def test_dec_zero():
    assert dec(0) == -1


def test_dec_negative():
    assert dec(-3) == -4


# discard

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
    assert result == m


# rex

def test_rex_matches_string():
    matcher = rex(r'^foo')
    assert matcher('foobar') is not None


def test_rex_no_match():
    matcher = rex(r'^foo')
    assert not matcher('barfoo')


def test_rex_non_string_returns_false():
    matcher = rex(r'^foo')
    assert not matcher(123)


def test_rex_exact_match():
    matcher = rex(r'^test$')
    assert matcher('test')
    assert not matcher('testing')


# ny

def test_ny_returns_true_for_any():
    assert ny('anything') is True
    assert ny(42) is True
    assert ny(None) is True


# _chunks

def test_chunks_basic():
    result = list(_chunks([1, 2, 3, 4], 2))
    assert result == [[1, 2], [3, 4]]


def test_chunks_uneven():
    result = list(_chunks([1, 2, 3], 2))
    assert result == [[1, 2], [3]]


def test_chunks_single():
    result = list(_chunks([1, 2, 3], 3))
    assert result == [[1, 2, 3]]


# transform

def test_transform_simple_set():
    m = pmap({'a': 1})
    result = transform(m, [['a'], 2])
    assert result['a'] == 2


def test_transform_inc():
    m = pmap({'a': 1})
    result = transform(m, [['a'], inc])
    assert result['a'] == 2


def test_transform_multiple():
    m = pmap({'a': 1, 'b': 2})
    result = transform(m, [['a'], inc, ['b'], dec])
    assert result['a'] == 2
    assert result['b'] == 1


def test_transform_nested():
    m = pmap({'a': pmap({'b': 1})})
    result = transform(m, [['a', 'b'], inc])
    assert result['a']['b'] == 2


# _do_to_path

def test_do_to_path_empty_path_callable():
    result = _do_to_path(5, [], inc)
    assert result == 6


def test_do_to_path_empty_path_value():
    result = _do_to_path(5, [], 10)
    assert result == 10


def test_do_to_path_with_path():
    m = pmap({'a': 1})
    result = _do_to_path(m, ['a'], inc)
    assert result['a'] == 2


# _items

def test_items_mapping():
    m = pmap({'a': 1, 'b': 2})
    items = dict(_items(m))
    assert items == {'a': 1, 'b': 2}


def test_items_sequence():
    v = pvector([10, 20, 30])
    items = list(_items(v))
    assert items == [(0, 10), (1, 20), (2, 30)]


# _get

def test_get_from_mapping():
    m = pmap({'a': 1})
    assert _get(m, 'a', None) == 1


def test_get_missing_key_returns_default():
    m = pmap({'a': 1})
    assert _get(m, 'missing', 'default') == 'default'


def test_get_from_sequence():
    v = pvector([10, 20, 30])
    assert _get(v, 1, None) == 20


def test_get_index_out_of_range():
    v = pvector([10, 20])
    assert _get(v, 5, 'missing') == 'missing'


def test_get_attribute():
    class Obj:
        foo = 42

    assert _get(Obj(), 'foo', None) == 42


# _get_keys_and_values

def test_get_keys_and_values_non_callable():
    m = pmap({'a': 1, 'b': 2})
    result = _get_keys_and_values(m, 'a')
    assert result == [('a', 1)]


def test_get_keys_and_values_unary_predicate():
    m = pmap({'foo': 1, 'bar': 2, 'baz': 3})
    result = _get_keys_and_values(m, rex(r'^b'))
    keys = [k for k, v in result]
    assert 'bar' in keys
    assert 'baz' in keys
    assert 'foo' not in keys


def test_get_keys_and_values_ny_predicate():
    m = pmap({'a': 1, 'b': 2})
    result = _get_keys_and_values(m, ny)
    assert len(result) == 2


def test_get_keys_and_values_binary_predicate():
    m = pmap({'a': 1, 'b': 2})
    result = _get_keys_and_values(m, lambda k, v: v > 1)
    assert result == [('b', 2)]


def test_get_keys_and_values_invalid_arity():
    m = pmap({'a': 1})
    with pytest.raises(ValueError, match="callable in transform path must take 1 or 2 arguments"):
        _get_keys_and_values(m, lambda k, v, x: True)


def test_get_keys_and_values_missing_key():
    m = pmap({'a': 1})
    result = _get_keys_and_values(m, 'missing')
    assert result == [('missing', _EMPTY_SENTINEL)]


# _get_arity

def test_get_arity_one_arg():
    assert _get_arity(lambda x: x) == 1


def test_get_arity_two_args():
    assert _get_arity(lambda x, y: x) == 2


def test_get_arity_no_args():
    assert _get_arity(lambda: None) == 0


def test_get_arity_with_default():
    def f(x, y=1):
        pass
    assert _get_arity(f) == 1


# _update_structure

def test_update_structure_set_value():
    m = pmap({'a': 1, 'b': 2})
    kvs = [('a', 1)]
    result = _update_structure(m, kvs, [], inc)
    assert result['a'] == 2


def test_update_structure_discard():
    m = pmap({'a': 1, 'b': 2})
    kvs = [('a', 1)]
    result = _update_structure(m, kvs, [], discard)
    assert 'a' not in result
    assert result['b'] == 2


def test_update_structure_nested_path():
    m = pmap({'a': pmap({'b': 1})})
    kvs = [('a', m['a'])]
    result = _update_structure(m, kvs, ['b'], inc)
    assert result['a']['b'] == 2


def test_update_structure_missing_key_discard():
    m = pmap({'a': 1})
    kvs = [('missing', _EMPTY_SENTINEL)]
    result = _update_structure(m, kvs, [], discard)
    assert result == m


def test_update_structure_vector_discard_multiple():
    v = pvector([1, 2, 3])
    kvs = list(_items(v))
    result = _update_structure(v, kvs, [], discard)
    assert len(result) == 0
