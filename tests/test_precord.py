"""
Tests for PRecord functionality in pyrsistent._precord module.
"""
import pickle
import pytest
from pyrsistent import PRecord, field, InvariantException


class SimpleRecord(PRecord):
    """A simple PRecord for basic testing."""
    name = field(type=str)
    age = field(type=int, initial=0)


class MandatoryFieldRecord(PRecord):
    """A PRecord with mandatory fields."""
    name = field(type=str, mandatory=True)
    value = field(type=int, mandatory=True)


class InvariantRecord(PRecord):
    """A PRecord with an invariant."""
    x = field(type=int)
    y = field(type=int)

    __invariant__ = lambda r: (r.x <= r.y, 'x must be less than or equal to y')


class SerializableRecord(PRecord):
    """A PRecord with a custom serializer."""
    name = field(type=str, serializer=lambda fmt, v: v.upper())
    count = field(type=int)


class CallableInitialRecord(PRecord):
    """A PRecord with a callable initial value."""
    data = field(initial=list)
    value = field(type=int, initial=42)


class TestPRecordMetaNew:
    """Tests for _PRecordMeta.__new__ (lines 10-18)."""

    def test_precord_fields_attribute_created(self):
        """Test that _precord_fields is set on the class."""
        assert hasattr(SimpleRecord, '_precord_fields')
        assert 'name' in SimpleRecord._precord_fields
        assert 'age' in SimpleRecord._precord_fields

    def test_precord_mandatory_fields_set(self):
        """Test that _precord_mandatory_fields is set correctly."""
        assert hasattr(MandatoryFieldRecord, '_precord_mandatory_fields')
        assert 'name' in MandatoryFieldRecord._precord_mandatory_fields
        assert 'value' in MandatoryFieldRecord._precord_mandatory_fields

    def test_precord_initial_values_set(self):
        """Test that _precord_initial_values is set correctly."""
        assert hasattr(SimpleRecord, '_precord_initial_values')
        assert 'age' in SimpleRecord._precord_initial_values
        assert SimpleRecord._precord_initial_values['age'] == 0

    def test_precord_invariants_stored(self):
        """Test that invariants are stored on the class."""
        assert hasattr(InvariantRecord, '_precord_invariants')
        assert len(InvariantRecord._precord_invariants) == 1


class TestPRecordNew:
    """Tests for PRecord.__new__ (lines 29-48)."""

    def test_create_simple_record(self):
        """Test creating a simple PRecord."""
        record = SimpleRecord(name='Alice', age=30)
        assert record.name == 'Alice'
        assert record.age == 30

    def test_create_record_with_initial_value(self):
        """Test creating a record uses initial values."""
        record = SimpleRecord(name='Bob')
        assert record.name == 'Bob'
        assert record.age == 0  # initial value

    def test_create_record_with_callable_initial(self):
        """Test creating a record with callable initial value."""
        record1 = CallableInitialRecord()
        record2 = CallableInitialRecord()
        # Each should get a fresh result from the callable
        assert record1.data == []
        assert record2.data == []
        assert record1.value == 42

    def test_create_record_overrides_initial(self):
        """Test that provided values override initial values."""
        record = SimpleRecord(name='Alice', age=25)
        assert record.age == 25


class TestPRecordSet:
    """Tests for PRecord.set (lines 50-61)."""

    def test_set_with_kwargs(self):
        """Test setting fields with keyword arguments."""
        record = SimpleRecord(name='Alice', age=30)
        new_record = record.set(age=31)
        assert new_record.age == 31
        assert new_record.name == 'Alice'

    def test_set_with_args(self):
        """Test setting fields with positional arguments (PMap style)."""
        record = SimpleRecord(name='Alice', age=30)
        new_record = record.set('age', 35)
        assert new_record.age == 35

    def test_set_multiple_fields(self):
        """Test setting multiple fields at once."""
        record = SimpleRecord(name='Alice', age=30)
        new_record = record.set(name='Bob', age=25)
        assert new_record.name == 'Bob'
        assert new_record.age == 25


class TestPRecordEvolver:
    """Tests for PRecord.evolver (lines 63-67)."""

    def test_evolver_returns_evolver(self):
        """Test that evolver() returns a _PRecordEvolver."""
        record = SimpleRecord(name='Alice', age=30)
        evolver = record.evolver()
        assert evolver is not None

    def test_evolver_allows_modifications(self):
        """Test that evolver allows modifications."""
        record = SimpleRecord(name='Alice', age=30)
        evolver = record.evolver()
        evolver['name'] = 'Bob'
        evolver.set('age', 25)
        new_record = evolver.persistent()
        assert new_record.name == 'Bob'
        assert new_record.age == 25


class TestPRecordRepr:
    """Tests for PRecord.__repr__ (lines 69-71)."""

    def test_repr_format(self):
        """Test that __repr__ returns the expected format."""
        record = SimpleRecord(name='Alice', age=30)
        repr_str = repr(record)
        assert repr_str.startswith('SimpleRecord(')
        assert 'name=' in repr_str
        assert 'age=' in repr_str


class TestPRecordCreate:
    """Tests for PRecord.create (lines 74-88)."""

    def test_create_from_dict(self):
        """Test creating a PRecord from a dictionary."""
        record = SimpleRecord.create({'name': 'Alice', 'age': 30})
        assert record.name == 'Alice'
        assert record.age == 30

    def test_create_returns_same_instance(self):
        """Test that create returns the same instance if already correct type."""
        record = SimpleRecord(name='Alice', age=30)
        same_record = SimpleRecord.create(record)
        assert same_record is record

    def test_create_with_ignore_extra(self):
        """Test create with ignore_extra=True."""
        record = SimpleRecord.create(
            {'name': 'Alice', 'age': 30, 'extra_field': 'ignored'},
            ignore_extra=True
        )
        assert record.name == 'Alice'
        assert record.age == 30
        assert 'extra_field' not in record


