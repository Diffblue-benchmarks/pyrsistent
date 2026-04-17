"""Tests for pyrsistent._field_common module."""
import pickle
import pytest

from pyrsistent._checked_types import (
    CheckedPMap,
    CheckedPSet,
    CheckedPVector,
    CheckedType,
    InvariantException,
    optional,
)
from pyrsistent._field_common import (
    PFIELD_NO_FACTORY,
    PFIELD_NO_INITIAL,
    PFIELD_NO_INVARIANT,
    PFIELD_NO_SERIALIZER,
    PTypeError,
    _PField,
    _check_field_parameters,
    _make_pmap_field_type,
    _make_seq_field_type,
    _restore_pmap_field_pickle,
    _restore_seq_field_pickle,
    _sequence_field,
    _types_to_names,
    check_global_invariants,
    check_type,
    field,
    is_field_ignore_extra_complaint,
    is_type_cls,
    pmap_field,
    pset_field,
    pvector_field,
    serialize,
    set_fields,
)
from pyrsistent import PRecord, PClass


# ---------------------------------------------------------------------------
# set_fields
# ---------------------------------------------------------------------------

class TestSetFields:
    def test_set_fields_collects_pfields_from_dict(self):
        pf = _PField(
            type=set(),
            invariant=PFIELD_NO_INVARIANT,
            initial=PFIELD_NO_INITIAL,
            mandatory=False,
            factory=PFIELD_NO_FACTORY,
            serializer=PFIELD_NO_SERIALIZER,
        )

        class FakeBase:
            pass

        dct = {"x": pf, "__module__": "test"}
        set_fields(dct, [FakeBase], name="_fields")
        assert "x" in dct["_fields"]
        assert "x" not in dct  # removed from top-level

    def test_set_fields_inherits_from_bases(self):
        pf = _PField(
            type=set(),
            invariant=PFIELD_NO_INVARIANT,
            initial=PFIELD_NO_INITIAL,
            mandatory=False,
            factory=PFIELD_NO_FACTORY,
            serializer=PFIELD_NO_SERIALIZER,
        )

        class FakeBase:
            _fields = {"y": pf}

        dct = {"__module__": "test"}
        set_fields(dct, [FakeBase], name="_fields")
        assert "y" in dct["_fields"]


# ---------------------------------------------------------------------------
# check_global_invariants
# ---------------------------------------------------------------------------

class TestCheckGlobalInvariants:
    def test_passes_when_invariants_hold(self):
        check_global_invariants(42, [lambda x: (True, None)])

    def test_raises_when_invariant_fails(self):
        with pytest.raises(InvariantException):
            check_global_invariants(42, [lambda x: (False, "bad")])

    def test_collects_multiple_errors(self):
        with pytest.raises(InvariantException) as exc_info:
            check_global_invariants(
                42,
                [lambda x: (False, "e1"), lambda x: (False, "e2")],
            )
        assert "e1" in exc_info.value.invariant_errors
        assert "e2" in exc_info.value.invariant_errors


# ---------------------------------------------------------------------------
# serialize
# ---------------------------------------------------------------------------

class TestSerialize:
    def test_uses_serializer_when_provided(self):
        result = serialize(lambda fmt, v: v * 2, "json", 5)
        assert result == 10

    def test_delegates_to_checked_type_when_no_serializer(self):
        class FakeChecked(CheckedType):
            @classmethod
            def create(cls, source_data, _factory_fields=None, ignore_extra=False):
                pass

            def serialize(self, format=None):
                return "serialized"

        obj = object.__new__(FakeChecked)
        result = serialize(PFIELD_NO_SERIALIZER, "json", obj)
        assert result == "serialized"

    def test_uses_default_serializer_for_non_checked(self):
        result = serialize(PFIELD_NO_SERIALIZER, "json", 42)
        assert result == 42


# ---------------------------------------------------------------------------
# check_type
# ---------------------------------------------------------------------------

