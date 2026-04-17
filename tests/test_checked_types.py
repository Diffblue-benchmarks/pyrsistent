"""Tests for pyrsistent._checked_types module."""
import pickle
from enum import Enum

import pytest

from pyrsistent import (
    CheckedPVector, CheckedPSet, CheckedPMap,
    InvariantException, CheckedKeyTypeError, CheckedValueTypeError,
    CheckedType, optional,
)
from pyrsistent._checked_types import (
    maybe_parse_user_type, maybe_parse_many_user_types,
    _store_types, _merge_invariant_results, wrap_invariant,
    _all_dicts, store_invariants, _get_class, get_type, get_types,
    _check_types, _invariant_errors, _invariant_errors_iterable,
    _checked_type_create, _restore_pickle,
)


# --- Test classes ---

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


class PositiveIntMap(CheckedPMap):
    __key_type__ = int
    __value_type__ = str
    __invariant__ = lambda k, v: (k > 0, 'Key must be positive')


class MyEnum(Enum):
    A = 1
    B = 2


class EnumVector(CheckedPVector):
    __type__ = MyEnum


# --- InvariantException tests ---

class TestInvariantException:
    def test_init_with_error_codes(self):
        ex = InvariantException(error_codes=['error1', 'error2'])
        assert ex.invariant_errors == ('error1', 'error2')
        assert ex.missing_fields == ()

    def test_init_with_missing_fields(self):
        ex = InvariantException(missing_fields=['field1', 'field2'])
        assert ex.invariant_errors == ()
        assert list(ex.missing_fields) == ['field1', 'field2']

    def test_init_with_callable_error_codes(self):
        ex = InvariantException(error_codes=[lambda: 'lazy_error'])
        assert ex.invariant_errors == ('lazy_error',)

    def test_str(self):
        ex = InvariantException(error_codes=['err'], missing_fields=['field'])
        s = str(ex)
        assert 'invariant_errors=[err]' in s
        assert 'missing_fields=[field]' in s


# --- maybe_parse_user_type tests ---

class TestMaybeParseUserType:
    def test_single_type(self):
        result = maybe_parse_user_type(int)
        assert result == [int]

    def test_string_type(self):
        result = maybe_parse_user_type('int')
        assert result == ['int']

    def test_enum_type_is_preserved(self):
        result = maybe_parse_user_type(MyEnum)
        assert result == [MyEnum]

    def test_iterable_of_types(self):
        result = maybe_parse_user_type([int, str])
        assert tuple(result) == (int, str)

    def test_nested_iterable_of_types(self):
        result = maybe_parse_user_type([[int], str])
        assert tuple(result) == (int, str)

    def test_invalid_type_raises_type_error(self):
        with pytest.raises(TypeError):
            maybe_parse_user_type(123)


class TestMaybeParseManyUserTypes:
    def test_parses_multiple_types(self):
        result = maybe_parse_many_user_types([int, str])
        assert tuple(result) == (int, str)


# --- _store_types tests ---

class TestStoreTypes:
    def test_store_types_from_dct(self):
        dct = {'__type__': int}
        _store_types(dct, [], '_checked_types', '__type__')
        assert dct['_checked_types'] == (int,)

    def test_store_types_from_bases(self):
        class Base:
            __type__ = str
        dct = {}
        _store_types(dct, [Base], '_checked_types', '__type__')
        assert dct['_checked_types'] == (str,)


# --- _merge_invariant_results tests ---

class TestMergeInvariantResults:
    def test_all_pass(self):
        results = [(True, None), (True, None)]
        verdict, data = _merge_invariant_results(results)
        assert verdict is True
        assert data == ()

    def test_some_fail(self):
        results = [(True, 'ok'), (False, 'error1'), (False, 'error2')]
        verdict, data = _merge_invariant_results(results)
        assert verdict is False
        assert data == ('error1', 'error2')


