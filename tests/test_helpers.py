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
    assert result == pmap({'a': 1, 'b': 2})


def test_freeze_nested_dict():
    result = freeze({'a': {'b': 2}})
    assert isinstance(result, PMap)
    assert isinstance(result['a'], PMap)


def test_freeze_list():
    result = freeze([1, 2, 3])
    assert isinstance(result, PVector)
    assert result == pvector([1, 2, 3])


def test_freeze_nested_list():
    result = freeze([[1, 2], [3, 4]])
    assert isinstance(result, PVector)
    assert isinstance(result[0], PVector)


def test_freeze_tuple():
    result = freeze((1, 2, 3))
    assert isinstance(result, tuple)
    assert result == (1, 2, 3)


def test_freeze_tuple_with_list():
    result = freeze((1, [2, 3]))
    assert isinstance(result, tuple)
    assert isinstance(result[1], PVector)


def test_freeze_set():
    result = freeze({1, 2, 3})
    assert isinstance(result, PSet)
    assert result == pset({1, 2, 3})


def test_freeze_scalar():
    assert freeze(42) == 42
    assert freeze('hello') == 'hello'
    assert freeze(None) is None


def test_freeze_defaultdict():
    dd = collections.defaultdict(int)
    dd['x'] = 10
    dd['y'] = 20
    result = freeze(dd)
    assert isinstance(result, PMap)
    assert result['x'] == 10
    assert result['y'] == 20


def test_freeze_pmap_strict():
    pm = pmap({'a': [1, 2]})
    result = freeze(pm, strict=True)
    assert isinstance(result, PMap)
    assert isinstance(result['a'], PVector)


def test_freeze_pvector_strict():
    pv = pvector([{'a': 1}])
    result = freeze(pv, strict=True)
    assert isinstance(result, PVector)
    assert isinstance(result[0], PMap)


def test_freeze_pmap_not_strict():
    pm = pmap({'a': [1, 2]})
    result = freeze(pm, strict=False)
    # strict=False: PMap is not re-frozen
    assert result == pm


def test_freeze_pvector_not_strict():
    pv = pvector([{'a': 1}])
    result = freeze(pv, strict=False)
    # strict=False: PVector is not re-frozen
    assert result == pv


def test_freeze_list_not_strict():
    result = freeze([1, 2, 3], strict=False)
    assert isinstance(result, PVector)


def test_freeze_dict_values_are_frozen():
    result = freeze({'a': [1, 2, 3]})
    assert isinstance(result['a'], PVector)


# thaw tests

def test_thaw_pvector():
    pv = pvector([1, 2, 3])
    result = thaw(pv)
    assert isinstance(result, list)
    assert result == [1, 2, 3]


def test_thaw_nested_pvector():
    pv = pvector([pvector([1, 2]), pvector([3, 4])])
    result = thaw(pv)
    assert isinstance(result, list)
    assert isinstance(result[0], list)


def test_thaw_pmap():
    pm = pmap({'a': 1, 'b': 2})
    result = thaw(pm)
    assert isinstance(result, dict)
    assert result == {'a': 1, 'b': 2}


def test_thaw_nested_pmap():
    pm = pmap({'a': pmap({'b': 2})})
    result = thaw(pm)
    assert isinstance(result, dict)
    assert isinstance(result['a'], dict)


def test_thaw_pset():
    ps = pset({1, 2, 3})
    result = thaw(ps)
    assert isinstance(result, set)
    assert result == {1, 2, 3}


def test_thaw_tuple():
    result = thaw((1, 2, 3))
    assert isinstance(result, tuple)
    assert result == (1, 2, 3)


def test_thaw_tuple_with_pvector():
    result = thaw((1, pvector([2, 3])))
    assert isinstance(result, tuple)
    assert isinstance(result[1], list)


def test_thaw_scalar():
    assert thaw(42) == 42
    assert thaw('hello') == 'hello'
    assert thaw(None) is None


def test_thaw_list_strict():
    result = thaw([pmap({'a': 1})], strict=True)
    assert isinstance(result, list)
    assert isinstance(result[0], dict)


def test_thaw_list_not_strict():
    pm = pmap({'a': 1})
    result = thaw([pm], strict=False)
    # strict=False: list elements not thawed
    assert isinstance(result, list)
    assert isinstance(result[0], PMap)


def test_thaw_dict_strict():
    result = thaw({'a': pvector([1, 2])}, strict=True)
    assert isinstance(result, dict)
    assert isinstance(result['a'], list)


def test_thaw_dict_not_strict():
    pv = pvector([1, 2])
    result = thaw({'a': pv}, strict=False)
    assert isinstance(result, dict)
    assert isinstance(result['a'], PVector)


def test_thaw_pmap_values_are_thawed():
    pm = pmap({'a': pvector([1, 2, 3])})
    result = thaw(pm)
    assert isinstance(result['a'], list)


# mutant tests

def test_mutant_basic():
    @mutant
    def add_item(lst, item):
        return lst.append(item)

    pv = pvector([1, 2, 3])
    result = add_item(pv, 4)
    assert isinstance(result, PVector)
    assert result == pvector([1, 2, 3, 4])


def test_mutant_freezes_args():
    received = []

    @mutant
    def capture(x):
        received.append(x)
        return x

    capture([1, 2, 3])
    assert isinstance(received[0], PVector)


def test_mutant_freezes_return():
    @mutant
    def identity(x):
        return x

    result = identity([1, 2, 3])
    assert isinstance(result, PVector)


def test_mutant_kwargs():
    @mutant
    def make_map(**kwargs):
        return kwargs

    result = make_map(a=[1, 2], b=3)
    assert isinstance(result, PMap)
    assert isinstance(result['a'], PVector)


def test_mutant_preserves_function_name():
    @mutant
    def my_function(x):
        return x

    assert my_function.__name__ == 'my_function'


def test_mutant_with_dict_arg():
    @mutant
    def get_value(d, key):
        return d[key]

    result = get_value({'a': [1, 2]}, 'a')
    assert isinstance(result, PVector)
