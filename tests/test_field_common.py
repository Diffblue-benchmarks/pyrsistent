"""
Tests for pyrsistent/_field_common.py
"""
import pickle
import pytest

from pyrsistent._field_common import (
    set_fields,
    check_global_invariants,
    serialize,
    check_type,
    is_type_cls,
    is_field_ignore_extra_complaint,
    _PField,
    field,
    _check_field_parameters,
    PTypeError,
    _restore_seq_field_pickle,
    _types_to_names,
    _make_seq_field_type,
    _sequence_field,
    pset_field,
    pvector_field,
    _restore_pmap_field_pickle,
    _make_pmap_field_type,
    pmap_field,
    PFIELD_NO_TYPE,
    PFIELD_NO_INVARIANT,
    PFIELD_NO_FACTORY,
    PFIELD_NO_INITIAL,
    PFIELD_NO_SERIALIZER,
)
from pyrsistent._checked_types import (
    CheckedPMap,
    CheckedPSet,
    CheckedPVector,
    CheckedType,
    InvariantException,
)
from pyrsistent import PRecord


# ---------------------------------------------------------------------------
# set_fields
# ---------------------------------------------------------------------------

class TestSetFields:
    def test_collects_pfield_instances_from_dct(self):
        f = field(type=int)
        dct = {'x': f, 'y': 'not_a_field'}
        set_fields(dct, [], 'fields')
        assert 'x' in dct['fields']
        assert dct['fields']['x'] is f
        assert 'x' not in dct

    def test_non_pfield_entries_stay_in_dct(self):
        dct = {'y': 'value'}
        set_fields(dct, [], 'fields')
        assert dct['y'] == 'value'

    def test_inherits_fields_from_bases(self):
        f = field(type=int)

        class Base:
            pass
        Base.fields = {'inherited': f}

        dct = {}
        set_fields(dct, [Base], 'fields')
        assert 'inherited' in dct['fields']

    def test_empty_dct_and_no_bases(self):
        dct = {}
        set_fields(dct, [], 'fields')
        assert dct['fields'] == {}


# ---------------------------------------------------------------------------
# check_global_invariants
# ---------------------------------------------------------------------------

class TestCheckGlobalInvariants:
    def test_passes_when_all_invariants_hold(self):
        invariants = [lambda s: (True, None)]
        # Should not raise
        check_global_invariants("subject", invariants)

    def test_raises_when_invariant_fails(self):
        invariants = [lambda s: (False, "error")]
        with pytest.raises(InvariantException):
            check_global_invariants("subject", invariants)

    def test_no_invariants_passes(self):
        check_global_invariants("subject", [])

    def test_raises_with_error_code(self):
        invariants = [lambda s: (False, "bad_value")]
        with pytest.raises(InvariantException) as exc_info:
            check_global_invariants("subject", invariants)
        assert "bad_value" in exc_info.value.invariant_errors


# ---------------------------------------------------------------------------
# serialize
# ---------------------------------------------------------------------------

class TestSerialize:
    def test_uses_default_serializer_on_plain_value(self):
        result = serialize(PFIELD_NO_SERIALIZER, None, 42)
        assert result == 42

    def test_custom_serializer_is_called(self):
        serializer = lambda fmt, val: val * 2
        result = serialize(serializer, None, 5)
        assert result == 10

    def test_checked_type_with_no_serializer_calls_serialize(self):
        class MyVec(CheckedPVector):
            __type__ = int

        vec = MyVec.create([1, 2, 3])
        result = serialize(PFIELD_NO_SERIALIZER, None, vec)
        # serialize(format=None) on a CheckedPVector returns a list
        assert result == [1, 2, 3]


# ---------------------------------------------------------------------------
# check_type
# ---------------------------------------------------------------------------

class TestCheckType:
    def test_no_type_constraint_passes_always(self):
        f = field()
        check_type(object, f, 'x', 42)  # no exception

    def test_matching_type_passes(self):
        f = field(type=int)
        check_type(object, f, 'x', 42)

    def test_wrong_type_raises_ptypeerror(self):
        f = field(type=int)
        with pytest.raises(PTypeError) as exc_info:
            check_type(object, f, 'x', "hello")
        assert exc_info.value.field == 'x'
        assert exc_info.value.actual_type is str

    def test_multiple_types_matching_passes(self):
        f = field(type=[int, str])
        check_type(object, f, 'x', "hello")

    def test_multiple_types_wrong_raises(self):
        f = field(type=[int, str])
        with pytest.raises(PTypeError):
            check_type(object, f, 'x', [])


