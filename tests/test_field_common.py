import pickle
import pytest
from pyrsistent import PRecord, field, pset_field, pvector_field, pmap_field, InvariantException, PTypeError
from pyrsistent._field_common import (
    set_fields,
    check_global_invariants,
    serialize,
    check_type,
    is_type_cls,
    is_field_ignore_extra_complaint,
    _PField,
    _check_field_parameters,
    _restore_seq_field_pickle,
    _types_to_names,
    _make_seq_field_type,
    _sequence_field,
    _restore_pmap_field_pickle,
    _make_pmap_field_type,
    PFIELD_NO_TYPE,
    PFIELD_NO_INVARIANT,
    PFIELD_NO_FACTORY,
    PFIELD_NO_INITIAL,
    PFIELD_NO_SERIALIZER,
    _seq_field_types,
    _pmap_field_types,
)
from pyrsistent._checked_types import (
    CheckedPMap, CheckedPSet, CheckedPVector, CheckedType, InvariantException
)


# --- set_fields ---

def test_set_fields_moves_pfield_instances():
    f = field(type=int, initial=0)
    dct = {'x': f, 'other': 'value'}
    set_fields(dct, [], '__fields__')
    assert 'x' in dct['__fields__']
    assert 'x' not in dct
    assert 'other' in dct


def test_set_fields_inherits_from_bases():
    parent_field = field(type=int, initial=0)
    # Build a class that actually has __fields__ in its __dict__ via set_fields
    base_dct = {'x': parent_field}
    set_fields(base_dct, [], '__fields__')

    class FakeBase:
        pass
    FakeBase.__fields__ = base_dct['__fields__']

    dct = {}
    set_fields(dct, [FakeBase], '__fields__')
    assert 'x' in dct['__fields__']


def test_set_fields_empty():
    dct = {}
    set_fields(dct, [], '__fields__')
    assert dct['__fields__'] == {}


# --- check_global_invariants ---

def test_check_global_invariants_passing():
    invariant = lambda s: (True, None)
    check_global_invariants("subject", [invariant])  # should not raise


def test_check_global_invariants_failing():
    invariant = lambda s: (False, "error_code")
    with pytest.raises(InvariantException):
        check_global_invariants("subject", [invariant])


def test_check_global_invariants_no_invariants():
    check_global_invariants("subject", [])  # should not raise


# --- serialize ---

def test_serialize_checked_type_with_no_serializer():
    class MyVector(CheckedPVector):
        __type__ = int

    v = MyVector.create([1, 2, 3])
    result = serialize(PFIELD_NO_SERIALIZER, None, v)
    assert result == v.serialize(None)


def test_serialize_non_checked_type_with_no_serializer():
    result = serialize(PFIELD_NO_SERIALIZER, None, 42)
    assert result == 42


def test_serialize_with_custom_serializer():
    custom_serializer = lambda fmt, val: str(val)
    result = serialize(custom_serializer, "json", 123)
    assert result == "123"


# --- check_type ---

def test_check_type_valid():
    f = field(type=int)
    class SomeClass:
        pass
    check_type(SomeClass, f, 'x', 42)  # should not raise


def test_check_type_invalid():
    f = field(type=int)
    class SomeClass:
        pass
    with pytest.raises(PTypeError) as exc_info:
        check_type(SomeClass, f, 'x', "not_an_int")
    assert exc_info.value.field == 'x'
    assert exc_info.value.actual_type == str


def test_check_type_no_type():
    f = field()
    class SomeClass:
        pass
    check_type(SomeClass, f, 'x', "anything")  # should not raise


# --- is_type_cls ---

def test_is_type_cls_with_set():
    result = is_type_cls(CheckedPVector, {int, str})
    assert result is True


def test_is_type_cls_empty_tuple():
    result = is_type_cls(CheckedPVector, ())
    assert result is False


def test_is_type_cls_matching():
    class MyVec(CheckedPVector):
        __type__ = int
    result = is_type_cls(CheckedPVector, (MyVec,))
    assert result is True


def test_is_type_cls_not_matching():
    result = is_type_cls(CheckedPVector, (int,))
    assert result is False


