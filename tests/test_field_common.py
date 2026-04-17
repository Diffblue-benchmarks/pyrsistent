"""Tests for pyrsistent._field_common module."""

import pickle
import pytest

from pyrsistent._field_common import (
    _PField,
    PTypeError,
    PFIELD_NO_TYPE,
    PFIELD_NO_INVARIANT,
    PFIELD_NO_FACTORY,
    PFIELD_NO_INITIAL,
    PFIELD_NO_SERIALIZER,
    field,
    _check_field_parameters,
    set_fields,
    check_global_invariants,
    serialize,
    check_type,
    is_type_cls,
    is_field_ignore_extra_complaint,
    _restore_seq_field_pickle,
    _types_to_names,
    _make_seq_field_type,
    _sequence_field,
    pset_field,
    pvector_field,
    _restore_pmap_field_pickle,
    _make_pmap_field_type,
    pmap_field,
    _seq_field_types,
    _pmap_field_types,
)
from pyrsistent._checked_types import (
    CheckedPVector,
    CheckedPSet,
    CheckedPMap,
    CheckedType,
    InvariantException,
)


class TestSetFields:
    """Tests for set_fields function."""

    def test_set_fields_basic(self):
        """Test set_fields with simple dictionary."""
        dct = {'__fields__': {}}

        class Base:
            pass

        set_fields(dct, (Base,), '__fields__')
        assert '__fields__' in dct
        assert isinstance(dct['__fields__'], dict)

    def test_set_fields_with_pfield(self):
        """Test set_fields moves _PField instances to fields dict."""
        test_field = _PField(
            type=set(),
            invariant=PFIELD_NO_INVARIANT,
            initial=PFIELD_NO_INITIAL,
            mandatory=False,
            factory=PFIELD_NO_FACTORY,
            serializer=PFIELD_NO_SERIALIZER
        )
        dct = {'name': test_field}

        class Base:
            pass

        set_fields(dct, (Base,), '__fields__')
        assert 'name' in dct['__fields__']
        assert dct['__fields__']['name'] is test_field
        assert 'name' not in dct

    def test_set_fields_inherits_from_bases(self):
        """Test set_fields inherits fields from base classes."""
        base_field = _PField(
            type=set(),
            invariant=PFIELD_NO_INVARIANT,
            initial=PFIELD_NO_INITIAL,
            mandatory=False,
            factory=PFIELD_NO_FACTORY,
            serializer=PFIELD_NO_SERIALIZER
        )

        class Base:
            __fields__ = {'base_name': base_field}

        dct = {}
        set_fields(dct, (Base,), '__fields__')
        assert 'base_name' in dct['__fields__']


class TestCheckGlobalInvariants:
    """Tests for check_global_invariants function."""

    def test_check_global_invariants_passes(self):
        """Test invariants that pass don't raise."""
        invariants = [lambda x: (True, None)]
        check_global_invariants("subject", invariants)

    def test_check_global_invariants_fails(self):
        """Test invariants that fail raise InvariantException."""
        invariants = [lambda x: (False, "error")]
        with pytest.raises(InvariantException) as excinfo:
            check_global_invariants("subject", invariants)
        assert "error" in excinfo.value.invariant_errors

    def test_check_global_invariants_multiple(self):
        """Test multiple invariants with some failing."""
        invariants = [
            lambda x: (True, None),
            lambda x: (False, "error1"),
            lambda x: (False, "error2"),
        ]
        with pytest.raises(InvariantException) as excinfo:
            check_global_invariants("subject", invariants)
        assert "error1" in excinfo.value.invariant_errors
        assert "error2" in excinfo.value.invariant_errors


class TestSerialize:
    """Tests for serialize function."""

    def test_serialize_with_no_serializer_non_checked_type(self):
        """Test serialize with no serializer and non-CheckedType value."""
        result = serialize(PFIELD_NO_SERIALIZER, "json", "value")
        assert result == "value"

    def test_serialize_with_custom_serializer(self):
        """Test serialize with custom serializer."""
        custom_serializer = lambda fmt, val: f"{fmt}:{val}"
        result = serialize(custom_serializer, "json", "value")
        assert result == "json:value"

    def test_serialize_with_no_serializer_checked_type(self):
        """Test serialize with no serializer and CheckedType value."""
        class SimpleVector(CheckedPVector):
            __type__ = int

        vec = SimpleVector([1, 2, 3])
        result = serialize(PFIELD_NO_SERIALIZER, "json", vec)
        assert result == [1, 2, 3]


