"""Tests for the helpers module."""
import pytest
import collections
from pyrsistent import freeze, thaw, mutant, pmap, pvector, pset, m, v, s
from pyrsistent._helpers import PMap, PVector, PSet


class TestFreeze:
    """Tests for the freeze function."""

    def test_freeze_dict_returns_pmap(self):
        """Test that freeze converts a dict to pmap."""
        result = freeze({'a': 1, 'b': 2})

        assert isinstance(result, PMap)
        assert result['a'] == 1
        assert result['b'] == 2

    def test_freeze_dict_recursively_freezes_values(self):
        """Test that freeze recursively freezes nested dicts."""
        result = freeze({'outer': {'inner': 1}})

        assert isinstance(result, PMap)
        assert isinstance(result['outer'], PMap)
        assert result['outer']['inner'] == 1

    def test_freeze_empty_dict(self):
        """Test that freeze works with empty dict."""
        result = freeze({})

        assert isinstance(result, PMap)
        assert len(result) == 0

    def test_freeze_list_returns_pvector(self):
        """Test that freeze converts a list to pvector."""
        result = freeze([1, 2, 3])

        assert isinstance(result, PVector)
        assert result[0] == 1
        assert result[1] == 2
        assert result[2] == 3

    def test_freeze_list_recursively_freezes_elements(self):
        """Test that freeze recursively freezes nested lists."""
        result = freeze([1, [2, 3]])

        assert isinstance(result, PVector)
        assert isinstance(result[1], PVector)
        assert result[1][0] == 2
        assert result[1][1] == 3

    def test_freeze_list_with_dict(self):
        """Test that freeze freezes list containing dicts."""
        result = freeze([{'a': 1}, {'b': 2}])

        assert isinstance(result, PVector)
        assert isinstance(result[0], PMap)
        assert result[0]['a'] == 1
        assert isinstance(result[1], PMap)
        assert result[1]['b'] == 2

    def test_freeze_empty_list(self):
        """Test that freeze works with empty list."""
        result = freeze([])

        assert isinstance(result, PVector)
        assert len(result) == 0

    def test_freeze_set_returns_pset(self):
        """Test that freeze converts a set to pset."""
        result = freeze({1, 2, 3})

        assert isinstance(result, PSet)
        assert 1 in result
        assert 2 in result
        assert 3 in result

    def test_freeze_empty_set(self):
        """Test that freeze works with empty set."""
        result = freeze(set())

        assert isinstance(result, PSet)
        assert len(result) == 0

    def test_freeze_tuple_returns_tuple(self):
        """Test that freeze converts a tuple to tuple (recursively)."""
        result = freeze((1, 2, 3))

        assert isinstance(result, tuple)
        assert result[0] == 1
        assert result[1] == 2
        assert result[2] == 3

    def test_freeze_tuple_recursively_freezes_elements(self):
        """Test that freeze recursively freezes nested tuples."""
        result = freeze((1, [2, 3]))

        assert isinstance(result, tuple)
        assert isinstance(result[1], PVector)
        assert result[1][0] == 2
        assert result[1][1] == 3

    def test_freeze_tuple_with_dict(self):
        """Test that freeze freezes tuple containing dicts."""
        result = freeze(({'a': 1}, {'b': 2}))

        assert isinstance(result, tuple)
        assert isinstance(result[0], PMap)
        assert result[0]['a'] == 1
        assert isinstance(result[1], PMap)
        assert result[1]['b'] == 2

    def test_freeze_empty_tuple(self):
        """Test that freeze works with empty tuple."""
        result = freeze(())

        assert isinstance(result, tuple)
        assert len(result) == 0

    def test_freeze_defaultdict_returns_pmap(self):
        """Test that freeze converts a defaultdict to pmap."""
        dd = collections.defaultdict(int, {'a': 1, 'b': 2})
        result = freeze(dd)

        assert isinstance(result, PMap)
        assert result['a'] == 1
        assert result['b'] == 2

    def test_freeze_defaultdict_recursively_freezes_values(self):
        """Test that freeze recursively freezes nested defaultdicts."""
        dd = collections.defaultdict(dict)
        dd['outer'] = {'inner': 1}
        result = freeze(dd)

        assert isinstance(result, PMap)
        assert isinstance(result['outer'], PMap)
        assert result['outer']['inner'] == 1

    def test_freeze_primitive_returns_unchanged(self):
        """Test that freeze returns primitives unchanged."""
        assert freeze(1) == 1
        assert freeze("hello") == "hello"
        assert freeze(3.14) == 3.14
        assert freeze(True) is True
        assert freeze(None) is None

    def test_freeze_nested_complex_structure(self):
        """Test that freeze works with complex nested structures."""
        data = {
            'list': [1, 2, {'nested': [3, 4]}],
            'dict': {'inner': {'deep': 5}},
            'tuple': (6, [7, 8]),
            'set': {9, 10}
        }
        result = freeze(data)

        assert isinstance(result, PMap)
        assert isinstance(result['list'], PVector)
        assert isinstance(result['list'][2], PMap)
        assert isinstance(result['list'][2]['nested'], PVector)
        assert isinstance(result['dict'], PMap)
        assert isinstance(result['dict']['inner'], PMap)
        assert isinstance(result['tuple'], tuple)
        assert isinstance(result['tuple'][1], PVector)
        assert isinstance(result['set'], PSet)

    def test_freeze_strict_true_freezes_pvector(self):
        """Test that freeze with strict=True recursively freezes pvectors."""
        pv = pvector([1, 2, 3])
        result = freeze(pv, strict=True)

        assert isinstance(result, PVector)
        assert result[0] == 1

    def test_freeze_strict_true_freezes_pmap(self):
        """Test that freeze with strict=True recursively freezes pmaps."""
        pm = pmap({'a': 1})
        result = freeze(pm, strict=True)

        assert isinstance(result, PMap)
        assert result['a'] == 1

    def test_freeze_strict_false_returns_primitives_unchanged(self):
        """Test that freeze with strict=False handles primitives."""
        assert freeze(123, strict=False) == 123
        assert freeze("test", strict=False) == "test"