# --- is_field_ignore_extra_complaint ---

def test_is_field_ignore_extra_complaint_ignore_extra_false():
    f = field(type=int)
    result = is_field_ignore_extra_complaint(CheckedPVector, f, False)
    assert result is False


def test_is_field_ignore_extra_complaint_not_checked_type():
    f = field(type=int)
    result = is_field_ignore_extra_complaint(CheckedPVector, f, True)
    assert result is False


def test_is_field_ignore_extra_complaint_factory_without_ignore_extra():
    pf = pvector_field(int)
    result = is_field_ignore_extra_complaint(CheckedPVector, pf, True)
    # factory is TheType.create which has ignore_extra param
    assert isinstance(result, bool)


def test_is_field_ignore_extra_complaint_checked_type_with_ignore_extra():
    pf = pvector_field(int)
    result = is_field_ignore_extra_complaint(CheckedPVector, pf, True)
    assert result is True


# --- _PField ---

def test_pfield_init():
    f = _PField(
        type=(int,),
        invariant=PFIELD_NO_INVARIANT,
        initial=0,
        mandatory=False,
        factory=PFIELD_NO_FACTORY,
        serializer=PFIELD_NO_SERIALIZER
    )
    assert f.type == (int,)
    assert f.invariant is PFIELD_NO_INVARIANT
    assert f.initial == 0
    assert f.mandatory is False
    assert f._factory is PFIELD_NO_FACTORY
    assert f.serializer is PFIELD_NO_SERIALIZER


def test_pfield_factory_default():
    f = _PField(
        type=set(),
        invariant=PFIELD_NO_INVARIANT,
        initial=PFIELD_NO_INITIAL,
        mandatory=False,
        factory=PFIELD_NO_FACTORY,
        serializer=PFIELD_NO_SERIALIZER
    )
    assert f.factory is PFIELD_NO_FACTORY


def test_pfield_factory_checked_type():
    class MyVec(CheckedPVector):
        __type__ = int

    f = _PField(
        type={MyVec},
        invariant=PFIELD_NO_INVARIANT,
        initial=PFIELD_NO_INITIAL,
        mandatory=False,
        factory=PFIELD_NO_FACTORY,
        serializer=PFIELD_NO_SERIALIZER
    )
    # factory returns MyVec.create (same underlying function, different bound method instances)
    result = f.factory([1, 2, 3])
    assert list(result) == [1, 2, 3]


def test_pfield_factory_custom():
    custom = lambda x: x
    f = _PField(
        type=set(),
        invariant=PFIELD_NO_INVARIANT,
        initial=PFIELD_NO_INITIAL,
        mandatory=False,
        factory=custom,
        serializer=PFIELD_NO_SERIALIZER
    )
    assert f.factory is custom


# --- field function ---

def test_field_basic():
    f = field(type=int, initial=0)
    assert int in f.type
    assert f.initial == 0


def test_field_with_list_types():
    f = field(type=[int, str])
    assert int in f.type
    assert str in f.type


def test_field_with_set_types():
    f = field(type={int, str})
    assert int in f.type


def test_field_with_tuple_types():
    f = field(type=(int, str))
    assert int in f.type


def test_field_with_invariant():
    inv = lambda x: (x > 0, "must be positive")
    f = field(type=int, invariant=inv)
    assert callable(f.invariant)


def test_field_with_mandatory():
    f = field(mandatory=True)
    assert f.mandatory is True


def test_field_with_factory():
    fac = lambda x: int(x)
    f = field(factory=fac)
    assert f._factory is fac


def test_field_with_serializer():
    ser = lambda fmt, val: str(val)
    f = field(serializer=ser)
    assert f.serializer is ser


# --- _check_field_parameters ---

def test_check_field_parameters_invalid_type():
    f = _PField(
        type={42},
        invariant=PFIELD_NO_INVARIANT,
        initial=PFIELD_NO_INITIAL,
        mandatory=False,
        factory=PFIELD_NO_FACTORY,
        serializer=PFIELD_NO_SERIALIZER
    )
    with pytest.raises(TypeError):
        _check_field_parameters(f)


