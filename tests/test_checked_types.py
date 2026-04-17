"""
Tests for pyrsistent/_checked_types.py covering uncovered lines.
"""
import pickle
from enum import Enum

import pytest

from pyrsistent._checked_types import (
    CheckedType,
    InvariantException,
    CheckedTypeError,
    CheckedKeyTypeError,
    CheckedValueTypeError,
    maybe_parse_user_type,
    maybe_parse_many_user_types,
    _store_types,
    _merge_invariant_results,
    wrap_invariant,
    _all_dicts,
    store_invariants,
    _get_class,
    get_type,
    get_types,
    _check_types,
    _invariant_errors,
    _invariant_errors_iterable,
    optional,
    _checked_type_create,
    CheckedPVector,
    CheckedPSet,
    CheckedPMap,
    _restore_pickle,
)
from pyrsistent._pvector import python_pvector


# ---------------------------------------------------------------------------
# Type fixtures
# ---------------------------------------------------------------------------

class IntVector(CheckedPVector):
    __type__ = int


class PositiveIntVector(CheckedPVector):
    __type__ = int
    __invariant__ = lambda n: (n > 0, 'Not positive')


class IntSet(CheckedPSet):
    __type__ = int


class PositiveIntSet(CheckedPSet):
    __type__ = int
    __invariant__ = lambda n: (n > 0, 'Not positive')


class IntToStrMap(CheckedPMap):
    __key_type__ = int
    __value_type__ = str


class IntToIntMap(CheckedPMap):
    __key_type__ = int
    __value_type__ = int
    __invariant__ = lambda k, v: (v > 0, 'Value not positive')


class IntVectorToStrMap(CheckedPMap):
    __key_type__ = int
    __value_type__ = IntVector


# ---------------------------------------------------------------------------
# CheckedType abstract methods
# ---------------------------------------------------------------------------

def test_checked_type_create_raises_not_implemented():
    with pytest.raises(NotImplementedError):
        CheckedType.create(None)


def test_checked_type_serialize_raises_not_implemented():
    with pytest.raises(NotImplementedError):
        CheckedType.serialize(object())


# ---------------------------------------------------------------------------
# _restore_pickle
# ---------------------------------------------------------------------------

def test_restore_pickle_creates_int_vector():
    result = _restore_pickle(IntVector, [1, 2, 3])
    assert isinstance(result, IntVector)
    assert list(result) == [1, 2, 3]


def test_restore_pickle_creates_int_set():
    result = _restore_pickle(IntSet, [1, 2])
    assert isinstance(result, IntSet)
    assert 1 in result


def test_restore_pickle_creates_map():
    result = _restore_pickle(IntToStrMap, {1: 'one'})
    assert isinstance(result, IntToStrMap)
    assert result[1] == 'one'


# ---------------------------------------------------------------------------
# InvariantException
# ---------------------------------------------------------------------------

def test_invariant_exception_init_defaults():
    exc = InvariantException()
    assert exc.invariant_errors == ()
    assert exc.missing_fields == ()


def test_invariant_exception_init_with_error_codes():
    exc = InvariantException(error_codes=['err1', 'err2'])
    assert 'err1' in exc.invariant_errors
    assert 'err2' in exc.invariant_errors


def test_invariant_exception_init_with_callable_error_codes():
    exc = InvariantException(error_codes=[lambda: 'dynamic'])
    assert exc.invariant_errors == ('dynamic',)


def test_invariant_exception_init_with_missing_fields():
    exc = InvariantException(missing_fields=['field_a', 'field_b'])
    assert 'field_a' in exc.missing_fields
    assert 'field_b' in exc.missing_fields


def test_invariant_exception_str_includes_errors():
    exc = InvariantException(error_codes=['err1'], missing_fields=['f1'])
    s = str(exc)
    assert 'err1' in s
    assert 'f1' in s


def test_invariant_exception_str_empty():
    exc = InvariantException()
    s = str(exc)
    assert 'invariant_errors' in s
    assert 'missing_fields' in s


# ---------------------------------------------------------------------------
# maybe_parse_user_type
# ---------------------------------------------------------------------------

def test_maybe_parse_user_type_plain_type():
    assert maybe_parse_user_type(int) == [int]


def test_maybe_parse_user_type_string():
    assert maybe_parse_user_type('some.module.Class') == ['some.module.Class']


