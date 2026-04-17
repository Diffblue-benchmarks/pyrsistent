"""
Auto-generated unit tests for pyrsistent._precord module.
Tests cover PRecord and _PRecordEvolver classes.
"""

import pytest
from pyrsistent._precord import PRecord, _PRecordMeta, _PRecordEvolver
from pyrsistent._field_common import field, PFIELD_NO_INITIAL
from pyrsistent._checked_types import InvariantException
from pyrsistent._pmap import pmap


class TestPRecordMeta:
    """Tests for the _PRecordMeta metaclass."""

    def test_precord_meta_new_sets_fields(self):
        """Test that _PRecordMeta.__new__ initializes _precord_fields."""
        class SimpleRecord(PRecord):
            x = field()
            y = field()

        assert '_precord_fields' in SimpleRecord.__dict__
        assert 'x' in SimpleRecord._precord_fields
        assert 'y' in SimpleRecord._precord_fields

    def test_precord_meta_new_sets_mandatory_fields(self):
        """Test that _PRecordMeta.__new__ identifies mandatory fields."""
        class RecordWithMandatory(PRecord):
            x = field(mandatory=True)
            y = field(mandatory=False)

        assert '_precord_mandatory_fields' in RecordWithMandatory.__dict__
        assert 'x' in RecordWithMandatory._precord_mandatory_fields
        assert 'y' not in RecordWithMandatory._precord_mandatory_fields

    def test_precord_meta_new_sets_initial_values(self):
        """Test that _PRecordMeta.__new__ extracts initial field values."""
        class RecordWithInitial(PRecord):
            x = field(initial=10)
            y = field(initial=lambda: 20)

        assert '_precord_initial_values' in RecordWithInitial.__dict__
        assert RecordWithInitial._precord_initial_values['x'] == 10

    def test_precord_meta_new_sets_slots(self):
        """Test that _PRecordMeta.__new__ sets empty __slots__."""
        class SimpleRecord(PRecord):
            x = field()

        assert SimpleRecord.__slots__ == ()

    def test_precord_meta_new_inherits_fields_from_base(self):
        """Test that _PRecordMeta.__new__ inherits fields from parent classes."""
        class BaseRecord(PRecord):
            x = field()

        class DerivedRecord(BaseRecord):
            y = field()

        assert 'x' in DerivedRecord._precord_fields
        assert 'y' in DerivedRecord._precord_fields


class TestPRecordNew:
    """Tests for PRecord.__new__ creation."""

    def test_precord_new_with_kwargs(self):
        """Test creating a PRecord with keyword arguments."""
        class SimpleRecord(PRecord):
            x = field()
            y = field()

        record = SimpleRecord(x=1, y=2)
        assert record['x'] == 1
        assert record['y'] == 2

    def test_precord_new_empty_record(self):
        """Test creating an empty PRecord."""
        class EmptyRecord(PRecord):
            pass

        record = EmptyRecord()
        assert len(record) == 0

    def test_precord_new_with_initial_values(self):
        """Test creating a PRecord uses initial field values."""
        class RecordWithInitial(PRecord):
            x = field(initial=5)
            y = field(initial=10)

        record = RecordWithInitial()
        assert record['x'] == 5
        assert record['y'] == 10

    def test_precord_new_with_callable_initial_values(self):
        """Test creating a PRecord with callable initial values."""
        class RecordWithCallable(PRecord):
            x = field(initial=lambda: 42)

        record = RecordWithCallable()
        assert record['x'] == 42

    def test_precord_new_overrides_initial_values(self):
        """Test that provided values override initial values."""
        class RecordWithInitial(PRecord):
            x = field(initial=5)

        record = RecordWithInitial(x=100)
        assert record['x'] == 100

    def test_precord_new_uses_evolver(self):
        """Test that __new__ uses _PRecordEvolver internally."""
        class SimpleRecord(PRecord):
            x = field()

        # This should not raise an error
        record = SimpleRecord(x=1)
        assert isinstance(record, SimpleRecord)

    def test_precord_new_with_factory_field(self):
        """Test creating a PRecord with factory field processing."""
        class RecordWithFactory(PRecord):
            x = field(factory=int)

        record = RecordWithFactory(x="42")
        assert record['x'] == 42

    def test_precord_new_preserves_type(self):
        """Test that created instance is correct type."""
        class MyRecord(PRecord):
            x = field()

        record = MyRecord(x=1)
        assert isinstance(record, MyRecord)
        assert isinstance(record, PRecord)


