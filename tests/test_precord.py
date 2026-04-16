import pickle
import pytest
from pyrsistent import PRecord, InvariantException, field


class SimpleRecord(PRecord):
    x = field(type=int)
    y = field(type=int)


class RecordWithMandatory(PRecord):
    name = field(type=str, mandatory=True)
    value = field(type=int)


class RecordWithInitial(PRecord):
    x = field(type=int, initial=0)
    y = field(type=int, initial=lambda: 42)


class RecordWithInvariant(PRecord):
    x = field(type=int, invariant=lambda v: (v > 0, 'x must be positive'))


class RecordWithSerializer(PRecord):
    x = field(type=int, serializer=lambda format, v: str(v))


class RecordWithGlobalInvariant(PRecord):
    x = field(type=int)
    y = field(type=int)

    __invariant__ = lambda self: (self.x < self.y, 'x must be less than y')


# Tests for _PRecordMeta.__new__ (lines 10-18)

def test_precord_meta_sets_fields():
    assert 'x' in SimpleRecord._precord_fields
    assert 'y' in SimpleRecord._precord_fields


def test_precord_meta_mandatory_fields():
    assert 'name' in RecordWithMandatory._precord_mandatory_fields


def test_precord_meta_initial_values():
    assert 'x' in RecordWithInitial._precord_initial_values
    assert 'y' in RecordWithInitial._precord_initial_values


def test_precord_meta_no_mandatory_fields():
    assert len(SimpleRecord._precord_mandatory_fields) == 0


# Tests for PRecord.__new__ (lines 29-48)

def test_precord_new_basic():
    r = SimpleRecord(x=1, y=2)
    assert r.x == 1
    assert r.y == 2


def test_precord_new_with_initial_values():
    r = RecordWithInitial()
    assert r.x == 0
    assert r.y == 42


def test_precord_new_initial_callable():
    r1 = RecordWithInitial()
    r2 = RecordWithInitial()
    assert r1.y == 42
    assert r2.y == 42


def test_precord_new_kwargs_override_initial():
    r = RecordWithInitial(x=10, y=100)
    assert r.x == 10
    assert r.y == 100


def test_precord_new_invalid_field_raises():
    with pytest.raises(AttributeError):
        SimpleRecord(z=1)


def test_precord_new_mandatory_missing_raises():
    with pytest.raises(InvariantException):
        RecordWithMandatory()


def test_precord_new_mandatory_present():
    r = RecordWithMandatory(name='test', value=5)
    assert r.name == 'test'
    assert r.value == 5


def test_precord_new_type_error_raises():
    with pytest.raises(TypeError):
        SimpleRecord(x='not_int', y=2)


# Tests for PRecord.set (lines 50-61)

def test_precord_set_kwargs():
    r = SimpleRecord(x=1, y=2)
    r2 = r.set(x=10)
    assert r2.x == 10
    assert r2.y == 2


def test_precord_set_args():
    r = SimpleRecord(x=1, y=2)
    r2 = r.set('x', 10)
    assert r2.x == 10


def test_precord_set_multiple_kwargs():
    r = SimpleRecord(x=1, y=2)
    r2 = r.set(x=10, y=20)
    assert r2.x == 10
    assert r2.y == 20


def test_precord_set_returns_new_record():
    r = SimpleRecord(x=1, y=2)
    r2 = r.set(x=10)
    assert r is not r2
    assert r.x == 1


# Tests for PRecord.evolver (lines 63-67)

def test_precord_evolver_returns_evolver():
    r = SimpleRecord(x=1, y=2)
    e = r.evolver()
    assert e is not None


def test_precord_evolver_modify_and_persist():
    r = SimpleRecord(x=1, y=2)
    e = r.evolver()
    e['x'] = 10
    r2 = e.persistent()
    assert r2.x == 10
    assert r2.y == 2


# Tests for PRecord.__repr__ (lines 69-70)

def test_precord_repr():
    r = SimpleRecord(x=1, y=2)
    rep = repr(r)
    assert 'SimpleRecord' in rep
    assert 'x=1' in rep
    assert 'y=2' in rep


def test_precord_repr_class_name():
    r = RecordWithMandatory(name='hello', value=5)
    rep = repr(r)
    assert 'RecordWithMandatory' in rep
    assert "name='hello'" in rep