def test_maybe_parse_user_type_enum_subclass():
    class MyEnum(Enum):
        A = 1

    result = maybe_parse_user_type(MyEnum)
    assert result == [MyEnum]


def test_maybe_parse_user_type_list_of_types():
    result = maybe_parse_user_type([int, str])
    assert int in result
    assert str in result


def test_maybe_parse_user_type_tuple_of_types():
    result = maybe_parse_user_type((int, float))
    assert int in result
    assert float in result


def test_maybe_parse_user_type_invalid_raises_type_error():
    with pytest.raises(TypeError):
        maybe_parse_user_type(42)


# ---------------------------------------------------------------------------
# maybe_parse_many_user_types
# ---------------------------------------------------------------------------

def test_maybe_parse_many_user_types_list():
    result = maybe_parse_many_user_types([int, str])
    assert int in result
    assert str in result


def test_maybe_parse_many_user_types_single():
    result = maybe_parse_many_user_types([int])
    assert int in result


# ---------------------------------------------------------------------------
# _store_types
# ---------------------------------------------------------------------------

def test_store_types_with_source():
    dct = {'__type__': int}
    _store_types(dct, [], '_checked_types', '__type__')
    assert int in dct['_checked_types']


def test_store_types_without_source():
    dct = {}
    _store_types(dct, [], '_checked_types', '__type__')
    assert dct['_checked_types'] == ()


def test_store_types_inherits_from_bases():
    class Base:
        __type__ = int

    dct = {}
    _store_types(dct, [Base], '_checked_types', '__type__')
    assert int in dct['_checked_types']


# ---------------------------------------------------------------------------
# _merge_invariant_results
# ---------------------------------------------------------------------------

def test_merge_invariant_results_all_pass():
    verdict, data = _merge_invariant_results([(True, 'ok1'), (True, 'ok2')])
    assert verdict is True
    assert data == ()


def test_merge_invariant_results_some_fail():
    verdict, data = _merge_invariant_results([(True, 'ok'), (False, 'err1')])
    assert verdict is False
    assert 'err1' in data


def test_merge_invariant_results_all_fail():
    verdict, data = _merge_invariant_results([(False, 'err1'), (False, 'err2')])
    assert verdict is False
    assert 'err1' in data
    assert 'err2' in data


def test_merge_invariant_results_empty():
    verdict, data = _merge_invariant_results([])
    assert verdict is True
    assert data == ()


# ---------------------------------------------------------------------------
# wrap_invariant
# ---------------------------------------------------------------------------

def test_wrap_invariant_single_bool_result_pass():
    inv = lambda x: (True, 'ok')
    wrapped = wrap_invariant(inv)
    assert wrapped(1) == (True, 'ok')


def test_wrap_invariant_single_bool_result_fail():
    inv = lambda x: (False, 'nope')
    wrapped = wrap_invariant(inv)
    assert wrapped(1) == (False, 'nope')


def test_wrap_invariant_multiple_results_some_fail():
    inv = lambda x: [(True, 'ok'), (False, 'err')]
    wrapped = wrap_invariant(inv)
    verdict, data = wrapped(1)
    assert verdict is False
    assert 'err' in data


def test_wrap_invariant_multiple_results_all_pass():
    inv = lambda x: [(True, 'ok1'), (True, 'ok2')]
    wrapped = wrap_invariant(inv)
    verdict, data = wrapped(1)
    assert verdict is True


# ---------------------------------------------------------------------------
# _all_dicts
# ---------------------------------------------------------------------------

def test_all_dicts_single_class():
    class A:
        x = 1

    dicts = list(_all_dicts([A]))
    assert A.__dict__ in dicts


def test_all_dicts_with_bases():
    class A:
        x = 1

    class B(A):
        y = 2

    dicts = list(_all_dicts([B]))
    assert B.__dict__ in dicts
    assert A.__dict__ in dicts


def test_all_dicts_no_duplicates():
    class A:
        _unique_dedup_marker = True

    class B(A):
        pass

    class C(A):
        pass

    dicts = list(_all_dicts([B, C]))
    # A's dict has _unique_dedup_marker; it should appear exactly once (deduplication)
    count = sum(1 for d in dicts if '_unique_dedup_marker' in d)
    assert count == 1