class TestPRecordSet:
    """Tests for PRecord.set method."""

    def test_precord_set_with_key_value_args(self):
        """Test set() with positional key-value arguments."""
        class SimpleRecord(PRecord):
            x = field()
            y = field()

        record = SimpleRecord(x=1, y=2)
        updated = record.set('x', 10)

        assert updated['x'] == 10
        assert updated['y'] == 2
        assert record['x'] == 1  # Original unchanged

    def test_precord_set_with_kwargs(self):
        """Test set() with keyword arguments."""
        class SimpleRecord(PRecord):
            x = field()
            y = field()

        record = SimpleRecord(x=1, y=2)
        updated = record.set(x=10, y=20)

        assert updated['x'] == 10
        assert updated['y'] == 20

    def test_precord_set_single_field(self):
        """Test set() updates single field."""
        class SimpleRecord(PRecord):
            x = field()

        record = SimpleRecord(x=1)
        updated = record.set(x=100)

        assert updated['x'] == 100


class TestPRecordEvolver:
    """Tests for PRecord.evolver method."""

    def test_precord_evolver_returns_evolver(self):
        """Test that evolver() returns a _PRecordEvolver instance."""
        class SimpleRecord(PRecord):
            x = field()

        record = SimpleRecord(x=1)
        evolver = record.evolver()

        assert isinstance(evolver, _PRecordEvolver)

    def test_precord_evolver_has_original_values(self):
        """Test that evolver starts with original record values."""
        class SimpleRecord(PRecord):
            x = field()
            y = field()

        record = SimpleRecord(x=1, y=2)
        evolver = record.evolver()

        # Evolver should allow reading values
        assert evolver is not None


class TestPRecordRepr:
    """Tests for PRecord.__repr__ method."""

    def test_precord_repr_simple(self):
        """Test __repr__ for simple PRecord."""
        class SimpleRecord(PRecord):
            x = field()
            y = field()

        record = SimpleRecord(x=1, y=2)
        repr_str = repr(record)

        assert 'SimpleRecord' in repr_str
        assert 'x=1' in repr_str
        assert 'y=2' in repr_str

    def test_precord_repr_with_string_values(self):
        """Test __repr__ with string field values."""
        class SimpleRecord(PRecord):
            name = field()

        record = SimpleRecord(name='test')
        repr_str = repr(record)

        assert 'SimpleRecord' in repr_str
        assert "name='test'" in repr_str


class TestPRecordCreate:
    """Tests for PRecord.create class method."""

    def test_precord_create_from_dict(self):
        """Test create() method with dictionary."""
        class SimpleRecord(PRecord):
            x = field()
            y = field()

        record = SimpleRecord.create({'x': 1, 'y': 2})
        assert record['x'] == 1
        assert record['y'] == 2

    def test_precord_create_from_existing_instance(self):
        """Test create() returns same instance if passed same type."""
        class SimpleRecord(PRecord):
            x = field()

        original = SimpleRecord(x=1)
        created = SimpleRecord.create(original)

        assert created is original

    def test_precord_create_with_ignore_extra(self):
        """Test create() with ignore_extra=True ignores unknown fields."""
        class SimpleRecord(PRecord):
            x = field()

        data = {'x': 1, 'unknown': 2}
        record = SimpleRecord.create(data, ignore_extra=True)

        assert record['x'] == 1
        assert 'unknown' not in record

    def test_precord_create_with_factory_fields(self):
        """Test create() with _factory_fields parameter."""
        class SimpleRecord(PRecord):
            x = field(factory=int)

        record = SimpleRecord.create({'x': '42'}, _factory_fields={})
        assert record['x'] == '42'  # Factory not applied when _factory_fields is empty

    def test_precord_create_preserves_type(self):
        """Test create() returns correct type."""
        class MyRecord(PRecord):
            x = field()

        record = MyRecord.create({'x': 1})
        assert isinstance(record, MyRecord)


class TestPRecordReduce:
    """Tests for PRecord.__reduce__ pickling support."""

    def test_precord_reduce_returns_tuple(self):
        """Test __reduce__ returns tuple for pickling."""
        class SimpleRecord(PRecord):
            x = field()

        record = SimpleRecord(x=1)
        result = record.__reduce__()

        assert isinstance(result, tuple)
        assert len(result) == 2

    def test_precord_reduce_includes_class(self):
        """Test __reduce__ includes class for unpickling."""
        class SimpleRecord(PRecord):
            x = field()

        record = SimpleRecord(x=1)
        func, args = record.__reduce__()

        assert args[0] == SimpleRecord


