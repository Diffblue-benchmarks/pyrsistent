import pickle
import pytest
from pyrsistent import PRecord, field, InvariantException


class ARecord(PRecord):
    x = field(type=int, mandatory=True)
    y = field(type=str, initial='default')


class BRecord(PRecord):
    name = field(type=str, mandatory=True)
    age = field(type=int, mandatory=True)


class RecordWithInitialCallable(PRecord):
    value = field(type=int, initial=lambda: 99)


class RecordWithInvariant(PRecord):
    x = field(type=int, mandatory=True, invariant=lambda val: (val > 0, 'x must be positive'))


class RecordWithSerializer(PRecord):
    name = field(type=str, mandatory=True, serializer=lambda fmt, val: val.upper())


class OptionalRecord(PRecord):
    x = field(type=int, initial=0)
    y = field(type=str, initial='')


class TestPRecordMetaNew:
    def test_precord_fields_set(self):
        assert 'x' in ARecord._precord_fields
        assert 'y' in ARecord._precord_fields

    def test_precord_mandatory_fields(self):
        assert 'x' in ARecord._precord_mandatory_fields
        assert 'y' not in ARecord._precord_mandatory_fields

    def test_precord_initial_values(self):
        assert 'y' in ARecord._precord_initial_values
        assert ARecord._precord_initial_values['y'] == 'default'

    def test_no_slots_bloat(self):
        assert ARecord.__slots__ == ()


class TestPRecordNew:
    def test_basic_creation(self):
        r = ARecord(x=1, y='hello')
        assert r.x == 1
        assert r.y == 'hello'

    def test_creation_with_initial_value(self):
        r = ARecord(x=42)
        assert r.x == 42
        assert r.y == 'default'

    def test_creation_with_callable_initial(self):
        r = RecordWithInitialCallable()
        assert r.value == 99

    def test_mandatory_field_missing_raises(self):
        with pytest.raises(InvariantException) as exc_info:
            ARecord(y='hello')
        assert any('ARecord.x' in f for f in exc_info.value.missing_fields)

    def test_creation_via_internal_buckets(self):
        r1 = ARecord(x=1, y='test')
        r2 = ARecord(_precord_size=r1._size, _precord_buckets=r1._buckets)
        assert r2.x == 1
        assert r2.y == 'test'

    def test_unknown_field_raises(self):
        with pytest.raises(AttributeError, match='not among the specified fields'):
            ARecord(x=1, y='hello', z=99)


class TestPRecordSet:
    def test_set_with_kwargs(self):
        r = ARecord(x=1, y='hello')
        r2 = r.set(y='world')
        assert r2.y == 'world'
        assert r.y == 'hello'

    def test_set_with_positional_args(self):
        r = ARecord(x=1, y='hello')
        r2 = r.set('y', 'world')
        assert r2.y == 'world'

    def test_set_multiple_kwargs(self):
        r = BRecord(name='Alice', age=30)
        r2 = r.set(name='Bob', age=25)
        assert r2.name == 'Bob'
        assert r2.age == 25


class TestPRecordEvolver:
    def test_evolver_returns_evolver(self):
        r = ARecord(x=1, y='hello')
        e = r.evolver()
        assert e is not None

    def test_evolver_set_and_persistent(self):
        r = ARecord(x=1, y='hello')
        e = r.evolver()
        e.set('x', 2)
        r2 = e.persistent()
        assert r2.x == 2
        assert r2.y == 'hello'

    def test_evolver_setitem(self):
        r = ARecord(x=1, y='hello')
        e = r.evolver()
        e['x'] = 5
        r2 = e.persistent()
        assert r2.x == 5

    def test_evolver_persistent_unchanged(self):
        r = ARecord(x=1, y='hello')
        e = r.evolver()
        r2 = e.persistent()
        assert r2 == r

    def test_evolver_invalid_field_raises(self):
        r = ARecord(x=1, y='hello')
        e = r.evolver()
        with pytest.raises(AttributeError, match='not among the specified fields'):
            e.set('nonexistent', 42)

    def test_evolver_invariant_failure(self):
        with pytest.raises(InvariantException):
            RecordWithInvariant(x=-1)

    def test_evolver_type_check(self):
        with pytest.raises(TypeError):
            ARecord(x='not_an_int')


class TestPRecordRepr:
    def test_repr_format(self):
        r = ARecord(x=1, y='hello')
        result = repr(r)
        assert result.startswith('ARecord(')
        assert 'x=1' in result
        assert "y='hello'" in result


class TestPRecordCreate:
    def test_create_from_dict(self):
        r = ARecord.create({'x': 10, 'y': 'test'})
        assert r.x == 10
        assert r.y == 'test'

    def test_create_from_existing_record(self):
        r = ARecord(x=1, y='hello')
        r2 = ARecord.create(r)
        assert r2 is r

    def test_create_with_ignore_extra(self):
        r = ARecord.create({'x': 5, 'y': 'hi', 'z': 'extra'}, ignore_extra=True)
        assert r.x == 5
        assert r.y == 'hi'

    def test_create_without_ignore_extra_raises(self):
        with pytest.raises(AttributeError):
            ARecord.create({'x': 5, 'y': 'hi', 'z': 'extra'})


class TestPRecordReduce:
    def test_pickle_roundtrip(self):
        r = ARecord(x=42, y='pickled')
        data = pickle.dumps(r)
        r2 = pickle.loads(data)
        assert r2.x == 42
        assert r2.y == 'pickled'
        assert type(r2) is ARecord

    def test_reduce_returns_tuple(self):
        r = ARecord(x=1, y='test')
        result = r.__reduce__()
        assert isinstance(result, tuple)
        assert len(result) == 2


class TestPRecordSerialize:
    def test_serialize_default(self):
        r = ARecord(x=1, y='hello')
        s = r.serialize()
        assert s == {'x': 1, 'y': 'hello'}

    def test_serialize_custom_serializer(self):
        r = RecordWithSerializer(name='alice')
        s = r.serialize()
        assert s['name'] == 'ALICE'


class TestPRecordEvolverFactoryFields:
    def test_evolver_with_factory_fields(self):
        r = ARecord.create({'x': 1, 'y': 'test'}, _factory_fields=set())
        assert r.x == 1

    def test_evolver_persistent_missing_mandatory_field(self):
        with pytest.raises(InvariantException) as exc_info:
            BRecord(name='Alice')
        assert any('BRecord.age' in f for f in exc_info.value.missing_fields)