# ---------------------------------------------------------------------------
# is_type_cls
# ---------------------------------------------------------------------------

class TestIsTypeCls:
    def test_set_type_returns_true(self):
        assert is_type_cls(int, {int}) is True

    def test_empty_tuple_returns_false(self):
        assert is_type_cls(int, ()) is False

    def test_subclass_returns_true(self):
        assert is_type_cls(object, (int,)) is True

    def test_non_subclass_returns_false(self):
        assert is_type_cls(str, (int,)) is False


# ---------------------------------------------------------------------------
# is_field_ignore_extra_complaint
# ---------------------------------------------------------------------------

class TestIsFieldIgnoreExtraComplaint:
    def test_returns_false_when_ignore_extra_is_false(self):
        f = field(type=int)
        assert is_field_ignore_extra_complaint(int, f, False) is False

    def test_returns_false_when_field_type_is_not_type_cls(self):
        f = field(type=str)
        assert is_field_ignore_extra_complaint(int, f, True) is False

    def test_returns_false_when_factory_has_no_ignore_extra_param(self):
        f = field(type=int)
        assert is_field_ignore_extra_complaint(int, f, True) is False

    def test_returns_true_for_checked_pvector_field_with_ignore_extra(self):
        f = pvector_field(int)
        assert is_field_ignore_extra_complaint(CheckedPVector, f, True) is True


# ---------------------------------------------------------------------------
# _PField
# ---------------------------------------------------------------------------

class TestPField:
    def test_init_stores_all_attributes(self):
        inv = lambda x: (True, None)
        fac = lambda x: x
        ser = lambda f, v: v
        pf = _PField(type=(int,), invariant=inv, initial=0, mandatory=True,
                     factory=fac, serializer=ser)
        assert pf.type == (int,)
        assert pf.invariant is inv
        assert pf.initial == 0
        assert pf.mandatory is True
        assert pf._factory is fac
        assert pf.serializer is ser

    def test_factory_returns_no_factory_when_no_checked_type(self):
        pf = _PField(type=(int,), invariant=PFIELD_NO_INVARIANT, initial=PFIELD_NO_INITIAL,
                     mandatory=False, factory=PFIELD_NO_FACTORY, serializer=PFIELD_NO_SERIALIZER)
        assert pf.factory is PFIELD_NO_FACTORY

    def test_factory_returns_create_for_single_checked_type(self):
        class MyVec(CheckedPVector):
            __type__ = int

        pf = _PField(type={MyVec}, invariant=PFIELD_NO_INVARIANT, initial=PFIELD_NO_INITIAL,
                     mandatory=False, factory=PFIELD_NO_FACTORY, serializer=PFIELD_NO_SERIALIZER)
        # Should return MyVec's create (not the default PFIELD_NO_FACTORY passthrough)
        assert pf.factory is not PFIELD_NO_FACTORY
        # Calling the factory should create an instance of MyVec
        result = pf.factory([1, 2, 3])
        assert isinstance(result, MyVec)

    def test_factory_returns_custom_factory(self):
        fac = lambda x: x
        pf = _PField(type=(int,), invariant=PFIELD_NO_INVARIANT, initial=PFIELD_NO_INITIAL,
                     mandatory=False, factory=fac, serializer=PFIELD_NO_SERIALIZER)
        assert pf.factory is fac


# ---------------------------------------------------------------------------
# field
# ---------------------------------------------------------------------------