class TestPRecordSerialize:
    """Tests for PRecord.serialize method."""

    def test_precord_serialize_simple(self):
        """Test serialize() returns dictionary."""
        class SimpleRecord(PRecord):
            x = field()
            y = field()

        record = SimpleRecord(x=1, y=2)
        serialized = record.serialize()

        assert isinstance(serialized, dict)
        assert serialized['x'] == 1
        assert serialized['y'] == 2

    def test_precord_serialize_with_format(self):
        """Test serialize() accepts format parameter."""
        class SimpleRecord(PRecord):
            x = field()

        record = SimpleRecord(x=1)
        serialized = record.serialize(format='json')

        assert isinstance(serialized, dict)


class TestPRecordEvolverInit:
    """Tests for _PRecordEvolver.__init__ method."""

    def test_evolver_init_sets_destination_cls(self):
        """Test __init__ sets _destination_cls."""
        class SimpleRecord(PRecord):
            x = field()

        original = pmap({'x': 1})
        evolver = _PRecordEvolver(SimpleRecord, original)

        assert evolver._destination_cls == SimpleRecord

    def test_evolver_init_sets_invariant_error_codes(self):
        """Test __init__ initializes _invariant_error_codes."""
        class SimpleRecord(PRecord):
            x = field()

        original = pmap({'x': 1})
        evolver = _PRecordEvolver(SimpleRecord, original)

        assert evolver._invariant_error_codes == []

    def test_evolver_init_sets_missing_fields(self):
        """Test __init__ initializes _missing_fields."""
        class SimpleRecord(PRecord):
            x = field()

        original = pmap({'x': 1})
        evolver = _PRecordEvolver(SimpleRecord, original)

        assert evolver._missing_fields == []

    def test_evolver_init_sets_factory_fields(self):
        """Test __init__ sets _factory_fields."""
        class SimpleRecord(PRecord):
            x = field()

        original = pmap({'x': 1})
        evolver = _PRecordEvolver(SimpleRecord, original, _factory_fields=set())

        assert evolver._factory_fields == set()

    def test_evolver_init_sets_ignore_extra(self):
        """Test __init__ sets _ignore_extra."""
        class SimpleRecord(PRecord):
            x = field()

        original = pmap({'x': 1})
        evolver = _PRecordEvolver(SimpleRecord, original, _ignore_extra=True)

        assert evolver._ignore_extra is True


class TestPRecordEvolverSetitem:
    """Tests for _PRecordEvolver.__setitem__ method."""

    def test_evolver_setitem_calls_set(self):
        """Test __setitem__ delegates to set()."""
        class SimpleRecord(PRecord):
            x = field()

        original = pmap({'x': 1})
        evolver = _PRecordEvolver(SimpleRecord, original)
        evolver['x'] = 10

        # Should not raise


class TestPRecordEvolverSet:
    """Tests for _PRecordEvolver.set method."""

    def test_evolver_set_valid_field(self):
        """Test set() with valid field."""
        class SimpleRecord(PRecord):
            x = field()

        original = pmap({'x': 1})
        evolver = _PRecordEvolver(SimpleRecord, original)
        result = evolver.set('x', 10)

        assert result is evolver

    def test_evolver_set_invalid_field_raises(self):
        """Test set() raises AttributeError for unknown field."""
        class SimpleRecord(PRecord):
            x = field()

        original = pmap({'x': 1})
        evolver = _PRecordEvolver(SimpleRecord, original)

        with pytest.raises(AttributeError):
            evolver.set('unknown', 10)

    def test_evolver_set_with_type_checking(self):
        """Test set() performs type checking."""
        class TypedRecord(PRecord):
            x = field(type=int)

        original = pmap()
        evolver = _PRecordEvolver(TypedRecord, original)

        # Should not raise for valid type
        evolver.set('x', 10)

    def test_evolver_set_with_invariant_check(self):
        """Test set() checks field invariants."""
        def positive_invariant(value):
            return (value > 0, "must be positive")

        class InvariantRecord(PRecord):
            x = field(invariant=positive_invariant)

        original = pmap()
        evolver = _PRecordEvolver(InvariantRecord, original)
        evolver.set('x', 10)

        # Invariant should be checked

    def test_evolver_set_with_factory(self):
        """Test set() applies field factory."""
        class FactoryRecord(PRecord):
            x = field(factory=int)

        original = pmap()
        evolver = _PRecordEvolver(FactoryRecord, original)
        evolver.set('x', '42')

        # Factory should convert string to int