class TestCheckType:
    def test_passes_with_correct_type(self):
        f = _PField(
            type={int},
            invariant=PFIELD_NO_INVARIANT,
            initial=PFIELD_NO_INITIAL,
            mandatory=False,
            factory=PFIELD_NO_FACTORY,
            serializer=PFIELD_NO_SERIALIZER,
        )

        class Dummy:
            pass

        check_type(Dummy, f, "x", 42)  # should not raise

    def test_raises_ptypeerror_on_wrong_type(self):
        f = _PField(
            type={int},
            invariant=PFIELD_NO_INVARIANT,
            initial=PFIELD_NO_INITIAL,
            mandatory=False,
            factory=PFIELD_NO_FACTORY,
            serializer=PFIELD_NO_SERIALIZER,
        )

        class Dummy:
            pass

        with pytest.raises(PTypeError) as exc_info:
            check_type(Dummy, f, "x", "hello")
        assert exc_info.value.source_class is Dummy
        assert exc_info.value.field == "x"
        assert exc_info.value.actual_type is str

    def test_no_type_constraint_allows_anything(self):
        f = _PField(
            type=set(),
            invariant=PFIELD_NO_INVARIANT,
            initial=PFIELD_NO_INITIAL,
            mandatory=False,
            factory=PFIELD_NO_FACTORY,
            serializer=PFIELD_NO_SERIALIZER,
        )

        class Dummy:
            pass

        check_type(Dummy, f, "x", "anything")  # should not raise


# ---------------------------------------------------------------------------
# is_type_cls
# ---------------------------------------------------------------------------

class TestIsTypeCls:
    def test_returns_true_for_set_type(self):
        assert is_type_cls(CheckedType, {int, str}) is True

    def test_returns_false_for_empty_tuple(self):
        assert is_type_cls(CheckedType, ()) is False

    def test_returns_true_when_type_matches(self):
        assert is_type_cls(CheckedPVector, (CheckedPVector,)) is True

    def test_returns_false_when_type_does_not_match(self):
        assert is_type_cls(CheckedPVector, (int,)) is False


# ---------------------------------------------------------------------------
# is_field_ignore_extra_complaint
# ---------------------------------------------------------------------------

class TestIsFieldIgnoreExtraComplaint:
    def test_returns_false_when_ignore_extra_is_false(self):
        f = _PField(
            type={int},
            invariant=PFIELD_NO_INVARIANT,
            initial=PFIELD_NO_INITIAL,
            mandatory=False,
            factory=PFIELD_NO_FACTORY,
            serializer=PFIELD_NO_SERIALIZER,
        )
        assert is_field_ignore_extra_complaint(int, f, False) is False

    def test_returns_false_when_type_does_not_match(self):
        f = _PField(
            type={int},
            invariant=PFIELD_NO_INVARIANT,
            initial=PFIELD_NO_INITIAL,
            mandatory=False,
            factory=lambda x: x,
            serializer=PFIELD_NO_SERIALIZER,
        )
        assert is_field_ignore_extra_complaint(CheckedPVector, f, True) is False

    def test_returns_true_when_factory_accepts_ignore_extra(self):
        def my_factory(x, ignore_extra=False):
            return x

        class MyCheckedVec(CheckedPVector):
            __type__ = int

        f = _PField(
            type={MyCheckedVec},
            invariant=PFIELD_NO_INVARIANT,
            initial=PFIELD_NO_INITIAL,
            mandatory=False,
            factory=my_factory,
            serializer=PFIELD_NO_SERIALIZER,
        )
        assert is_field_ignore_extra_complaint(CheckedPVector, f, True) is True

    def test_returns_false_when_factory_lacks_ignore_extra(self):
        def my_factory(x):
            return x

        class MyCheckedVec2(CheckedPVector):
            __type__ = int

        f = _PField(
            type={MyCheckedVec2},
            invariant=PFIELD_NO_INVARIANT,
            initial=PFIELD_NO_INITIAL,
            mandatory=False,
            factory=my_factory,
            serializer=PFIELD_NO_SERIALIZER,
        )
        assert is_field_ignore_extra_complaint(CheckedPVector, f, True) is False


# ---------------------------------------------------------------------------
# _PField
# ---------------------------------------------------------------------------