class TestField:
    def test_field_with_defaults(self):
        f = field()
        assert f.type == PFIELD_NO_TYPE or f.type == set()
        assert f.mandatory is False

    def test_field_with_single_type(self):
        f = field(type=int)
        assert int in f.type

    def test_field_with_list_of_types(self):
        f = field(type=[int, str])
        assert int in f.type
        assert str in f.type

    def test_field_with_tuple_of_types(self):
        f = field(type=(int, str))
        assert int in f.type
        assert str in f.type

    def test_field_with_set_of_types(self):
        f = field(type={int, str})
        assert int in f.type
        assert str in f.type

    def test_field_with_invariant(self):
        inv = lambda x: (x > 0, "must be positive")
        f = field(type=int, invariant=inv)
        assert callable(f.invariant)

    def test_field_with_initial(self):
        f = field(initial=42)
        assert f.initial == 42

    def test_field_mandatory(self):
        f = field(mandatory=True)
        assert f.mandatory is True

    def test_field_with_factory(self):
        fac = lambda x: int(x)
        f = field(factory=fac)
        assert f._factory is fac

    def test_field_with_serializer(self):
        ser = lambda fmt, val: str(val)
        f = field(serializer=ser)
        assert f.serializer is ser

    def test_field_invalid_type_raises(self):
        with pytest.raises(TypeError):
            field(type=42)  # not a valid type

    def test_field_invalid_invariant_raises(self):
        with pytest.raises(TypeError):
            field(invariant="not_callable")

    def test_field_invalid_factory_raises(self):
        with pytest.raises(TypeError):
            field(factory="not_callable")

    def test_field_invalid_serializer_raises(self):
        with pytest.raises(TypeError):
            field(serializer="not_callable")

    def test_field_initial_wrong_type_raises(self):
        with pytest.raises(TypeError):
            field(type=int, initial="wrong")


# ---------------------------------------------------------------------------
# _check_field_parameters
# ---------------------------------------------------------------------------

class TestCheckFieldParameters:
    def test_valid_field_does_not_raise(self):
        f = field(type=int, initial=0)
        _check_field_parameters(f)  # Should not raise

    def test_invalid_type_entry_raises(self):
        f = field()
        f.type = {42}  # not a type or string
        with pytest.raises(TypeError):
            _check_field_parameters(f)

    def test_invalid_invariant_raises(self):
        f = field()
        f.invariant = "not_callable"
        with pytest.raises(TypeError):
            _check_field_parameters(f)

    def test_initial_wrong_type_raises(self):
        with pytest.raises(TypeError):
            field(type=int, initial="string")

    def test_string_type_entries_are_valid(self):
        # String types (forward references) should be acceptable in type set
        # but only when fully qualified (module.ClassName)
        f = field()
        f.type = {"builtins.int"}
        # Should not raise for fully-qualified string types
        _check_field_parameters(f)


# ---------------------------------------------------------------------------
# PTypeError
# ---------------------------------------------------------------------------

class TestPTypeError:
    def test_init_stores_attributes(self):
        err = PTypeError(int, 'x', {str}, float, "message")
        assert err.source_class is int
        assert err.field == 'x'
        assert err.expected_types == {str}
        assert err.actual_type is float
        assert str(err) == "message"

    def test_is_type_error(self):
        err = PTypeError(int, 'x', {str}, float, "message")
        assert isinstance(err, TypeError)

    def test_can_be_raised_and_caught(self):
        with pytest.raises(PTypeError):
            raise PTypeError(int, 'x', {str}, float, "bad type")


# ---------------------------------------------------------------------------
# _types_to_names
# ---------------------------------------------------------------------------

class TestTypesToNames:
    def test_single_type(self):
        result = _types_to_names((int,))
        assert result == "Int"

    def test_multiple_types(self):
        result = _types_to_names((int, str))
        assert "Int" in result
        assert "Str" in result

    def test_empty_tuple(self):
        result = _types_to_names(())
        assert result == ""


# ---------------------------------------------------------------------------
# _make_seq_field_type
# ---------------------------------------------------------------------------

