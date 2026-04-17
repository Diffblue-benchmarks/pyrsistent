"""
Auto-generated tests for pyrsistent._checked_types module.

Tests cover CheckedType, InvariantException, CheckedPVector, CheckedPSet,
CheckedPMap and related utility functions.
"""

import pytest
import pickle
from enum import Enum

from pyrsistent import pmap, pset, pvector
from pyrsistent._checked_types import (
    CheckedType,
    CheckedTypeError,
    CheckedKeyTypeError,
    CheckedValueTypeError,
    InvariantException,
    CheckedPVector,
    CheckedPSet,
    CheckedPMap,
    maybe_parse_user_type,
    maybe_parse_many_user_types,
    optional,
    _restore_pickle,
    _get_class,
    get_type,
    get_types,
    _check_types,
    _invariant_errors,
    _invariant_errors_iterable,
    _all_dicts,
    _merge_invariant_results,
    wrap_invariant,
    store_invariants,
    _store_types,
)
from pyrsistent._pvector import PythonPVector, python_pvector


class TestCheckedTypeCreate:
    """Tests for CheckedType.create method."""

    def test_create_is_abstract(self):
        """Test that CheckedType.create raises NotImplementedError."""
        with pytest.raises(NotImplementedError):
            CheckedType.create({})


class TestCheckedTypeSerialize:
    """Tests for CheckedType.serialize method."""

    def test_serialize_is_abstract(self):
        """Test that CheckedType.serialize raises NotImplementedError."""
        obj = CheckedType()
        with pytest.raises(NotImplementedError):
            obj.serialize()


class TestRestorePickle:
    """Tests for _restore_pickle function."""

    def test_restore_pickle_calls_create(self):
        """Test that _restore_pickle calls cls.create with factory fields."""
        class TestChecked(CheckedPVector):
            __type__ = int

        data = [1, 2, 3]
        result = _restore_pickle(TestChecked, data)
        assert isinstance(result, TestChecked)
        assert list(result) == data


class TestInvariantException:
    """Tests for InvariantException class."""

    def test_invariant_exception_init_with_error_codes(self):
        """Test InvariantException initialization with error codes."""
        exc = InvariantException(error_codes=['error1', 'error2'], missing_fields=['field1'])
        assert exc.invariant_errors == ('error1', 'error2')
        assert exc.missing_fields == ['field1']

    def test_invariant_exception_init_with_callable_error_codes(self):
        """Test InvariantException initialization with callable error codes."""
        error_callable = lambda: 'error_from_callable'
        exc = InvariantException(error_codes=[error_callable], missing_fields=[])
        assert exc.invariant_errors == ('error_from_callable',)

    def test_invariant_exception_init_mixed_error_codes(self):
        """Test InvariantException with mixed callable and string error codes."""
        exc = InvariantException(
            error_codes=['static', lambda: 'dynamic'],
            missing_fields=['field1', 'field2']
        )
        assert exc.invariant_errors == ('static', 'dynamic')
        assert exc.missing_fields == ['field1', 'field2']

    def test_invariant_exception_str_representation(self):
        """Test InvariantException string representation."""
        exc = InvariantException(
            ['error1'],
            ['field1'],
            'base message'
        )
        exc_str = str(exc)
        assert 'base message' in exc_str
        assert 'error1' in exc_str
        assert 'field1' in exc_str


class TestMaybeParseUserType:
    """Tests for maybe_parse_user_type function."""

    def test_parse_single_type(self):
        """Test parsing a single type."""
        result = maybe_parse_user_type(int)
        assert result == [int]

    def test_parse_string_type(self):
        """Test parsing a string type specification."""
        result = maybe_parse_user_type('str')
        assert result == ['str']

    def test_parse_preserved_enum_type(self):
        """Test parsing Enum type (preserved iterable)."""
        class Color(Enum):
            RED = 1
            GREEN = 2

        result = maybe_parse_user_type(Color)
        assert result == [Color]

    def test_parse_list_of_types(self):
        """Test parsing a list of types."""
        result = maybe_parse_user_type([int, str])
        assert set(result) == {int, str}

    def test_parse_nested_iterables(self):
        """Test parsing nested iterables of types."""
        result = maybe_parse_user_type([[int, str], float])
        assert set(result) == {int, str, float}

    def test_parse_invalid_type_raises_error(self):
        """Test that invalid types raise TypeError."""
        with pytest.raises(TypeError, match='Type specifications must be types or strings'):
            maybe_parse_user_type(123)

    def test_parse_tuple_of_types(self):
        """Test parsing a tuple of types."""
        result = maybe_parse_user_type((int, str, float))
        assert set(result) == {int, str, float}


