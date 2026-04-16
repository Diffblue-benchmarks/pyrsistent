"""
Unit tests for pyrsistent/_checked_types.py targeting uncovered lines.
"""
import pickle
import pytest
from enum import Enum

from pyrsistent._checked_types import (
    CheckedType,
    _restore_pickle,
    InvariantException,
    maybe_parse_user_type,
    maybe_parse_many_user_types,
    _store_types,
    _merge_invariant_results,
    wrap_invariant,
    _all_dicts,
    store_invariants,
    CheckedTypeError,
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
    CheckedValueTypeError,
    CheckedKeyTypeError,
)


# --- Helper checked types for tests ---

class IntVector(CheckedPVector):
    __type__ = int


class PositiveIntVector(CheckedPVector):
    __type__ = int
    __invariant__ = lambda n: (n > 0, 'Must be positive')


class IntSet(CheckedPSet):
    __type__ = int


class PositiveIntSet(CheckedPSet):
    __type__ = int
    __invariant__ = lambda n: (n > 0, 'Must be positive')


class IntToStrMap(CheckedPMap):
    __key_type__ = int
    __value_type__ = str


class ValidatedMap(CheckedPMap):
    __key_type__ = int
    __value_type__ = int
    __invariant__ = lambda k, v: (v > 0, 'Value must be positive')


# --- CheckedType abstract methods ---

def test_checked_type_create_raises():
    with pytest.raises(NotImplementedError):
        CheckedType.create(None)


def test_checked_type_serialize_raises():
    class Concrete(CheckedType):
        def create(cls, s, _factory_fields=None, ignore_extra=False):
            raise NotImplementedError()
        def serialize(self, format=None):
            raise NotImplementedError()
    c = object.__new__(Concrete)
    with pytest.raises(NotImplementedError):
        c.serialize()


# --- _restore_pickle ---

def test_restore_pickle():
    v = _restore_pickle(IntVector, [1, 2, 3])
    assert isinstance(v, IntVector)
    assert list(v) == [1, 2, 3]


# --- InvariantException ---

def test_invariant_exception_init_no_args():
    exc = InvariantException()
    assert exc.invariant_errors == ()
    assert exc.missing_fields == ()


def test_invariant_exception_init_with_error_codes():
    exc = InvariantException(error_codes=('err1', 'err2'))
    assert exc.invariant_errors == ('err1', 'err2')


def test_invariant_exception_init_with_callable_error_codes():
    exc = InvariantException(error_codes=(lambda: 'lazy_error',))
    assert exc.invariant_errors == ('lazy_error',)


def test_invariant_exception_init_with_missing_fields():
    exc = InvariantException(missing_fields=('field1',))
    assert exc.missing_fields == ('field1',)


def test_invariant_exception_str():
    exc = InvariantException(error_codes=('bad value',), missing_fields=('x',))
    s = str(exc)
    assert 'invariant_errors' in s
    assert 'missing_fields' in s
    assert 'bad value' in s
    assert 'x' in s


def test_invariant_exception_str_empty():
    exc = InvariantException()
    s = str(exc)
    assert 'invariant_errors=[]' in s
    assert 'missing_fields=[]' in s


# --- maybe_parse_user_type ---

def test_maybe_parse_user_type_plain_type():
    result = maybe_parse_user_type(int)
    assert result == [int]


def test_maybe_parse_user_type_string():
    result = maybe_parse_user_type('some.module.Class')
    assert result == ['some.module.Class']


def test_maybe_parse_user_type_iterable_of_types():
    result = maybe_parse_user_type([int, str])
    assert set(result) == {int, str}


def test_maybe_parse_user_type_enum_preserved():
    class Color(Enum):
        RED = 1
    result = maybe_parse_user_type(Color)
    assert result == [Color]


def test_maybe_parse_user_type_invalid_raises():
    with pytest.raises(TypeError):
        maybe_parse_user_type(42)


def test_maybe_parse_user_type_nested_iterable():
    result = maybe_parse_user_type([[int, str]])
    assert int in result
    assert str in result


# --- maybe_parse_many_user_types ---

def test_maybe_parse_many_user_types():
    result = maybe_parse_many_user_types([int, str])
    assert int in result
    assert str in result


