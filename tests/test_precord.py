import pickle
import pytest
from pyrsistent import PRecord, field
from pyrsistent._checked_types import InvariantException
from pyrsistent._precord import _PRecordEvolver
from pyrsistent._pmap import pmap


# --- Record definitions used by tests ---

class SimpleRecord(PRecord):
    x = field()
    y = field()


class TypedRecord(PRecord):
    name = field(type=str)
    value = field(type=int)


class MandatoryRecord(PRecord):
    required = field(mandatory=True)
    optional = field()


class InitialRecord(PRecord):
    count = field(initial=0)
    nums = field(initial=list)


class InvariantRecord(PRecord):
    value = field(invariant=lambda v: (v > 0, 'value must be positive'))


class GlobalInvariantRecord(PRecord):
    x = field()
    y = field()
    __invariant__ = lambda r: (r.x != r.y, 'x and y must differ')


class SerializerRecord(PRecord):
    name = field(serializer=lambda fmt, value: value.upper() if fmt == 'upper' else value)


# --- Tests for _PRecordMeta.__new__ (lines 10-18) ---

def test_meta_sets_precord_fields():
    assert 'x' in SimpleRecord._precord_fields
    assert 'y' in SimpleRecord._precord_fields


def test_meta_sets_mandatory_fields():
    assert 'required' in MandatoryRecord._precord_mandatory_fields
    assert 'optional' not in MandatoryRecord._precord_mandatory_fields


def test_meta_sets_initial_values():
    assert 'count' in InitialRecord._precord_initial_values
    assert 'nums' in InitialRecord._precord_initial_values


def test_meta_callable_initial_value():
    r = InitialRecord()
    assert r.nums == []


def test_meta_slots_is_empty_tuple():
    assert SimpleRecord.__slots__ == ()


def test_meta_inherits_fields_from_base():
    class ExtendedRecord(SimpleRecord):
        z = field()
    assert 'x' in ExtendedRecord._precord_fields
    assert 'y' in ExtendedRecord._precord_fields
    assert 'z' in ExtendedRecord._precord_fields


# --- Tests for PRecord.__new__ (lines 29-48) ---

def test_new_basic_creation():
    r = SimpleRecord(x=1, y=2)
    assert r.x == 1
    assert r.y == 2


def test_new_with_initial_value():
    r = InitialRecord()
    assert r.count == 0


def test_new_callable_initial_gives_new_instance_each_time():
    r1 = InitialRecord()
    r2 = InitialRecord()
    assert r1.nums == []
    assert r2.nums == []
    assert r1.nums is not r2.nums


def test_new_initial_overridden_by_kwarg():
    r = InitialRecord(count=5)
    assert r.count == 5


def test_new_invalid_field_raises_attribute_error():
    with pytest.raises(AttributeError) as exc_info:
        SimpleRecord(z=1)
    assert 'z' in str(exc_info.value)


def test_new_empty_record():
    r = SimpleRecord()
    assert len(r) == 0


def test_new_mandatory_field_missing_raises():
    with pytest.raises(InvariantException):
        MandatoryRecord()


def test_new_mandatory_field_ok():
    r = MandatoryRecord(required='value')
    assert r.required == 'value'


# --- Tests for PRecord.set (lines 50-61) ---

def test_set_via_kwargs():
    r = SimpleRecord(x=1, y=2)
    r2 = r.set(x=10)
    assert r2.x == 10
    assert r2.y == 2


def test_set_multiple_kwargs():
    r = SimpleRecord(x=1, y=2)
    r2 = r.set(x=10, y=20)
    assert r2.x == 10
    assert r2.y == 20


def test_set_positional_args():
    r = SimpleRecord(x=1, y=2)
    r2 = r.set('x', 99)
    assert r2.x == 99


def test_set_original_unchanged():
    r = SimpleRecord(x=1, y=2)
    r.set(x=10)
    assert r.x == 1


# --- Tests for PRecord.evolver (lines 63-67) ---

def test_evolver_returns_precord_evolver():
    r = SimpleRecord(x=1, y=2)
    e = r.evolver()
    assert isinstance(e, _PRecordEvolver)


def test_evolver_destination_cls():
    r = SimpleRecord(x=1, y=2)
    e = r.evolver()
    assert e._destination_cls is SimpleRecord