class TestPField:
    def test_init_stores_all_attributes(self):
        pf = _PField(
            type={int},
            invariant=PFIELD_NO_INVARIANT,
            initial=0,
            mandatory=True,
            factory=PFIELD_NO_FACTORY,
            serializer=PFIELD_NO_SERIALIZER,
        )
        assert pf.type == {int}
        assert pf.initial == 0
        assert pf.mandatory is True

    def test_factory_returns_custom_factory(self):
        custom = lambda x: x + 1
        pf = _PField(
            type={int},
            invariant=PFIELD_NO_INVARIANT,
            initial=PFIELD_NO_INITIAL,
            mandatory=False,
            factory=custom,
            serializer=PFIELD_NO_SERIALIZER,
        )
        assert pf.factory is custom

    def test_factory_returns_default_factory_when_no_factory(self):
        pf = _PField(
            type={int},
            invariant=PFIELD_NO_INVARIANT,
            initial=PFIELD_NO_INITIAL,
            mandatory=False,
            factory=PFIELD_NO_FACTORY,
            serializer=PFIELD_NO_SERIALIZER,
        )
        assert pf.factory is PFIELD_NO_FACTORY

    def test_factory_uses_checked_type_create_when_single_checked_type(self):
        class MyVec(CheckedPVector):
            __type__ = int

        pf = _PField(
            type={MyVec},
            invariant=PFIELD_NO_INVARIANT,
            initial=PFIELD_NO_INITIAL,
            mandatory=False,
            factory=PFIELD_NO_FACTORY,
            serializer=PFIELD_NO_SERIALIZER,
        )
        assert pf.factory == MyVec.create

    def test_factory_no_factory_multiple_types_returns_default(self):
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

class TestFieldFunction:
    def test_field_with_single_type(self):
        f = field(type=int)
        assert int in f.type

    def test_field_with_list_of_types(self):
        f = field(type=[int, str])
        assert int in f.type
        assert str in f.type

    def test_field_with_set_of_types(self):
        f = field(type={int, float})
        assert int in f.type
        assert float in f.type

    def test_field_with_tuple_of_types(self):
        f = field(type=(int,))
        assert int in f.type

    def test_field_with_invariant(self):
        inv = lambda x: (x > 0, "must be positive")
        f = field(type=int, invariant=inv)
        assert callable(f.invariant)

    def test_field_mandatory(self):
        f = field(mandatory=True)
        assert f.mandatory is True

    def test_field_with_initial(self):
        f = field(type=int, initial=0)
        assert f.initial == 0

    def test_field_with_factory(self):
        factory = lambda x: int(x)
        f = field(factory=factory)
        assert f.factory is factory

    def test_field_with_serializer(self):
        ser = lambda fmt, v: str(v)
        f = field(serializer=ser)
        assert f.serializer is ser


# ---------------------------------------------------------------------------
# _check_field_parameters
# ---------------------------------------------------------------------------

class TestCheckFieldParameters:
    def test_raises_on_invalid_type_parameter(self):
        pf = _PField(
            type={42},  # not a type or str
            invariant=PFIELD_NO_INVARIANT,
            initial=PFIELD_NO_INITIAL,
            mandatory=False,
            factory=PFIELD_NO_FACTORY,
            serializer=PFIELD_NO_SERIALIZER,
        )
        with pytest.raises(TypeError, match="Type parameter expected"):
            _check_field_parameters(pf)

    def test_raises_on_invalid_initial_type(self):
        pf = _PField(
            type={int},
            invariant=PFIELD_NO_INVARIANT,
            initial="not_an_int",
            mandatory=False,
            factory=PFIELD_NO_FACTORY,
            serializer=PFIELD_NO_SERIALIZER,
        )
        with pytest.raises(TypeError, match="Initial has invalid type"):
            _check_field_parameters(pf)

    def test_raises_on_non_callable_invariant(self):
        pf = _PField(
            type=set(),
            invariant="not_callable",
            initial=PFIELD_NO_INITIAL,
            mandatory=False,
            factory=PFIELD_NO_FACTORY,
            serializer=PFIELD_NO_SERIALIZER,
        )
        with pytest.raises(TypeError, match="Invariant must be callable"):
            _check_field_parameters(pf)

    def test_raises_on_non_callable_factory(self):
        pf = _PField(
            type=set(),
            invariant=PFIELD_NO_INVARIANT,
            initial=PFIELD_NO_INITIAL,
            mandatory=False,
            factory="not_callable",
            serializer=PFIELD_NO_SERIALIZER,
        )
        with pytest.raises(TypeError, match="Factory must be callable"):
            _check_field_parameters(pf)

    def test_raises_on_non_callable_serializer(self):
        pf = _PField(
            type=set(),
            invariant=PFIELD_NO_INVARIANT,
            initial=PFIELD_NO_INITIAL,
            mandatory=False,
            factory=PFIELD_NO_FACTORY,
            serializer="not_callable",
        )
        with pytest.raises(TypeError, match="Serializer must be callable"):
            _check_field_parameters(pf)

    def test_allows_callable_initial(self):
        pf = _PField(
            type={int},
            invariant=PFIELD_NO_INVARIANT,
            initial=lambda: 0,
            mandatory=False,
            factory=PFIELD_NO_FACTORY,
            serializer=PFIELD_NO_SERIALIZER,
        )
        _check_field_parameters(pf)  # should not raise

    def test_allows_valid_parameters(self):
        pf = _PField(
            type={int},
            invariant=PFIELD_NO_INVARIANT,
            initial=42,
            mandatory=False,
            factory=PFIELD_NO_FACTORY,
            serializer=PFIELD_NO_SERIALIZER,
        )
        _check_field_parameters(pf)  # should not raise

    def test_allows_string_type_parameter(self):
        pf = _PField(
            type={"builtins.int"},
            invariant=PFIELD_NO_INVARIANT,
            initial=PFIELD_NO_INITIAL,
            mandatory=False,
            factory=PFIELD_NO_FACTORY,
            serializer=PFIELD_NO_SERIALIZER,
        )
        _check_field_parameters(pf)  # should not raise