def test_all_dicts_empty():
    dicts = list(_all_dicts([]))
    assert dicts == []


# ---------------------------------------------------------------------------
# store_invariants
# ---------------------------------------------------------------------------

def test_store_invariants_single():
    inv = lambda x: (True, 'ok')
    dct = {'__invariant__': inv}
    store_invariants(dct, [], '_checked_invariants', '__invariant__')
    assert len(dct['_checked_invariants']) == 1


def test_store_invariants_no_invariant():
    dct = {}
    store_invariants(dct, [], '_checked_invariants', '__invariant__')
    assert dct['_checked_invariants'] == ()


def test_store_invariants_non_callable_raises():
    dct = {'__invariant__': 'not_callable'}
    with pytest.raises(TypeError):
        store_invariants(dct, [], '_checked_invariants', '__invariant__')


def test_store_invariants_inherits_from_bases():
    inv = lambda x: (True, 'ok')

    class Base:
        __invariant__ = inv

    dct = {}
    store_invariants(dct, [Base], '_checked_invariants', '__invariant__')
    assert len(dct['_checked_invariants']) == 1


# ---------------------------------------------------------------------------
# CheckedTypeError
# ---------------------------------------------------------------------------

def test_checked_type_error_attributes():
    err = CheckedTypeError(list, [str], float, 3.14, 'msg')
    assert err.source_class is list
    assert err.expected_types == [str]
    assert err.actual_type is float
    assert err.actual_value == 3.14


def test_checked_key_type_error_is_checked_type_error():
    err = CheckedKeyTypeError(dict, [int], str, 'key', 'bad key')
    assert isinstance(err, CheckedTypeError)
    assert isinstance(err, TypeError)


def test_checked_value_type_error_is_checked_type_error():
    err = CheckedValueTypeError(list, [int], str, 'val', 'bad val')
    assert isinstance(err, CheckedTypeError)


# ---------------------------------------------------------------------------
# _get_class
# ---------------------------------------------------------------------------

def test_get_class_valid_dotted_path():
    cls = _get_class('pyrsistent._pmap.PMap')
    from pyrsistent._pmap import PMap
    assert cls is PMap


def test_get_class_another_module():
    cls = _get_class('pyrsistent._pset.PSet')
    from pyrsistent._pset import PSet
    assert cls is PSet


# ---------------------------------------------------------------------------
# get_type
# ---------------------------------------------------------------------------

def test_get_type_with_type_object():
    assert get_type(int) is int
    assert get_type(str) is str


def test_get_type_with_string():
    result = get_type('pyrsistent._pmap.PMap')
    from pyrsistent._pmap import PMap
    assert result is PMap


# ---------------------------------------------------------------------------
# get_types
# ---------------------------------------------------------------------------

def test_get_types_with_types():
    result = get_types([int, str, float])
    assert result == [int, str, float]


def test_get_types_with_string():
    result = get_types(['pyrsistent._pmap.PMap'])
    from pyrsistent._pmap import PMap
    assert PMap in result


def test_get_types_empty():
    assert get_types([]) == []


# ---------------------------------------------------------------------------
# _check_types
# ---------------------------------------------------------------------------

def test_check_types_valid_single_type():
    _check_types([1, 2, 3], [int], list)


def test_check_types_valid_multiple_types():
    _check_types([1, 'a', 2.0], [int, str, float], list)


def test_check_types_empty_expected_no_error():
    _check_types([1, 'a', None], [], list)


def test_check_types_invalid_raises_default_exception():
    with pytest.raises(CheckedValueTypeError):
        _check_types(['a', 'b'], [int], list)


def test_check_types_invalid_raises_custom_exception():
    with pytest.raises(CheckedKeyTypeError):
        _check_types(['a'], [int], dict, CheckedKeyTypeError)


def test_check_types_error_message():
    with pytest.raises(CheckedValueTypeError) as exc_info:
        _check_types(['oops'], [int], list)
    assert 'int' in str(exc_info.value)


# ---------------------------------------------------------------------------
# _invariant_errors
# ---------------------------------------------------------------------------

def test_invariant_errors_no_violation():
    result = _invariant_errors(5, [lambda x: (True, 'ok')])
    assert result == []


def test_invariant_errors_with_violation():
    result = _invariant_errors(-1, [lambda x: (x > 0, 'Negative')])
    assert 'Negative' in result