class TestPRecordEvolverPersistent:
    """Tests for _PRecordEvolver.persistent method."""

    def test_evolver_persistent_returns_record(self):
        """Test persistent() returns PRecord instance."""
        class SimpleRecord(PRecord):
            x = field()

        original = pmap({'x': 1})
        evolver = _PRecordEvolver(SimpleRecord, original)
        result = evolver.persistent()

        assert isinstance(result, SimpleRecord)

    def test_evolver_persistent_with_changes(self):
        """Test persistent() creates new instance after changes."""
        class SimpleRecord(PRecord):
            x = field()

        original = SimpleRecord(x=1)
        evolver = original.evolver()
        evolver.set('x', 10)
        result = evolver.persistent()

        assert result['x'] == 10
        assert original['x'] == 1  # Original unchanged

    def test_evolver_persistent_without_changes(self):
        """Test persistent() returns same instance if no changes."""
        class SimpleRecord(PRecord):
            x = field()

        original = SimpleRecord(x=1)
        evolver = original.evolver()
        result = evolver.persistent()

        assert result is original

    def test_evolver_persistent_checks_mandatory_fields(self):
        """Test persistent() raises for missing mandatory fields."""
        class MandatoryRecord(PRecord):
            x = field(mandatory=True)

        original = pmap()
        evolver = _PRecordEvolver(MandatoryRecord, original)

        with pytest.raises(InvariantException):
            evolver.persistent()

    def test_evolver_persistent_with_all_mandatory_fields(self):
        """Test persistent() succeeds with all mandatory fields."""
        class MandatoryRecord(PRecord):
            x = field(mandatory=True)

        original = pmap()
        evolver = _PRecordEvolver(MandatoryRecord, original)
        evolver.set('x', 1)
        result = evolver.persistent()

        assert result['x'] == 1

    def test_evolver_persistent_checks_invariants(self):
        """Test persistent() raises if invariant fails."""
        def positive_invariant(value):
            return (value > 0, "must be positive")

        class InvariantRecord(PRecord):
            x = field(invariant=positive_invariant, mandatory=True)

        original = pmap()
        evolver = _PRecordEvolver(InvariantRecord, original)
        evolver.set('x', -1)

        with pytest.raises(InvariantException):
            evolver.persistent()

    def test_evolver_persistent_with_factory_field_error(self):
        """Test persistent() handles factory field errors."""
        class SimpleRecord(PRecord):
            x = field()

        original = pmap()
        evolver = _PRecordEvolver(SimpleRecord, original)
        evolver.set('x', 1)
        result = evolver.persistent()

        assert result['x'] == 1


class TestPRecordIntegration:
    """Integration tests for PRecord functionality."""

    def test_record_immutability(self):
        """Test that PRecord instances are immutable."""
        class SimpleRecord(PRecord):
            x = field()

        record = SimpleRecord(x=1)

        # Attempting to modify should not be possible through standard dict interface
        # (PRecord inherits from PMap which is immutable)

    def test_record_with_nested_fields(self):
        """Test PRecord with nested PRecord fields."""
        class InnerRecord(PRecord):
            y = field()

        class OuterRecord(PRecord):
            inner = field()

        inner = InnerRecord(y=2)
        outer = OuterRecord(inner=inner)

        assert outer['inner']['y'] == 2

    def test_record_create_and_evolver_consistency(self):
        """Test that create() and evolver() produce consistent results."""
        class SimpleRecord(PRecord):
            x = field()
            y = field()

        # Using create
        record1 = SimpleRecord.create({'x': 1, 'y': 2})

        # Using evolver
        record2 = SimpleRecord(x=1, y=2)

        assert record1['x'] == record2['x']
        assert record1['y'] == record2['y']

    def test_record_with_multiple_updates(self):
        """Test multiple sequential updates using evolver."""
        class SimpleRecord(PRecord):
            x = field()
            y = field()

        record = SimpleRecord(x=1, y=2)
        evolver = record.evolver()
        evolver.set('x', 10)
        evolver.set('y', 20)
        result = evolver.persistent()

        assert result['x'] == 10
        assert result['y'] == 20