class TestThaw:
    """Tests for the thaw function."""

    def test_thaw_pmap_returns_dict(self):
        """Test that thaw converts a pmap to dict."""
        pm = pmap({'a': 1, 'b': 2})
        result = thaw(pm)

        assert isinstance(result, dict)
        assert result['a'] == 1
        assert result['b'] == 2

    def test_thaw_pmap_recursively_thaws_values(self):
        """Test that thaw recursively thaws nested pmaps."""
        pm = pmap({'outer': pmap({'inner': 1})})
        result = thaw(pm)

        assert isinstance(result, dict)
        assert isinstance(result['outer'], dict)
        assert result['outer']['inner'] == 1

    def test_thaw_empty_pmap(self):
        """Test that thaw works with empty pmap."""
        pm = pmap({})
        result = thaw(pm)

        assert isinstance(result, dict)
        assert len(result) == 0

    def test_thaw_pvector_returns_list(self):
        """Test that thaw converts a pvector to list."""
        pv = pvector([1, 2, 3])
        result = thaw(pv)

        assert isinstance(result, list)
        assert result[0] == 1
        assert result[1] == 2
        assert result[2] == 3

    def test_thaw_pvector_recursively_thaws_elements(self):
        """Test that thaw recursively thaws nested pvectors."""
        pv = pvector([1, pvector([2, 3])])
        result = thaw(pv)

        assert isinstance(result, list)
        assert isinstance(result[1], list)
        assert result[1][0] == 2
        assert result[1][1] == 3

    def test_thaw_pvector_with_pmap(self):
        """Test that thaw thaws pvector containing pmaps."""
        pv = pvector([pmap({'a': 1}), pmap({'b': 2})])
        result = thaw(pv)

        assert isinstance(result, list)
        assert isinstance(result[0], dict)
        assert result[0]['a'] == 1
        assert isinstance(result[1], dict)
        assert result[1]['b'] == 2

    def test_thaw_empty_pvector(self):
        """Test that thaw works with empty pvector."""
        pv = pvector([])
        result = thaw(pv)

        assert isinstance(result, list)
        assert len(result) == 0

    def test_thaw_pset_returns_set(self):
        """Test that thaw converts a pset to set."""
        ps = pset([1, 2, 3])
        result = thaw(ps)

        assert isinstance(result, set)
        assert 1 in result
        assert 2 in result
        assert 3 in result

    def test_thaw_empty_pset(self):
        """Test that thaw works with empty pset."""
        ps = pset([])
        result = thaw(ps)

        assert isinstance(result, set)
        assert len(result) == 0

    def test_thaw_tuple_returns_tuple(self):
        """Test that thaw converts a tuple to tuple (recursively)."""
        result = thaw((1, 2, 3))

        assert isinstance(result, tuple)
        assert result[0] == 1
        assert result[1] == 2
        assert result[2] == 3

    def test_thaw_tuple_recursively_thaws_elements(self):
        """Test that thaw recursively thaws nested tuples."""
        pv = pvector([1, 2])
        result = thaw((1, pv))

        assert isinstance(result, tuple)
        assert isinstance(result[1], list)
        assert result[1][0] == 1
        assert result[1][1] == 2

    def test_thaw_tuple_with_pmap(self):
        """Test that thaw thaws tuple containing pmaps."""
        pm1 = pmap({'a': 1})
        pm2 = pmap({'b': 2})
        result = thaw((pm1, pm2))

        assert isinstance(result, tuple)
        assert isinstance(result[0], dict)
        assert result[0]['a'] == 1
        assert isinstance(result[1], dict)
        assert result[1]['b'] == 2

    def test_thaw_empty_tuple(self):
        """Test that thaw works with empty tuple."""
        result = thaw(())

        assert isinstance(result, tuple)
        assert len(result) == 0

    def test_thaw_primitive_returns_unchanged(self):
        """Test that thaw returns primitives unchanged."""
        assert thaw(1) == 1
        assert thaw("hello") == "hello"
        assert thaw(3.14) == 3.14
        assert thaw(True) is True
        assert thaw(None) is None

    def test_thaw_nested_complex_structure(self):
        """Test that thaw works with complex nested structures."""
        data = pmap({
            'list': pvector([1, 2, pmap({'nested': pvector([3, 4])})]),
            'dict': pmap({'inner': pmap({'deep': 5})}),
            'tuple': (6, pvector([7, 8])),
            'set': pset([9, 10])
        })
        result = thaw(data)

        assert isinstance(result, dict)
        assert isinstance(result['list'], list)
        assert isinstance(result['list'][2], dict)
        assert isinstance(result['list'][2]['nested'], list)
        assert isinstance(result['dict'], dict)
        assert isinstance(result['dict']['inner'], dict)
        assert isinstance(result['tuple'], tuple)
        assert isinstance(result['tuple'][1], list)
        assert isinstance(result['set'], set)

    def test_thaw_strict_true_thaws_lists(self):
        """Test that thaw with strict=True recursively thaws lists."""
        data = [1, 2, [3, 4]]
        result = thaw(data, strict=True)

        assert isinstance(result, list)
        assert result[0] == 1
        assert isinstance(result[2], list)

    def test_thaw_strict_true_thaws_dicts(self):
        """Test that thaw with strict=True recursively thaws dicts."""
        data = {'a': 1, 'b': {'c': 2}}
        result = thaw(data, strict=True)

        assert isinstance(result, dict)
        assert isinstance(result['b'], dict)

    def test_thaw_strict_false_returns_primitives_unchanged(self):
        """Test that thaw with strict=False handles primitives."""
        assert thaw(123, strict=False) == 123
        assert thaw("test", strict=False) == "test"