class TestCheckType:
    """Tests for check_type function."""

    def test_check_type_passes_valid_type(self):
        """Test check_type passes for valid type."""
        test_field = _PField(
            type={int},
            invariant=PFIELD_NO_INVARIANT,
            initial=PFIELD_NO_INITIAL,
            mandatory=False,
            factory=PFIELD_NO_FACTORY,
            serializer=PFIELD_NO_SERIALIZER
        )

        class TestClass:
            pass

        # Should not raise
        check_type(TestClass, test_field, "test_field", 42)

    def test_check_type_fails_invalid_type(self):
        """Test check_type raises PTypeError for invalid type."""
        test_field = _PField(
            type={int},
            invariant=PFIELD_NO_INVARIANT,
            initial=PFIELD_NO_INITIAL,
            mandatory=False,
            factory=PFIELD_NO_FACTORY,
            serializer=PFIELD_NO_SERIALIZER
        )

        class TestClass:
            pass

        with pytest.raises(PTypeError) as excinfo:
            check_type(TestClass, test_field, "test_field", "not an int")

        assert excinfo.value.source_class is TestClass
        assert excinfo.value.field == "test_field"
        assert excinfo.value.actual_type is str

    def test_check_type_no_type_specified(self):
        """Test check_type passes when no type is specified."""
        test_field = _PField(
            type=set(),
            invariant=PFIELD_NO_INVARIANT,
            initial=PFIELD_NO_INITIAL,
            mandatory=False,
            factory=PFIELD_NO_FACTORY,
            serializer=PFIELD_NO_SERIALIZER
        )

        class TestClass:
            pass

        # Should not raise when no type specified
        check_type(TestClass, test_field, "test_field", "any value")


class TestIsTypeCls:
    """Tests for is_type_cls function."""

    def test_is_type_cls_with_set(self):
        """Test is_type_cls returns True for set field_type."""
        result = is_type_cls(CheckedPVector, {int})
        assert result is True

    def test_is_type_cls_with_matching_type(self):
        """Test is_type_cls with matching subclass."""
        class MyVector(CheckedPVector):
            __type__ = int

        result = is_type_cls(CheckedPVector, (MyVector,))
        assert result is True

    def test_is_type_cls_with_non_matching_type(self):
        """Test is_type_cls with non-matching type."""
        result = is_type_cls(CheckedPVector, (str,))
        assert result is False

    def test_is_type_cls_with_empty_tuple(self):
        """Test is_type_cls with empty tuple returns False."""
        result = is_type_cls(CheckedPVector, ())
        assert result is False


class TestIsFieldIgnoreExtraComplaint:
    """Tests for is_field_ignore_extra_complaint function."""

    def test_ignore_extra_false_returns_false(self):
        """Test returns False when ignore_extra is False."""
        test_field = _PField(
            type={CheckedPVector},
            invariant=PFIELD_NO_INVARIANT,
            initial=PFIELD_NO_INITIAL,
            mandatory=False,
            factory=lambda x, _factory_fields=None, ignore_extra=False: x,
            serializer=PFIELD_NO_SERIALIZER
        )
        result = is_field_ignore_extra_complaint(CheckedPVector, test_field, False)
        assert result is False

    def test_non_matching_type_returns_false(self):
        """Test returns False when type doesn't match."""
        test_field = _PField(
            type={str},
            invariant=PFIELD_NO_INVARIANT,
            initial=PFIELD_NO_INITIAL,
            mandatory=False,
            factory=lambda x: x,
            serializer=PFIELD_NO_SERIALIZER
        )
        result = is_field_ignore_extra_complaint(CheckedPVector, test_field, True)
        assert result is False

    def test_factory_without_ignore_extra_returns_false(self):
        """Test returns False when factory doesn't have ignore_extra param."""
        class MyVector(CheckedPVector):
            __type__ = int

        test_field = _PField(
            type={MyVector},
            invariant=PFIELD_NO_INVARIANT,
            initial=PFIELD_NO_INITIAL,
            mandatory=False,
            factory=lambda x: x,
            serializer=PFIELD_NO_SERIALIZER
        )
        result = is_field_ignore_extra_complaint(CheckedPVector, test_field, True)
        assert result is False

    def test_factory_with_ignore_extra_returns_true(self):
        """Test returns True when all conditions met."""
        class MyVector(CheckedPVector):
            __type__ = int

        test_field = _PField(
            type={MyVector},
            invariant=PFIELD_NO_INVARIANT,
            initial=PFIELD_NO_INITIAL,
            mandatory=False,
            factory=lambda x, _factory_fields=None, ignore_extra=False: x,
            serializer=PFIELD_NO_SERIALIZER
        )
        result = is_field_ignore_extra_complaint(CheckedPVector, test_field, True)
        assert result is True


