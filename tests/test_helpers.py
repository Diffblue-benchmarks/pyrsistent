"""
Tests for pyrsistent._helpers module (freeze, thaw, mutant functions).
"""
import collections
import pytest
from pyrsistent import freeze, thaw, mutant, pmap, pvector, pset, PMap, PVector, PSet


class TestFreeze:
    """Tests for the freeze function."""

    def test_freeze_dict_returns_pmap(self):
        result = freeze({'a': 1, 'b': 2})

        assert isinstance(result, PMap)
        assert result['a'] == 1
        assert result['b'] == 2

    def test_freeze_dict_recursively_freezes_values(self):
        result = freeze({'outer': {'inner': 1}})

        assert isinstance(result, PMap)
        assert isinstance(result['outer'], PMap)
        assert result['outer']['inner'] == 1

    def test_freeze_defaultdict_returns_pmap(self):
        d = collections.defaultdict(list)
        d['a'] = 1
        d['b'] = 2

        result = freeze(d)

        assert isinstance(result, PMap)
        assert result['a'] == 1
        assert result['b'] == 2

    def test_freeze_list_returns_pvector(self):
        result = freeze([1, 2, 3])

        assert isinstance(result, PVector)
        assert list(result) == [1, 2, 3]

    def test_freeze_list_recursively_freezes_elements(self):
        result = freeze([1, {'a': 2}, [3, 4]])

        assert isinstance(result, PVector)
        assert isinstance(result[1], PMap)
        assert isinstance(result[2], PVector)

    def test_freeze_set_returns_pset(self):
        result = freeze({1, 2, 3})

        assert isinstance(result, PSet)
        assert set(result) == {1, 2, 3}

    def test_freeze_tuple_returns_tuple_with_frozen_elements(self):
        result = freeze((1, {'a': 2}, [3, 4]))

        assert isinstance(result, tuple)
        assert result[0] == 1
        assert isinstance(result[1], PMap)
        assert isinstance(result[2], PVector)

    def test_freeze_nested_tuple_recursively_freezes(self):
        result = freeze((1, (2, [3])))

        assert isinstance(result, tuple)
        assert isinstance(result[1], tuple)
        assert isinstance(result[1][1], PVector)

    def test_freeze_primitive_returns_unchanged(self):
        assert freeze(42) == 42
        assert freeze("string") == "string"
        assert freeze(3.14) == 3.14
        assert freeze(None) is None

    def test_freeze_empty_dict(self):
        result = freeze({})

        assert isinstance(result, PMap)
        assert len(result) == 0

    def test_freeze_empty_list(self):
        result = freeze([])

        assert isinstance(result, PVector)
        assert len(result) == 0

    def test_freeze_empty_set(self):
        result = freeze(set())

        assert isinstance(result, PSet)
        assert len(result) == 0

    def test_freeze_already_frozen_pmap_strict_true(self):
        original = pmap({'a': [1, 2]})
        result = freeze(original, strict=True)

        assert isinstance(result, PMap)
        assert isinstance(result['a'], PVector)

    def test_freeze_already_frozen_pvector_strict_true(self):
        original = pvector([{'a': 1}])
        result = freeze(original, strict=True)

        assert isinstance(result, PVector)
        assert isinstance(result[0], PMap)

    def test_freeze_strict_false_does_not_recurse_into_pmap(self):
        original = pmap({'a': [1, 2]})
        result = freeze(original, strict=False)

        assert result is original

    def test_freeze_strict_false_does_not_recurse_into_pvector(self):
        original = pvector([{'a': 1}])
        result = freeze(original, strict=False)

        assert result is original