def test_invariant_errors_multiple_invariants():
    invs = [
        lambda x: (x > 0, 'Must be positive'),
        lambda x: (x < 100, 'Must be < 100'),
    ]
    result = _invariant_errors(-5, invs)
    assert 'Must be positive' in result
    assert 'Must be < 100' not in result


# ---------------------------------------------------------------------------
# _invariant_errors_iterable
# ---------------------------------------------------------------------------

def test_invariant_errors_iterable_no_violations():
    result = _invariant_errors_iterable([1, 2, 3], [lambda x: (x > 0, 'Negative')])
    assert result == []


def test_invariant_errors_iterable_with_violations():
    result = _invariant_errors_iterable([-1, 2, -3], [lambda x: (x > 0, 'Negative')])
    assert len(result) == 2


def test_invariant_errors_iterable_empty():
    result = _invariant_errors_iterable([], [lambda x: (False, 'err')])
    assert result == []


# ---------------------------------------------------------------------------
# optional
# ---------------------------------------------------------------------------

def test_optional_single_type():
    result = optional(int)
    assert int in result
    assert type(None) in result


def test_optional_multiple_types():
    result = optional(int, str, float)
    assert int in result
    assert str in result
    assert float in result
    assert type(None) in result


def test_optional_returns_tuple():
    assert isinstance(optional(int), tuple)


# ---------------------------------------------------------------------------
# CheckedPVector
# ---------------------------------------------------------------------------

def test_checked_pvector_create_list():
    v = IntVector([1, 2, 3])
    assert list(v) == [1, 2, 3]


def test_checked_pvector_create_empty():
    v = IntVector()
    assert list(v) == []


def test_checked_pvector_create_type_error():
    with pytest.raises(CheckedValueTypeError):
        IntVector([1, 'two', 3])


def test_checked_pvector_invariant_violation():
    with pytest.raises(InvariantException):
        PositiveIntVector([-1, 2, 3])


def test_checked_pvector_set():
    v = IntVector([1, 2, 3])
    v2 = v.set(1, 10)
    assert list(v2) == [1, 10, 3]


def test_checked_pvector_set_type_error():
    v = IntVector([1, 2, 3])
    with pytest.raises(CheckedValueTypeError):
        v.set(1, 'nope')


def test_checked_pvector_append():
    v = IntVector([1, 2])
    v2 = v.append(3)
    assert list(v2) == [1, 2, 3]


def test_checked_pvector_append_type_error():
    v = IntVector([1, 2])
    with pytest.raises(CheckedValueTypeError):
        v.append('nope')


def test_checked_pvector_extend():
    v = IntVector([1, 2])
    v2 = v.extend([3, 4])
    assert list(v2) == [1, 2, 3, 4]


def test_checked_pvector_extend_type_error():
    v = IntVector([1, 2])
    with pytest.raises(CheckedValueTypeError):
        v.extend(['a', 'b'])


def test_checked_pvector_serialize_plain():
    v = IntVector([1, 2, 3])
    assert v.serialize() == [1, 2, 3]


def test_checked_pvector_serialize_nested_checked_type():
    class Inner(CheckedPVector):
        __type__ = int

    class Outer(CheckedPVector):
        __type__ = Inner

    outer = Outer([Inner([1, 2]), Inner([3])])
    result = outer.serialize()
    assert result == [[1, 2], [3]]


def test_checked_pvector_reduce_pickle():
    v = IntVector([1, 2, 3])
    pickled = pickle.dumps(v)
    unpickled = pickle.loads(pickled)
    assert isinstance(unpickled, IntVector)
    assert list(unpickled) == [1, 2, 3]


def test_checked_pvector_repr():
    v = IntVector([1, 2, 3])
    assert repr(v) == 'IntVector([1, 2, 3])'


def test_checked_pvector_str_equals_repr():
    v = IntVector([1, 2])
    assert str(v) == repr(v)


def test_checked_pvector_evolver_returns_evolver():
    v = IntVector([1, 2, 3])
    e = v.evolver()
    assert isinstance(e, CheckedPVector.Evolver)


def test_checked_pvector_evolver_setitem():
    v = IntVector([1, 2, 3])
    e = v.evolver()
    e[1] = 10
    result = e.persistent()
    assert list(result) == [1, 10, 3]