class TestPField:
    """Tests for _PField class."""

    def test_pfield_init(self):
        """Test _PField initialization."""
        pf = _PField(
            type={int, str},
            invariant=lambda x: (True, None),
            initial=42,
            mandatory=True,
            factory=lambda x: x,
            serializer=lambda fmt, val: str(val)
        )

        assert pf.type == {int, str}
        assert pf.initial == 42
        assert pf.mandatory is True

    def test_pfield_factory_with_no_factory(self):
        """Test _PField factory property with no factory specified."""
        pf = _PField(
            type=set(),
            invariant=PFIELD_NO_INVARIANT,
            initial=PFIELD_NO_INITIAL,
            mandatory=False,
            factory=PFIELD_NO_FACTORY,
            serializer=PFIELD_NO_SERIALIZER
        )

        # With empty type and no factory, should return PFIELD_NO_FACTORY
        factory = pf.factory
        assert factory is PFIELD_NO_FACTORY

    def test_pfield_factory_with_checked_type(self):
        """Test _PField factory property with CheckedType."""
        class MyVector(CheckedPVector):
            __type__ = int

        pf = _PField(
            type={MyVector},
            invariant=PFIELD_NO_INVARIANT,
            initial=PFIELD_NO_INITIAL,
            mandatory=False,
            factory=PFIELD_NO_FACTORY,
            serializer=PFIELD_NO_SERIALIZER
        )

        # Should return MyVector.create
        factory = pf.factory
        assert factory == MyVector.create

    def test_pfield_factory_with_custom_factory(self):
        """Test _PField factory property with custom factory."""
        custom_factory = lambda x: x * 2
        pf = _PField(
            type={int},
            invariant=PFIELD_NO_INVARIANT,
            initial=PFIELD_NO_INITIAL,
            mandatory=False,
            factory=custom_factory,
            serializer=PFIELD_NO_SERIALIZER
        )

        assert pf.factory is custom_factory


class TestField:
    """Tests for field function."""

    def test_field_basic(self):
        """Test field creation with basic parameters."""
        f = field(type=int, mandatory=True)
        assert isinstance(f, _PField)
        assert f.mandatory is True
        assert int in f.type

    def test_field_with_multiple_types_list(self):
        """Test field with list of types."""
        f = field(type=[int, str])
        assert int in f.type
        assert str in f.type

    def test_field_with_multiple_types_set(self):
        """Test field with set of types."""
        f = field(type={int, str})
        assert int in f.type
        assert str in f.type

    def test_field_with_invariant(self):
        """Test field with custom invariant."""
        def my_invariant(x):
            return (x > 0, "must be positive")

        f = field(type=int, invariant=my_invariant)
        assert f.invariant is not PFIELD_NO_INVARIANT

    def test_field_with_initial_value(self):
        """Test field with initial value."""
        f = field(type=int, initial=42)
        assert f.initial == 42

    def test_field_with_factory(self):
        """Test field with custom factory."""
        custom_factory = lambda x: int(x)
        f = field(type=int, factory=custom_factory)
        assert f._factory is custom_factory

    def test_field_with_serializer(self):
        """Test field with custom serializer."""
        custom_serializer = lambda fmt, val: str(val)
        f = field(type=int, serializer=custom_serializer)
        assert f.serializer is custom_serializer