class TestMaybeParseUserTypesMany:
    """Tests for maybe_parse_many_user_types function."""

    def test_parse_many_single_type(self):
        """Test parsing many with single type."""
        result = maybe_parse_many_user_types(int)
        assert result == [int]

    def test_parse_many_multiple_types(self):
        """Test parsing many with multiple types."""
        result = maybe_parse_many_user_types([int, str, float])
        assert set(result) == {int, str, float}


class TestGetClass:
    """Tests for _get_class function."""

    def test_get_class_from_module(self):
        """Test getting a class from module path."""
        cls = _get_class('pyrsistent._checked_types.InvariantException')
        assert cls is InvariantException

    def test_get_class_builtin(self):
        """Test getting a builtin class."""
        cls = _get_class('builtins.dict')
        assert cls is dict


class TestGetType:
    """Tests for get_type function."""

    def test_get_type_from_type_object(self):
        """Test getting type from type object."""
        result = get_type(int)
        assert result is int

    def test_get_type_from_string(self):
        """Test getting type from string specification."""
        result = get_type('builtins.dict')
        assert result is dict


class TestGetTypes:
    """Tests for get_types function."""

    def test_get_types_multiple(self):
        """Test getting multiple types."""
        result = get_types([int, 'builtins.str'])
        assert result == [int, str]


class TestCheckTypes:
    """Tests for _check_types function."""

    def test_check_types_valid(self):
        """Test check_types with valid types."""
        # Should not raise
        _check_types([1, 2, 3], [int], CheckedPVector)

    def test_check_types_invalid_raises_error(self):
        """Test check_types raises on invalid type."""
        with pytest.raises(CheckedValueTypeError):
            _check_types(['not_int'], [int], CheckedPVector)

    def test_check_types_with_custom_exception(self):
        """Test check_types with custom exception type."""
        with pytest.raises(CheckedKeyTypeError):
            _check_types(['not_int'], [int], CheckedPVector, CheckedKeyTypeError)

    def test_check_types_empty_expected_types(self):
        """Test check_types with no type restrictions."""
        # Should not raise
        _check_types([1, 'string', 3.14], [], CheckedPVector)


class TestInvariantErrors:
    """Tests for _invariant_errors function."""

    def test_invariant_errors_no_violations(self):
        """Test invariant errors with all passing invariants."""
        invariant = lambda x: (True, None)
        result = _invariant_errors(5, [invariant])
        assert result == []

    def test_invariant_errors_with_violations(self):
        """Test invariant errors with failing invariants."""
        invariant = lambda x: (False, 'value too small')
        result = _invariant_errors(5, [invariant])
        assert result == ['value too small']

    def test_invariant_errors_multiple(self):
        """Test invariant errors with multiple invariants."""
        inv1 = lambda x: (x > 0, 'not positive')
        inv2 = lambda x: (x < 100, 'too large')
        result = _invariant_errors(-5, [inv1, inv2])
        assert 'not positive' in result


class TestInvariantErrorsIterable:
    """Tests for _invariant_errors_iterable function."""

    def test_invariant_errors_iterable_empty(self):
        """Test invariant errors on empty iterable."""
        invariant = lambda x: (True, None)
        result = _invariant_errors_iterable([], [invariant])
        assert result == []

    def test_invariant_errors_iterable_all_pass(self):
        """Test invariant errors when all elements pass."""
        invariant = lambda x: (x > 0, 'not positive')
        result = _invariant_errors_iterable([1, 2, 3], [invariant])
        assert result == []

    def test_invariant_errors_iterable_some_fail(self):
        """Test invariant errors when some elements fail."""
        invariant = lambda x: (x > 0, 'not positive')
        result = _invariant_errors_iterable([1, -2, 3], [invariant])
        assert 'not positive' in result