# --- wrap_invariant tests ---

class TestWrapInvariant:
    def test_single_result_pass(self):
        invariant = lambda x: (True, None)
        wrapped = wrap_invariant(invariant)
        result = wrapped(5)
        assert result == (True, None)

    def test_single_result_fail(self):
        invariant = lambda x: (False, 'error')
        wrapped = wrap_invariant(invariant)
        result = wrapped(5)
        assert result == (False, 'error')

    def test_multiple_results_merged(self):
        invariant = lambda x: [(True, None), (False, 'err')]
        wrapped = wrap_invariant(invariant)
        result = wrapped(5)
        assert result == (False, ('err',))


# --- _all_dicts tests ---

class TestAllDicts:
    def test_single_class(self):
        class A:
            x = 1
        dicts = list(_all_dicts([A]))
        assert len(dicts) >= 1
        assert 'x' in dicts[0]

    def test_inheritance_chain(self):
        class A:
            a = 1
        class B(A):
            b = 2
        dicts = list(_all_dicts([B]))
        assert any('a' in d for d in dicts)
        assert any('b' in d for d in dicts)


# --- store_invariants tests ---

class TestStoreInvariants:
    def test_store_single_invariant(self):
        invariant = lambda x: (True, None)
        dct = {'__invariant__': invariant}
        store_invariants(dct, [], '_invariants', '__invariant__')
        assert len(dct['_invariants']) == 1

    def test_non_callable_invariant_raises(self):
        dct = {'__invariant__': 'not_callable'}
        with pytest.raises(TypeError, match='Invariants must be callable'):
            store_invariants(dct, [], '_invariants', '__invariant__')


# --- _get_class tests ---

class TestGetClass:
    def test_get_builtin_class(self):
        cls = _get_class('builtins.int')
        assert cls is int

    def test_invalid_module_raises(self):
        with pytest.raises((ImportError, ModuleNotFoundError)):
            _get_class('nonexistent.module.Class')


# --- get_type and get_types tests ---

class TestGetType:
    def test_type_returned_as_is(self):
        assert get_type(int) is int

    def test_string_resolved(self):
        result = get_type('builtins.int')
        assert result is int


class TestGetTypes:
    def test_multiple_types(self):
        result = get_types([int, 'builtins.str'])
        assert result == [int, str]


# --- _check_types tests ---

class TestCheckTypes:
    def test_valid_types_pass(self):
        _check_types([1, 2, 3], (int,), IntVector)

    def test_invalid_type_raises(self):
        with pytest.raises(CheckedValueTypeError) as exc_info:
            _check_types(['string'], (int,), IntVector)
        assert exc_info.value.source_class is IntVector
        assert exc_info.value.actual_type is str

    def test_empty_expected_types_passes(self):
        _check_types(['anything'], (), IntVector)

    def test_custom_exception_type(self):
        with pytest.raises(CheckedKeyTypeError):
            _check_types(['string'], (int,), IntToStrMap, CheckedKeyTypeError)


# --- _invariant_errors tests ---

class TestInvariantErrors:
    def test_no_errors(self):
        invariants = [lambda x: (True, None)]
        errors = _invariant_errors(5, invariants)
        assert errors == []

    def test_with_errors(self):
        invariants = [lambda x: (False, 'error1'), lambda x: (True, None)]
        errors = _invariant_errors(5, invariants)
        assert errors == ['error1']


class TestInvariantErrorsIterable:
    def test_no_errors(self):
        invariants = [lambda x: (True, None)]
        errors = _invariant_errors_iterable([1, 2, 3], invariants)
        assert errors == []

    def test_with_errors(self):
        invariants = [lambda x: (x > 0, 'Must be positive')]
        errors = _invariant_errors_iterable([-1, 1, -2], invariants)
        assert len(errors) == 2


# --- optional tests ---