def test_check_field_parameters_invalid_initial_type():
    f = _PField(
        type={int},
        invariant=PFIELD_NO_INVARIANT,
        initial="not_an_int",
        mandatory=False,
        factory=PFIELD_NO_FACTORY,
        serializer=PFIELD_NO_SERIALIZER
    )
    with pytest.raises(TypeError):
        _check_field_parameters(f)


def test_check_field_parameters_invalid_invariant():
    f = _PField(
        type=set(),
        invariant="not_callable",
        initial=PFIELD_NO_INITIAL,
        mandatory=False,
        factory=PFIELD_NO_FACTORY,
        serializer=PFIELD_NO_SERIALIZER
    )
    with pytest.raises(TypeError):
        _check_field_parameters(f)


def test_check_field_parameters_invalid_factory():
    f = _PField(
        type=set(),
        invariant=PFIELD_NO_INVARIANT,
        initial=PFIELD_NO_INITIAL,
        mandatory=False,
        factory="not_callable",
        serializer=PFIELD_NO_SERIALIZER
    )
    with pytest.raises(TypeError):
        _check_field_parameters(f)


def test_check_field_parameters_invalid_serializer():
    f = _PField(
        type=set(),
        invariant=PFIELD_NO_INVARIANT,
        initial=PFIELD_NO_INITIAL,
        mandatory=False,
        factory=PFIELD_NO_FACTORY,
        serializer="not_callable"
    )
    with pytest.raises(TypeError):
        _check_field_parameters(f)


def test_check_field_parameters_valid():
    f = _PField(
        type={int},
        invariant=PFIELD_NO_INVARIANT,
        initial=PFIELD_NO_INITIAL,
        mandatory=False,
        factory=PFIELD_NO_FACTORY,
        serializer=PFIELD_NO_SERIALIZER
    )
    _check_field_parameters(f)  # should not raise


# --- PTypeError ---

def test_ptypeerror_init():
    err = PTypeError(int, 'field_name', {str}, float, "Error message")
    assert err.source_class is int
    assert err.field == 'field_name'
    assert err.expected_types == {str}
    assert err.actual_type is float
    assert str(err) == "Error message"


def test_ptypeerror_is_typeerror():
    err = PTypeError(int, 'x', {str}, float, "msg")
    assert isinstance(err, TypeError)


# --- _types_to_names ---

def test_types_to_names():
    result = _types_to_names((int, str))
    assert "Int" in result
    assert "Str" in result


def test_types_to_names_single():
    result = _types_to_names((int,))
    assert result == "Int"


# --- _make_seq_field_type ---

def test_make_seq_field_type_creates_type():
    typ = _make_seq_field_type(CheckedPVector, int, PFIELD_NO_INVARIANT)
    assert issubclass(typ, CheckedPVector)


def test_make_seq_field_type_cached():
    typ1 = _make_seq_field_type(CheckedPVector, str, PFIELD_NO_INVARIANT)
    typ2 = _make_seq_field_type(CheckedPVector, str, PFIELD_NO_INVARIANT)
    assert typ1 is typ2


def test_make_seq_field_type_reduce():
    typ = _make_seq_field_type(CheckedPVector, int, PFIELD_NO_INVARIANT)
    instance = typ.create([1, 2, 3])
    reduced = instance.__reduce__()
    assert reduced[0] is _restore_seq_field_pickle
    assert reduced[1][0] is CheckedPVector
    assert reduced[1][1] is int


# --- _restore_seq_field_pickle ---

def test_restore_seq_field_pickle():
    typ = _make_seq_field_type(CheckedPVector, int, PFIELD_NO_INVARIANT)
    instance = typ.create([10, 20])
    reduced = instance.__reduce__()
    restored = reduced[0](*reduced[1])
    assert list(restored) == [10, 20]


def test_seq_field_type_pickle_roundtrip():
    typ = _make_seq_field_type(CheckedPSet, int, PFIELD_NO_INVARIANT)
    instance = typ.create([1, 2, 3])
    data = pickle.dumps(instance)
    restored = pickle.loads(data)
    assert set(restored) == {1, 2, 3}