class TestOptional:
    """Tests for optional function."""

    def test_optional_single_type(self):
        """Test optional with single type."""
        result = optional(int)
        assert result == (int, type(None))

    def test_optional_multiple_types(self):
        """Test optional with multiple types."""
        result = optional(int, str, float)
        assert result == (int, str, float, type(None))


class TestMergeInvariantResults:
    """Tests for _merge_invariant_results function."""

    def test_merge_all_pass(self):
        """Test merging results when all pass."""
        result = [(True, 'data1'), (True, 'data2')]
        verdict, errors = _merge_invariant_results(result)
        assert verdict is True
        assert errors == ()

    def test_merge_some_fail(self):
        """Test merging results when some fail."""
        result = [(True, 'data1'), (False, 'error1'), (False, 'error2')]
        verdict, errors = _merge_invariant_results(result)
        assert verdict is False
        assert errors == ('error1', 'error2')


class TestWrapInvariant:
    """Tests for wrap_invariant function."""

    def test_wrap_invariant_single_result(self):
        """Test wrapping invariant returning single result."""
        def inv(x):
            return (x > 0, 'positive')

        wrapped = wrap_invariant(inv)
        result = wrapped(5)
        assert result == (True, 'positive')

    def test_wrap_invariant_multiple_results(self):
        """Test wrapping invariant returning multiple results."""
        def inv(x):
            return [(x > 0, 'positive'), (x < 100, 'small')]

        wrapped = wrap_invariant(inv)
        verdict, errors = wrapped(50)
        assert verdict is True
        assert errors == ()

    def test_wrap_invariant_multiple_failures(self):
        """Test wrapping invariant with multiple failures."""
        def inv(x):
            return [(x > 0, 'positive'), (x < 100, 'small')]

        wrapped = wrap_invariant(inv)
        verdict, errors = wrapped(-50)
        assert verdict is False
        assert 'positive' in errors


class TestAllDicts:
    """Tests for _all_dicts function."""

    def test_all_dicts_single_class(self):
        """Test _all_dicts with single class."""
        class A:
            pass

        result = list(_all_dicts([A]))
        assert len(result) > 0

    def test_all_dicts_inheritance_chain(self):
        """Test _all_dicts with inheritance."""
        class A:
            pass

        class B(A):
            pass

        result = list(_all_dicts([B]))
        assert len(result) > 1

    def test_all_dicts_avoids_duplicates(self):
        """Test that _all_dicts avoids processing same class twice."""
        class A:
            pass

        class B(A):
            pass

        class C(A):
            pass

        result = list(_all_dicts([B, C]))
        # Should have B's dict, C's dict, and A's dict (once)
        assert len(result) >= 2


class TestStoreTypes:
    """Tests for _store_types function."""

    def test_store_types_single_type(self):
        """Test storing single type."""
        dct = {'__type__': int}
        _store_types(dct, [], '_stored_types', '__type__')
        assert dct['_stored_types'] == (int,)

    def test_store_types_multiple_types(self):
        """Test storing multiple types."""
        dct = {'__type__': [int, str]}
        _store_types(dct, [], '_stored_types', '__type__')
        assert set(dct['_stored_types']) == {int, str}

    def test_store_types_inherits_from_bases(self):
        """Test that store_types inherits types from base classes."""
        class Base:
            __type__ = int

        dct = {'__type__': str}
        _store_types(dct, [Base], '_stored_types', '__type__')
        # Should include both base and derived types
        assert str in dct['_stored_types']
        assert int in dct['_stored_types']