# ---------------------------------------------------------------------------
# PTypeError
# ---------------------------------------------------------------------------

class TestPTypeError:
    def test_init_stores_attributes(self):
        err = PTypeError(int, "x", (int,), str, "msg")
        assert err.source_class is int
        assert err.field == "x"
        assert err.expected_types == (int,)
        assert err.actual_type is str
        assert str(err) == "msg"

    def test_is_typeerror_subclass(self):
        err = PTypeError(int, "x", (int,), str, "msg")
        assert isinstance(err, TypeError)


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


# ---------------------------------------------------------------------------
# _make_seq_field_type & _restore_seq_field_pickle
# ---------------------------------------------------------------------------

class TestMakeSeqFieldType:
    def test_creates_checked_pvector_subclass(self):
        TheType = _make_seq_field_type(
            CheckedPVector, int, PFIELD_NO_INVARIANT
        )
        assert issubclass(TheType, CheckedPVector)
        assert "PVector" in TheType.__name__

    def test_caches_type(self):
        t1 = _make_seq_field_type(CheckedPVector, str, PFIELD_NO_INVARIANT)
        t2 = _make_seq_field_type(CheckedPVector, str, PFIELD_NO_INVARIANT)
        assert t1 is t2

    def test_creates_checked_pset_subclass(self):
        TheType = _make_seq_field_type(
            CheckedPSet, int, PFIELD_NO_INVARIANT
        )
        assert issubclass(TheType, CheckedPSet)
        assert "PSet" in TheType.__name__

    def test_reduce_for_pickling(self):
        TheType = _make_seq_field_type(
            CheckedPVector, float, PFIELD_NO_INVARIANT
        )
        instance = TheType.create([1.0, 2.0])
        data = pickle.dumps(instance)
        restored = pickle.loads(data)
        assert list(restored) == [1.0, 2.0]


class TestRestoreSeqFieldPickle:
    def test_restores_from_pickle_data(self):
        TheType = _make_seq_field_type(
            CheckedPVector, int, PFIELD_NO_INVARIANT
        )
        instance = TheType.create([1, 2, 3])
        restored = _restore_seq_field_pickle(CheckedPVector, int, [1, 2, 3])
        assert list(restored) == [1, 2, 3]


# ---------------------------------------------------------------------------
# _sequence_field / pvector_field / pset_field
# ---------------------------------------------------------------------------

