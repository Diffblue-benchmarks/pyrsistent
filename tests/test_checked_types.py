import pickle
from enum import Enum

import pytest

from pyrsistent import (
    CheckedPVector, CheckedPSet, CheckedPMap,
    InvariantException, CheckedKeyTypeError, CheckedValueTypeError,
    CheckedType, optional,
)
from pyrsistent._checked_types import (
    _restore_pickle,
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
    _checked_type_create,
)


# --- Helper checked types for testing ---

class Naturals(CheckedPVector):
    __type__ = int
    __invariant__ = lambda n: (n >= 0, 'Negative')


class Strings(CheckedPVector):
    __type__ = str


class IntSet(CheckedPSet):
    __type__ = int


class PositiveSet(CheckedPSet):
    __type__ = int
    __invariant__ = lambda n: (n > 0, 'Not positive')


class IntToStr(CheckedPMap):
    __key_type__ = int
    __value_type__ = str


class StrToInt(CheckedPMap):
    __key_type__ = str
    __value_type__ = int
    __invariant__ = lambda k, v: (v >= 0, 'Negative value')


class Color(Enum):
    RED = 1
    GREEN = 2


class ColorSet(CheckedPSet):
    __type__ = Color


# --- Tests for CheckedType base ---

class TestCheckedTypeCreate:
    def test_create_raises_not_implemented(self):
        with pytest.raises(NotImplementedError):
            CheckedType.create({})

    def test_serialize_raises_not_implemented(self):
        v = Naturals([1, 2])
        # CheckedType.serialize is abstract; CheckedPVector overrides it.
        # Call base directly via unbound method.
        with pytest.raises(NotImplementedError):
            CheckedType.serialize(CheckedType)


# --- Tests for _restore_pickle ---

class TestRestorePickle:
    def test_restore_pickle_vector(self):
        result = _restore_pickle(Naturals, [1, 2, 3])
        assert isinstance(result, Naturals)
        assert list(result) == [1, 2, 3]

    def test_restore_pickle_set(self):
        result = _restore_pickle(IntSet, [10, 20])
        assert isinstance(result, IntSet)
        assert set(result) == {10, 20}

    def test_restore_pickle_map(self):
        result = _restore_pickle(IntToStr, {1: 'a', 2: 'b'})
        assert isinstance(result, IntToStr)
        assert dict(result) == {1: 'a', 2: 'b'}


# --- Tests for InvariantException ---

class TestInvariantException:
    def test_init_stores_errors_and_missing(self):
        exc = InvariantException(error_codes=('e1', 'e2'), missing_fields=('f1',))
        assert exc.invariant_errors == ('e1', 'e2')
        assert exc.missing_fields == ('f1',)

    def test_init_calls_callable_errors(self):
        exc = InvariantException(error_codes=(lambda: 'lazy_error',), missing_fields=())
        assert exc.invariant_errors == ('lazy_error',)

    def test_str_contains_errors_and_fields(self):
        exc = InvariantException(error_codes=('err',), missing_fields=('field1', 'field2'))
        s = str(exc)
        assert 'invariant_errors=[err]' in s
        assert 'missing_fields=[field1, field2]' in s

    def test_empty_init(self):
        exc = InvariantException()
        assert exc.invariant_errors == ()
        assert exc.missing_fields == ()
        assert 'invariant_errors=[]' in str(exc)


# --- Tests for maybe_parse_user_type ---

class TestMaybeParseUserType:
    def test_single_type(self):
        assert maybe_parse_user_type(int) == [int]

    def test_string_type(self):
        assert maybe_parse_user_type('builtins.int') == ['builtins.int']

    def test_iterable_types(self):
        result = maybe_parse_user_type((int, str))
        assert result == (int, str)

    def test_enum_type(self):
        result = maybe_parse_user_type(Color)
        assert result == [Color]

    def test_nested_iterable(self):
        result = maybe_parse_user_type(((int,), (str,)))
        assert int in result
        assert str in result

    def test_invalid_type_raises(self):
        with pytest.raises(TypeError, match='Type specifications must be types or strings'):
            maybe_parse_user_type(42)


# --- Tests for maybe_parse_many_user_types ---

class TestMaybeParseManyUserTypes:
    def test_parses_list_of_types(self):
        result = maybe_parse_many_user_types((int, str))
        assert int in result
        assert str in result


# --- Tests for _store_types ---

class TestStoreTypes:
    def test_stores_types_from_dct(self):
        dct = {'__type__': int}
        _store_types(dct, [], '_checked_types', '__type__')
        assert int in dct['_checked_types']
        assert len(dct['_checked_types']) == 1

    def test_stores_types_from_bases(self):
        class Base:
            __type__ = str
        dct = {}
        _store_types(dct, [Base], '_checked_types', '__type__')
        assert str in dct['_checked_types']
        assert len(dct['_checked_types']) == 1

    def test_empty_when_no_source(self):
        dct = {}
        _store_types(dct, [], '_checked_types', '__type__')
        assert dct['_checked_types'] == ()