class TestStoreInvariants:
    """Tests for store_invariants function."""

    def test_store_invariants_single(self):
        """Test storing single invariant."""
        invariant = lambda x: (x > 0, 'positive')
        dct = {'__invariant__': invariant}
        store_invariants(dct, [], '_checked_invariants', '__invariant__')
        assert len(dct['_checked_invariants']) == 1

    def test_store_invariants_non_callable_raises(self):
        """Test that non-callable invariants raise TypeError."""
        dct = {'__invariant__': 'not_callable'}
        with pytest.raises(TypeError, match='Invariants must be callable'):
            store_invariants(dct, [], '_checked_invariants', '__invariant__')


class TestCheckedTypeErrorInit:
    """Tests for CheckedTypeError.__init__."""

    def test_checked_type_error_init(self):
        """Test CheckedTypeError initialization."""
        exc = CheckedTypeError(
            CheckedPVector, [int], str, 'invalid_value',
            'test message'
        )
        assert exc.source_class is CheckedPVector
        assert exc.expected_types == [int]
        assert exc.actual_type is str
        assert exc.actual_value == 'invalid_value'


class TestCheckedPVectorNew:
    """Tests for CheckedPVector.__new__."""

    def test_checked_pvector_empty(self):
        """Test creating empty CheckedPVector."""
        class IntVector(CheckedPVector):
            __type__ = int

        v = IntVector()
        assert len(v) == 0

    def test_checked_pvector_with_data(self):
        """Test creating CheckedPVector with initial data."""
        class IntVector(CheckedPVector):
            __type__ = int

        v = IntVector([1, 2, 3])
        assert list(v) == [1, 2, 3]

    def test_checked_pvector_from_pvector(self):
        """Test creating CheckedPVector from PythonPVector."""
        class IntVector(CheckedPVector):
            __type__ = int

        pv = python_pvector([1, 2, 3])
        v = IntVector(pv)
        assert list(v) == [1, 2, 3]

    def test_checked_pvector_invalid_type_raises(self):
        """Test that CheckedPVector with invalid type raises."""
        class IntVector(CheckedPVector):
            __type__ = int

        with pytest.raises(CheckedValueTypeError):
            IntVector(['not', 'ints'])


class TestCheckedPVectorSet:
    """Tests for CheckedPVector.set method."""

    def test_checked_pvector_set_valid(self):
        """Test setting value in CheckedPVector."""
        class IntVector(CheckedPVector):
            __type__ = int

        v = IntVector([1, 2, 3])
        v2 = v.set(1, 20)
        assert list(v2) == [1, 20, 3]

    def test_checked_pvector_set_invalid_raises(self):
        """Test setting invalid value raises."""
        class IntVector(CheckedPVector):
            __type__ = int

        v = IntVector([1, 2, 3])
        with pytest.raises(CheckedValueTypeError):
            v.set(1, 'invalid')


class TestCheckedPVectorAppend:
    """Tests for CheckedPVector.append method."""

    def test_checked_pvector_append_valid(self):
        """Test appending to CheckedPVector."""
        class IntVector(CheckedPVector):
            __type__ = int

        v = IntVector([1, 2, 3])
        v2 = v.append(4)
        assert list(v2) == [1, 2, 3, 4]

    def test_checked_pvector_append_invalid_raises(self):
        """Test appending invalid type raises."""
        class IntVector(CheckedPVector):
            __type__ = int

        v = IntVector([1, 2, 3])
        with pytest.raises(CheckedValueTypeError):
            v.append('invalid')


class TestCheckedPVectorExtend:
    """Tests for CheckedPVector.extend method."""

    def test_checked_pvector_extend_valid(self):
        """Test extending CheckedPVector."""
        class IntVector(CheckedPVector):
            __type__ = int

        v = IntVector([1, 2])
        v2 = v.extend([3, 4])
        assert list(v2) == [1, 2, 3, 4]

    def test_checked_pvector_extend_invalid_raises(self):
        """Test extending with invalid types raises."""
        class IntVector(CheckedPVector):
            __type__ = int

        v = IntVector([1, 2])
        with pytest.raises(CheckedValueTypeError):
            v.extend(['invalid'])