class TestMakeSeqFieldType:
    def test_creates_checked_pvector_subclass(self):
        TheType = _make_seq_field_type(CheckedPVector, int, PFIELD_NO_INVARIANT)
        assert issubclass(TheType, CheckedPVector)

    def test_creates_checked_pset_subclass(self):
        TheType = _make_seq_field_type(CheckedPSet, str, PFIELD_NO_INVARIANT)
        assert issubclass(TheType, CheckedPSet)

    def test_caches_type(self):
        TheType1 = _make_seq_field_type(CheckedPVector, float, PFIELD_NO_INVARIANT)
        TheType2 = _make_seq_field_type(CheckedPVector, float, PFIELD_NO_INVARIANT)
        assert TheType1 is TheType2

    def test_type_has_correct_name(self):
        TheType = _make_seq_field_type(CheckedPVector, int, PFIELD_NO_INVARIANT)
        assert "PVector" in TheType.__name__

    def test_reduce_returns_restore_function(self):
        TheType = _make_seq_field_type(CheckedPVector, int, PFIELD_NO_INVARIANT)
        instance = TheType.create([1, 2])
        reduce_result = instance.__reduce__()
        assert reduce_result[0] is _restore_seq_field_pickle
        assert reduce_result[1][0] is CheckedPVector
        assert reduce_result[1][1] is int


# ---------------------------------------------------------------------------
# _restore_seq_field_pickle
# ---------------------------------------------------------------------------

class TestRestoreSeqFieldPickle:
    def test_restores_pvector(self):
        TheType = _make_seq_field_type(CheckedPVector, int, PFIELD_NO_INVARIANT)
        result = _restore_seq_field_pickle(CheckedPVector, int, [1, 2, 3])
        assert list(result) == [1, 2, 3]
        assert isinstance(result, TheType)


# ---------------------------------------------------------------------------
# Pickling of seq field types
# ---------------------------------------------------------------------------

class TestSeqFieldTypePickle:
    def test_pvector_field_type_is_picklable(self):
        TheType = _make_seq_field_type(CheckedPVector, int, PFIELD_NO_INVARIANT)
        instance = TheType.create([1, 2, 3])
        pickled = pickle.dumps(instance)
        restored = pickle.loads(pickled)
        assert list(restored) == [1, 2, 3]

    def test_pset_field_type_is_picklable(self):
        TheType = _make_seq_field_type(CheckedPSet, int, PFIELD_NO_INVARIANT)
        instance = TheType.create([1, 2])
        pickled = pickle.dumps(instance)
        restored = pickle.loads(pickled)
        assert set(restored) == {1, 2}


# ---------------------------------------------------------------------------
# _sequence_field
# ---------------------------------------------------------------------------

class TestSequenceField:
    def test_creates_pvector_field(self):
        f = _sequence_field(CheckedPVector, int, optional=False, initial=())
        assert isinstance(f, _PField)

    def test_creates_pset_field(self):
        f = _sequence_field(CheckedPSet, int, optional=False, initial=())
        assert isinstance(f, _PField)

    def test_optional_allows_none(self):
        f = _sequence_field(CheckedPVector, int, optional=True, initial=())
        result = f.factory(None)
        assert result is None

    def test_non_optional_creates_type(self):
        f = _sequence_field(CheckedPVector, int, optional=False, initial=())
        result = f.factory([1, 2, 3])
        assert list(result) == [1, 2, 3]

    def test_initial_value_used(self):
        f = _sequence_field(CheckedPVector, int, optional=False, initial=[1, 2])
        assert list(f.initial) == [1, 2]


# ---------------------------------------------------------------------------
# pset_field
# ---------------------------------------------------------------------------

class TestPsetField:
    def test_creates_field(self):
        f = pset_field(int)
        assert isinstance(f, _PField)

    def test_field_enforces_type(self):
        class MyRecord(PRecord):
            numbers = pset_field(int)

        r = MyRecord()
        assert list(r.numbers) == []

    def test_optional_allows_none(self):
        f = pset_field(int, optional=True)
        result = f.factory(None)
        assert result is None

    def test_non_optional_rejects_none(self):
        f = pset_field(int, optional=False)
        with pytest.raises(Exception):
            f.factory(None)

    def test_with_initial(self):
        f = pset_field(int, initial=(1, 2))
        assert set(f.initial) == {1, 2}


# ---------------------------------------------------------------------------
# pvector_field
# ---------------------------------------------------------------------------

class TestPvectorField:
    def test_creates_field(self):
        f = pvector_field(int)
        assert isinstance(f, _PField)

    def test_field_enforces_type(self):
        class MyRecord(PRecord):
            numbers = pvector_field(int)

        r = MyRecord()
        assert list(r.numbers) == []

    def test_optional_allows_none(self):
        f = pvector_field(int, optional=True)
        result = f.factory(None)
        assert result is None

    def test_with_initial(self):
        f = pvector_field(int, initial=(1, 2, 3))
        assert list(f.initial) == [1, 2, 3]