# --- Tests for _merge_invariant_results ---

class TestMergeInvariantResults:
    def test_all_pass(self):
        result = _merge_invariant_results([(True, 'ok1'), (True, 'ok2')])
        assert result == (True, ())

    def test_some_fail(self):
        result = _merge_invariant_results([(True, 'ok'), (False, 'err1'), (False, 'err2')])
        assert result[0] is False
        assert result[1] == ('err1', 'err2')

    def test_empty(self):
        result = _merge_invariant_results([])
        assert result == (True, ())


# --- Tests for wrap_invariant ---

class TestWrapInvariant:
    def test_simple_invariant(self):
        inv = lambda x: (x > 0, 'must be positive')
        wrapped = wrap_invariant(inv)
        assert wrapped(5) == (True, 'must be positive')
        assert wrapped(-1) == (False, 'must be positive')

    def test_multi_result_invariant(self):
        def multi_inv(x):
            return [(x > 0, 'positive'), (x < 100, 'under_100')]
        wrapped = wrap_invariant(multi_inv)
        assert wrapped(50) == (True, ())
        assert wrapped(-1)[0] is False


# --- Tests for _all_dicts ---

class TestAllDicts:
    def test_basic(self):
        class A:
            x = 1
        class B(A):
            y = 2
        dicts = list(_all_dicts([B]))
        assert any('y' in d for d in dicts)
        assert any('x' in d for d in dicts)

    def test_no_duplicates(self):
        class A:
            x = 'marker_a'
        class B(A):
            pass
        class C(A):
            pass
        dicts = list(_all_dicts([B, C]))
        # A's dict should only appear once (check by content marker)
        a_dicts = [d for d in dicts if d.get('x') == 'marker_a']
        assert len(a_dicts) == 1


# --- Tests for store_invariants ---

class TestStoreInvariants:
    def test_store_callable_invariant(self):
        inv = lambda x: (True, '')
        dct = {'__invariant__': inv}
        store_invariants(dct, [], '_checked_invariants', '__invariant__')
        assert len(dct['_checked_invariants']) == 1

    def test_non_callable_raises(self):
        dct = {'__invariant__': 42}
        with pytest.raises(TypeError, match='Invariants must be callable'):
            store_invariants(dct, [], '_checked_invariants', '__invariant__')

    def test_inherit_from_bases(self):
        class Base:
            __invariant__ = lambda x: (True, '')
        dct = {'__invariant__': lambda x: (True, '')}
        store_invariants(dct, [Base], '_checked_invariants', '__invariant__')
        assert len(dct['_checked_invariants']) == 2

    def test_no_invariant(self):
        dct = {}
        store_invariants(dct, [], '_checked_invariants', '__invariant__')
        assert dct['_checked_invariants'] == ()


# --- Tests for _get_class, get_type, get_types ---

class TestGetClassGetType:
    def test_get_class(self):
        cls = _get_class('builtins.int')
        assert cls is int

    def test_get_type_with_type(self):
        assert get_type(int) is int

    def test_get_type_with_string(self):
        assert get_type('builtins.int') is int

    def test_get_types(self):
        result = get_types([int, 'builtins.str'])
        assert result == [int, str]


# --- Tests for _check_types ---

class TestCheckTypes:
    def test_passes_for_correct_types(self):
        _check_types([1, 2, 3], [int], Naturals)

    def test_raises_for_wrong_type(self):
        with pytest.raises(CheckedValueTypeError):
            _check_types(['a'], [int], Naturals)

    def test_empty_expected_types_allows_anything(self):
        _check_types(['anything', 42], [], Naturals)

    def test_key_type_error(self):
        with pytest.raises(CheckedKeyTypeError):
            _check_types(['a'], [int], IntToStr, CheckedKeyTypeError)


# --- Tests for _invariant_errors ---

class TestInvariantErrors:
    def test_returns_errors_for_failing(self):
        inv = lambda x: (x > 0, 'not positive')
        errors = _invariant_errors(-1, [inv])
        assert errors == ['not positive']

    def test_returns_empty_for_passing(self):
        inv = lambda x: (x > 0, 'not positive')
        errors = _invariant_errors(5, [inv])
        assert errors == []


# --- Tests for _invariant_errors_iterable ---

class TestInvariantErrorsIterable:
    def test_collects_all_errors(self):
        inv = lambda x: (x > 0, 'not positive')
        errors = _invariant_errors_iterable([-1, -2, 3], [inv])
        assert len(errors) == 2


# --- Tests for optional ---