class TestCheckFieldParameters:
    """Tests for _check_field_parameters function."""

    def test_check_field_parameters_valid(self):
        """Test _check_field_parameters with valid field."""
        f = _PField(
            type={int},
            invariant=PFIELD_NO_INVARIANT,
            initial=PFIELD_NO_INITIAL,
            mandatory=False,
            factory=PFIELD_NO_FACTORY,
            serializer=PFIELD_NO_SERIALIZER
        )
        # Should not raise
        _check_field_parameters(f)

    def test_check_field_parameters_invalid_type_spec(self):
        """Test _check_field_parameters with invalid type specification."""
        f = _PField(
            type={123},  # Not a type or string
            invariant=PFIELD_NO_INVARIANT,
            initial=PFIELD_NO_INITIAL,
            mandatory=False,
            factory=PFIELD_NO_FACTORY,
            serializer=PFIELD_NO_SERIALIZER
        )
        with pytest.raises(TypeError) as excinfo:
            _check_field_parameters(f)
        assert "Type parameter expected" in str(excinfo.value)

    def test_check_field_parameters_invalid_initial_type(self):
        """Test _check_field_parameters with mismatched initial type."""
        f = _PField(
            type={int},
            invariant=PFIELD_NO_INVARIANT,
            initial="not an int",  # Wrong type
            mandatory=False,
            factory=PFIELD_NO_FACTORY,
            serializer=PFIELD_NO_SERIALIZER
        )
        with pytest.raises(TypeError) as excinfo:
            _check_field_parameters(f)
        assert "Initial has invalid type" in str(excinfo.value)

    def test_check_field_parameters_non_callable_invariant(self):
        """Test _check_field_parameters with non-callable invariant."""
        f = _PField(
            type={int},
            invariant="not callable",
            initial=PFIELD_NO_INITIAL,
            mandatory=False,
            factory=PFIELD_NO_FACTORY,
            serializer=PFIELD_NO_SERIALIZER
        )
        with pytest.raises(TypeError) as excinfo:
            _check_field_parameters(f)
        assert "Invariant must be callable" in str(excinfo.value)

    def test_check_field_parameters_non_callable_factory(self):
        """Test _check_field_parameters with non-callable factory."""
        f = _PField(
            type={int},
            invariant=PFIELD_NO_INVARIANT,
            initial=PFIELD_NO_INITIAL,
            mandatory=False,
            factory="not callable",
            serializer=PFIELD_NO_SERIALIZER
        )
        with pytest.raises(TypeError) as excinfo:
            _check_field_parameters(f)
        assert "Factory must be callable" in str(excinfo.value)

    def test_check_field_parameters_non_callable_serializer(self):
        """Test _check_field_parameters with non-callable serializer."""
        f = _PField(
            type={int},
            invariant=PFIELD_NO_INVARIANT,
            initial=PFIELD_NO_INITIAL,
            mandatory=False,
            factory=PFIELD_NO_FACTORY,
            serializer="not callable"
        )
        with pytest.raises(TypeError) as excinfo:
            _check_field_parameters(f)
        assert "Serializer must be callable" in str(excinfo.value)


class TestPTypeError:
    """Tests for PTypeError class."""

    def test_ptypeerror_init(self):
        """Test PTypeError initialization."""
        class TestClass:
            pass

        error = PTypeError(
            TestClass,
            "test_field",
            (int, str),
            list,
            "Invalid type"
        )

        assert error.source_class is TestClass
        assert error.field == "test_field"
        assert error.expected_types == (int, str)
        assert error.actual_type is list
        assert "Invalid type" in str(error)


class TestTypesToNames:
    """Tests for _types_to_names function."""

    def test_types_to_names_single(self):
        """Test _types_to_names with single type."""
        result = _types_to_names((int,))
        assert result == "Int"

    def test_types_to_names_multiple(self):
        """Test _types_to_names with multiple types."""
        result = _types_to_names((int, str))
        assert "Int" in result
        assert "Str" in result


class TestMakeSeqFieldType:
    """Tests for _make_seq_field_type function."""

    def test_make_seq_field_type_vector(self):
        """Test _make_seq_field_type creates CheckedPVector subclass."""
        # Clear cache to ensure fresh creation
        key = (CheckedPVector, (float,))
        _seq_field_types.pop(key, None)

        TheType = _make_seq_field_type(CheckedPVector, (float,), PFIELD_NO_INVARIANT)

        assert issubclass(TheType, CheckedPVector)
        assert TheType.__type__ == (float,)
        assert "PVector" in TheType.__name__

    def test_make_seq_field_type_set(self):
        """Test _make_seq_field_type creates CheckedPSet subclass."""
        key = (CheckedPSet, (float,))
        _seq_field_types.pop(key, None)

        TheType = _make_seq_field_type(CheckedPSet, (float,), PFIELD_NO_INVARIANT)

        assert issubclass(TheType, CheckedPSet)
        assert TheType.__type__ == (float,)
        assert "PSet" in TheType.__name__

    def test_make_seq_field_type_caches(self):
        """Test _make_seq_field_type returns cached type on second call."""
        key = (CheckedPVector, (bool,))
        _seq_field_types.pop(key, None)

        TheType1 = _make_seq_field_type(CheckedPVector, (bool,), PFIELD_NO_INVARIANT)
        TheType2 = _make_seq_field_type(CheckedPVector, (bool,), PFIELD_NO_INVARIANT)

        assert TheType1 is TheType2