def test_checked_pvector_evolver_setitem_type_error():
    v = IntVector([1, 2, 3])
    e = v.evolver()
    with pytest.raises(CheckedValueTypeError):
        e[1] = 'bad'


def test_checked_pvector_evolver_append():
    v = IntVector([1, 2])
    e = v.evolver()
    e.append(3)
    result = e.persistent()
    assert list(result) == [1, 2, 3]


def test_checked_pvector_evolver_extend():
    v = IntVector([1])
    e = v.evolver()
    e.extend([2, 3])
    result = e.persistent()
    assert list(result) == [1, 2, 3]


def test_checked_pvector_evolver_persistent_invariant_error():
    e = CheckedPVector.Evolver(PositiveIntVector, python_pvector())
    e._invariant_errors.append('error_data')
    with pytest.raises(InvariantException):
        e.persistent()


def test_checked_pvector_evolver_persistent_no_changes():
    v = IntVector([1, 2, 3])
    e = v.evolver()
    result = e.persistent()
    assert list(result) == [1, 2, 3]


def test_checked_pvector_create_classmethod():
    v = IntVector.create([1, 2, 3])
    assert isinstance(v, IntVector)
    assert list(v) == [1, 2, 3]


def test_checked_pvector_create_already_instance():
    v = IntVector([1, 2, 3])
    v2 = IntVector.create(v)
    assert v is v2


def test_checked_pvector_create_with_nested_checked_type():
    class Inner(CheckedPVector):
        __type__ = int

    class Outer(CheckedPVector):
        __type__ = Inner

    result = Outer.create([[1, 2], [3, 4]])
    assert isinstance(result[0], Inner)
    assert list(result[0]) == [1, 2]


# ---------------------------------------------------------------------------
# CheckedPSet
# ---------------------------------------------------------------------------

def test_checked_pset_create():
    s = IntSet([1, 2, 3])
    assert 1 in s
    assert 2 in s
    assert 3 in s


def test_checked_pset_create_empty():
    s = IntSet()
    assert len(s) == 0


def test_checked_pset_type_error():
    with pytest.raises(CheckedValueTypeError):
        IntSet([1, 'a'])


def test_checked_pset_invariant_violation():
    with pytest.raises(InvariantException):
        PositiveIntSet([-1, 2])


def test_checked_pset_repr_has_class_name():
    s = IntSet([1, 2])
    assert 'IntSet' in repr(s)


def test_checked_pset_str_equals_repr():
    s = IntSet([1])
    assert str(s) == repr(s)


def test_checked_pset_serialize_plain():
    s = IntSet([1, 2, 3])
    result = s.serialize()
    assert isinstance(result, set)
    assert result == {1, 2, 3}


def test_checked_pset_serialize_nested_checked_type():
    class IntSetOfSets(CheckedPSet):
        __type__ = int

    # Nested: a vector containing a set
    class VecSet(CheckedPVector):
        __type__ = IntSetOfSets

    inner = IntSetOfSets([1, 2])
    outer = VecSet([inner])
    result = outer.serialize()
    assert result == [{1, 2}]


def test_checked_pset_reduce_pickle():
    s = IntSet([1, 2, 3])
    pickled = pickle.dumps(s)
    unpickled = pickle.loads(pickled)
    assert isinstance(unpickled, IntSet)
    assert 1 in unpickled


def test_checked_pset_evolver():
    s = IntSet([1, 2])
    e = s.evolver()
    assert isinstance(e, CheckedPSet.Evolver)


def test_checked_pset_evolver_add():
    s = IntSet([1, 2])
    e = s.evolver()
    e.add(3)
    result = e.persistent()
    assert 3 in result


def test_checked_pset_evolver_add_type_error():
    s = IntSet([1, 2])
    e = s.evolver()
    with pytest.raises(CheckedValueTypeError):
        e.add('nope')


def test_checked_pset_evolver_persistent_with_invariant_error():
    e = CheckedPSet.Evolver(PositiveIntSet, IntSet())
    e._invariant_errors.append('bad')
    with pytest.raises(InvariantException):
        e.persistent()


def test_checked_pset_evolver_persistent_no_changes():
    s = IntSet([1, 2])
    e = s.evolver()
    result = e.persistent()
    assert 1 in result
    assert 2 in result