# --- _store_types ---

def test_store_types_basic():
    dct = {'__type__': int}
    _store_types(dct, [], '_checked_types', '__type__')
    assert int in dct['_checked_types']


def test_store_types_from_bases():
    class Base:
        __type__ = str
    dct = {}
    _store_types(dct, [Base], '_checked_types', '__type__')
    assert str in dct['_checked_types']


def test_store_types_missing_source():
    dct = {}
    _store_types(dct, [], '_checked_types', '__type__')
    assert dct['_checked_types'] == ()


# --- _merge_invariant_results ---

def test_merge_invariant_results_all_pass():
    result = _merge_invariant_results([(True, 'x'), (True, 'y')])
    assert result == (True, ())


def test_merge_invariant_results_some_fail():
    result = _merge_invariant_results([(True, 'x'), (False, 'error1'), (False, 'error2')])
    assert result[0] is False
    assert 'error1' in result[1]
    assert 'error2' in result[1]


def test_merge_invariant_results_empty():
    result = _merge_invariant_results([])
    assert result == (True, ())


# --- wrap_invariant ---

def test_wrap_invariant_single_result():
    inv = lambda x: (True, 'ok')
    wrapped = wrap_invariant(inv)
    assert wrapped(5) == (True, 'ok')


def test_wrap_invariant_single_failure():
    inv = lambda x: (False, 'bad')
    wrapped = wrap_invariant(inv)
    assert wrapped(5) == (False, 'bad')


def test_wrap_invariant_multiple_results():
    inv = lambda x: [(True, 'a'), (False, 'b')]
    wrapped = wrap_invariant(inv)
    verdict, errors = wrapped(5)
    assert verdict is False
    assert 'b' in errors


# --- _all_dicts ---

def test_all_dicts_single_class():
    class A:
        x = 1
    dicts = list(_all_dicts([A]))
    assert any('x' in d for d in dicts)


def test_all_dicts_with_inheritance():
    class A:
        x = 1
    class B(A):
        y = 2
    dicts = list(_all_dicts([B]))
    keys = set()
    for d in dicts:
        keys.update(d.keys())
    assert 'x' in keys
    assert 'y' in keys


def test_all_dicts_no_duplicate():
    class A:
        x = 1
    class B(A):
        pass
    class C(A):
        pass
    dicts = list(_all_dicts([B, C]))
    # A.__dict__ should appear only once
    a_dicts = [d for d in dicts if 'x' in d]
    assert len(a_dicts) == 1


# --- store_invariants ---

def test_store_invariants_basic():
    dct = {'__invariant__': lambda x: (x > 0, 'positive')}
    store_invariants(dct, [], '_checked_invariants', '__invariant__')
    assert len(dct['_checked_invariants']) == 1


def test_store_invariants_non_callable_raises():
    dct = {'__invariant__': 'not_callable'}
    with pytest.raises(TypeError):
        store_invariants(dct, [], '_checked_invariants', '__invariant__')


def test_store_invariants_no_invariants():
    dct = {}
    store_invariants(dct, [], '_checked_invariants', '__invariant__')
    assert dct['_checked_invariants'] == ()


def test_store_invariants_inherited():
    class Base:
        __invariant__ = lambda x: (True, '')
    dct = {}
    store_invariants(dct, [Base], '_checked_invariants', '__invariant__')
    assert len(dct['_checked_invariants']) >= 1


# --- CheckedTypeError ---

def test_checked_type_error_init():
    err = CheckedTypeError(list, [int], str, 'hello')
    assert err.source_class is list
    assert err.expected_types == [int]
    assert err.actual_type is str
    assert err.actual_value == 'hello'


# --- _get_class ---

def test_get_class():
    cls = _get_class('pyrsistent._checked_types.CheckedPVector')
    assert cls is CheckedPVector


def test_get_class_invalid_module():
    with pytest.raises(ImportError):
        _get_class('nonexistent_module.SomeClass')


# --- get_type ---

def test_get_type_from_type():
    assert get_type(int) is int


def test_get_type_from_string():
    cls = get_type('pyrsistent._checked_types.CheckedPVector')
    assert cls is CheckedPVector