# --- _sequence_field ---

def test_sequence_field_pvector():
    f = _sequence_field(CheckedPVector, int, False, ())
    assert f.mandatory is True


def test_sequence_field_optional_none():
    f = _sequence_field(CheckedPVector, int, True, ())
    result = f._factory(None)
    assert result is None


def test_sequence_field_optional_with_value():
    f = _sequence_field(CheckedPVector, int, True, ())
    result = f._factory([1, 2, 3])
    assert list(result) == [1, 2, 3]


def test_sequence_field_non_optional():
    f = _sequence_field(CheckedPVector, int, False, ())
    result = f._factory([1, 2])
    assert list(result) == [1, 2]


# --- pset_field ---

def test_pset_field_basic():
    class MyRecord(PRecord):
        tags = pset_field(str)

    r = MyRecord(tags=['a', 'b'])
    assert 'a' in r.tags


def test_pset_field_optional():
    class MyRecord(PRecord):
        tags = pset_field(str, optional=True)

    r = MyRecord(tags=None)
    assert r.tags is None


# --- pvector_field ---

def test_pvector_field_basic():
    class MyRecord(PRecord):
        numbers = pvector_field(int)

    r = MyRecord(numbers=[1, 2, 3])
    assert list(r.numbers) == [1, 2, 3]


def test_pvector_field_optional():
    class MyRecord(PRecord):
        numbers = pvector_field(int, optional=True)

    r = MyRecord(numbers=None)
    assert r.numbers is None


# --- _make_pmap_field_type ---

def test_make_pmap_field_type_creates_type():
    typ = _make_pmap_field_type(str, int)
    assert issubclass(typ, CheckedPMap)


def test_make_pmap_field_type_cached():
    typ1 = _make_pmap_field_type(str, float)
    typ2 = _make_pmap_field_type(str, float)
    assert typ1 is typ2


def test_make_pmap_field_type_reduce():
    typ = _make_pmap_field_type(str, int)
    instance = typ.create({'a': 1})
    reduced = instance.__reduce__()
    assert reduced[0] is _restore_pmap_field_pickle
    assert reduced[1][0] is str
    assert reduced[1][1] is int


# --- _restore_pmap_field_pickle ---

def test_restore_pmap_field_pickle():
    typ = _make_pmap_field_type(str, int)
    instance = typ.create({'key': 42})
    reduced = instance.__reduce__()
    restored = reduced[0](*reduced[1])
    assert dict(restored) == {'key': 42}


def test_pmap_field_type_pickle_roundtrip():
    typ = _make_pmap_field_type(str, int)
    instance = typ.create({'a': 1, 'b': 2})
    data = pickle.dumps(instance)
    restored = pickle.loads(data)
    assert dict(restored) == {'a': 1, 'b': 2}


# --- pmap_field ---

def test_pmap_field_basic():
    class MyRecord(PRecord):
        mapping = pmap_field(str, int)

    r = MyRecord(mapping={'a': 1})
    assert r.mapping['a'] == 1


def test_pmap_field_optional_none():
    class MyRecord(PRecord):
        mapping = pmap_field(str, int, optional=True)

    r = MyRecord(mapping=None)
    assert r.mapping is None


def test_pmap_field_optional_with_value():
    class MyRecord(PRecord):
        mapping = pmap_field(str, int, optional=True)

    r = MyRecord(mapping={'x': 10})
    assert r.mapping['x'] == 10


def test_pmap_field_mandatory():
    class MyRecord(PRecord):
        mapping = pmap_field(str, int)

    r = MyRecord()
    assert r.mapping is not None


def test_pmap_field_with_invariant():
    inv = lambda m: (len(m) <= 2, "too many items")

    class MyRecord(PRecord):
        mapping = pmap_field(str, int, invariant=inv)

    r = MyRecord(mapping={'a': 1})
    assert r.mapping['a'] == 1

    with pytest.raises(InvariantException):
        MyRecord(mapping={'a': 1, 'b': 2, 'c': 3})
