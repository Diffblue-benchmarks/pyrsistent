import pickle
import pytest
from pyrsistent import PRecord, field, InvariantException
from pyrsistent._field_common import PTypeError


class SimpleRecord(PRecord):
    x = field()
    y = field()


class TypedRecord(PRecord):
    name = field(type=str)
    age = field(type=int)


class MandatoryRecord(PRecord):
    required_field = field(mandatory=True)
    optional_field = field()


class InitialValueRecord(PRecord):
    counter = field(initial=0)
    items = field(initial=list)


class InvariantRecord(PRecord):
    value = field(invariant=lambda v: (v > 0, 'value must be positive'))


class SerializerRecord(PRecord):
    name = field(serializer=lambda fmt, v: v.upper() if fmt == 'upper' else v)
    age = field()


class GlobalInvariantRecord(PRecord):
    x = field(type=int)
    y = field(type=int)

    __invariant__ = lambda r: (r.x < r.y, 'x must be less than y')


# ── _PRecordMeta.__new__ ────────────────────────────────────────────────────


def test_precord_meta_sets_precord_fields():
    assert 'x' in SimpleRecord._precord_fields
    assert 'y' in SimpleRecord._precord_fields


def test_precord_meta_mandatory_fields_empty_when_none_mandatory():
    assert SimpleRecord._precord_mandatory_fields == set()


def test_precord_meta_mandatory_fields_populated():
    assert 'required_field' in MandatoryRecord._precord_mandatory_fields


def test_precord_meta_initial_values_populated():
    assert 'counter' in InitialValueRecord._precord_initial_values


def test_precord_meta_initial_values_empty_when_none():
    assert SimpleRecord._precord_initial_values == {}


def test_precord_meta_slots_set():
    assert SimpleRecord.__slots__ == ()


# ── PRecord.__new__ ─────────────────────────────────────────────────────────


def test_precord_new_creates_record_with_fields():
    r = SimpleRecord(x=1, y=2)
    assert r['x'] == 1
    assert r['y'] == 2


def test_precord_new_creates_empty_record():
    r = SimpleRecord()
    assert len(r) == 0


def test_precord_new_with_initial_values():
    r = InitialValueRecord()
    assert r['counter'] == 0


def test_precord_new_with_callable_initial_value():
    r = InitialValueRecord()
    assert r['items'] == []


def test_precord_new_kwargs_override_initial():
    r = InitialValueRecord(counter=5)
    assert r['counter'] == 5


def test_precord_new_raises_for_unknown_field():
    with pytest.raises(AttributeError):
        SimpleRecord(z=99)


def test_precord_new_mandatory_field_missing_raises():
    with pytest.raises(InvariantException):
        MandatoryRecord()


def test_precord_new_mandatory_field_present_ok():
    r = MandatoryRecord(required_field='hello')
    assert r['required_field'] == 'hello'


def test_precord_new_type_check():
    with pytest.raises(PTypeError):
        TypedRecord(name=123, age=30)


# ── PRecord.set ─────────────────────────────────────────────────────────────


def test_set_with_kwargs_updates_field():
    r = SimpleRecord(x=1, y=2)
    r2 = r.set(x=10)
    assert r2['x'] == 10
    assert r2['y'] == 2


def test_set_with_positional_args_updates_field():
    r = SimpleRecord(x=1, y=2)
    r2 = r.set('x', 99)
    assert r2['x'] == 99


def test_set_multiple_kwargs():
    r = SimpleRecord(x=1, y=2)
    r2 = r.set(x=10, y=20)
    assert r2['x'] == 10
    assert r2['y'] == 20


def test_set_returns_new_record():
    r = SimpleRecord(x=1, y=2)
    r2 = r.set(x=5)
    assert r is not r2


# ── PRecord.evolver ──────────────────────────────────────────────────────────


def test_evolver_returns_evolver_instance():
    r = SimpleRecord(x=1, y=2)
    e = r.evolver()
    assert e is not None


def test_evolver_can_create_persistent():
    r = SimpleRecord(x=1, y=2)
    e = r.evolver()
    e['x'] = 42
    r2 = e.persistent()
    assert r2['x'] == 42


def test_evolver_modifications_dont_affect_original():
    r = SimpleRecord(x=1, y=2)
    e = r.evolver()
    e['x'] = 99
    assert r['x'] == 1


# ── PRecord.__repr__ ─────────────────────────────────────────────────────────


def test_repr_contains_class_name():
    r = SimpleRecord(x=1, y=2)
    assert 'SimpleRecord' in repr(r)


def test_repr_contains_field_values():
    r = SimpleRecord(x=1, y=2)
    result = repr(r)
    assert '1' in result
    assert '2' in result


# ── PRecord.create ───────────────────────────────────────────────────────────


def test_create_from_dict():
    r = SimpleRecord.create({'x': 1, 'y': 2})
    assert r['x'] == 1
    assert r['y'] == 2


def test_create_returns_same_instance_if_already_record():
    r = SimpleRecord(x=1, y=2)
    r2 = SimpleRecord.create(r)
    assert r is r2


def test_create_with_ignore_extra_filters_unknown_keys():
    r = SimpleRecord.create({'x': 1, 'y': 2, 'z': 99}, ignore_extra=True)
    assert r['x'] == 1
    assert 'z' not in r


def test_create_without_ignore_extra_raises_on_extra_keys():
    with pytest.raises(AttributeError):
        SimpleRecord.create({'x': 1, 'y': 2, 'z': 99})