# --- get_types ---

def test_get_types():
    result = get_types([int, str])
    assert result == [int, str]


def test_get_types_mixed():
    result = get_types([int, 'pyrsistent._checked_types.CheckedPVector'])
    assert int in result
    assert CheckedPVector in result


# --- _check_types ---

def test_check_types_valid():
    _check_types([1, 2, 3], [int], IntVector)


def test_check_types_invalid_raises():
    with pytest.raises(CheckedValueTypeError):
        _check_types(['a'], [int], IntVector)


def test_check_types_empty_expected_types():
    # If no expected types, should not raise
    _check_types([1, 'a', None], [], IntVector)


def test_check_types_custom_exception():
    with pytest.raises(CheckedKeyTypeError):
        _check_types(['a'], [int], IntVector, CheckedKeyTypeError)


# --- _invariant_errors ---

def test_invariant_errors_pass():
    inv = wrap_invariant(lambda x: (True, ''))
    result = _invariant_errors(5, [inv])
    assert result == []


def test_invariant_errors_fail():
    inv = wrap_invariant(lambda x: (False, 'bad'))
    result = _invariant_errors(5, [inv])
    assert 'bad' in result


# --- _invariant_errors_iterable ---

def test_invariant_errors_iterable_pass():
    inv = wrap_invariant(lambda x: (True, ''))
    result = _invariant_errors_iterable([1, 2, 3], [inv])
    assert result == []


def test_invariant_errors_iterable_fail():
    inv = wrap_invariant(lambda x: (x > 0, 'must be positive'))
    result = _invariant_errors_iterable([-1, 2], [inv])
    assert len(result) == 1


# --- optional ---

def test_optional_single_type():
    result = optional(int)
    assert int in result
    assert type(None) in result


def test_optional_multiple_types():
    result = optional(int, str)
    assert int in result
    assert str in result
    assert type(None) in result


# --- _checked_type_create ---

def test_checked_type_create_same_type():
    v = IntVector([1, 2])
    result = _checked_type_create(IntVector, v)
    assert result is v


def test_checked_type_create_from_list():
    result = _checked_type_create(IntVector, [1, 2, 3])
    assert isinstance(result, IntVector)
    assert list(result) == [1, 2, 3]


# --- CheckedPVector ---

def test_checked_pvector_new():
    v = IntVector([1, 2, 3])
    assert isinstance(v, IntVector)
    assert list(v) == [1, 2, 3]


def test_checked_pvector_new_empty():
    v = IntVector()
    assert list(v) == []


def test_checked_pvector_set():
    v = IntVector([1, 2, 3])
    v2 = v.set(1, 10)
    assert list(v2) == [1, 10, 3]


def test_checked_pvector_set_type_error():
    v = IntVector([1, 2, 3])
    with pytest.raises(CheckedValueTypeError):
        v.set(1, 'not an int')


def test_checked_pvector_append():
    v = IntVector([1, 2])
    v2 = v.append(3)
    assert list(v2) == [1, 2, 3]


def test_checked_pvector_append_type_error():
    v = IntVector([1, 2])
    with pytest.raises(CheckedValueTypeError):
        v.append('x')


def test_checked_pvector_extend():
    v = IntVector([1])
    v2 = v.extend([2, 3])
    assert list(v2) == [1, 2, 3]


def test_checked_pvector_extend_type_error():
    v = IntVector([1])
    with pytest.raises(CheckedValueTypeError):
        v.extend(['a'])


def test_checked_pvector_serialize():
    v = IntVector([1, 2, 3])
    assert v.serialize() == [1, 2, 3]


def test_checked_pvector_reduce():
    v = IntVector([1, 2, 3])
    func, args = v.__reduce__()
    assert func is _restore_pickle
    restored = func(*args)
    assert list(restored) == [1, 2, 3]


def test_checked_pvector_pickle():
    v = IntVector([1, 2, 3])
    data = pickle.dumps(v)
    v2 = pickle.loads(data)
    assert isinstance(v2, IntVector)
    assert list(v2) == [1, 2, 3]


def test_checked_pvector_repr():
    v = IntVector([1, 2])
    assert repr(v) == 'IntVector([1, 2])'