# ---------------------------------------------------------------------------
# _make_pmap_field_type
# ---------------------------------------------------------------------------

class TestMakePmapFieldType:
    def test_creates_checked_pmap_subclass(self):
        TheMap = _make_pmap_field_type(str, int)
        assert issubclass(TheMap, CheckedPMap)

    def test_caches_type(self):
        TheMap1 = _make_pmap_field_type(str, float)
        TheMap2 = _make_pmap_field_type(str, float)
        assert TheMap1 is TheMap2

    def test_type_has_correct_name(self):
        TheMap = _make_pmap_field_type(str, int)
        assert "PMap" in TheMap.__name__

    def test_reduce_returns_restore_function(self):
        TheMap = _make_pmap_field_type(str, int)
        instance = TheMap.create({'a': 1})
        reduce_result = instance.__reduce__()
        assert reduce_result[0] is _restore_pmap_field_pickle


# ---------------------------------------------------------------------------
# _restore_pmap_field_pickle
# ---------------------------------------------------------------------------

class TestRestorePmapFieldPickle:
    def test_restores_pmap(self):
        TheMap = _make_pmap_field_type(str, int)
        result = _restore_pmap_field_pickle(str, int, {'a': 1})
        assert dict(result) == {'a': 1}
        assert isinstance(result, TheMap)


# ---------------------------------------------------------------------------
# Pickling of pmap field types
# ---------------------------------------------------------------------------

class TestPmapFieldTypePickle:
    def test_pmap_field_type_is_picklable(self):
        TheMap = _make_pmap_field_type(str, int)
        instance = TheMap.create({'a': 1, 'b': 2})
        pickled = pickle.dumps(instance)
        restored = pickle.loads(pickled)
        assert dict(restored) == {'a': 1, 'b': 2}


# ---------------------------------------------------------------------------
# pmap_field
# ---------------------------------------------------------------------------

class TestPmapField:
    def test_creates_field(self):
        f = pmap_field(str, int)
        assert isinstance(f, _PField)

    def test_field_enforces_type_in_precord(self):
        class MyRecord(PRecord):
            mapping = pmap_field(str, int)

        r = MyRecord()
        assert dict(r.mapping) == {}

    def test_optional_allows_none(self):
        f = pmap_field(str, int, optional=True)
        result = f.factory(None)
        assert result is None

    def test_non_optional_creates_map(self):
        f = pmap_field(str, int, optional=False)
        result = f.factory({'a': 1})
        assert dict(result) == {'a': 1}

    def test_with_invariant(self):
        inv = lambda m: (len(m) > 0, "Map must not be empty")
        f = pmap_field(str, int, invariant=inv)
        assert callable(f.invariant)

    def test_field_is_mandatory(self):
        f = pmap_field(str, int)
        assert f.mandatory is True


# ---------------------------------------------------------------------------
# Integration: PRecord with various field types
# ---------------------------------------------------------------------------

class TestPRecordIntegration:
    def test_precord_with_field(self):
        class MyRecord(PRecord):
            name = field(type=str, mandatory=True)
            count = field(type=int, initial=0)

        r = MyRecord(name='hello')
        assert r.name == 'hello'
        assert r.count == 0

    def test_precord_with_pvector_field(self):
        class MyRecord(PRecord):
            numbers = pvector_field(int)

        r = MyRecord(numbers=[1, 2, 3])
        assert list(r.numbers) == [1, 2, 3]

    def test_precord_with_pset_field(self):
        class MyRecord(PRecord):
            tags = pset_field(str)

        r = MyRecord(tags={'a', 'b'})
        assert set(r.tags) == {'a', 'b'}

    def test_precord_with_pmap_field(self):
        class MyRecord(PRecord):
            data = pmap_field(str, int)

        r = MyRecord(data={'x': 1})
        assert dict(r.data) == {'x': 1}

    def test_precord_type_error(self):
        class MyRecord(PRecord):
            count = field(type=int)

        with pytest.raises((PTypeError, TypeError)):
            MyRecord(count="not_an_int")
