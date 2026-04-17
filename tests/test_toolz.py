"""Tests for the _toolz module."""
import pytest
from pyrsistent import freeze
from pyrsistent._toolz import get_in


class TestGetIn:
    """Tests for the get_in function."""

    def test_get_in_single_key_dict(self):
        """Test that get_in retrieves a value from a dict with a single key."""
        result = get_in(['name'], {'name': 'Alice', 'age': 30})

        assert result == 'Alice'

    def test_get_in_nested_dict(self):
        """Test that get_in retrieves nested dict values."""
        data = {'purchase': {'items': ['Apple', 'Orange']}}
        result = get_in(['purchase', 'items'], data)

        assert result == ['Apple', 'Orange']

    def test_get_in_nested_dict_with_list_index(self):
        """Test that get_in handles nested dicts with list indexing."""
        transaction = freeze({
            'name': 'Alice',
            'purchase': {
                'items': ['Apple', 'Orange'],
                'costs': [0.50, 1.25]
            },
            'credit card': '5555-1234-1234-1234'
        })
        result = get_in(['purchase', 'items', 0], transaction)

        assert result == 'Apple'

    def test_get_in_list_indexing(self):
        """Test that get_in works with list indexing."""
        data = [[1, 2], [3, 4]]
        result = get_in([0, 1], data)

        assert result == 2

    def test_get_in_missing_dict_key_returns_default(self):
        """Test that get_in returns default when dict key is missing."""
        data = {'a': 1}
        result = get_in(['b'], data)

        assert result is None

    def test_get_in_missing_dict_key_with_custom_default(self):
        """Test that get_in returns custom default when dict key is missing."""
        data = {'purchase': {}}
        result = get_in(['purchase', 'total'], data, 0)

        assert result == 0

    def test_get_in_out_of_range_list_index_returns_default(self):
        """Test that get_in returns default when list index is out of range."""
        data = [[1, 2], [3, 4]]
        result = get_in([0, 5], data)

        assert result is None

    def test_get_in_invalid_list_key_returns_default(self):
        """Test that get_in returns default when accessing list with invalid key type."""
        data = ['Apple', 'Orange']
        result = get_in(['apple'], data)

        assert result is None

    def test_get_in_missing_key_no_default_raises_keyerror(self):
        """Test that get_in raises KeyError when no_default is True and key is missing."""
        data = {'a': 1}
        with pytest.raises(KeyError):
            get_in(['b'], data, no_default=True)

    def test_get_in_out_of_range_index_no_default_raises_indexerror(self):
        """Test that get_in raises IndexError when no_default is True and index is out of range."""
        data = [1, 2, 3]
        with pytest.raises(IndexError):
            get_in([10], data, no_default=True)

    def test_get_in_invalid_type_no_default_raises_typeerror(self):
        """Test that get_in raises TypeError when no_default is True and type error occurs."""
        data = {'nested': {'value': 42}}
        with pytest.raises(TypeError):
            get_in(['nested', 'value', 0], data, no_default=True)

    def test_get_in_empty_keys_returns_collection(self):
        """Test that get_in with empty keys returns the collection itself."""
        data = {'a': 1, 'b': 2}
        result = get_in([], data)

        assert result == data

    def test_get_in_with_frozen_data_structure(self):
        """Test that get_in works with frozen persistent data structures."""
        frozen_data = freeze({'user': {'profile': {'name': 'Bob'}}})
        result = get_in(['user', 'profile', 'name'], frozen_data)

        assert result == 'Bob'

    def test_get_in_complex_nested_structure(self):
        """Test that get_in handles complex nested structures."""
        data = {
            'level1': {
                'level2': {
                    'level3': [1, 2, {'key': 'value'}]
                }
            }
        }
        result = get_in(['level1', 'level2', 'level3', 2, 'key'], data)

        assert result == 'value'

    def test_get_in_nested_list_access(self):
        """Test that get_in handles nested list access correctly."""
        data = [[[1, 2], [3, 4]], [[5, 6], [7, 8]]]
        result = get_in([1, 0, 1], data)

        assert result == 6