def test_evolver_modify_and_persist():
    r = SimpleRecord(x=1, y=2)
    e = r.evolver()
    e['x'] = 10
    r2 = e.persistent()
    assert r2.x == 10
    assert r2.y == 2


# --- Tests for PRecord.__repr__ (lines 69-71) ---

def test_repr_contains_class_name():
    r = SimpleRecord(x=1, y=2)
    assert 'SimpleRecord' in repr(r)


def test_repr_contains_field_values():
    r = SimpleRecord(x=1, y=2)
    result = repr(r)
    assert 'x=1' in result
    assert 'y=2' in result


def test_repr_format():
    r = SimpleRecord(x=1, y=2)
    result = repr(r)
    assert result.startswith('SimpleRecord(')
    assert result.endswith(')')


# --- Tests for PRecord.create (lines 74-88) ---

def test_create_from_dict():
    r = SimpleRecord.create({'x': 1, 'y': 2})
    assert r.x == 1
    assert r.y == 2


def test_create_returns_same_instance_if_already_cls():
    r = SimpleRecord(x=1, y=2)
    r2 = SimpleRecord.create(r)
    assert r is r2


def test_create_ignore_extra_fields():
    r = SimpleRecord.create({'x': 1, 'y': 2, 'z': 99}, ignore_extra=True)
    assert r.x == 1
    assert r.y == 2


def test_create_ignore_extra_removes_unknown_fields():
    r = SimpleRecord.create({'x': 1, 'z': 99}, ignore_extra=True)
    assert 'z' not in r


def test_create_basic_typed():
    r = TypedRecord.create({'name': 'hello', 'value': 42})
    assert r.name == 'hello'
    assert r.value == 42


def test_create_raises_on_extra_fields_by_default():
    with pytest.raises(AttributeError):
        SimpleRecord.create({'x': 1, 'z': 99})


# --- Tests for PRecord.__reduce__ (lines 90-92) ---

def test_reduce_returns_tuple():
    r = SimpleRecord(x=1, y=2)
    result = r.__reduce__()
    assert isinstance(result, tuple)
    assert len(result) == 2


def test_pickle_roundtrip():
    r = SimpleRecord(x=1, y=2)
    data = pickle.dumps(r)
    r2 = pickle.loads(data)
    assert r2.x == 1
    assert r2.y == 2


def test_pickle_preserves_type():
    r = SimpleRecord(x=1, y=2)
    data = pickle.dumps(r)
    r2 = pickle.loads(data)
    assert isinstance(r2, SimpleRecord)


# --- Tests for PRecord.serialize (lines 94-99) ---

def test_serialize_returns_dict():
    r = SimpleRecord(x=1, y=2)
    result = r.serialize()
    assert isinstance(result, dict)


def test_serialize_basic():
    r = SimpleRecord(x=1, y=2)
    result = r.serialize()
    assert result == {'x': 1, 'y': 2}


def test_serialize_with_custom_serializer():
    r = SerializerRecord(name='hello')
    result = r.serialize(format='upper')
    assert result['name'] == 'HELLO'


def test_serialize_without_format():
    r = SerializerRecord(name='hello')
    result = r.serialize()
    assert result['name'] == 'hello'


# --- Tests for _PRecordEvolver.__init__ (lines 105-111) ---

def test_evolver_init_defaults():
    e = _PRecordEvolver(SimpleRecord, pmap())
    assert e._destination_cls is SimpleRecord
    assert e._invariant_error_codes == []
    assert e._missing_fields == []
    assert e._factory_fields is None
    assert e._ignore_extra is False


def test_evolver_init_with_ignore_extra():
    e = _PRecordEvolver(SimpleRecord, pmap(), _ignore_extra=True)
    assert e._ignore_extra is True


def test_evolver_init_with_factory_fields():
    some_field = SimpleRecord._precord_fields['x']
    e = _PRecordEvolver(SimpleRecord, pmap(), _factory_fields=[some_field])
    assert e._factory_fields == [some_field]


# --- Tests for _PRecordEvolver.__setitem__ (lines 113-114) ---

def test_evolver_setitem_valid_field():
    e = _PRecordEvolver(SimpleRecord, pmap())
    e['x'] = 1
    e['y'] = 2
    r = e.persistent()
    assert r.x == 1
    assert r.y == 2


def test_evolver_setitem_invalid_field_raises():
    r = SimpleRecord(x=1, y=2)
    e = r.evolver()
    with pytest.raises(AttributeError):
        e['invalid_field'] = 99