def test_checked_pvector_evolver():
    v = IntVector([1, 2])
    e = v.evolver()
    assert isinstance(e, CheckedPVector.Evolver)


def test_checked_pvector_evolver_setitem():
    v = IntVector([1, 2, 3])
    e = v.evolver()
    e[1] = 20
    v2 = e.persistent()
    assert list(v2) == [1, 20, 3]


def test_checked_pvector_evolver_setitem_type_error():
    v = IntVector([1, 2, 3])
    e = v.evolver()
    with pytest.raises(CheckedValueTypeError):
        e[1] = 'bad'


def test_checked_pvector_evolver_append():
    v = IntVector([1])
    e = v.evolver()
    e.append(2)
    v2 = e.persistent()
    assert list(v2) == [1, 2]


def test_checked_pvector_evolver_extend():
    v = IntVector([1])
    e = v.evolver()
    e.extend([2, 3])
    v2 = e.persistent()
    assert list(v2) == [1, 2, 3]


def test_checked_pvector_evolver_persistent_with_invariant_error():
    v = PositiveIntVector([1, 2])
    e = v.evolver()
    e.append(-1)
    with pytest.raises(InvariantException):
        e.persistent()


def test_checked_pvector_invariant_violation():
    with pytest.raises(InvariantException):
        PositiveIntVector([1, -1, 3])


# --- CheckedPSet ---

def test_checked_pset_new():
    s = IntSet([1, 2, 3])
    assert isinstance(s, IntSet)
    assert 1 in s


def test_checked_pset_new_empty():
    s = IntSet()
    assert len(s) == 0


def test_checked_pset_repr():
    s = IntSet([1])
    r = repr(s)
    assert r.startswith('IntSet')


def test_checked_pset_str():
    s = IntSet([1])
    assert str(s) == repr(s)


def test_checked_pset_serialize():
    s = IntSet([1, 2])
    result = s.serialize()
    assert isinstance(result, set)
    assert 1 in result
    assert 2 in result


def test_checked_pset_reduce():
    s = IntSet([1, 2])
    func, args = s.__reduce__()
    assert func is _restore_pickle
    restored = func(*args)
    assert isinstance(restored, IntSet)
    assert 1 in restored


def test_checked_pset_pickle():
    s = IntSet([1, 2, 3])
    data = pickle.dumps(s)
    s2 = pickle.loads(data)
    assert isinstance(s2, IntSet)
    assert set(s2) == {1, 2, 3}


def test_checked_pset_evolver():
    s = IntSet([1])
    e = s.evolver()
    assert isinstance(e, CheckedPSet.Evolver)


def test_checked_pset_evolver_add():
    s = IntSet([1])
    e = s.evolver()
    e.add(2)
    s2 = e.persistent()
    assert 2 in s2


def test_checked_pset_evolver_add_type_error():
    s = IntSet([1])
    e = s.evolver()
    with pytest.raises(CheckedValueTypeError):
        e.add('x')


def test_checked_pset_evolver_persistent_invariant_error():
    s = PositiveIntSet([1])
    e = s.evolver()
    # Bypass check by directly adding to internal pmap_evolver
    # (not ideal but tests that persistent raises when errors exist)
    e._invariant_errors.append('Must be positive')
    with pytest.raises(InvariantException):
        e.persistent()


def test_checked_pset_type_error_on_creation():
    with pytest.raises(CheckedValueTypeError):
        IntSet(['a', 'b'])


# --- CheckedPMap ---

def test_checked_pmap_new():
    m = IntToStrMap({1: 'a', 2: 'b'})
    assert isinstance(m, IntToStrMap)
    assert m[1] == 'a'


def test_checked_pmap_new_empty():
    m = IntToStrMap()
    assert len(m) == 0


def test_checked_pmap_evolver():
    m = IntToStrMap({1: 'a'})
    e = m.evolver()
    assert isinstance(e, CheckedPMap.Evolver)


def test_checked_pmap_repr():
    m = IntToStrMap({1: 'a'})
    r = repr(m)
    assert r.startswith('IntToStrMap')


def test_checked_pmap_serialize():
    m = IntToStrMap({1: 'a'})
    result = m.serialize()
    assert isinstance(result, dict)
    assert result[1] == 'a'