def test_checked_pset_create_classmethod():
    s = IntSet.create([1, 2, 3])
    assert isinstance(s, IntSet)
    assert 1 in s


def test_checked_pset_create_already_instance():
    s = IntSet([1, 2])
    s2 = IntSet.create(s)
    assert s is s2


# ---------------------------------------------------------------------------
# CheckedPMap
# ---------------------------------------------------------------------------

def test_checked_pmap_create():
    m = IntToStrMap({1: 'one', 2: 'two'})
    assert m[1] == 'one'
    assert m[2] == 'two'


def test_checked_pmap_create_empty():
    m = IntToStrMap()
    assert len(m) == 0


def test_checked_pmap_key_type_error():
    with pytest.raises(CheckedKeyTypeError):
        IntToStrMap({'bad_key': 'val'})


def test_checked_pmap_value_type_error():
    with pytest.raises(CheckedValueTypeError):
        IntToStrMap({1: 42})


def test_checked_pmap_invariant_violation():
    with pytest.raises(InvariantException):
        IntToIntMap({1: -1})


def test_checked_pmap_evolver():
    m = IntToStrMap({1: 'one'})
    e = m.evolver()
    assert isinstance(e, CheckedPMap.Evolver)


def test_checked_pmap_evolver_set():
    m = IntToStrMap({1: 'one'})
    e = m.evolver()
    e.set(2, 'two')
    result = e.persistent()
    assert result[2] == 'two'


def test_checked_pmap_evolver_set_key_type_error():
    m = IntToStrMap({1: 'one'})
    e = m.evolver()
    with pytest.raises(CheckedKeyTypeError):
        e.set('bad', 'val')


def test_checked_pmap_evolver_set_value_type_error():
    m = IntToStrMap({1: 'one'})
    e = m.evolver()
    with pytest.raises(CheckedValueTypeError):
        e.set(2, 99)


def test_checked_pmap_evolver_persistent_no_changes():
    m = IntToStrMap({1: 'one'})
    e = m.evolver()
    result = e.persistent()
    assert result[1] == 'one'


def test_checked_pmap_evolver_persistent_with_invariant_error():
    e = CheckedPMap.Evolver(IntToIntMap, IntToIntMap())
    e._invariant_errors.append('bad_data')
    with pytest.raises(InvariantException):
        e.persistent()


def test_checked_pmap_repr():
    m = IntToStrMap({1: 'one'})
    assert 'IntToStrMap' in repr(m)


def test_checked_pmap_str_equals_repr():
    m = IntToStrMap({1: 'one'})
    assert str(m) == repr(m)


def test_checked_pmap_serialize_plain():
    m = IntToStrMap({1: 'one', 2: 'two'})
    result = m.serialize()
    assert isinstance(result, dict)
    assert result[1] == 'one'


def test_checked_pmap_serialize_with_checked_value():
    m = IntVectorToStrMap({1: IntVector([10, 20])})
    result = m.serialize()
    assert result[1] == [10, 20]


def test_checked_pmap_reduce_pickle():
    m = IntToStrMap({1: 'one', 2: 'two'})
    pickled = pickle.dumps(m)
    unpickled = pickle.loads(pickled)
    assert isinstance(unpickled, IntToStrMap)
    assert unpickled[1] == 'one'


def test_checked_pmap_create_classmethod():
    m = IntToStrMap.create({1: 'one', 2: 'two'})
    assert isinstance(m, IntToStrMap)
    assert m[1] == 'one'


def test_checked_pmap_create_already_instance():
    m = IntToStrMap({1: 'one'})
    m2 = IntToStrMap.create(m)
    assert m is m2


def test_checked_pmap_create_with_nested_checked_value():
    class InnerVec(CheckedPVector):
        __type__ = int

    class VecMap(CheckedPMap):
        __key_type__ = int
        __value_type__ = InnerVec

    result = VecMap.create({1: [1, 2, 3]})
    assert isinstance(result[1], InnerVec)
    assert list(result[1]) == [1, 2, 3]


def test_checked_pmap_create_with_nested_checked_key():
    class KeyVec(CheckedPVector):
        __type__ = int

    class MapWithCheckedKey(CheckedPMap):
        __key_type__ = KeyVec
        __value_type__ = str

    key = KeyVec([1, 2])
    result = MapWithCheckedKey.create({key: 'val'})
    assert result[key] == 'val'
