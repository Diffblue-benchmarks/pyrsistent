import pytest
from pyrsistent._toolz import get_in


def test_get_in_nested_dict():
    coll = {'a': {'b': {'c': 42}}}
    assert get_in(['a', 'b', 'c'], coll) == 42


def test_get_in_single_key():
    coll = {'x': 10}
    assert get_in(['x'], coll) == 10


def test_get_in_list_index():
    coll = [1, 2, 3]
    assert get_in([1], coll) == 2


def test_get_in_nested_list():
    coll = {'items': ['Apple', 'Orange']}
    assert get_in(['items', 0], coll) == 'Apple'


def test_get_in_missing_key_returns_default_none():
    coll = {'a': 1}
    assert get_in(['b'], coll) is None


def test_get_in_missing_key_returns_custom_default():
    coll = {}
    assert get_in(['missing'], coll, default=0) == 0


def test_get_in_index_out_of_range_returns_default():
    coll = [1, 2, 3]
    assert get_in([10], coll) is None


def test_get_in_no_default_raises_key_error():
    with pytest.raises(KeyError):
        get_in(['y'], {}, no_default=True)


def test_get_in_no_default_raises_index_error():
    with pytest.raises(IndexError):
        get_in([5], [], no_default=True)


def test_get_in_type_error_returns_default():
    coll = {'a': 1}
    assert get_in(['a', 'b'], coll) is None


def test_get_in_no_default_raises_on_type_error():
    coll = {'a': 1}
    with pytest.raises(TypeError):
        get_in(['a', 'b'], coll, no_default=True)


def test_get_in_empty_keys_returns_coll():
    coll = {'a': 1}
    assert get_in([], coll) == {'a': 1}
