"""
Unit tests for pyrsistent._field_common module.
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
    CheckedPSet,
    CheckedPVector,
    CheckedPMap,
    CheckedType,
    InvariantException,
)


# ---------------------------------------------------------------------------
# set_fields
# ---------------------------------------------------------------------------

class TestSetFields:
    def test_moves_pfield_instances_into_name_dict(self):
        f = field(type=int)
        dct = {'x': f, '__module__': 'test'}
        set_fields(dct, [], 'fields')
        assert 'x' not in dct
        assert dct['fields']['x'] is f

    def test_inherits_fields_from_bases(self):
        f1 = field(type=int)
        f2 = field(type=str)

        class FakeBase:
            fields = {'a': f1}

        dct = {'b': f2}
        set_fields(dct, [FakeBase], 'fields')
        assert dct['fields']['a'] is f1
        assert dct['fields']['b'] is f2

    def test_empty_when_no_pfields(self):
        dct = {'not_a_field': 42}
        set_fields(dct, [], 'fields')
        assert dct['fields'] == {}

    def test_non_pfield_values_stay_in_dct(self):
        dct = {'value': 99}
        set_fields(dct, [], 'fields')
        assert dct['value'] == 99


# ---------------------------------------------------------------------------
# check_global_invariants
# ---------------------------------------------------------------------------

class TestCheckGlobalInvariants:
    def test_passes_when_all_invariants_satisfied(self):
        inv = lambda s: (True, None)
        # No exception should be raised
        check_global_invariants("subject", [inv])

    def test_raises_when_invariant_fails(self):
        inv = lambda s: (False, "bad value")
        with pytest.raises(InvariantException):
            check_global_invariants("subject", [inv])

    def test_raises_with_multiple_failing_invariants(self):
        inv1 = lambda s: (False, "err1")
        inv2 = lambda s: (False, "err2")
        with pytest.raises(InvariantException):
            check_global_invariants("subject", [inv1, inv2])

    def test_no_exception_for_empty_invariants(self):
        check_global_invariants("anything", [])


# ---------------------------------------------------------------------------
# serialize
# ---------------------------------------------------------------------------

class TestSerialize:
    def test_default_serializer_returns_value(self):
        result = serialize(PFIELD_NO_SERIALIZER, None, 42)
        assert result == 42

    def test_custom_serializer_called(self):
        serializer = lambda fmt, val: val * 2
        result = serialize(serializer, None, 5)
        assert result == 10

    def test_checked_type_with_no_serializer_uses_serialize_method(self):
        # pset_field produces a CheckedPSet; test serialize on it
        f = pset_field(int)
        TheType = type(f.initial)
        instance = TheType.create([1, 2])
        result = serialize(PFIELD_NO_SERIALIZER, None, instance)
        # CheckedPSet.serialize() returns a set
        assert isinstance(result, (list, set, frozenset))


# ---------------------------------------------------------------------------
# check_type
# ---------------------------------------------------------------------------

class TestCheckType:
    def test_passes_when_value_has_correct_type(self):
        f = field(type=int)
        check_type(type('Rec', (), {}), f, 'x', 42)  # no exception

    def test_raises_ptype_error_for_wrong_type(self):
        f = field(type=int)

        class Rec:
            pass

        with pytest.raises(PTypeError) as exc_info:
            check_type(Rec, f, 'x', "not an int")
        err = exc_info.value
        assert err.field == 'x'
        assert err.actual_type is str

    def test_no_check_when_no_type(self):
        f = field()  # no type specified
        check_type(object, f, 'anything', "any value")  # no exception

    def test_passes_with_multiple_allowed_types(self):
        f = field(type=(int, str))
        check_type(object, f, 'x', "hello")  # no exception


# ---------------------------------------------------------------------------
# is_type_cls
# ---------------------------------------------------------------------------

class TestIsTypeCls:
    def test_returns_true_for_set_type(self):
        # type spec given as a set literal triggers True
        result = is_type_cls(int, {int})
        assert result is True

    def test_returns_false_for_empty_tuple(self):
        result = is_type_cls(int, ())
        assert result is False

    def test_returns_true_when_subclass(self):
        result = is_type_cls(int, (int,))
        assert result is True

    def test_returns_false_when_not_subclass(self):
        result = is_type_cls(int, (str,))
        assert result is False


# ---------------------------------------------------------------------------
# is_field_ignore_extra_complaint
# ---------------------------------------------------------------------------

class TestIsFieldIgnoreExtraComplaint:
    def test_returns_false_when_ignore_extra_is_false(self):
        f = pvector_field(int)
        result = is_field_ignore_extra_complaint(CheckedPVector, f, False)
        assert result is False

    def test_returns_false_when_factory_has_no_ignore_extra_param(self):
        # A plain field() has PFIELD_NO_FACTORY which doesn't accept ignore_extra
        f = field(type=int)
        result = is_field_ignore_extra_complaint(CheckedPVector, f, True)
        assert result is False

    def test_returns_true_for_pvector_field_with_ignore_extra(self):
        f = pvector_field(int)
        result = is_field_ignore_extra_complaint(CheckedPVector, f, True)
        assert result is True

    def test_returns_true_for_pset_field_with_ignore_extra(self):
        f = pset_field(int)
        result = is_field_ignore_extra_complaint(CheckedPSet, f, True)
        assert result is True


# ---------------------------------------------------------------------------
# _PField
# ---------------------------------------------------------------------------

class TestPField:
    def test_init_stores_all_attributes(self):
        inv = lambda _: (True, None)
        factory = lambda x: x
        serializer = lambda fmt, v: v
        pf = _PField(
            type={int},
            invariant=inv,
            initial=0,
            mandatory=True,
            factory=factory,
            serializer=serializer,
        )
        assert pf.type == {int}
        assert pf.invariant is inv
        assert pf.initial == 0
        assert pf.mandatory is True
        assert pf._factory is factory
        assert pf.serializer is serializer

    def test_factory_property_returns_custom_factory(self):
        custom = lambda x: int(x)
        pf = _PField(
            type={int},
            invariant=PFIELD_NO_INVARIANT,
            initial=PFIELD_NO_INITIAL,
            mandatory=False,
            factory=custom,
            serializer=PFIELD_NO_SERIALIZER,
        )
        assert pf.factory is custom

    def test_factory_property_uses_checked_type_create_when_no_factory(self):
        # When _factory is PFIELD_NO_FACTORY and type is a single CheckedType subclass
        TheType = _make_seq_field_type(CheckedPVector, int, PFIELD_NO_INVARIANT)
        pf = _PField(
            type={TheType},
            invariant=PFIELD_NO_INVARIANT,
            initial=PFIELD_NO_INITIAL,
            mandatory=False,
            factory=PFIELD_NO_FACTORY,
            serializer=PFIELD_NO_SERIALIZER,
        )
        # factory should be TheType.create (bound method equality check)
        factory = pf.factory
        result = factory([1, 2])
        assert list(result) == [1, 2]
        assert isinstance(result, TheType)

    def test_factory_property_falls_back_when_multiple_types(self):
        pf = _PField(
            type={int, str},
            invariant=PFIELD_NO_INVARIANT,
            initial=PFIELD_NO_INITIAL,
            mandatory=False,
            factory=PFIELD_NO_FACTORY,
            serializer=PFIELD_NO_SERIALIZER,
        )
        assert pf.factory is PFIELD_NO_FACTORY


# ---------------------------------------------------------------------------
# field()
# ---------------------------------------------------------------------------

class TestField:
    def test_creates_field_with_defaults(self):
        f = field()
        assert f.type == set()
        assert f.mandatory is False
        assert f.initial is PFIELD_NO_INITIAL

    def test_creates_field_with_single_type(self):
        f = field(type=int)
        assert int in f.type

    def test_creates_field_with_list_of_types(self):
        f = field(type=[int, str])
        assert int in f.type
        assert str in f.type

    def test_creates_field_with_set_of_types(self):
        f = field(type={int, str})
        assert int in f.type
        assert str in f.type

    def test_creates_field_with_tuple_of_types(self):
        f = field(type=(int, str))
        assert int in f.type

    def test_wraps_callable_invariant(self):
        inv = lambda v: (v > 0, "must be positive")
        f = field(invariant=inv)
        assert callable(f.invariant)

    def test_mandatory_field(self):
        f = field(mandatory=True)
        assert f.mandatory is True

    def test_initial_value(self):
        f = field(initial=42)
        assert f.initial == 42

    def test_custom_factory(self):
        factory = int
        f = field(factory=factory)
        assert f._factory is factory

    def test_custom_serializer(self):
        serializer = lambda fmt, v: str(v)
        f = field(serializer=serializer)
        assert f.serializer is serializer


# ---------------------------------------------------------------------------
# _check_field_parameters
# ---------------------------------------------------------------------------

class TestCheckFieldParameters:
    def test_raises_for_non_type_in_type_set(self):
        pf = _PField(
            type={42},  # not a type, not a string
            invariant=PFIELD_NO_INVARIANT,
            initial=PFIELD_NO_INITIAL,
            mandatory=False,
            factory=PFIELD_NO_FACTORY,
            serializer=PFIELD_NO_SERIALIZER,
        )
        with pytest.raises(TypeError):
            _check_field_parameters(pf)

    def test_raises_for_wrong_initial_type(self):
        pf = _PField(
            type={int},
            invariant=PFIELD_NO_INVARIANT,
            initial="not an int",
            mandatory=False,
            factory=PFIELD_NO_FACTORY,
            serializer=PFIELD_NO_SERIALIZER,
        )
        with pytest.raises(TypeError, match="Initial has invalid type"):
            _check_field_parameters(pf)

    def test_raises_when_invariant_not_callable(self):
        pf = _PField(
            type=set(),
            invariant="not callable",
            initial=PFIELD_NO_INITIAL,
            mandatory=False,
            factory=PFIELD_NO_FACTORY,
            serializer=PFIELD_NO_SERIALIZER,
        )
        with pytest.raises(TypeError, match="Invariant must be callable"):
            _check_field_parameters(pf)

    def test_raises_when_factory_not_callable(self):
        pf = _PField(
            type=set(),
            invariant=PFIELD_NO_INVARIANT,
            initial=PFIELD_NO_INITIAL,
            mandatory=False,
            factory="not callable",
            serializer=PFIELD_NO_SERIALIZER,
        )
        with pytest.raises(TypeError, match="Factory must be callable"):
            _check_field_parameters(pf)

    def test_raises_when_serializer_not_callable(self):
        pf = _PField(
            type=set(),
            invariant=PFIELD_NO_INVARIANT,
            initial=PFIELD_NO_INITIAL,
            mandatory=False,
            factory=PFIELD_NO_FACTORY,
            serializer="not callable",
        )
        with pytest.raises(TypeError, match="Serializer must be callable"):
            _check_field_parameters(pf)

    def test_accepts_callable_initial_with_type_mismatch(self):
        # callable initial should not be type-checked
        pf = _PField(
            type={int},
            invariant=PFIELD_NO_INVARIANT,
            initial=list,  # callable, not an int
            mandatory=False,
            factory=PFIELD_NO_FACTORY,
            serializer=PFIELD_NO_SERIALIZER,
        )
        _check_field_parameters(pf)  # no exception


# ---------------------------------------------------------------------------
# PTypeError
# ---------------------------------------------------------------------------

class TestPTypeError:
    def test_init_stores_attributes(self):
        class MyRecord:
            pass

        err = PTypeError(MyRecord, 'my_field', {int}, str, "message")
        assert err.source_class is MyRecord
        assert err.field == 'my_field'
        assert err.expected_types == {int}
        assert err.actual_type is str

    def test_is_type_error(self):
        err = PTypeError(object, 'f', {int}, str, "msg")
        assert isinstance(err, TypeError)

    def test_message_in_args(self):
        err = PTypeError(object, 'f', {int}, str, "custom msg")
        assert "custom msg" in str(err)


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

    def test_empty(self):
        result = _types_to_names(())
        assert result == ""


# ---------------------------------------------------------------------------
# _make_seq_field_type
# ---------------------------------------------------------------------------

class TestMakeSeqFieldType:
    def test_creates_pvector_subclass(self):
        TheType = _make_seq_field_type(CheckedPVector, int, PFIELD_NO_INVARIANT)
        assert issubclass(TheType, CheckedPVector)

    def test_creates_pset_subclass(self):
        TheType = _make_seq_field_type(CheckedPSet, str, PFIELD_NO_INVARIANT)
        assert issubclass(TheType, CheckedPSet)

    def test_caches_created_type(self):
        t1 = _make_seq_field_type(CheckedPVector, float, PFIELD_NO_INVARIANT)
        t2 = _make_seq_field_type(CheckedPVector, float, PFIELD_NO_INVARIANT)
        assert t1 is t2

    def test_type_name_contains_item_type_name(self):
        TheType = _make_seq_field_type(CheckedPVector, int, PFIELD_NO_INVARIANT)
        assert "Int" in TheType.__name__
        assert "PVector" in TheType.__name__

    def test_reduce_for_pickling(self):
        TheType = _make_seq_field_type(CheckedPVector, int, PFIELD_NO_INVARIANT)
        instance = TheType.create([1, 2, 3])
        reduced = instance.__reduce__()
        assert reduced[0] is _restore_seq_field_pickle
        assert reduced[1][0] is CheckedPVector
        assert reduced[1][1] is int
        assert reduced[1][2] == [1, 2, 3]


# ---------------------------------------------------------------------------
# _restore_seq_field_pickle
# ---------------------------------------------------------------------------

class TestRestoreSeqFieldPickle:
    def test_restores_pvector(self):
        TheType = _make_seq_field_type(CheckedPVector, int, PFIELD_NO_INVARIANT)
        result = _restore_seq_field_pickle(CheckedPVector, int, [10, 20])
        assert list(result) == [10, 20]

    def test_round_trip_pickle(self):
        TheType = _make_seq_field_type(CheckedPVector, int, PFIELD_NO_INVARIANT)
        instance = TheType.create([7, 8, 9])
        restored = pickle.loads(pickle.dumps(instance))
        assert list(restored) == [7, 8, 9]


# ---------------------------------------------------------------------------
# _sequence_field
# ---------------------------------------------------------------------------

class TestSequenceField:
    def test_creates_pvector_field(self):
        f = _sequence_field(CheckedPVector, int, False, ())
        assert f.mandatory is True

    def test_creates_optional_field(self):
        f = _sequence_field(CheckedPVector, int, True, ())
        # factory should accept None
        result = f._factory(None)
        assert result is None

    def test_optional_factory_creates_type_for_non_none(self):
        f = _sequence_field(CheckedPVector, int, True, ())
        result = f._factory([1, 2, 3])
        assert list(result) == [1, 2, 3]

    def test_non_optional_factory_creates_type(self):
        f = _sequence_field(CheckedPVector, int, False, ())
        result = f._factory([4, 5])
        assert list(result) == [4, 5]

    def test_initial_value_is_set(self):
        f = _sequence_field(CheckedPVector, int, False, [1, 2])
        assert list(f.initial) == [1, 2]


# ---------------------------------------------------------------------------
# pset_field
# ---------------------------------------------------------------------------

class TestPSetField:
    def test_creates_field(self):
        f = pset_field(int)
        assert f.mandatory is True

    def test_initial_is_empty_pset(self):
        f = pset_field(int)
        assert len(f.initial) == 0

    def test_optional_pset_field(self):
        f = pset_field(int, optional=True)
        result = f._factory(None)
        assert result is None

    def test_custom_initial(self):
        f = pset_field(int, initial=[1, 2, 3])
        assert len(f.initial) == 3


# ---------------------------------------------------------------------------
# pvector_field
# ---------------------------------------------------------------------------

class TestPVectorField:
    def test_creates_field(self):
        f = pvector_field(int)
        assert f.mandatory is True

    def test_initial_is_empty_pvector(self):
        f = pvector_field(int)
        assert len(f.initial) == 0

    def test_optional_pvector_field(self):
        f = pvector_field(int, optional=True)
        result = f._factory(None)
        assert result is None

    def test_custom_initial(self):
        f = pvector_field(int, initial=[10, 20])
        assert list(f.initial) == [10, 20]


# ---------------------------------------------------------------------------
# _make_pmap_field_type
# ---------------------------------------------------------------------------

class TestMakePmapFieldType:
    def test_creates_checked_pmap_subclass(self):
        TheMap = _make_pmap_field_type(str, int)
        assert issubclass(TheMap, CheckedPMap)

    def test_caches_created_type(self):
        t1 = _make_pmap_field_type(str, float)
        t2 = _make_pmap_field_type(str, float)
        assert t1 is t2

    def test_type_name_reflects_key_and_value(self):
        TheMap = _make_pmap_field_type(str, int)
        assert "Str" in TheMap.__name__
        assert "Int" in TheMap.__name__
        assert "PMap" in TheMap.__name__

    def test_reduce_for_pickling(self):
        TheMap = _make_pmap_field_type(str, int)
        instance = TheMap.create({'a': 1})
        reduced = instance.__reduce__()
        assert reduced[0] is _restore_pmap_field_pickle
        assert reduced[1][2] == {'a': 1}


# ---------------------------------------------------------------------------
# _restore_pmap_field_pickle
# ---------------------------------------------------------------------------

class TestRestorePmapFieldPickle:
    def test_restores_pmap(self):
        _make_pmap_field_type(str, int)  # ensure type is cached
        result = _restore_pmap_field_pickle(str, int, {'x': 1})
        assert result['x'] == 1

    def test_round_trip_pickle(self):
        TheMap = _make_pmap_field_type(str, int)
        instance = TheMap.create({'hello': 42})
        restored = pickle.loads(pickle.dumps(instance))
        assert restored['hello'] == 42


# ---------------------------------------------------------------------------
# pmap_field
# ---------------------------------------------------------------------------

class TestPmapField:
    def test_creates_field(self):
        f = pmap_field(str, int)
        assert f.mandatory is True

    def test_initial_is_empty_pmap(self):
        f = pmap_field(str, int)
        assert len(f.initial) == 0

    def test_optional_pmap_field_factory_accepts_none(self):
        f = pmap_field(str, int, optional=True)
        result = f._factory(None)
        assert result is None

    def test_optional_pmap_field_factory_creates_map(self):
        f = pmap_field(str, int, optional=True)
        result = f._factory({'key': 1})
        assert result['key'] == 1

    def test_non_optional_factory_creates_map(self):
        f = pmap_field(str, int)
        result = f._factory({'a': 2})
        assert result['a'] == 2

    def test_invariant_passed_through(self):
        inv = lambda m: (len(m) <= 2, "too many keys")
        f = pmap_field(str, int, invariant=inv)
        assert callable(f.invariant)


# ---------------------------------------------------------------------------
# Integration: using field() with PRecord
# ---------------------------------------------------------------------------

class TestFieldWithPRecord:
    def test_precord_with_typed_field(self):
        from pyrsistent import PRecord
        class MyRecord(PRecord):
            x = field(type=int, mandatory=True)

        r = MyRecord(x=5)
        assert r.x == 5

    def test_precord_type_error_on_wrong_type(self):
        from pyrsistent import PRecord
        class MyRecord(PRecord):
            x = field(type=int, mandatory=True)

        with pytest.raises(PTypeError):
            MyRecord(x="not an int")

    def test_precord_with_pvector_field(self):
        from pyrsistent import PRecord
        class MyRecord(PRecord):
            numbers = pvector_field(int)

        r = MyRecord(numbers=[1, 2, 3])
        assert list(r.numbers) == [1, 2, 3]

    def test_precord_with_pset_field(self):
        from pyrsistent import PRecord
        class MyRecord(PRecord):
            tags = pset_field(str)

        r = MyRecord(tags=['a', 'b'])
        assert 'a' in r.tags
        assert 'b' in r.tags

    def test_precord_with_pmap_field(self):
        from pyrsistent import PRecord
        class MyRecord(PRecord):
            data = pmap_field(str, int)

        r = MyRecord(data={'k': 1})
        assert r.data['k'] == 1