class TestThaw:
    """Tests for the thaw function."""

    def test_thaw_pmap_returns_dict(self):
        result = thaw(pmap({'a': 1, 'b': 2}))

        assert isinstance(result, dict)
        assert result == {'a': 1, 'b': 2}

    def test_thaw_pmap_recursively_thaws_values(self):
        result = thaw(pmap({'outer': pmap({'inner': 1})}))

        assert isinstance(result, dict)
        assert isinstance(result['outer'], dict)
        assert result['outer']['inner'] == 1

    def test_thaw_pvector_returns_list(self):
        result = thaw(pvector([1, 2, 3]))

        assert isinstance(result, list)
        assert result == [1, 2, 3]

    def test_thaw_pvector_recursively_thaws_elements(self):
        result = thaw(pvector([1, pmap({'a': 2}), pvector([3, 4])]))

        assert isinstance(result, list)
        assert isinstance(result[1], dict)
        assert isinstance(result[2], list)

    def test_thaw_pset_returns_set(self):
        result = thaw(pset([1, 2, 3]))

        assert isinstance(result, set)
        assert result == {1, 2, 3}

    def test_thaw_tuple_returns_tuple_with_thawed_elements(self):
        result = thaw((1, pmap({'a': 2}), pvector([3, 4])))

        assert isinstance(result, tuple)
        assert result[0] == 1
        assert isinstance(result[1], dict)
        assert isinstance(result[2], list)

    def test_thaw_nested_tuple_recursively_thaws(self):
        result = thaw((1, (2, pvector([3]))))

        assert isinstance(result, tuple)
        assert isinstance(result[1], tuple)
        assert isinstance(result[1][1], list)

    def test_thaw_primitive_returns_unchanged(self):
        assert thaw(42) == 42
        assert thaw("string") == "string"
        assert thaw(3.14) == 3.14
        assert thaw(None) is None

    def test_thaw_empty_pmap(self):
        result = thaw(pmap({}))

        assert isinstance(result, dict)
        assert len(result) == 0

    def test_thaw_empty_pvector(self):
        result = thaw(pvector([]))

        assert isinstance(result, list)
        assert len(result) == 0

    def test_thaw_empty_pset(self):
        result = thaw(pset([]))

        assert isinstance(result, set)
        assert len(result) == 0

    def test_thaw_strict_true_recurses_into_dict(self):
        original = {'a': pvector([1, 2])}
        result = thaw(original, strict=True)

        assert isinstance(result, dict)
        assert isinstance(result['a'], list)

    def test_thaw_strict_true_recurses_into_list(self):
        original = [pmap({'a': 1})]
        result = thaw(original, strict=True)

        assert isinstance(result, list)
        assert isinstance(result[0], dict)

    def test_thaw_strict_false_does_not_recurse_into_dict(self):
        original = {'a': pvector([1, 2])}
        result = thaw(original, strict=False)

        assert result is original

    def test_thaw_strict_false_does_not_recurse_into_list(self):
        original = [pmap({'a': 1})]
        result = thaw(original, strict=False)

        assert result is original


class TestMutant:
    """Tests for the mutant decorator."""

    def test_mutant_freezes_return_value(self):
        @mutant
        def return_dict():
            return {'a': 1}

        result = return_dict()

        assert isinstance(result, PMap)

    def test_mutant_freezes_positional_args(self):
        @mutant
        def get_list(lst):
            return lst

        original = [1, 2, 3]
        result = get_list(original)

        assert isinstance(result, PVector)
        assert list(result) == [1, 2, 3]
        assert original == [1, 2, 3]  # Original unchanged

    def test_mutant_freezes_keyword_args(self):
        @mutant
        def process_kwargs(**kwargs):
            return kwargs

        result = process_kwargs(a=[1, 2], b={'x': 1})

        assert isinstance(result, PMap)
        assert isinstance(result['a'], PVector)
        assert isinstance(result['b'], PMap)

    def test_mutant_preserves_function_name(self):
        @mutant
        def my_function():
            return {}

        assert my_function.__name__ == 'my_function'

    def test_mutant_handles_nested_structures(self):
        @mutant
        def create_nested():
            return {'outer': [1, {'inner': 2}]}

        result = create_nested()

        assert isinstance(result, PMap)
        assert isinstance(result['outer'], PVector)
        assert isinstance(result['outer'][1], PMap)

    def test_mutant_multiple_args(self):
        @mutant
        def combine(a, b, c):
            return [a, b, c]

        result = combine([1], {'x': 2}, (3,))

        assert isinstance(result, PVector)
        assert isinstance(result[0], PVector)
        assert isinstance(result[1], PMap)
        assert isinstance(result[2], tuple)

    def test_mutant_mixed_args_kwargs(self):
        @mutant
        def mixed(pos_arg, kw_arg=None):
            return {'pos': pos_arg, 'kw': kw_arg}

        result = mixed([1, 2], kw_arg={'a': 3})

        assert isinstance(result, PMap)
        assert isinstance(result['pos'], PVector)
        assert isinstance(result['kw'], PMap)


class TestFreezeThawRoundtrip:
    """Tests for freeze/thaw roundtrip behavior."""

    def test_freeze_thaw_dict_roundtrip(self):
        original = {'a': 1, 'b': {'c': 2}}
        frozen = freeze(original)
        thawed = thaw(frozen)

        assert thawed == original

    def test_freeze_thaw_list_roundtrip(self):
        original = [1, [2, 3], {'a': 4}]
        frozen = freeze(original)
        thawed = thaw(frozen)

        assert thawed == original

    def test_freeze_thaw_set_roundtrip(self):
        original = {1, 2, 3}
        frozen = freeze(original)
        thawed = thaw(frozen)

        assert thawed == original

    def test_freeze_thaw_tuple_roundtrip(self):
        original = (1, [2], {'a': 3})
        frozen = freeze(original)
        thawed = thaw(frozen)

        assert thawed == original