class TestPRecordReduce:
    """Tests for PRecord.__reduce__ (lines 90-92)."""

    def test_pickle_and_unpickle(self):
        """Test that PRecord can be pickled and unpickled."""
        record = SimpleRecord(name='Alice', age=30)
        pickled = pickle.dumps(record)
        unpickled = pickle.loads(pickled)
        assert unpickled.name == 'Alice'
        assert unpickled.age == 30
        assert type(unpickled) is SimpleRecord


class TestPRecordSerialize:
    """Tests for PRecord.serialize (lines 94-99)."""

    def test_serialize_basic(self):
        """Test basic serialization."""
        record = SimpleRecord(name='Alice', age=30)
        serialized = record.serialize()
        assert serialized == {'name': 'Alice', 'age': 30}

    def test_serialize_with_custom_serializer(self):
        """Test serialization with custom serializer."""
        record = SerializableRecord(name='alice', count=5)
        serialized = record.serialize()
        assert serialized['name'] == 'ALICE'  # custom serializer uppercases
        assert serialized['count'] == 5


class TestPRecordEvolverInit:
    """Tests for _PRecordEvolver.__init__ (lines 105-111)."""

    def test_evolver_initialization(self):
        """Test that evolver initializes correctly."""
        record = SimpleRecord(name='Alice', age=30)
        evolver = record.evolver()
        # Evolver should be usable
        evolver['name'] = 'Bob'
        new_record = evolver.persistent()
        assert new_record.name == 'Bob'


class TestPRecordEvolverSetitem:
    """Tests for _PRecordEvolver.__setitem__ (lines 113-114)."""

    def test_evolver_setitem(self):
        """Test setting items via __setitem__."""
        record = SimpleRecord(name='Alice', age=30)
        evolver = record.evolver()
        evolver['name'] = 'Charlie'
        new_record = evolver.persistent()
        assert new_record.name == 'Charlie'


class TestPRecordEvolverSet:
    """Tests for _PRecordEvolver.set (lines 116-139)."""

    def test_evolver_set_valid_field(self):
        """Test setting a valid field."""
        record = SimpleRecord(name='Alice', age=30)
        evolver = record.evolver()
        evolver.set('age', 35)
        new_record = evolver.persistent()
        assert new_record.age == 35

    def test_evolver_set_invalid_field_raises(self):
        """Test that setting an invalid field raises AttributeError."""
        record = SimpleRecord(name='Alice', age=30)
        evolver = record.evolver()
        with pytest.raises(AttributeError) as exc_info:
            evolver.set('invalid_field', 'value')
        assert 'invalid_field' in str(exc_info.value)
        assert 'SimpleRecord' in str(exc_info.value)


class TestPRecordEvolverPersistent:
    """Tests for _PRecordEvolver.persistent (lines 141-161)."""

    def test_evolver_persistent_creates_record(self):
        """Test that persistent() creates a new PRecord."""
        record = SimpleRecord(name='Alice', age=30)
        evolver = record.evolver()
        evolver['name'] = 'Bob'
        new_record = evolver.persistent()
        assert isinstance(new_record, SimpleRecord)
        assert new_record.name == 'Bob'

    def test_evolver_persistent_missing_mandatory_fields(self):
        """Test that missing mandatory fields raise InvariantException."""
        with pytest.raises(InvariantException) as exc_info:
            MandatoryFieldRecord()
        assert len(exc_info.value.missing_fields) == 2

    def test_evolver_persistent_invariant_check(self):
        """Test that invariants are checked on persistent()."""
        with pytest.raises(InvariantException):
            InvariantRecord(x=10, y=5)  # x > y violates invariant

    def test_evolver_persistent_valid_invariant(self):
        """Test creating a record that satisfies invariants."""
        record = InvariantRecord(x=5, y=10)
        assert record.x == 5
        assert record.y == 10

    def test_evolver_persistent_unchanged_returns_original(self):
        """Test that unchanged evolver returns the original record."""
        record = SimpleRecord(name='Alice', age=30)
        evolver = record.evolver()
        # Don't make any changes
        same_record = evolver.persistent()
        assert same_record is record


class TestPRecordIntegration:
    """Integration tests for PRecord functionality."""

    def test_pmap_interface(self):
        """Test that PRecord supports PMap-like operations."""
        record = SimpleRecord(name='Alice', age=30)
        # Test dict-like access
        assert record['name'] == 'Alice'
        # Test iteration
        assert set(record.keys()) == {'name', 'age'}
        assert set(record.values()) == {'Alice', 30}

    def test_immutability(self):
        """Test that PRecord is immutable."""
        record = SimpleRecord(name='Alice', age=30)
        new_record = record.set(age=31)
        # Original should be unchanged
        assert record.age == 30
        assert new_record.age == 31

    def test_nested_updates(self):
        """Test multiple consecutive updates."""
        record = SimpleRecord(name='Alice', age=30)
        record2 = record.set(name='Bob')
        record3 = record2.set(age=25)
        assert record.name == 'Alice'
        assert record.age == 30
        assert record2.name == 'Bob'
        assert record2.age == 30
        assert record3.name == 'Bob'
        assert record3.age == 25