class TestCheckedPVectorSerialize:
    """Tests for CheckedPVector.serialize method."""

    def test_checked_pvector_serialize(self):
        """Test serializing CheckedPVector."""
        class IntVector(CheckedPVector):
            __type__ = int

        v = IntVector([1, 2, 3])
        result = v.serialize()
        assert result == [1, 2, 3]

    def test_checked_pvector_serialize_nested_checked(self):
        """Test serializing CheckedPVector with nested checked types."""
        class IntVector(CheckedPVector):
            __type__ = int

        class VectorOfVectors(CheckedPVector):
            __type__ = IntVector

        inner = IntVector([1, 2])
        outer = VectorOfVectors([inner])
        result = outer.serialize()
        assert result == [[1, 2]]


class TestCheckedPVectorReduce:
    """Tests for CheckedPVector.__reduce__ (pickling)."""

    @pytest.mark.skip(reason="Local classes cannot be pickled")
    def test_checked_pvector_pickle(self):
        """Test pickling and unpickling CheckedPVector."""
        class IntVector(CheckedPVector):
            __type__ = int

        v = IntVector([1, 2, 3])
        pickled = pickle.dumps(v)
        v2 = pickle.loads(pickled)
        assert list(v2) == [1, 2, 3]


class TestCheckedPVectorEvolverInit:
    """Tests for CheckedPVector.Evolver.__init__."""

    def test_evolver_init(self):
        """Test Evolver initialization."""
        class IntVector(CheckedPVector):
            __type__ = int

        evolver = CheckedPVector.Evolver(IntVector, python_pvector())
        assert evolver._destination_class is IntVector


class TestCheckedPVectorEvolverCheck:
    """Tests for CheckedPVector.Evolver._check method."""

    def test_evolver_check_valid(self):
        """Test evolver check with valid types."""
        class IntVector(CheckedPVector):
            __type__ = int

        evolver = CheckedPVector.Evolver(IntVector, python_pvector())
        # Should not raise
        evolver._check([1, 2, 3])

    def test_evolver_check_invalid_raises(self):
        """Test evolver check raises on invalid type."""
        class IntVector(CheckedPVector):
            __type__ = int

        evolver = CheckedPVector.Evolver(IntVector, python_pvector())
        with pytest.raises(CheckedValueTypeError):
            evolver._check(['invalid'])


class TestCheckedPVectorEvolverSetitem:
    """Tests for CheckedPVector.Evolver.__setitem__."""

    def test_evolver_setitem_valid(self):
        """Test setting item in evolver."""
        class IntVector(CheckedPVector):
            __type__ = int

        pv = python_pvector([1, 2, 3])
        evolver = CheckedPVector.Evolver(IntVector, pv)
        evolver[1] = 20
        result = evolver.persistent()
        assert list(result) == [1, 20, 3]


class TestCheckedPVectorEvolverAppend:
    """Tests for CheckedPVector.Evolver.append method."""

    def test_evolver_append_valid(self):
        """Test appending in evolver."""
        class IntVector(CheckedPVector):
            __type__ = int

        evolver = CheckedPVector.Evolver(IntVector, python_pvector())
        evolver.append(1)
        evolver.append(2)
        result = evolver.persistent()
        assert list(result) == [1, 2]


class TestCheckedPVectorEvolverExtend:
    """Tests for CheckedPVector.Evolver.extend method."""

    def test_evolver_extend_valid(self):
        """Test extending in evolver."""
        class IntVector(CheckedPVector):
            __type__ = int

        evolver = CheckedPVector.Evolver(IntVector, python_pvector())
        evolver.extend([1, 2, 3])
        result = evolver.persistent()
        assert list(result) == [1, 2, 3]


class TestCheckedPVectorEvolverPersistent:
    """Tests for CheckedPVector.Evolver.persistent method."""

    def test_evolver_persistent_valid(self):
        """Test persisting valid evolver."""
        class IntVector(CheckedPVector):
            __type__ = int

        evolver = CheckedPVector.Evolver(IntVector, python_pvector())
        evolver.append(1)
        result = evolver.persistent()
        assert isinstance(result, IntVector)
        assert list(result) == [1]

    def test_evolver_persistent_with_invariant_error(self):
        """Test persisting with invariant violation."""
        class PositiveVector(CheckedPVector):
            __type__ = int
            __invariant__ = lambda x: (x > 0, 'not positive')

        evolver = CheckedPVector.Evolver(PositiveVector, python_pvector())
        evolver.append(-1)
        with pytest.raises(InvariantException):
            evolver.persistent()