class TestOptional:
    def test_creates_tuple_with_none(self):
        result = optional(int)
        assert result == (int, type(None))

    def test_multiple_types(self):
        result = optional(int, str)
        assert result == (int, str, type(None))


# --- CheckedPVector tests ---

class TestCheckedPVector:
    def test_create_from_list(self):
        v = IntVector([1, 2, 3])
        assert list(v) == [1, 2, 3]

    def test_create_from_checked_vector(self):
        v1 = IntVector([1, 2, 3])
        v2 = IntVector.create(v1)
        assert v1 is v2

    def test_set(self):
        v = IntVector([1, 2, 3])
        v2 = v.set(1, 10)
        assert list(v2) == [1, 10, 3]

    def test_append(self):
        v = IntVector([1, 2])
        v2 = v.append(3)
        assert list(v2) == [1, 2, 3]

    def test_extend(self):
        v = IntVector([1])
        v2 = v.extend([2, 3])
        assert list(v2) == [1, 2, 3]

    def test_serialize(self):
        v = IntVector([1, 2, 3])
        assert v.serialize() == [1, 2, 3]

    def test_reduce_pickle(self):
        v = IntVector([1, 2, 3])
        pickled = pickle.dumps(v)
        restored = pickle.loads(pickled)
        assert list(restored) == [1, 2, 3]
        assert type(restored) is IntVector

    def test_repr(self):
        v = IntVector([1, 2, 3])
        assert repr(v) == "IntVector([1, 2, 3])"

    def test_evolver(self):
        v = IntVector([1, 2, 3])
        e = v.evolver()
        e[1] = 10
        v2 = e.persistent()
        assert list(v2) == [1, 10, 3]

    def test_evolver_append(self):
        v = IntVector([1])
        e = v.evolver()
        e.append(2)
        v2 = e.persistent()
        assert list(v2) == [1, 2]

    def test_evolver_extend(self):
        v = IntVector([1])
        e = v.evolver()
        e.extend([2, 3])
        v2 = e.persistent()
        assert list(v2) == [1, 2, 3]

    def test_invariant_violation_raises(self):
        with pytest.raises(InvariantException):
            PositiveIntVector([-1])

    def test_type_violation_raises(self):
        with pytest.raises(CheckedValueTypeError):
            IntVector(['string'])


# --- CheckedPSet tests ---

class TestCheckedPSet:
    def test_create_from_list(self):
        s = IntSet([1, 2, 3])
        assert set(s) == {1, 2, 3}

    def test_create_from_checked_set(self):
        s1 = IntSet([1, 2, 3])
        s2 = IntSet.create(s1)
        assert s1 is s2

    def test_repr(self):
        s = IntSet([1])
        r = repr(s)
        assert 'IntSet' in r

    def test_str(self):
        s = IntSet([1])
        assert 'IntSet' in str(s)

    def test_serialize(self):
        s = IntSet([1, 2, 3])
        assert s.serialize() == {1, 2, 3}

    def test_reduce_pickle(self):
        s = IntSet([1, 2, 3])
        pickled = pickle.dumps(s)
        restored = pickle.loads(pickled)
        assert set(restored) == {1, 2, 3}
        assert type(restored) is IntSet

    def test_evolver(self):
        s = IntSet([1])
        e = s.evolver()
        e.add(2)
        s2 = e.persistent()
        assert set(s2) == {1, 2}

    def test_invariant_violation_raises(self):
        with pytest.raises(InvariantException):
            PositiveIntSet([-1])

    def test_type_violation_raises(self):
        with pytest.raises(CheckedValueTypeError):
            IntSet(['string'])


# --- CheckedPMap tests ---