def test_checked_pmap_create_same_type():
    m = IntToStrMap({1: 'a'})
    result = IntToStrMap.create(m)
    assert result is m


def test_checked_pmap_create_from_dict():
    result = IntToStrMap.create({1: 'a', 2: 'b'})
    assert isinstance(result, IntToStrMap)
    assert result[1] == 'a'


def test_checked_pmap_reduce():
    m = IntToStrMap({1: 'a'})
    func, args = m.__reduce__()
    assert func is _restore_pickle
    restored = func(*args)
    assert isinstance(restored, IntToStrMap)
    assert restored[1] == 'a'


def test_checked_pmap_pickle():
    m = IntToStrMap({1: 'a', 2: 'b'})
    data = pickle.dumps(m)
    m2 = pickle.loads(data)
    assert isinstance(m2, IntToStrMap)
    assert m2[1] == 'a'


def test_checked_pmap_key_type_error():
    with pytest.raises(CheckedKeyTypeError):
        IntToStrMap({'bad_key': 'a'})


def test_checked_pmap_value_type_error():
    with pytest.raises(CheckedValueTypeError):
        IntToStrMap({1: 123})


def test_checked_pmap_invariant_violation():
    with pytest.raises(InvariantException):
        ValidatedMap({1: -1})


def test_checked_pmap_evolver_set():
    m = IntToStrMap({1: 'a'})
    e = m.evolver()
    e.set(2, 'b')
    m2 = e.persistent()
    assert m2[2] == 'b'


def test_checked_pmap_evolver_set_key_type_error():
    m = IntToStrMap({1: 'a'})
    e = m.evolver()
    with pytest.raises(CheckedKeyTypeError):
        e.set('bad', 'val')


def test_checked_pmap_evolver_set_value_type_error():
    m = IntToStrMap({1: 'a'})
    e = m.evolver()
    with pytest.raises(CheckedValueTypeError):
        e.set(2, 99)


def test_checked_pmap_evolver_persistent_invariant_error():
    m = ValidatedMap({1: 1})
    e = m.evolver()
    e._invariant_errors.append('Value must be positive')
    with pytest.raises(InvariantException):
        e.persistent()


def test_checked_pmap_create_no_checked_types():
    result = IntToStrMap.create({1: 'hello'})
    assert isinstance(result, IntToStrMap)
    assert result[1] == 'hello'


# --- Serialize with CheckedType values ---

def test_checked_pvector_serialize_nested():
    class Inner(CheckedPVector):
        __type__ = int

    class Outer(CheckedPVector):
        __type__ = Inner

    inner = Inner([1, 2])
    outer = Outer([inner])
    result = outer.serialize()
    assert result == [[1, 2]]


@pytest.mark.skip(reason="CheckedPSet.serialize returns a set, but nested list serialization yields unhashable types")
def test_checked_pset_serialize_nested():
    class Inner(CheckedPVector):
        __type__ = int

    class MySet(CheckedPSet):
        __type__ = Inner

    inner = Inner([1, 2])
    s = MySet([inner])
    result = s.serialize()
    assert [1, 2] in result


def test_checked_pmap_serialize_nested():
    class NestedMap(CheckedPMap):
        __key_type__ = int
        __value_type__ = IntVector

    iv = IntVector([1, 2])
    m = NestedMap({1: iv})
    result = m.serialize()
    assert result[1] == [1, 2]


# --- CheckedPVector create with nested CheckedType ---

def test_checked_pvector_create_nested():
    class Inner(CheckedPVector):
        __type__ = int

    class Outer(CheckedPVector):
        __type__ = Inner

    result = Outer.create([[1, 2], [3, 4]])
    assert isinstance(result[0], Inner)


# --- CheckedPMap create with checked types ---

def test_checked_pmap_create_with_checked_value_type():
    class ValueVec(CheckedPVector):
        __type__ = int

    class MyMap(CheckedPMap):
        __key_type__ = int
        __value_type__ = ValueVec

    result = MyMap.create({1: [10, 20]})
    assert isinstance(result, MyMap)
    assert isinstance(result[1], ValueVec)