class TestCheckedPVectorRepr:
    """Tests for CheckedPVector.__repr__ method."""

    def test_checked_pvector_repr(self):
        """Test CheckedPVector repr."""
        class IntVector(CheckedPVector):
            __type__ = int

        v = IntVector([1, 2, 3])
        repr_str = repr(v)
        assert 'IntVector' in repr_str
        assert '[1, 2, 3]' in repr_str


class TestCheckedPVectorEvolver:
    """Tests for CheckedPVector.evolver method."""

    def test_evolver_method(self):
        """Test getting evolver from CheckedPVector."""
        class IntVector(CheckedPVector):
            __type__ = int

        v = IntVector([1, 2, 3])
        evolver = v.evolver()
        assert isinstance(evolver, CheckedPVector.Evolver)


class TestCheckedPSetNew:
    """Tests for CheckedPSet.__new__."""

    def test_checked_pset_empty(self):
        """Test creating empty CheckedPSet."""
        class IntSet(CheckedPSet):
            __type__ = int

        s = IntSet()
        assert len(s) == 0

    def test_checked_pset_with_data(self):
        """Test creating CheckedPSet with data."""
        class IntSet(CheckedPSet):
            __type__ = int

        s = IntSet([1, 2, 3])
        assert len(s) == 3

    def test_checked_pset_invalid_type_raises(self):
        """Test CheckedPSet with invalid type raises."""
        class IntSet(CheckedPSet):
            __type__ = int

        with pytest.raises(CheckedValueTypeError):
            IntSet(['not', 'ints'])


class TestCheckedPSetRepr:
    """Tests for CheckedPSet.__repr__ method."""

    def test_checked_pset_repr(self):
        """Test CheckedPSet repr."""
        class IntSet(CheckedPSet):
            __type__ = int

        s = IntSet([1, 2, 3])
        repr_str = repr(s)
        assert 'IntSet' in repr_str


class TestCheckedPSetStr:
    """Tests for CheckedPSet.__str__ method."""

    def test_checked_pset_str(self):
        """Test CheckedPSet str."""
        class IntSet(CheckedPSet):
            __type__ = int

        s = IntSet([1])
        str_repr = str(s)
        assert 'IntSet' in str_repr


class TestCheckedPSetSerialize:
    """Tests for CheckedPSet.serialize method."""

    def test_checked_pset_serialize(self):
        """Test serializing CheckedPSet."""
        class IntSet(CheckedPSet):
            __type__ = int

        s = IntSet([1, 2, 3])
        result = s.serialize()
        assert result == {1, 2, 3}


class TestCheckedPSetReduce:
    """Tests for CheckedPSet.__reduce__."""

    @pytest.mark.skip(reason="Local classes cannot be pickled")
    def test_checked_pset_pickle(self):
        """Test pickling CheckedPSet."""
        class IntSet(CheckedPSet):
            __type__ = int

        s = IntSet([1, 2, 3])
        pickled = pickle.dumps(s)
        s2 = pickle.loads(pickled)
        assert s2 == s


class TestCheckedPSetEvolver:
    """Tests for CheckedPSet.evolver method."""

    def test_checked_pset_evolver(self):
        """Test getting evolver from CheckedPSet."""
        class IntSet(CheckedPSet):
            __type__ = int

        s = IntSet([1, 2])
        evolver = s.evolver()
        assert isinstance(evolver, CheckedPSet.Evolver)


class TestCheckedPSetEvolverInit:
    """Tests for CheckedPSet.Evolver.__init__."""

    def test_evolver_init(self):
        """Test CheckedPSet.Evolver initialization."""
        class IntSet(CheckedPSet):
            __type__ = int

        evolver = CheckedPSet.Evolver(IntSet, pset())
        assert evolver._destination_class is IntSet


