"""
Tests for pyrsistent._toolz module (get_in function).
"""
import pytest
from pyrsistent import freeze, pmap, pvector
from pyrsistent._toolz import get_in


class TestGetIn:
    """Tests for the get_in function."""

    def test_get_in_nested_dict_returns_value(self):
        data = {'a': {'b': {'c': 42}}}

        result = get_in(['a', 'b', 'c'], data)

        assert result == 42

    def test_get_in_single_key_returns_value(self):
        data = {'name': 'Alice'}

        result = get_in(['name'], data)

        assert result == 'Alice'

    def test_get_in_list_index_returns_value(self):
        data = {'items': ['apple', 'banana', 'cherry']}

        result = get_in(['items', 1], data)

        assert result == 'banana'

    def test_get_in_mixed_dict_and_list(self):
        data = {'users': [{'name': 'Alice'}, {'name': 'Bob'}]}

        result = get_in(['users', 0, 'name'], data)

        assert result == 'Alice'

    def test_get_in_empty_keys_returns_collection(self):
        data = {'a': 1}

        result = get_in([], data)

        assert result == data

    def test_get_in_missing_key_returns_default_none(self):
        data = {'a': 1}

        result = get_in(['b'], data)

        assert result is None

    def test_get_in_missing_nested_key_returns_default_none(self):
        data = {'a': {'b': 1}}

        result = get_in(['a', 'c'], data)

        assert result is None

    def test_get_in_missing_key_returns_custom_default(self):
        data = {'a': 1}

        result = get_in(['b'], data, default='not found')

        assert result == 'not found'

    def test_get_in_missing_key_returns_zero_default(self):
        data = {'purchase': {'items': ['Apple']}}

        result = get_in(['purchase', 'total'], data, 0)

        assert result == 0

    def test_get_in_index_out_of_range_returns_default(self):
        data = {'items': [1, 2, 3]}

        result = get_in(['items', 10], data)

        assert result is None

    def test_get_in_type_error_returns_default(self):
        data = {'items': ['Apple', 'Orange']}

        result = get_in(['items', 'apple'], data)

        assert result is None

    def test_get_in_no_default_raises_key_error(self):
        data = {'a': 1}

        with pytest.raises(KeyError) as exc_info:
            get_in(['y'], data, no_default=True)

        assert exc_info.value.args[0] == 'y'

    def test_get_in_no_default_raises_index_error(self):
        data = {'items': [1, 2]}

        with pytest.raises(IndexError):
            get_in(['items', 10], data, no_default=True)

    def test_get_in_no_default_raises_type_error(self):
        data = {'items': [1, 2]}

        with pytest.raises(TypeError):
            get_in(['items', 'invalid_key'], data, no_default=True)

    def test_get_in_works_with_frozen_pmap(self):
        data = freeze({'name': 'Alice', 'purchase': {'items': ['Apple', 'Orange']}})

        result = get_in(['purchase', 'items', 0], data)

        assert result == 'Apple'

    def test_get_in_works_with_pmap_and_pvector(self):
        data = pmap({'items': pvector(['a', 'b', 'c'])})

        result = get_in(['items', 2], data)

        assert result == 'c'

    def test_get_in_deeply_nested_structure(self):
        data = {'level1': {'level2': {'level3': {'level4': 'deep_value'}}}}

        result = get_in(['level1', 'level2', 'level3', 'level4'], data)

        assert result == 'deep_value'

    def test_get_in_with_none_value_in_path(self):
        data = {'a': {'b': None}}

        result = get_in(['a', 'b', 'c'], data, default='fallback')

        assert result == 'fallback'
