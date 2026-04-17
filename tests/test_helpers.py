import collections
import pytest
from pyrsistent import freeze, thaw, mutant, pmap, pvector, pset, PMap, PVector, PSet


class TestFreeze:
    def test_freeze_dict(self):
        result = freeze({"a": 1, "b": 2})
        assert isinstance(result, PMap)
        assert result["a"] == 1
        assert result["b"] == 2

    def test_freeze_nested_dict(self):
        result = freeze({"a": {"b": 3}})
        assert isinstance(result, PMap)
        assert isinstance(result["a"], PMap)
        assert result["a"]["b"] == 3

    def test_freeze_defaultdict(self):
        dd = collections.defaultdict(int)
        dd["x"] = 10
        dd["y"] = 20
        result = freeze(dd)
        assert isinstance(result, PMap)
        assert result["x"] == 10
        assert result["y"] == 20

    def test_freeze_list(self):
        result = freeze([1, 2, 3])
        assert isinstance(result, PVector)
        assert list(result) == [1, 2, 3]

    def test_freeze_nested_list(self):
        result = freeze([1, [2, 3]])
        assert isinstance(result, PVector)
        assert isinstance(result[1], PVector)

    def test_freeze_tuple(self):
        result = freeze((1, 2, [3]))
        assert isinstance(result, tuple)
        assert result[0] == 1
        assert result[1] == 2
        assert isinstance(result[2], PVector)

    def test_freeze_set(self):
        result = freeze({1, 2, 3})
        assert isinstance(result, PSet)
        assert set(result) == {1, 2, 3}

    def test_freeze_passthrough_scalar(self):
        assert freeze(42) == 42
        assert freeze("hello") == "hello"
        assert freeze(None) is None

    def test_freeze_strict_pmap(self):
        pm = pmap({"a": [1, 2]})
        result = freeze(pm, strict=True)
        assert isinstance(result, PMap)
        assert isinstance(result["a"], PVector)

    def test_freeze_strict_pvector(self):
        pv = pvector([{"a": 1}])
        result = freeze(pv, strict=True)
        assert isinstance(result, PVector)
        assert isinstance(result[0], PMap)

    def test_freeze_non_strict_pmap(self):
        pm = pmap({"a": [1, 2]})
        result = freeze(pm, strict=False)
        # With strict=False, PMap is not dict, so it passes through
        assert isinstance(result, PMap)

    def test_freeze_list_with_dict(self):
        result = freeze([1, {"a": 3}])
        assert result == pvector([1, pmap({"a": 3})])

    def test_freeze_complex_nested(self):
        data = {"items": [1, 2, {"nested": True}], "count": 3}
        result = freeze(data)
        assert isinstance(result, PMap)
        assert isinstance(result["items"], PVector)
        assert isinstance(result["items"][2], PMap)
        assert result["items"][2]["nested"] is True


class TestThaw:
    def test_thaw_pvector(self):
        pv = pvector([1, 2, 3])
        result = thaw(pv)
        assert isinstance(result, list)
        assert result == [1, 2, 3]

    def test_thaw_pmap(self):
        pm = pmap({"a": 1, "b": 2})
        result = thaw(pm)
        assert isinstance(result, dict)
        assert result == {"a": 1, "b": 2}

    def test_thaw_pset(self):
        ps = pset([1, 2, 3])
        result = thaw(ps)
        assert isinstance(result, set)
        assert result == {1, 2, 3}

    def test_thaw_tuple(self):
        t = (1, pvector([2, 3]))
        result = thaw(t)
        assert isinstance(result, tuple)
        assert result[0] == 1
        assert isinstance(result[1], list)
        assert result[1] == [2, 3]

    def test_thaw_passthrough_scalar(self):
        assert thaw(42) == 42
        assert thaw("hello") == "hello"
        assert thaw(None) is None

    def test_thaw_nested(self):
        data = pvector([1, pmap({"a": 3})])
        result = thaw(data)
        assert result == [1, {"a": 3}]

    def test_thaw_strict_list(self):
        result = thaw([1, {"a": 2}], strict=True)
        assert isinstance(result, list)
        assert isinstance(result[1], dict)

    def test_thaw_strict_dict(self):
        result = thaw({"a": [1, 2]}, strict=True)
        assert isinstance(result, dict)
        assert isinstance(result["a"], list)

    def test_thaw_non_strict_list(self):
        result = thaw([1, 2], strict=False)
        # With strict=False, list is not PVector, passes through
        assert result == [1, 2]
        assert isinstance(result, list)

    def test_thaw_pmap_nested_values(self):
        pm = pmap({"a": pvector([1, 2]), "b": pset([3])})
        result = thaw(pm)
        assert isinstance(result, dict)
        assert isinstance(result["a"], list)
        assert isinstance(result["b"], set)


class TestMutant:
    def test_mutant_decorator_basic(self):
        @mutant
        def add_to_list(lst):
            return list(lst) + [4]

        result = add_to_list([1, 2, 3])
        assert isinstance(result, PVector)

    def test_mutant_freezes_args_and_return(self):
        @mutant
        def process(data):
            # data is frozen (PMap), return a plain dict
            return {"key": "value"}

        result = process({"a": 1})
        assert isinstance(result, PMap)
        assert result["key"] == "value"

    def test_mutant_with_kwargs(self):
        @mutant
        def func_with_kwargs(x, option=None):
            return {"x": x, "option": option}

        result = func_with_kwargs({"a": 1}, option={"b": 2})
        assert isinstance(result, PMap)

    def test_mutant_preserves_function_name(self):
        @mutant
        def my_func():
            return {}

        assert my_func.__name__ == "my_func"