class TestOptional:
    def test_optional_type(self):
        result = optional(int, str)
        assert int in result
        assert str in result
        assert type(None) in result


# --- Tests for CheckedPVector ---

class TestCheckedPVector:
    def test_create_from_list(self):
        v = Naturals([1, 2, 3])
        assert list(v) == [1, 2, 3]

    def test_create_returns_existing(self):
        v = Naturals([1, 2])
        v2 = Naturals.create(v)
        assert v is v2

    def test_create_from_raw(self):
        v = Naturals.create([1, 2, 3])
        assert list(v) == [1, 2, 3]

    def test_type_error_on_wrong_type(self):
        with pytest.raises(CheckedValueTypeError):
            Naturals(['a'])

    def test_invariant_error(self):
        with pytest.raises(InvariantException):
            Naturals([-1])

    def test_set(self):
        v = Naturals([1, 2, 3])
        v2 = v.set(1, 10)
        assert list(v2) == [1, 10, 3]

    def test_append(self):
        v = Naturals([1])
        v2 = v.append(2)
        assert list(v2) == [1, 2]

    def test_extend(self):
        v = Naturals([1])
        v2 = v.extend([2, 3])
        assert list(v2) == [1, 2, 3]

    def test_serialize(self):
        v = Naturals([1, 2, 3])
        assert v.serialize() == [1, 2, 3]

    def test_repr(self):
        v = Naturals([1, 2])
        assert repr(v) == 'Naturals([1, 2])'

    def test_reduce_pickle(self):
        v = Naturals([1, 2, 3])
        data = pickle.dumps(v)
        v2 = pickle.loads(data)
        assert isinstance(v2, Naturals)
        assert list(v2) == [1, 2, 3]

    def test_evolver(self):
        v = Naturals([1, 2])
        e = v.evolver()
        e.append(3)
        e[0] = 10
        v2 = e.persistent()
        assert isinstance(v2, Naturals)
        assert list(v2) == [10, 2, 3]

    def test_evolver_extend(self):
        v = Naturals([1])
        e = v.evolver()
        e.extend([2, 3])
        v2 = e.persistent()
        assert list(v2) == [1, 2, 3]

    def test_evolver_type_error(self):
        v = Naturals([1])
        e = v.evolver()
        with pytest.raises(CheckedValueTypeError):
            e.append('bad')

    def test_evolver_invariant_error(self):
        v = Naturals([1])
        e = v.evolver()
        e.append(-1)
        with pytest.raises(InvariantException):
            e.persistent()

    def test_evolver_persistent_no_change(self):
        v = Naturals([1, 2])
        e = v.evolver()
        v2 = e.persistent()
        assert v2 is v


# --- Tests for CheckedPSet ---

class TestCheckedPSet:
    def test_create_from_list(self):
        s = IntSet([1, 2, 3])
        assert set(s) == {1, 2, 3}

    def test_create_returns_existing(self):
        s = IntSet([1, 2])
        s2 = IntSet.create(s)
        assert s is s2

    def test_type_error(self):
        with pytest.raises(CheckedValueTypeError):
            IntSet(['a'])

    def test_invariant_error(self):
        with pytest.raises(InvariantException):
            PositiveSet([-1])

    def test_repr(self):
        s = IntSet([1])
        r = repr(s)
        assert r.startswith('IntSet(')

    def test_str(self):
        s = IntSet([1])
        assert str(s) == repr(s)

    def test_serialize(self):
        s = IntSet([1, 2])
        assert s.serialize() == {1, 2}

    def test_reduce_pickle(self):
        s = IntSet([1, 2, 3])
        data = pickle.dumps(s)
        s2 = pickle.loads(data)
        assert isinstance(s2, IntSet)
        assert set(s2) == {1, 2, 3}

    def test_evolver(self):
        s = IntSet([1, 2])
        e = s.evolver()
        e.add(3)
        s2 = e.persistent()
        assert isinstance(s2, IntSet)
        assert 3 in s2

    def test_evolver_type_error(self):
        s = IntSet([1])
        e = s.evolver()
        with pytest.raises(CheckedValueTypeError):
            e.add('bad')

    def test_evolver_invariant_error(self):
        s = PositiveSet([1])
        e = s.evolver()
        e.add(-1)
        with pytest.raises(InvariantException):
            e.persistent()

    def test_evolver_persistent_no_change(self):
        s = IntSet([1, 2])
        e = s.evolver()
        s2 = e.persistent()
        assert s2 is s

    def test_create_from_raw(self):
        s = IntSet.create([10, 20])
        assert set(s) == {10, 20}


# --- Tests for CheckedPMap ---

