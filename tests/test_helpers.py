import collections
import pytest
from pyrsistent._helpers import freeze, thaw, mutant
from pyrsistent._pmap import PMap, pmap
from pyrsistent._pset import PSet, pset
from pyrsistent._pvector import PVector, pvector


# freeze tests

def test_freeze_dict():
    result = freeze({'a': 1, 'b': 2})
    assert isinstance(result, PMap)
    assert result['a'] == 1
    assert result['b'] == 2


def test_freeze_dict_recursive():
    result = freeze({'a': [1, 2], 'b': {'c': 3}})
    assert isinstance(result, PMap)
    assert isinstance(result['a'], PVector)
    assert isinstance(result['b'], PMap)


def test_freeze_list():
    result = freeze([1, 2, 3])
    assert isinstance(result, PVector)
    assert list(result) == [1, 2, 3]


def test_freeze_list_recursive():
    result = freeze([1, [2, 3]])
    assert isinstance(result, PVector)
    assert isinstance(result[1], PVector)


def test_freeze_tuple():
    result = freeze((1, 2, 3))
    assert isinstance(result, tuple)
    assert result == (1, 2, 3)


def test_freeze_tuple_recursive():
    result = freeze((1, [2, 3]))
    assert isinstance(result, tuple)
    assert isinstance(result[1], PVector)


def test_freeze_set():
    result = freeze({1, 2, 3})
    assert isinstance(result, PSet)
    assert set(result) == {1, 2, 3}


def test_freeze_primitive():
    assert freeze(42) == 42
    assert freeze('hello') == 'hello'
    assert freeze(None) is None


def test_freeze_defaultdict():
    d = collections.defaultdict(int)
    d['a'] = 1
    d['b'] = 2
    result = freeze(d)
    assert isinstance(result, PMap)
    assert result['a'] == 1


def test_freeze_pmap_strict():
    pm = pmap({'a': [1, 2]})
    result = freeze(pm, strict=True)
    assert isinstance(result, PMap)
    assert isinstance(result['a'], PVector)


def test_freeze_pmap_not_strict():
    pm = pmap({'a': [1, 2]})
    result = freeze(pm, strict=False)
    assert isinstance(result, PMap)
    assert result['a'] == [1, 2]


def test_freeze_pvector_strict():
    pv = pvector([1, [2, 3]])
    result = freeze(pv, strict=True)
    assert isinstance(result, PVector)
    assert isinstance(result[1], PVector)


def test_freeze_pvector_not_strict():
    pv = pvector([1, [2, 3]])
    result = freeze(pv, strict=False)
    # When not strict, pvector is not re-frozen
    assert isinstance(result, PVector)
    assert result[1] == [2, 3]


# thaw tests

def test_thaw_pvector():
    pv = pvector([1, 2, 3])
    result = thaw(pv)
    assert isinstance(result, list)
    assert result == [1, 2, 3]


def test_thaw_pvector_recursive():
    pv = pvector([1, pvector([2, 3])])
    result = thaw(pv)
    assert isinstance(result, list)
    assert isinstance(result[1], list)


def test_thaw_pmap():
    pm = pmap({'a': 1, 'b': 2})
    result = thaw(pm)
    assert isinstance(result, dict)
    assert result == {'a': 1, 'b': 2}


def test_thaw_pmap_recursive():
    pm = pmap({'a': pvector([1, 2])})
    result = thaw(pm)
    assert isinstance(result, dict)
    assert isinstance(result['a'], list)


def test_thaw_pset():
    ps = pset([1, 2, 3])
    result = thaw(ps)
    assert isinstance(result, set)
    assert result == {1, 2, 3}


def test_thaw_tuple():
    result = thaw((1, 2, 3))
    assert isinstance(result, tuple)
    assert result == (1, 2, 3)


def test_thaw_tuple_recursive():
    result = thaw((1, pvector([2, 3])))
    assert isinstance(result, tuple)
    assert isinstance(result[1], list)


def test_thaw_primitive():
    assert thaw(42) == 42
    assert thaw('hello') == 'hello'
    assert thaw(None) is None


def test_thaw_list_strict():
    result = thaw([1, pvector([2, 3])], strict=True)
    assert isinstance(result, list)
    assert isinstance(result[1], list)


def test_thaw_list_not_strict():
    result = thaw([1, pvector([2, 3])], strict=False)
    assert isinstance(result, list)
    assert isinstance(result[1], PVector)


def test_thaw_dict_strict():
    result = thaw({'a': pvector([1, 2])}, strict=True)
    assert isinstance(result, dict)
    assert isinstance(result['a'], list)


def test_thaw_dict_not_strict():
    result = thaw({'a': pvector([1, 2])}, strict=False)
    assert isinstance(result, dict)
    assert isinstance(result['a'], PVector)


# mutant tests

def test_mutant_decorator_returns_frozen():
    @mutant
    def add_to_list(lst):
        lst = lst.append(4)
        return lst

    result = add_to_list([1, 2, 3])
    assert isinstance(result, PVector)


def test_mutant_freezes_arguments():
    received = []

    @mutant
    def capture(arg):
        received.append(arg)
        return arg

    capture([1, 2, 3])
    assert isinstance(received[0], PVector)


def test_mutant_freezes_kwargs():
    received = {}

    @mutant
    def capture(**kwargs):
        received.update(kwargs)
        return kwargs

    capture(a=[1, 2])
    assert isinstance(received['a'], PVector)


def test_mutant_preserves_function_name():
    @mutant
    def my_function(x):
        return x

    assert my_function.__name__ == 'my_function'


def test_mutant_with_dict_arg():
    @mutant
    def identity(d):
        return d

    result = identity({'a': 1})
    assert isinstance(result, PMap)


def test_mutant_with_nested_structures():
    @mutant
    def identity(x):
        return x

    result = identity({'a': [1, 2, 3]})
    assert isinstance(result, PMap)
    assert isinstance(result['a'], PVector)