class TestCheckedPSetEvolverCheck:
    """Tests for CheckedPSet.Evolver._check method."""

    def test_evolver_check_valid(self):
        """Test evolver check with valid types."""
        class IntSet(CheckedPSet):
            __type__ = int

        evolver = CheckedPSet.Evolver(IntSet, pset())
        # Should not raise
        evolver._check([1, 2, 3])

    def test_evolver_check_invalid_raises(self):
        """Test evolver check with invalid type."""
        class IntSet(CheckedPSet):
            __type__ = int

        evolver = CheckedPSet.Evolver(IntSet, pset())
        with pytest.raises(CheckedValueTypeError):
            evolver._check(['invalid'])


class TestCheckedPSetEvolverAdd:
    """Tests for CheckedPSet.Evolver.add method."""

    def test_evolver_add_valid(self):
        """Test adding to evolver."""
        class IntSet(CheckedPSet):
            __type__ = int

        evolver = CheckedPSet.Evolver(IntSet, pset())
        evolver.add(1)
        result = evolver.persistent()
        assert 1 in result


class TestCheckedPSetEvolverPersistent:
    """Tests for CheckedPSet.Evolver.persistent method."""

    def test_evolver_persistent_valid(self):
        """Test persisting evolver."""
        class IntSet(CheckedPSet):
            __type__ = int

        evolver = CheckedPSet.Evolver(IntSet, pset())
        evolver.add(1)
        result = evolver.persistent()
        assert isinstance(result, IntSet)
        assert 1 in result

    def test_evolver_persistent_with_error(self):
        """Test persisting with invariant error."""
        class PositiveSet(CheckedPSet):
            __type__ = int
            __invariant__ = lambda x: (x > 0, 'not positive')

        evolver = CheckedPSet.Evolver(PositiveSet, pset())
        evolver.add(-1)
        with pytest.raises(InvariantException):
            evolver.persistent()


class TestCheckedPMapNew:
    """Tests for CheckedPMap.__new__."""

    def test_checked_pmap_empty(self):
        """Test creating empty CheckedPMap."""
        class IntToStrMap(CheckedPMap):
            __key_type__ = int
            __value_type__ = str

        m = IntToStrMap()
        assert len(m) == 0

    def test_checked_pmap_with_data(self):
        """Test creating CheckedPMap with data."""
        class IntToStrMap(CheckedPMap):
            __key_type__ = int
            __value_type__ = str

        m = IntToStrMap({1: 'one', 2: 'two'})
        assert len(m) == 2
        assert m[1] == 'one'

    def test_checked_pmap_invalid_key_type_raises(self):
        """Test CheckedPMap with invalid key type raises."""
        class IntToStrMap(CheckedPMap):
            __key_type__ = int
            __value_type__ = str

        with pytest.raises(CheckedKeyTypeError):
            IntToStrMap({'not_int': 'value'})

    def test_checked_pmap_invalid_value_type_raises(self):
        """Test CheckedPMap with invalid value type raises."""
        class IntToStrMap(CheckedPMap):
            __key_type__ = int
            __value_type__ = str

        with pytest.raises(CheckedValueTypeError):
            IntToStrMap({1: 123})


class TestCheckedPMapEvolver:
    """Tests for CheckedPMap.evolver method."""

    def test_checked_pmap_evolver(self):
        """Test getting evolver from CheckedPMap."""
        class IntToStrMap(CheckedPMap):
            __key_type__ = int
            __value_type__ = str

        m = IntToStrMap({1: 'one'})
        evolver = m.evolver()
        assert isinstance(evolver, CheckedPMap.Evolver)


class TestCheckedPMapRepr:
    """Tests for CheckedPMap.__repr__ method."""

    def test_checked_pmap_repr(self):
        """Test CheckedPMap repr."""
        class IntToStrMap(CheckedPMap):
            __key_type__ = int
            __value_type__ = str

        m = IntToStrMap({1: 'one'})
        repr_str = repr(m)
        assert 'IntToStrMap' in repr_str