class TestMutant:
    """Tests for the mutant decorator."""

    def test_mutant_freezes_arguments(self):
        """Test that mutant decorator freezes input arguments."""
        @mutant
        def modify_list(lst):
            lst.append(4)
            return lst

        # Original list should not be modified
        original = [1, 2, 3]
        result = modify_list(original)

        assert original == [1, 2, 3]
        assert isinstance(result, PVector)

    def test_mutant_freezes_dict_arguments(self):
        """Test that mutant decorator freezes dict arguments."""
        @mutant
        def read_dict(d):
            # Cannot modify frozen dict, but can read from it
            value = d['a']
            return {'read_value': value}

        original = {'a': 1}
        result = read_dict(original)

        assert original == {'a': 1}
        assert isinstance(result, PMap)
        assert result['read_value'] == 1

    def test_mutant_freezes_return_value(self):
        """Test that mutant decorator freezes the return value."""
        @mutant
        def create_mutable():
            return [1, 2, 3]

        result = create_mutable()

        assert isinstance(result, PVector)

    def test_mutant_with_multiple_arguments(self):
        """Test that mutant decorator handles multiple arguments."""
        @mutant
        def combine(lst, d):
            # Arguments are frozen, so we can't mutate them
            # Just return them combined
            return {'list': lst, 'dict': d}

        result = combine([1, 2, 3], {'a': 1})

        assert isinstance(result, PMap)
        assert isinstance(result['list'], PVector)
        assert isinstance(result['dict'], PMap)

    def test_mutant_with_kwargs(self):
        """Test that mutant decorator handles keyword arguments."""
        @mutant
        def process(a, b=None):
            return {'a': a, 'b': b}

        result = process(1, b={'c': 2})

        assert isinstance(result, PMap)
        assert result['a'] == 1
        assert isinstance(result['b'], PMap)

    def test_mutant_preserves_function_metadata(self):
        """Test that mutant decorator preserves function metadata."""
        @mutant
        def my_function(x):
            """My docstring."""
            return x

        assert my_function.__name__ == 'my_function'
        assert my_function.__doc__ == 'My docstring.'

    def test_mutant_with_nested_structures(self):
        """Test that mutant decorator freezes nested structures."""
        @mutant
        def process_nested(data):
            return data

        input_data = {'list': [1, 2], 'dict': {'inner': 3}}
        result = process_nested(input_data)

        assert isinstance(result, PMap)
        assert isinstance(result['list'], PVector)
        assert isinstance(result['dict'], PMap)

    def test_mutant_with_empty_containers(self):
        """Test that mutant decorator handles empty containers."""
        @mutant
        def process_empty(lst, d):
            return {'list': lst, 'dict': d}

        result = process_empty([], {})

        assert isinstance(result, PMap)
        assert isinstance(result['list'], PVector)
        assert len(result['list']) == 0
        assert isinstance(result['dict'], PMap)
        assert len(result['dict']) == 0

    def test_mutant_with_primitive_arguments(self):
        """Test that mutant decorator handles primitive arguments."""
        @mutant
        def add(a, b):
            return a + b

        result = add(1, 2)

        assert result == 3

    def test_mutant_with_tuple_arguments(self):
        """Test that mutant decorator handles tuple arguments."""
        @mutant
        def process_tuple(t):
            return t

        input_tuple = (1, [2, 3])
        result = process_tuple(input_tuple)

        assert isinstance(result, tuple)
        assert isinstance(result[1], PVector)

    def test_mutant_inner_f_with_args_and_kwargs(self):
        """Test that inner_f handles both args and kwargs properly."""
        @mutant
        def complex_func(a, b, c=None, d=None):
            return {'a': a, 'b': b, 'c': c, 'd': d}

        result = complex_func([1], {'x': 2}, c=[3], d={'y': 4})

        assert isinstance(result, PMap)
        assert isinstance(result['a'], PVector)
        assert isinstance(result['b'], PMap)
        assert isinstance(result['c'], PVector)
        assert isinstance(result['d'], PMap)
