import pytest
from pyrsistent._toolz import get_in


def test_get_in_simple_dict():
    result = get_in(['a'], {'a': 1})
    assert result == 1


def test_get_in_nested_dict():
    result = get_in(['a', 'b'], {'a': {'b': 42}})
    assert result == 42


def test_get_in_list_index():
    result = get_in([0], ['x', 'y', 'z'])
    assert result == 'x'


def test_get_in_nested_dict_and_list():
    result = get_in(['items', 1], {'items': ['a', 'b', 'c']})
    assert result == 'b'


def test_get_in_missing_key_returns_default_none():
    result = get_in(['missing'], {'a': 1})
    assert result is None


def test_get_in_missing_key_returns_custom_default():
    result = get_in(['missing'], {'a': 1}, default=0)
    assert result == 0


def test_get_in_missing_nested_key_returns_default():
    result = get_in(['a', 'b', 'c'], {'a': {'b': {}}}, default='fallback')
    assert result == 'fallback'


def test_get_in_index_out_of_range_returns_default():
    result = get_in([10], [1, 2, 3], default='missing')
    assert result == 'missing'


def test_get_in_no_default_raises_key_error():
    with pytest.raises(KeyError):
        get_in(['missing'], {'a': 1}, no_default=True)


def test_get_in_no_default_raises_index_error():
    with pytest.raises(IndexError):
        get_in([99], [1, 2, 3], no_default=True)


def test_get_in_empty_keys_returns_coll():
    result = get_in([], {'a': 1})
    assert result == {'a': 1}


def test_get_in_type_error_returns_default():
    result = get_in(['a', 'b'], {'a': 'not_a_dict'}, default='fallback')
    assert result == 'fallback'


def test_get_in_type_error_no_default_raises():
    with pytest.raises(TypeError):
        get_in(['a', 'b'], {'a': 'not_a_dict'}, no_default=True)