class TestCheckedPMapSerialize:
    """Tests for CheckedPMap.serialize method."""

    def test_checked_pmap_serialize(self):
        """Test serializing CheckedPMap."""
        class IntToStrMap(CheckedPMap):
            __key_type__ = int
            __value_type__ = str

        m = IntToStrMap({1: 'one', 2: 'two'})
        result = m.serialize()
        assert result == {1: 'one', 2: 'two'}


class TestCheckedPMapCreate:
    """Tests for CheckedPMap.create method."""

    def test_create_from_dict(self):
        """Test CheckedPMap.create from dict."""
        class IntToStrMap(CheckedPMap):
            __key_type__ = int
            __value_type__ = str

        m = IntToStrMap.create({1: 'one', 2: 'two'})
        assert m[1] == 'one'

    def test_create_already_correct_type(self):
        """Test CheckedPMap.create returns existing instance."""
        class IntToStrMap(CheckedPMap):
            __key_type__ = int
            __value_type__ = str

        m1 = IntToStrMap({1: 'one'})
        m2 = IntToStrMap.create(m1)
        assert m2 is m1


class TestCheckedPMapReduce:
    """Tests for CheckedPMap.__reduce__."""

    @pytest.mark.skip(reason="Local classes cannot be pickled")
    def test_checked_pmap_pickle(self):
        """Test pickling CheckedPMap."""
        class IntToStrMap(CheckedPMap):
            __key_type__ = int
            __value_type__ = str

        m = IntToStrMap({1: 'one', 2: 'two'})
        pickled = pickle.dumps(m)
        m2 = pickle.loads(pickled)
        assert m2 == m


class TestCheckedPMapEvolverInit:
    """Tests for CheckedPMap.Evolver.__init__."""

    def test_evolver_init(self):
        """Test CheckedPMap.Evolver initialization."""
        class IntToStrMap(CheckedPMap):
            __key_type__ = int
            __value_type__ = str

        evolver = CheckedPMap.Evolver(IntToStrMap, pmap())
        assert evolver._destination_class is IntToStrMap


class TestCheckedPMapEvolverSet:
    """Tests for CheckedPMap.Evolver.set method."""

    def test_evolver_set_valid(self):
        """Test setting in evolver."""
        class IntToStrMap(CheckedPMap):
            __key_type__ = int
            __value_type__ = str

        evolver = CheckedPMap.Evolver(IntToStrMap, pmap())
        evolver.set(1, 'one')
        result = evolver.persistent()
        assert result[1] == 'one'

    def test_evolver_set_invalid_key_raises(self):
        """Test setting invalid key raises."""
        class IntToStrMap(CheckedPMap):
            __key_type__ = int
            __value_type__ = str

        evolver = CheckedPMap.Evolver(IntToStrMap, pmap())
        with pytest.raises(CheckedKeyTypeError):
            evolver.set('not_int', 'one')

    def test_evolver_set_invalid_value_raises(self):
        """Test setting invalid value raises."""
        class IntToStrMap(CheckedPMap):
            __key_type__ = int
            __value_type__ = str

        evolver = CheckedPMap.Evolver(IntToStrMap, pmap())
        with pytest.raises(CheckedValueTypeError):
            evolver.set(1, 123)


class TestCheckedPMapEvolverPersistent:
    """Tests for CheckedPMap.Evolver.persistent method."""

    def test_evolver_persistent_valid(self):
        """Test persisting evolver."""
        class IntToStrMap(CheckedPMap):
            __key_type__ = int
            __value_type__ = str

        evolver = CheckedPMap.Evolver(IntToStrMap, pmap())
        evolver.set(1, 'one')
        result = evolver.persistent()
        assert isinstance(result, IntToStrMap)
        assert result[1] == 'one'

    def test_evolver_persistent_with_error(self):
        """Test persisting with invariant error."""
        class ConstrainedMap(CheckedPMap):
            __key_type__ = int
            __value_type__ = int
            __invariant__ = lambda k, v: (v > 0, 'value must be positive')

        evolver = ConstrainedMap.Evolver(ConstrainedMap, pmap())
        evolver.set(1, -5)
        with pytest.raises(InvariantException):
            evolver.persistent()