# Tests for PRecord.create (lines 73-88)

def test_precord_create_from_dict():
    r = SimpleRecord.create({'x': 1, 'y': 2})
    assert r.x == 1
    assert r.y == 2


def test_precord_create_from_existing():
    r1 = SimpleRecord(x=1, y=2)
    r2 = SimpleRecord.create(r1)
    assert r2 is r1


def test_precord_create_ignore_extra():
    r = SimpleRecord.create({'x': 1, 'y': 2, 'z': 3}, ignore_extra=True)
    assert r.x == 1
    assert r.y == 2


def test_precord_create_without_ignore_extra_raises():
    with pytest.raises(AttributeError):
        SimpleRecord.create({'x': 1, 'y': 2, 'z': 3})


# Tests for PRecord.__reduce__ (lines 90-92)

def test_precord_pickle_roundtrip():
    r = SimpleRecord(x=1, y=2)
    data = pickle.dumps(r)
    r2 = pickle.loads(data)
    assert r2.x == 1
    assert r2.y == 2


def test_precord_pickle_mandatory():
    r = RecordWithMandatory(name='test', value=42)
    data = pickle.dumps(r)
    r2 = pickle.loads(data)
    assert r2.name == 'test'
    assert r2.value == 42


# Tests for PRecord.serialize (lines 94-99)

def test_precord_serialize():
    r = RecordWithSerializer(x=5)
    result = r.serialize()
    assert result == {'x': '5'}


def test_precord_serialize_no_custom_serializer():
    r = SimpleRecord(x=1, y=2)
    result = r.serialize()
    assert result == {'x': 1, 'y': 2}


# Tests for _PRecordEvolver.__init__ (lines 105-111)

def test_evolver_init():
    r = SimpleRecord(x=1, y=2)
    e = r.evolver()
    assert e._destination_cls is SimpleRecord
    assert e._invariant_error_codes == []
    assert e._missing_fields == []


# Tests for _PRecordEvolver.__setitem__ (lines 113-114)

def test_evolver_setitem():
    r = SimpleRecord(x=1, y=2)
    e = r.evolver()
    e['x'] = 99
    assert e.persistent().x == 99


# Tests for _PRecordEvolver.set (lines 116-139)

def test_evolver_set_valid_field():
    r = SimpleRecord(x=1, y=2)
    e = r.evolver()
    e.set('y', 20)
    assert e.persistent().y == 20


def test_evolver_set_invalid_field_raises():
    r = SimpleRecord(x=1, y=2)
    e = r.evolver()
    with pytest.raises(AttributeError):
        e.set('z', 10)


def test_evolver_set_invariant_failure():
    r = RecordWithInvariant(x=1)
    e = r.evolver()
    e.set('x', -1)
    with pytest.raises(InvariantException):
        e.persistent()


def test_evolver_set_valid_invariant():
    r = RecordWithInvariant(x=1)
    e = r.evolver()
    e.set('x', 5)
    r2 = e.persistent()
    assert r2.x == 5


# Tests for _PRecordEvolver.persistent (lines 141-161)

def test_evolver_persistent_global_invariant_pass():
    r = RecordWithGlobalInvariant(x=1, y=2)
    assert r.x == 1
    assert r.y == 2


def test_evolver_persistent_global_invariant_fail():
    with pytest.raises(InvariantException):
        RecordWithGlobalInvariant(x=5, y=2)


def test_evolver_persistent_mandatory_missing():
    e = RecordWithMandatory.evolver(RecordWithMandatory(name='a', value=1))
    # Create a new evolver without mandatory field
    from pyrsistent._precord import _PRecordEvolver
    from pyrsistent._pmap import pmap
    e2 = _PRecordEvolver(RecordWithMandatory, pmap())
    e2.set('value', 1)
    with pytest.raises(InvariantException):
        e2.persistent()


def test_evolver_persistent_returns_same_if_not_dirty():
    r = SimpleRecord(x=1, y=2)
    e = r.evolver()
    r2 = e.persistent()
    assert r2 == r


def test_evolver_persistent_type_check():
    r = SimpleRecord(x=1, y=2)
    e = r.evolver()
    with pytest.raises(TypeError):
        e.set('x', 'not_an_int')