# --- Tests for _PRecordEvolver.set (lines 116-139) ---

def test_evolver_set_valid_field():
    e = _PRecordEvolver(SimpleRecord, pmap())
    e.set('x', 1)
    e.set('y', 2)
    r = e.persistent()
    assert r.x == 1
    assert r.y == 2


def test_evolver_set_unknown_field_raises():
    e = _PRecordEvolver(SimpleRecord, pmap())
    with pytest.raises(AttributeError) as exc_info:
        e.set('unknown', 1)
    assert 'unknown' in str(exc_info.value)
    assert 'SimpleRecord' in str(exc_info.value)


def test_evolver_set_type_error():
    from pyrsistent._field_common import PTypeError
    e = _PRecordEvolver(TypedRecord, pmap())
    with pytest.raises(PTypeError):
        e.set('name', 123)  # name should be str, not int


def test_evolver_set_invariant_failure_deferred():
    e = _PRecordEvolver(InvariantRecord, pmap())
    e.set('value', -1)  # invariant fails, but raised at persistent()
    with pytest.raises(InvariantException):
        e.persistent()


def test_evolver_set_factory_called():
    class FactoryRecord(PRecord):
        val = field(factory=int)

    e = _PRecordEvolver(FactoryRecord, pmap())
    e.set('val', '42')
    r = e.persistent()
    assert r.val == 42


def test_evolver_set_factory_exception_collected():
    def bad_factory(val):
        raise InvariantException(('factory_error',), ('missing_field',), 'Factory error')

    class BadFactoryRecord(PRecord):
        val = field(factory=bad_factory)

    e = _PRecordEvolver(BadFactoryRecord, pmap())
    e.set('val', 'something')
    assert 'factory_error' in e._invariant_error_codes
    assert 'missing_field' in e._missing_fields


def test_evolver_set_factory_fields_skips_factory():
    class FactoryRecord(PRecord):
        x = field(factory=int)
        y = field()

    y_field = FactoryRecord._precord_fields['y']
    # only y_field is in _factory_fields, so x's factory is skipped
    e = _PRecordEvolver(FactoryRecord, pmap(), _factory_fields=[y_field])
    e.set('x', 1)  # factory skipped, must pass value directly
    e.set('y', 2)
    r = e.persistent()
    assert r.x == 1
    assert r.y == 2


def test_evolver_set_ignore_extra_propagated_to_nested():
    """Test the is_field_ignore_extra_complaint path with a nested PRecord field."""
    class OuterRecord(PRecord):
        inner = field(type=SimpleRecord)

    r = OuterRecord.create({'inner': {'x': 1, 'y': 2}}, ignore_extra=True)
    assert r.inner.x == 1
    assert r.inner.y == 2


# --- Tests for _PRecordEvolver.persistent (lines 141-161) ---

def test_evolver_persistent_creates_record():
    e = _PRecordEvolver(SimpleRecord, pmap())
    e.set('x', 1)
    e.set('y', 2)
    r = e.persistent()
    assert isinstance(r, SimpleRecord)
    assert r.x == 1
    assert r.y == 2


def test_evolver_persistent_not_dirty_returns_equivalent():
    r = SimpleRecord(x=1, y=2)
    e = r.evolver()
    r2 = e.persistent()
    assert r2 == r


def test_evolver_persistent_missing_mandatory_field_raises():
    e = _PRecordEvolver(MandatoryRecord, pmap())
    with pytest.raises(InvariantException):
        e.persistent()


def test_evolver_persistent_invariant_errors_raised():
    e = _PRecordEvolver(InvariantRecord, pmap())
    e.set('value', -1)
    with pytest.raises(InvariantException) as exc_info:
        e.persistent()
    assert exc_info.value.invariant_errors


def test_evolver_persistent_global_invariant_failure():
    r = GlobalInvariantRecord(x=1, y=2)
    e = r.evolver()
    e.set('x', 2)  # now x == y == 2, violates global invariant
    with pytest.raises(InvariantException):
        e.persistent()


def test_evolver_persistent_global_invariant_ok():
    r = GlobalInvariantRecord(x=1, y=2)
    e = r.evolver()
    e.set('x', 3)
    r2 = e.persistent()
    assert r2.x == 3
    assert r2.y == 2
