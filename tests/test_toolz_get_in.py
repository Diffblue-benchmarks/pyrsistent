import pytest
from pyrsistent._toolz import get_in
from pyrsistent import freeze


def test_get_in_nested_dict():
    coll = {'a': {'b': {'c': 42}}}
    assert get_in(['a', 'b', 'c'], coll) == 42


def test_get_in_single_key():
    coll = {'name': 'Alice'}
    assert get_in(['name'], coll) == 'Alice'


def test_get_in_list_index():
    coll = {'items': ['Apple', 'Orange']}
    assert get_in(['items', 0], coll) == 'Apple'
    assert get_in(['items', 1], coll) == 'Orange'


def test_get_in_missing_key_returns_none():
    coll = {'a': 1}
    assert get_in(['missing'], coll) is None


def test_get_in_missing_key_returns_default():
    coll = {'a': 1}
    assert get_in(['missing'], coll, default=0) == 0


def test_get_in_missing_nested_key_returns_default():
    coll = {'purchase': {'items': []}}
    assert get_in(['purchase', 'total'], coll, 0) == 0


def test_get_in_no_default_raises_key_error():
    with pytest.raises(KeyError):
        get_in(['y'], {}, no_default=True)


def test_get_in_index_error_returns_default():
    coll = {'items': ['Apple']}
    assert get_in(['items', 10], coll) is None


def test_get_in_index_error_no_default_raises():
    coll = [1, 2, 3]
    with pytest.raises(IndexError):
        get_in([10], coll, no_default=True)


def test_get_in_type_error_returns_default():
    coll = {'a': 42}
    assert get_in(['a', 'b'], coll) is None


def test_get_in_type_error_no_default_raises():
    coll = {'a': 42}
    with pytest.raises(TypeError):
        get_in(['a', 'b'], coll, no_default=True)


def test_get_in_empty_keys_returns_coll():
    coll = {'a': 1}
    assert get_in([], coll) == coll


def test_get_in_with_frozen_structure():
    transaction = freeze({
        'name': 'Alice',
        'purchase': {
            'items': ['Apple', 'Orange'],
            'costs': [0.50, 1.25]
        }
    })
    assert get_in(['purchase', 'items', 0], transaction) == 'Apple'
    assert get_in(['name'], transaction) == 'Alice'
    assert get_in(['purchase', 'total'], transaction) is None


def test_get_in_default_none_by_default():
    result = get_in(['nonexistent'], {'a': 1})
    assert result is None


def test_get_in_no_default_false_returns_default():
    result = get_in(['nonexistent'], {'a': 1}, default='fallback', no_default=False)
    assert result == 'fallback'