class TestCheckedPMap:
    def test_create_from_dict(self):
        m = IntToStrMap({1: 'a', 2: 'b'})
        assert dict(m) == {1: 'a', 2: 'b'}

    def test_create_from_checked_map(self):
        m1 = IntToStrMap({1: 'a'})
        m2 = IntToStrMap.create(m1)
        assert m1 is m2

    def test_evolver(self):
        m = IntToStrMap({1: 'a'})
        e = m.evolver()
        e.set(2, 'b')
        m2 = e.persistent()
        assert dict(m2) == {1: 'a', 2: 'b'}

    def test_repr(self):
        m = IntToStrMap({1: 'a'})
        r = repr(m)
        assert 'IntToStrMap' in r

    def test_serialize(self):
        m = IntToStrMap({1: 'a', 2: 'b'})
        assert m.serialize() == {1: 'a', 2: 'b'}

    def test_reduce_pickle(self):
        m = IntToStrMap({1: 'a'})
        pickled = pickle.dumps(m)
        restored = pickle.loads(pickled)
        assert dict(restored) == {1: 'a'}
        assert type(restored) is IntToStrMap

    def test_key_type_violation_raises(self):
        with pytest.raises(CheckedKeyTypeError):
            IntToStrMap({'str': 'a'})

    def test_value_type_violation_raises(self):
        with pytest.raises(CheckedValueTypeError):
            IntToStrMap({1: 123})

    def test_invariant_violation_raises(self):
        with pytest.raises(InvariantException):
            PositiveIntMap({-1: 'a'})


# --- _restore_pickle tests ---

class TestRestorePickle:
    def test_restore_vector(self):
        v = _restore_pickle(IntVector, [1, 2, 3])
        assert list(v) == [1, 2, 3]

    def test_restore_set(self):
        s = _restore_pickle(IntSet, [1, 2, 3])
        assert set(s) == {1, 2, 3}

    def test_restore_map(self):
        m = _restore_pickle(IntToStrMap, {1: 'a'})
        assert dict(m) == {1: 'a'}


# --- _checked_type_create tests ---

class TestCheckedTypeCreate:
    def test_create_returns_same_instance(self):
        v = IntVector([1, 2, 3])
        result = _checked_type_create(IntVector, v)
        assert result is v


# --- Nested CheckedType tests ---

class InnerVector(CheckedPVector):
    __type__ = int


class OuterVector(CheckedPVector):
    __type__ = InnerVector


class TestNestedCheckedTypes:
    def test_create_nested_vector(self):
        outer = OuterVector.create([[1, 2], [3, 4]])
        assert len(outer) == 2
        assert list(outer[0]) == [1, 2]
        assert type(outer[0]) is InnerVector


# --- Evolver persistent unchanged tests ---

class TestEvolverPersistentUnchanged:
    def test_vector_evolver_unchanged(self):
        v = IntVector([1, 2, 3])
        e = v.evolver()
        v2 = e.persistent()
        assert v is v2

    def test_set_evolver_unchanged(self):
        s = IntSet([1, 2, 3])
        e = s.evolver()
        s2 = e.persistent()
        assert s is s2

    def test_map_evolver_unchanged(self):
        m = IntToStrMap({1: 'a'})
        e = m.evolver()
        m2 = e.persistent()
        assert m is m2


# --- CheckedType serialization with nested types ---

class InnerMap(CheckedPMap):
    __key_type__ = str
    __value_type__ = int


class OuterMap(CheckedPMap):
    __key_type__ = str
    __value_type__ = InnerMap


class TestNestedCheckedMapCreate:
    def test_create_nested_map(self):
        outer = OuterMap.create({'a': {'x': 1, 'y': 2}})
        assert 'a' in outer
        assert type(outer['a']) is InnerMap
        assert dict(outer['a']) == {'x': 1, 'y': 2}


class TestEnumType:
    def test_enum_in_checked_vector(self):
        v = EnumVector([MyEnum.A, MyEnum.B])
        assert list(v) == [MyEnum.A, MyEnum.B]

    def test_serialize_enum_vector(self):
        v = EnumVector([MyEnum.A])
        result = v.serialize()
        assert result == [MyEnum.A]