class TestRestoreSeqFieldPickle:
    """Tests for _restore_seq_field_pickle function."""

    def test_restore_seq_field_pickle_vector(self):
        """Test _restore_seq_field_pickle for vector."""
        # First create the type to populate cache
        key = (CheckedPVector, (int,))
        _seq_field_types.pop(key, None)
        TheType = _make_seq_field_type(CheckedPVector, (int,), PFIELD_NO_INVARIANT)

        # Create instance and pickle
        original = TheType([1, 2, 3])
        pickled = pickle.dumps(original)
        restored = pickle.loads(pickled)

        assert list(restored) == [1, 2, 3]
        assert type(restored).__name__ == type(original).__name__


class TestSequenceField:
    """Tests for _sequence_field function."""

    def test_sequence_field_pvector(self):
        """Test _sequence_field creates pvector field."""
        f = _sequence_field(CheckedPVector, (int,), False, ())

        assert isinstance(f, _PField)
        assert f.mandatory is True

    def test_sequence_field_optional(self):
        """Test _sequence_field with optional=True."""
        f = _sequence_field(CheckedPVector, (int,), True, ())

        # Factory should handle None
        result = f._factory(None)
        assert result is None

    def test_sequence_field_with_initial(self):
        """Test _sequence_field with initial values."""
        f = _sequence_field(CheckedPVector, (int,), False, (1, 2, 3))

        assert list(f.initial) == [1, 2, 3]


class TestPsetField:
    """Tests for pset_field function."""

    def test_pset_field_basic(self):
        """Test pset_field creates a set field."""
        f = pset_field(int)

        assert isinstance(f, _PField)
        assert f.mandatory is True

    def test_pset_field_optional(self):
        """Test pset_field with optional=True."""
        f = pset_field(int, optional=True)

        result = f._factory(None)
        assert result is None


class TestPvectorField:
    """Tests for pvector_field function."""

    def test_pvector_field_basic(self):
        """Test pvector_field creates a vector field."""
        f = pvector_field(int)

        assert isinstance(f, _PField)
        assert f.mandatory is True

    def test_pvector_field_optional(self):
        """Test pvector_field with optional=True."""
        f = pvector_field(int, optional=True)

        result = f._factory(None)
        assert result is None


class TestMakePmapFieldType:
    """Tests for _make_pmap_field_type function."""

    def test_make_pmap_field_type_basic(self):
        """Test _make_pmap_field_type creates CheckedPMap subclass."""
        key = (str, float)
        _pmap_field_types.pop(key, None)

        TheMap = _make_pmap_field_type(str, float)

        assert issubclass(TheMap, CheckedPMap)
        assert TheMap.__key_type__ == str
        assert TheMap.__value_type__ == float
        assert "PMap" in TheMap.__name__

    def test_make_pmap_field_type_caches(self):
        """Test _make_pmap_field_type returns cached type on second call."""
        key = (bool, bool)
        _pmap_field_types.pop(key, None)

        TheMap1 = _make_pmap_field_type(bool, bool)
        TheMap2 = _make_pmap_field_type(bool, bool)

        assert TheMap1 is TheMap2


class TestRestorePmapFieldPickle:
    """Tests for _restore_pmap_field_pickle function."""

    def test_restore_pmap_field_pickle(self):
        """Test _restore_pmap_field_pickle for pmap."""
        key = (str, int)
        _pmap_field_types.pop(key, None)
        TheMap = _make_pmap_field_type(str, int)

        original = TheMap({"a": 1, "b": 2})
        pickled = pickle.dumps(original)
        restored = pickle.loads(pickled)

        assert dict(restored) == {"a": 1, "b": 2}
        assert type(restored).__name__ == type(original).__name__


class TestPmapField:
    """Tests for pmap_field function."""

    def test_pmap_field_basic(self):
        """Test pmap_field creates a map field."""
        f = pmap_field(str, int)

        assert isinstance(f, _PField)
        assert f.mandatory is True

    def test_pmap_field_optional(self):
        """Test pmap_field with optional=True."""
        f = pmap_field(str, int, optional=True)

        # Factory should handle None
        result = f._factory(None)
        assert result is None

    def test_pmap_field_with_invariant(self):
        """Test pmap_field with invariant."""
        def my_invariant(m):
            return (len(m) <= 10, "too many entries")

        f = pmap_field(str, int, invariant=my_invariant)
        assert f.invariant is not PFIELD_NO_INVARIANT