# ── PRecord.__reduce__ / pickle ──────────────────────────────────────────────


def test_pickle_round_trip():
    r = SimpleRecord(x=1, y=2)
    data = pickle.dumps(r)
    r2 = pickle.loads(data)
    assert r2['x'] == 1
    assert r2['y'] == 2


def test_pickle_preserves_type():
    r = SimpleRecord(x=1, y=2)
    r2 = pickle.loads(pickle.dumps(r))
    assert type(r2) is SimpleRecord


# ── PRecord.serialize ────────────────────────────────────────────────────────


def test_serialize_returns_dict():
    r = SerializerRecord(name='alice', age=30)
    result = r.serialize()
    assert isinstance(result, dict)


def test_serialize_applies_custom_serializer():
    r = SerializerRecord(name='alice', age=30)
    result = r.serialize(format='upper')
    assert result['name'] == 'ALICE'


def test_serialize_default_format():
    r = SerializerRecord(name='alice', age=30)
    result = r.serialize()
    assert result['name'] == 'alice'


# ── _PRecordEvolver.__init__ ─────────────────────────────────────────────────


def test_evolver_init_sets_destination_cls():
    from pyrsistent._precord import _PRecordEvolver
    from pyrsistent._pmap import pmap
    e = _PRecordEvolver(SimpleRecord, pmap())
    assert e._destination_cls is SimpleRecord


def test_evolver_init_empty_error_codes():
    from pyrsistent._precord import _PRecordEvolver
    from pyrsistent._pmap import pmap
    e = _PRecordEvolver(SimpleRecord, pmap())
    assert e._invariant_error_codes == []


def test_evolver_init_empty_missing_fields():
    from pyrsistent._precord import _PRecordEvolver
    from pyrsistent._pmap import pmap
    e = _PRecordEvolver(SimpleRecord, pmap())
    assert e._missing_fields == []


def test_evolver_init_factory_fields_none_by_default():
    from pyrsistent._precord import _PRecordEvolver
    from pyrsistent._pmap import pmap
    e = _PRecordEvolver(SimpleRecord, pmap())
    assert e._factory_fields is None


def test_evolver_init_ignore_extra_false_by_default():
    from pyrsistent._precord import _PRecordEvolver
    from pyrsistent._pmap import pmap
    e = _PRecordEvolver(SimpleRecord, pmap())
    assert e._ignore_extra is False


# ── _PRecordEvolver.__setitem__ ──────────────────────────────────────────────


def test_evolver_setitem_sets_field():
    e = SimpleRecord(x=1, y=2).evolver()
    e['x'] = 10
    assert e.persistent()['x'] == 10


def test_evolver_setitem_unknown_field_raises():
    e = SimpleRecord(x=1, y=2).evolver()
    with pytest.raises(AttributeError):
        e['z'] = 99


# ── _PRecordEvolver.set ──────────────────────────────────────────────────────


def test_evolver_set_valid_field():
    e = SimpleRecord(x=1, y=2).evolver()
    e.set('x', 42)
    assert e.persistent()['x'] == 42


def test_evolver_set_unknown_field_raises():
    e = SimpleRecord(x=1, y=2).evolver()
    with pytest.raises(AttributeError):
        e.set('z', 99)


def test_evolver_set_type_violation_raises():
    e = TypedRecord(name='alice', age=30).evolver()
    with pytest.raises(PTypeError):
        e.set('name', 123)
        e.persistent()


def test_evolver_set_invariant_violation_collected():
    e = InvariantRecord().evolver()
    e.set('value', -1)
    with pytest.raises(InvariantException):
        e.persistent()


def test_evolver_set_factory_applied():
    class FactoryRecord(PRecord):
        value = field(factory=int)

    e = FactoryRecord().evolver()
    e.set('value', '42')
    r = e.persistent()
    assert r['value'] == 42


# ── _PRecordEvolver.persistent ───────────────────────────────────────────────


def test_evolver_persistent_returns_precord_type():
    r = SimpleRecord(x=1, y=2)
    e = r.evolver()
    r2 = e.persistent()
    assert isinstance(r2, SimpleRecord)


def test_evolver_persistent_missing_mandatory_raises():
    from pyrsistent._precord import _PRecordEvolver
    from pyrsistent._pmap import pmap
    e = _PRecordEvolver(MandatoryRecord, pmap())
    with pytest.raises(InvariantException):
        e.persistent()


def test_evolver_persistent_global_invariant_checked():
    e = GlobalInvariantRecord(x=1, y=2).evolver()
    e['x'] = 5
    with pytest.raises(InvariantException):
        e.persistent()


def test_evolver_persistent_clean_evolver_returns_same():
    r = SimpleRecord(x=1, y=2)
    e = r.evolver()
    r2 = e.persistent()
    assert r2 == r


def test_evolver_persistent_with_invariant_error_and_missing_field():
    from pyrsistent._precord import _PRecordEvolver
    from pyrsistent._pmap import pmap

    class BothBadRecord(PRecord):
        required_field = field(mandatory=True)
        value = field(invariant=lambda v: (v > 0, 'must be positive'))

    e = _PRecordEvolver(BothBadRecord, pmap())
    e.set('value', -1)
    with pytest.raises(InvariantException) as exc_info:
        e.persistent()
    ex = exc_info.value
    assert ex.missing_fields or ex.invariant_errors