class TestSequenceField:
    def test_pvector_field_creates_field(self):
        f = pvector_field(int)
        assert f.mandatory is True
        assert f.type  # non-empty type set

    def test_pset_field_creates_field(self):
        f = pset_field(int)
        assert f.mandatory is True
        assert f.type

    def test_pvector_field_optional(self):
        f = pvector_field(int, optional=True)
        assert f.type

    def test_pset_field_optional(self):
        f = pset_field(int, optional=True)
        assert f.type

    def test_pvector_field_with_initial(self):
        f = pvector_field(int, initial=(1, 2, 3))
        assert f.initial is not PFIELD_NO_INITIAL

    def test_pset_field_with_initial(self):
        f = pset_field(int, initial=(1, 2))
        assert f.initial is not PFIELD_NO_INITIAL

    def test_pvector_field_with_invariant(self):
        inv = lambda x: (len(x) < 5, "too long")
        f = pvector_field(int, invariant=inv)
        assert callable(f.invariant)

    def test_pset_field_with_item_invariant(self):
        item_inv = lambda x: (x > 0, "must be positive")
        f = pset_field(int, item_invariant=item_inv)
        assert f.type

    def test_optional_pvector_factory_returns_none_for_none(self):
        f = pvector_field(int, optional=True)
        result = f.factory(None)
        assert result is None

    def test_optional_pvector_factory_creates_for_data(self):
        f = pvector_field(int, optional=True)
        result = f.factory([1, 2])
        assert list(result) == [1, 2]

    def test_optional_pset_factory_returns_none_for_none(self):
        f = pset_field(int, optional=True)
        result = f.factory(None)
        assert result is None


# ---------------------------------------------------------------------------
# _make_pmap_field_type & _restore_pmap_field_pickle
# ---------------------------------------------------------------------------

class TestMakePmapFieldType:
    def test_creates_checked_pmap_subclass(self):
        TheMap = _make_pmap_field_type(str, int)
        assert issubclass(TheMap, CheckedPMap)
        assert "PMap" in TheMap.__name__

    def test_caches_type(self):
        t1 = _make_pmap_field_type(str, float)
        t2 = _make_pmap_field_type(str, float)
        assert t1 is t2

    def test_reduce_for_pickling(self):
        TheMap = _make_pmap_field_type(str, int)
        instance = TheMap.create({"a": 1, "b": 2})
        data = pickle.dumps(instance)
        restored = pickle.loads(data)
        assert dict(restored) == {"a": 1, "b": 2}


class TestRestorePmapFieldPickle:
    def test_restores_from_pickle_data(self):
        _make_pmap_field_type(str, int)  # ensure type is registered
        restored = _restore_pmap_field_pickle(str, int, {"x": 10})
        assert dict(restored) == {"x": 10}


# ---------------------------------------------------------------------------
# pmap_field
# ---------------------------------------------------------------------------

class TestPmapField:
    def test_creates_field(self):
        f = pmap_field(str, int)
        assert f.mandatory is True
        assert f.type

    def test_optional(self):
        f = pmap_field(str, int, optional=True)
        assert f.type

    def test_optional_factory_returns_none_for_none(self):
        f = pmap_field(str, int, optional=True)
        result = f.factory(None)
        assert result is None

    def test_optional_factory_creates_for_data(self):
        f = pmap_field(str, int, optional=True)
        result = f.factory({"a": 1})
        assert dict(result) == {"a": 1}

    def test_non_optional_factory_creates(self):
        f = pmap_field(str, int)
        result = f.factory({"b": 2})
        assert dict(result) == {"b": 2}

    def test_with_invariant(self):
        inv = lambda x: (len(x) < 3, "too many entries")
        f = pmap_field(str, int, invariant=inv)
        assert callable(f.invariant)


# ---------------------------------------------------------------------------
# Integration: PRecord using field helpers
# ---------------------------------------------------------------------------

class TestPRecordIntegration:
    def test_precord_with_pvector_field(self):
        class MyRecord(PRecord):
            items = pvector_field(int)

        r = MyRecord(items=[1, 2, 3])
        assert list(r["items"]) == [1, 2, 3]

    def test_precord_with_pset_field(self):
        class MyRecord(PRecord):
            tags = pset_field(str)

        r = MyRecord(tags=["a", "b"])
        assert set(r["tags"]) == {"a", "b"}

    def test_precord_with_pmap_field(self):
        class MyRecord(PRecord):
            data = pmap_field(str, int)

        r = MyRecord(data={"x": 1})
        assert dict(r["data"]) == {"x": 1}

    def test_precord_with_typed_field(self):
        class MyRecord(PRecord):
            name = field(type=str, mandatory=True)

        r = MyRecord(name="hello")
        assert r["name"] == "hello"

    def test_precord_type_check_raises(self):
        class MyRecord(PRecord):
            value = field(type=int, mandatory=True)

        with pytest.raises(PTypeError):
            MyRecord(value="not_int")