class TestCheckedPMap:
    def test_create_from_dict(self):
        m = IntToStr({1: 'a', 2: 'b'})
        assert dict(m) == {1: 'a', 2: 'b'}

    def test_create_returns_existing(self):
        m = IntToStr({1: 'a'})
        m2 = IntToStr.create(m)
        assert m is m2

    def test_create_from_raw(self):
        m = IntToStr.create({1: 'a'})
        assert dict(m) == {1: 'a'}

    def test_key_type_error(self):
        with pytest.raises(CheckedKeyTypeError):
            IntToStr({'bad': 'a'})

    def test_value_type_error(self):
        with pytest.raises(CheckedValueTypeError):
            IntToStr({1: 42})

    def test_invariant_error(self):
        with pytest.raises(InvariantException):
            StrToInt({'x': -1})

    def test_repr(self):
        m = IntToStr({1: 'a'})
        r = repr(m)
        assert r.startswith('IntToStr(')

    def test_serialize(self):
        m = IntToStr({1: 'a'})
        assert m.serialize() == {1: 'a'}

    def test_reduce_pickle(self):
        m = IntToStr({1: 'a', 2: 'b'})
        data = pickle.dumps(m)
        m2 = pickle.loads(data)
        assert isinstance(m2, IntToStr)
        assert dict(m2) == {1: 'a', 2: 'b'}

    def test_evolver(self):
        m = IntToStr({1: 'a'})
        e = m.evolver()
        e.set(2, 'b')
        m2 = e.persistent()
        assert isinstance(m2, IntToStr)
        assert dict(m2) == {1: 'a', 2: 'b'}

    def test_evolver_persistent_no_change(self):
        m = IntToStr({1: 'a'})
        e = m.evolver()
        m2 = e.persistent()
        assert m2 is m

    def test_evolver_key_type_error(self):
        m = IntToStr({1: 'a'})
        e = m.evolver()
        with pytest.raises(CheckedKeyTypeError):
            e.set('bad', 'a')

    def test_evolver_value_type_error(self):
        m = IntToStr({1: 'a'})
        e = m.evolver()
        with pytest.raises(CheckedValueTypeError):
            e.set(2, 42)


# --- Tests for _checked_type_create with nested checked types ---

class InnerVector(CheckedPVector):
    __type__ = int


class OuterVector(CheckedPVector):
    __type__ = InnerVector


class TestCheckedTypeCreateNested:
    def test_nested_vector_create(self):
        v = OuterVector.create([[1, 2], [3, 4]])
        assert isinstance(v[0], InnerVector)
        assert list(v[0]) == [1, 2]

    def test_create_already_correct_type(self):
        inner = InnerVector([1, 2])
        v = OuterVector.create([inner])
        assert v[0] is inner


# --- Tests for CheckedPMap.create with nested checked types ---

class InnerMap(CheckedPMap):
    __key_type__ = str
    __value_type__ = int


class OuterMap(CheckedPMap):
    __key_type__ = str
    __value_type__ = InnerMap


class TestCheckedPMapCreateNested:
    def test_nested_map_create(self):
        m = OuterMap.create({'a': {'x': 1}})
        assert isinstance(m['a'], InnerMap)
        assert dict(m['a']) == {'x': 1}

    def test_create_already_correct_value_type(self):
        inner = InnerMap({'x': 1})
        m = OuterMap.create({'a': inner})
        assert m['a'] is inner


# --- Tests for _CheckedTypeMeta default_serializer ---

class TestCheckedTypeMetaDefaultSerializer:
    def test_default_serializer_plain_value(self):
        v = Strings(['hello', 'world'])
        serialized = v.serialize()
        assert serialized == ['hello', 'world']

    def test_default_serializer_checked_type_value(self):
        v = OuterVector.create([[1, 2]])
        serialized = v.serialize()
        assert serialized == [[1, 2]]


# --- Tests for CheckedTypeError ---

class TestCheckedTypeError:
    def test_init_stores_attributes(self):
        err = CheckedValueTypeError(Naturals, (int,), str, 'bad', 'message')
        assert err.source_class is Naturals
        assert err.expected_types == (int,)
        assert err.actual_type is str
        assert err.actual_value == 'bad'


# --- Tests for _CheckedMapTypeMeta default_serializer ---

class TestCheckedMapTypeMetaDefaultSerializer:
    def test_plain_key_value(self):
        m = IntToStr({1: 'a'})
        assert m.serialize() == {1: 'a'}

    def test_checked_type_value_serialization(self):
        m = OuterMap.create({'k': {'x': 1}})
        serialized = m.serialize()
        assert serialized == {'k': {'x': 1}}


# --- Tests for CheckedPSet with Enum ---

class TestCheckedPSetEnum:
    def test_enum_set(self):
        s = ColorSet([Color.RED, Color.GREEN])
        assert Color.RED in s
        assert Color.GREEN in s
