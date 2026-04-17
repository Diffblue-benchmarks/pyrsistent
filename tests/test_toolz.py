import pytest
from pyrsistent import freeze
from pyrsistent._toolz import get_in


class TestGetIn:
    def test_get_in_nested_dict(self):
        data = freeze({'a': {'b': {'c': 42}}})
        assert get_in(['a', 'b', 'c'], data) == 42

    def test_get_in_single_key(self):
        data = freeze({'name': 'Alice'})
        assert get_in(['name'], data) == 'Alice'

    def test_get_in_list_index(self):
        data = freeze({'items': ['Apple', 'Orange']})
        assert get_in(['items', 0], data) == 'Apple'

    def test_get_in_missing_key_returns_default(self):
        data = freeze({'a': 1})
        assert get_in(['b'], data) is None

    def test_get_in_missing_key_returns_custom_default(self):
        data = freeze({'a': 1})
        assert get_in(['b'], data, default=0) == 0

    def test_get_in_missing_nested_key_returns_default(self):
        data = freeze({'a': {'b': 1}})
        assert get_in(['a', 'c'], data, default='missing') == 'missing'

    def test_get_in_index_out_of_range_returns_default(self):
        data = freeze({'items': [1, 2]})
        assert get_in(['items', 10], data) is None

    def test_get_in_type_error_returns_default(self):
        data = freeze({'items': [1, 2]})
        assert get_in(['items', 'bad_key'], data) is None

    def test_get_in_no_default_raises_key_error(self):
        data = freeze({'a': 1})
        with pytest.raises(KeyError):
            get_in(['b'], data, no_default=True)

    def test_get_in_no_default_raises_index_error(self):
        data = freeze({'items': [1]})
        with pytest.raises(IndexError):
            get_in(['items', 5], data, no_default=True)

    def test_get_in_no_default_raises_type_error(self):
        data = freeze({'items': [1]})
        with pytest.raises(TypeError):
            get_in(['items', 'key'], data, no_default=True)

    def test_get_in_empty_keys_returns_coll(self):
        data = freeze({'a': 1})
        assert get_in([], data) == data

    def test_get_in_with_plain_dict(self):
        data = {'x': {'y': 99}}
        assert get_in(['x', 'y'], data) == 99
