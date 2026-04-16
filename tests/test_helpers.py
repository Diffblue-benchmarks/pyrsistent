import collections
import pytest
from pyrsistent._helpers import freeze, thaw, mutant
from pyrsistent._pmap import pmap, PMap
from pyrsistent._pset import pset, PSet
from pyrsistent._pvector import pvector, PVector


# freeze tests

def test_freeze_dict():
    result = freeze({'a': 1, 'b': 2})
    assert result == pmap({'a': 1, 'b': 2})
    assert isinstance(result, PMap)


def test_freeze_dict_recursive():
    result = freeze({'a': [1, 2], 'b': {'c': 3}})
    assert result == pmap({'a': pvector([1, 2]), 'b': pmap({'c': 3})})


def test_freeze_defaultdict():
    d = collections.defaultdict(int, {'x': 1, 'y': 2})
    result = freeze(d)
    assert isinstance(result, PMap)
    assert result == pmap({'x': 1, 'y': 2})


def test_freeze_list():
    result = freeze([1, 2, 3])
    assert result == pvector([1, 2, 3])
    assert isinstance(result, PVector)


def test_freeze_list_recursive():
    result = freeze([1, [2, 3]])
    assert result == pvector([1, pvector([2, 3])])


def test_freeze_tuple():
    result = freeze((1, 2, 3))
    assert result == (1, 2, 3)
    assert isinstance(result, tuple)


def test_freeze_tuple_recursive():
    result = freeze((1, [2, 3]))
    assert result == (1, pvector([2, 3]))


def test_freeze_set():
    result = freeze({1, 2, 3})
    assert result == pset([1, 2, 3])
    assert isinstance(result, PSet)


def test_freeze_passthrough():
    assert freeze(42) == 42
    assert freeze("hello") == "hello"
    assert freeze(None) is None


def test_freeze_pmap_strict():
    pm = pmap({'a': [1, 2]})
    result = freeze(pm, strict=True)
    assert result == pmap({'a': pvector([1, 2])})


def test_freeze_pvector_strict():
    pv = pvector([1, [2, 3]])
    result = freeze(pv, strict=True)
    assert result == pvector([1, pvector([2, 3])])


def test_freeze_pmap_not_strict():
    pm = pmap({'a': [1, 2]})
    result = freeze(pm, strict=False)
    # When strict=False, pmap is not recursively frozen - returns as-is
    assert result is pm


def test_freeze_pvector_not_strict():
    pv = pvector([1, [2, 3]])
    result = freeze(pv, strict=False)
    assert result is pv


# thaw tests

def test_thaw_pvector():
    result = thaw(pvector([1, 2, 3]))
    assert result == [1, 2, 3]
    assert isinstance(result, list)


def test_thaw_pvector_recursive():
    result = thaw(pvector([1, pvector([2, 3])]))
    assert result == [1, [2, 3]]


def test_thaw_pmap():
    result = thaw(pmap({'a': 1, 'b': 2}))
    assert result == {'a': 1, 'b': 2}
    assert isinstance(result, dict)


def test_thaw_pmap_recursive():
    result = thaw(pmap({'a': pvector([1, 2])}))
    assert result == {'a': [1, 2]}


def test_thaw_tuple():
    result = thaw((1, 2, 3))
    assert result == (1, 2, 3)
    assert isinstance(result, tuple)


def test_thaw_tuple_recursive():
    result = thaw((1, pvector([2, 3])))
    assert result == (1, [2, 3])


def test_thaw_pset():
    result = thaw(pset([1, 2, 3]))
    assert result == {1, 2, 3}
    assert isinstance(result, set)


def test_thaw_passthrough():
    assert thaw(42) == 42
    assert thaw("hello") == "hello"
    assert thaw(None) is None


def test_thaw_list_strict():
    result = thaw([pvector([1, 2]), 3], strict=True)
    assert result == [[1, 2], 3]


def test_thaw_list_not_strict():
    inner = pvector([1, 2])
    result = thaw([inner, 3], strict=False)
    # When strict=False, plain lists are returned as-is (not recursively thawed)
    assert result == [pvector([1, 2]), 3]


def test_thaw_dict_strict():
    result = thaw({'a': pvector([1, 2])}, strict=True)
    assert result == {'a': [1, 2]}


def test_thaw_dict_not_strict():
    inner = pvector([1, 2])
    result = thaw({'a': inner}, strict=False)
    assert result == {'a': pvector([1, 2])}


# mutant decorator tests

def test_mutant_freezes_args_and_return():
    @mutant
    def add_item(v, item):
        return v.append(item)

    pv = pvector([1, 2])
    result = add_item(pv, 3)
    assert result == pvector([1, 2, 3])
    assert isinstance(result, PVector)


def test_mutant_freezes_list_args():
    @mutant
    def identity(x):
        return x

    result = identity([1, 2, 3])
    assert result == pvector([1, 2, 3])


def test_mutant_freezes_kwargs():
    @mutant
    def build_map(**kwargs):
        return kwargs

    result = build_map(a=1, b=[2, 3])
    assert isinstance(result, PMap)
    assert result['b'] == pvector([2, 3])


def test_mutant_preserves_function_name():
    @mutant
    def my_function(x):
        return x

    assert my_function.__name__ == 'my_function'
