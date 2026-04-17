"""
Tests for pyrsistent._field_common module.

Auto-generated tests for field-related functionality in pyrsistent.
"""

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
    CheckedType,
    CheckedPVector,
    CheckedPSet,
    CheckedPMap,
    InvariantException,
)
from pyrsistent._pmap import pmap, PMap
from pyrsistent._pset import pset, PSet
from pyrsistent._pvector import pvector, PVector


class TestSetFields:
    """Tests for the set_fields function."""

    def test_set_fields_collects_pfield_from_dict(self):
        """set_fields should collect _PField objects from dict."""
        pfield_obj = _PField(type=(), invariant=PFIELD_NO_INVARIANT, initial=PFIELD_NO_INITIAL,
                              mandatory=False, factory=PFIELD_NO_FACTORY, serializer=PFIELD_NO_SERIALIZER)
        dct = {'my_field': pfield_obj}
        bases = ()
        name = '__pfields__'

        set_fields(dct, bases, name)

        assert name in dct
        assert 'my_field' in dct[name]
        assert 'my_field' not in dct

    def test_set_fields_inherits_from_bases(self):
        """set_fields should inherit fields from base classes."""
        pfield1 = _PField(type=(), invariant=PFIELD_NO_INVARIANT, initial=PFIELD_NO_INITIAL,
                          mandatory=False, factory=PFIELD_NO_FACTORY, serializer=PFIELD_NO_SERIALIZER)
        pfield2 = _PField(type=(), invariant=PFIELD_NO_INVARIANT, initial=PFIELD_NO_INITIAL,
                          mandatory=False, factory=PFIELD_NO_FACTORY, serializer=PFIELD_NO_SERIALIZER)

        base1_dict = {'__pfields__': {'field1': pfield1}}
        dct = {'field2': pfield2}
        bases = (type('Base', (), base1_dict),)
        name = '__pfields__'

        set_fields(dct, bases, name)

        assert 'field1' in dct[name]
        assert 'field2' in dct[name]


class TestCheckGlobalInvariant:
    """Tests for the check_global_invariants function."""

    def test_check_global_invariants_passes_when_all_ok(self):
        """check_global_invariants should not raise when all invariants pass."""
        invariant1 = lambda x: (True, None)
        invariant2 = lambda x: (True, None)

        check_global_invariants("test_subject", [invariant1, invariant2])

    def test_check_global_invariants_raises_when_invariant_fails(self):
        """check_global_invariants should raise InvariantException when invariant fails."""
        invariant1 = lambda x: (False, "error1")
        invariant2 = lambda x: (True, None)

        with pytest.raises(InvariantException) as exc_info:
            check_global_invariants("test_subject", [invariant1, invariant2])

        assert "error1" in exc_info.value.invariant_errors

    def test_check_global_invariants_collects_multiple_errors(self):
        """check_global_invariants should collect multiple invariant errors."""
        invariant1 = lambda x: (False, "error1")
        invariant2 = lambda x: (False, "error2")

        with pytest.raises(InvariantException) as exc_info:
            check_global_invariants("test_subject", [invariant1, invariant2])

        assert len(exc_info.value.invariant_errors) == 2


class TestSerialize:
    """Tests for the serialize function."""

    def test_serialize_uses_default_serializer(self):
        """serialize should use provided serializer for non-CheckedType values."""
        test_serializer = lambda fmt, val: f"serialized_{val}"
        result = serialize(test_serializer, "json", "test_value")

        assert result == "serialized_test_value"

    def test_serialize_uses_value_serializer_for_checked_type(self):
        """serialize should use CheckedType's serialize method when using PFIELD_NO_SERIALIZER."""
        class MockCheckedType(CheckedType):
            def serialize(self, format=None):
                return "checked_serialized"

            @classmethod
            def create(cls, source_data, _factory_fields=None, ignore_extra=False):
                return cls()

        mock_obj = MockCheckedType()
        result = serialize(PFIELD_NO_SERIALIZER, "json", mock_obj)

        assert result == "checked_serialized"

    def test_serialize_uses_provided_serializer_for_checked_type(self):
        """serialize should use provided serializer even for CheckedType if not PFIELD_NO_SERIALIZER."""
        class MockCheckedType(CheckedType):
            def serialize(self, format=None):
                return "checked_serialized"

            @classmethod
            def create(cls, source_data, _factory_fields=None, ignore_extra=False):
                return cls()

        mock_obj = MockCheckedType()
        test_serializer = lambda fmt, val: "custom_serialized"
        result = serialize(test_serializer, "json", mock_obj)

        assert result == "custom_serialized"


class TestCheckType:
    """Tests for the check_type function."""

    def test_check_type_passes_for_correct_type(self):
        """check_type should not raise for correct type."""
        pfield = _PField(type={int}, invariant=PFIELD_NO_INVARIANT, initial=PFIELD_NO_INITIAL,
                        mandatory=False, factory=PFIELD_NO_FACTORY, serializer=PFIELD_NO_SERIALIZER)

        check_type(type('TestClass', (), {}), pfield, 'field_name', 42)

    def test_check_type_raises_for_incorrect_type(self):
        """check_type should raise PTypeError for incorrect type."""
        test_class = type('TestClass', (), {})
        pfield = _PField(type={int}, invariant=PFIELD_NO_INVARIANT, initial=PFIELD_NO_INITIAL,
                        mandatory=False, factory=PFIELD_NO_FACTORY, serializer=PFIELD_NO_SERIALIZER)

        with pytest.raises(PTypeError) as exc_info:
            check_type(test_class, pfield, 'field_name', "wrong_type")

        assert exc_info.value.source_class == test_class
        assert exc_info.value.field == 'field_name'

    def test_check_type_with_multiple_allowed_types(self):
        """check_type should accept any of multiple allowed types."""
        pfield = _PField(type={int, str}, invariant=PFIELD_NO_INVARIANT, initial=PFIELD_NO_INITIAL,
                        mandatory=False, factory=PFIELD_NO_FACTORY, serializer=PFIELD_NO_SERIALIZER)

        check_type(type('TestClass', (), {}), pfield, 'field_name', 42)
        check_type(type('TestClass', (), {}), pfield, 'field_name', "string_value")


class TestIsTypeCls:
    """Tests for the is_type_cls function."""

    def test_is_type_cls_returns_true_for_set(self):
        """is_type_cls should return True when field_type is a set."""
        result = is_type_cls(int, {int, str})

        assert result is True

    def test_is_type_cls_returns_true_for_matching_type(self):
        """is_type_cls should return True when field type matches."""
        result = is_type_cls(int, (int,))

        assert result is True

    def test_is_type_cls_returns_false_for_empty_tuple(self):
        """is_type_cls should return False for empty tuple."""
        result = is_type_cls(int, ())

        assert result is False

    def test_is_type_cls_returns_false_for_non_matching_type(self):
        """is_type_cls should return False when field type doesn't match."""
        result = is_type_cls(int, (str,))

        assert result is False

    def test_is_type_cls_with_subclass(self):
        """is_type_cls should recognize subclasses."""
        class MyInt(int):
            pass

        result = is_type_cls(int, (MyInt,))

        assert result is True


class TestIsFieldIgnoreExtraComplaint:
    """Tests for the is_field_ignore_extra_complaint function."""

    def test_is_field_ignore_extra_complaint_false_when_ignore_extra_false(self):
        """is_field_ignore_extra_complaint should return False when ignore_extra is False."""
        pfield = _PField(type={int}, invariant=PFIELD_NO_INVARIANT, initial=PFIELD_NO_INITIAL,
                        mandatory=False, factory=PFIELD_NO_FACTORY, serializer=PFIELD_NO_SERIALIZER)

        result = is_field_ignore_extra_complaint(int, pfield, False)

        assert result is False

    def test_is_field_ignore_extra_complaint_false_when_type_mismatch(self):
        """is_field_ignore_extra_complaint should return False when type doesn't match."""
        pfield = _PField(type={str}, invariant=PFIELD_NO_INVARIANT, initial=PFIELD_NO_INITIAL,
                        mandatory=False, factory=PFIELD_NO_FACTORY, serializer=PFIELD_NO_SERIALIZER)

        result = is_field_ignore_extra_complaint(int, pfield, True)

        assert result is False

    def test_is_field_ignore_extra_complaint_true_when_conditions_met(self):
        """is_field_ignore_extra_complaint should return True when all conditions are met."""
        def factory_with_ignore_extra(arg, ignore_extra=False):
            return arg

        pfield = _PField(type={int}, invariant=PFIELD_NO_INVARIANT, initial=PFIELD_NO_INITIAL,
                        mandatory=False, factory=factory_with_ignore_extra, serializer=PFIELD_NO_SERIALIZER)

        result = is_field_ignore_extra_complaint(int, pfield, True)

        assert result is True


class TestPFieldInit:
    """Tests for _PField.__init__ method."""

    def test_pfield_init_stores_all_parameters(self):
        """_PField.__init__ should store all parameters."""
        invariant_func = lambda x: (True, None)
        factory_func = lambda x: x
        serializer_func = lambda fmt, x: x

        pfield = _PField(type={int}, invariant=invariant_func, initial=42,
                        mandatory=True, factory=factory_func, serializer=serializer_func)

        assert pfield.type == {int}
        assert pfield.invariant == invariant_func
        assert pfield.initial == 42
        assert pfield.mandatory is True
        assert pfield._factory == factory_func
        assert pfield.serializer == serializer_func


class TestPFieldFactory:
    """Tests for _PField.factory property."""

    def test_pfield_factory_returns_default_factory(self):
        """_PField.factory should return default factory when set."""
        factory_func = lambda x: x * 2
        pfield = _PField(type={int}, invariant=PFIELD_NO_INVARIANT, initial=PFIELD_NO_INITIAL,
                        mandatory=False, factory=factory_func, serializer=PFIELD_NO_SERIALIZER)

        assert pfield.factory == factory_func

    def test_pfield_factory_returns_checked_type_create_when_no_factory(self):
        """_PField.factory should return CheckedType.create when no factory and single CheckedType."""
        class MockCheckedType(CheckedType):
            @classmethod
            def create(cls, source_data, _factory_fields=None, ignore_extra=False):
                return cls()

            def serialize(self, format=None):
                return {}

        pfield = _PField(type={MockCheckedType}, invariant=PFIELD_NO_INVARIANT, initial=PFIELD_NO_INITIAL,
                        mandatory=False, factory=PFIELD_NO_FACTORY, serializer=PFIELD_NO_SERIALIZER)

        assert pfield.factory == MockCheckedType.create


class TestField:
    """Tests for the field function."""

    def test_field_with_single_type(self):
        """field should accept a single type."""
        f = field(type=int)

        assert isinstance(f, _PField)
        assert int in f.type

    def test_field_with_multiple_types_as_list(self):
        """field should accept multiple types as list."""
        f = field(type=[int, str])

        assert int in f.type
        assert str in f.type

    def test_field_with_multiple_types_as_tuple(self):
        """field should accept multiple types as tuple."""
        f = field(type=(int, str))

        assert int in f.type
        assert str in f.type

    def test_field_with_multiple_types_as_set(self):
        """field should accept multiple types as set."""
        f = field(type={int, str})

        assert int in f.type
        assert str in f.type

    def test_field_with_invariant(self):
        """field should accept and wrap invariant function."""
        invariant = lambda x: (x > 0, "Must be positive")
        f = field(type=int, invariant=invariant)

        assert f.invariant is not None

    def test_field_with_initial(self):
        """field should accept initial value."""
        f = field(type=int, initial=42)

        assert f.initial == 42

    def test_field_with_mandatory(self):
        """field should accept mandatory parameter."""
        f = field(type=int, mandatory=True)

        assert f.mandatory is True

    def test_field_with_factory(self):
        """field should accept factory function."""
        factory = lambda x: int(x)
        f = field(type=int, factory=factory)

        assert f._factory == factory

    def test_field_with_serializer(self):
        """field should accept serializer function."""
        serializer = lambda fmt, x: str(x)
        f = field(type=int, serializer=serializer)

        assert f.serializer == serializer


class TestCheckFieldParameters:
    """Tests for the _check_field_parameters function."""

    def test_check_field_parameters_passes_for_valid_field(self):
        """_check_field_parameters should not raise for valid field."""
        pfield = _PField(type={int}, invariant=PFIELD_NO_INVARIANT, initial=PFIELD_NO_INITIAL,
                        mandatory=False, factory=PFIELD_NO_FACTORY, serializer=PFIELD_NO_SERIALIZER)

        _check_field_parameters(pfield)

    def test_check_field_parameters_raises_for_non_type(self):
        """_check_field_parameters should raise for non-type in type parameter."""
        pfield = _PField(type={42}, invariant=PFIELD_NO_INVARIANT, initial=PFIELD_NO_INITIAL,
                        mandatory=False, factory=PFIELD_NO_FACTORY, serializer=PFIELD_NO_SERIALIZER)

        with pytest.raises(TypeError):
            _check_field_parameters(pfield)

    def test_check_field_parameters_accepts_string_type(self):
        """_check_field_parameters should accept string as type."""
        pfield = _PField(type={'builtins.int'}, invariant=PFIELD_NO_INVARIANT, initial=PFIELD_NO_INITIAL,
                        mandatory=False, factory=PFIELD_NO_FACTORY, serializer=PFIELD_NO_SERIALIZER)

        _check_field_parameters(pfield)

    def test_check_field_parameters_raises_for_invalid_initial(self):
        """_check_field_parameters should raise for initial value of wrong type."""
        pfield = _PField(type={int}, invariant=PFIELD_NO_INVARIANT, initial="wrong",
                        mandatory=False, factory=PFIELD_NO_FACTORY, serializer=PFIELD_NO_SERIALIZER)

        with pytest.raises(TypeError):
            _check_field_parameters(pfield)

    def test_check_field_parameters_accepts_callable_initial(self):
        """_check_field_parameters should accept callable initial value."""
        pfield = _PField(type={int}, invariant=PFIELD_NO_INVARIANT, initial=lambda: 42,
                        mandatory=False, factory=PFIELD_NO_FACTORY, serializer=PFIELD_NO_SERIALIZER)

        _check_field_parameters(pfield)

    def test_check_field_parameters_raises_for_non_callable_invariant(self):
        """_check_field_parameters should raise for non-callable invariant."""
        pfield = _PField(type={int}, invariant="not_callable", initial=PFIELD_NO_INITIAL,
                        mandatory=False, factory=PFIELD_NO_FACTORY, serializer=PFIELD_NO_SERIALIZER)

        with pytest.raises(TypeError):
            _check_field_parameters(pfield)

    def test_check_field_parameters_raises_for_non_callable_factory(self):
        """_check_field_parameters should raise for non-callable factory."""
        pfield = _PField(type={int}, invariant=PFIELD_NO_INVARIANT, initial=PFIELD_NO_INITIAL,
                        mandatory=False, factory="not_callable", serializer=PFIELD_NO_SERIALIZER)

        with pytest.raises(TypeError):
            _check_field_parameters(pfield)

    def test_check_field_parameters_raises_for_non_callable_serializer(self):
        """_check_field_parameters should raise for non-callable serializer."""
        pfield = _PField(type={int}, invariant=PFIELD_NO_INVARIANT, initial=PFIELD_NO_INITIAL,
                        mandatory=False, factory=PFIELD_NO_FACTORY, serializer="not_callable")

        with pytest.raises(TypeError):
            _check_field_parameters(pfield)


class TestPTypeErrorInit:
    """Tests for PTypeError.__init__ method."""

    def test_ptypeerror_stores_attributes(self):
        """PTypeError.__init__ should store all attributes."""
        source_class = type('TestClass', (), {})
        expected_types = (int, str)
        actual_type = bool

        error = PTypeError(source_class, 'field_name', expected_types, actual_type, "message")

        assert error.source_class == source_class
        assert error.field == 'field_name'
        assert error.expected_types == expected_types
        assert error.actual_type == actual_type


class TestRestoreSeqFieldPickle:
    """Tests for _restore_seq_field_pickle function."""

    def test_restore_seq_field_pickle_restores_vector_field(self):
        """_restore_seq_field_pickle should restore CheckedPVector field."""
        seq_type = _make_seq_field_type(CheckedPVector, int, PFIELD_NO_INVARIANT)
        data = [1, 2, 3]

        result = _restore_seq_field_pickle(CheckedPVector, int, data)

        assert isinstance(result, seq_type)

    def test_restore_seq_field_pickle_restores_set_field(self):
        """_restore_seq_field_pickle should restore CheckedPSet field."""
        seq_type = _make_seq_field_type(CheckedPSet, int, PFIELD_NO_INVARIANT)
        data = [1, 2, 3]

        result = _restore_seq_field_pickle(CheckedPSet, int, data)

        assert isinstance(result, seq_type)


class TestTypesToNames:
    """Tests for _types_to_names function."""

    def test_types_to_names_single_type(self):
        """_types_to_names should convert single type to name."""
        result = _types_to_names((int,))

        assert result == "Int"

    def test_types_to_names_multiple_types(self):
        """_types_to_names should convert multiple types to names."""
        result = _types_to_names((int, str))

        assert "Int" in result and "Str" in result

    def test_types_to_names_with_string_type(self):
        """_types_to_names should handle string types."""
        result = _types_to_names(("builtins.int",))

        assert result == "Int"


class TestMakeSeqFieldType:
    """Tests for _make_seq_field_type function."""

    def test_make_seq_field_type_creates_new_type(self):
        """_make_seq_field_type should create new checked type."""
        result = _make_seq_field_type(CheckedPVector, int, PFIELD_NO_INVARIANT)

        assert issubclass(result, CheckedPVector)

    def test_make_seq_field_type_caches_type(self):
        """_make_seq_field_type should cache created types."""
        result1 = _make_seq_field_type(CheckedPVector, int, PFIELD_NO_INVARIANT)
        result2 = _make_seq_field_type(CheckedPVector, int, PFIELD_NO_INVARIANT)

        assert result1 is result2

    def test_make_seq_field_type_reduce_method(self):
        """_make_seq_field_type should create type with working __reduce__."""
        seq_type = _make_seq_field_type(CheckedPVector, int, PFIELD_NO_INVARIANT)
        instance = seq_type.create([1, 2, 3])

        reduce_result = instance.__reduce__()

        assert reduce_result[0] == _restore_seq_field_pickle


class TestSequenceField:
    """Tests for _sequence_field function."""

    def test_sequence_field_vector_non_optional(self):
        """_sequence_field should create non-optional vector field."""
        result = _sequence_field(CheckedPVector, int, False, ())

        assert isinstance(result, _PField)

    def test_sequence_field_vector_optional(self):
        """_sequence_field should create optional vector field."""
        result = _sequence_field(CheckedPVector, int, True, ())

        assert isinstance(result, _PField)

    def test_sequence_field_set_non_optional(self):
        """_sequence_field should create non-optional set field."""
        result = _sequence_field(CheckedPSet, int, False, ())

        assert isinstance(result, _PField)

    def test_sequence_field_with_initial(self):
        """_sequence_field should apply initial value."""
        initial_data = [1, 2, 3]
        result = _sequence_field(CheckedPVector, int, False, initial_data)

        assert result.initial is not None


class TestPsetField:
    """Tests for pset_field function."""

    def test_pset_field_creates_field(self):
        """pset_field should create a field."""
        result = pset_field(int)

        assert isinstance(result, _PField)

    def test_pset_field_optional(self):
        """pset_field should support optional parameter."""
        result = pset_field(int, optional=True)

        assert isinstance(result, _PField)

    def test_pset_field_with_initial(self):
        """pset_field should support initial parameter."""
        result = pset_field(int, initial=[1, 2, 3])

        assert result.initial is not None


class TestPvectorField:
    """Tests for pvector_field function."""

    def test_pvector_field_creates_field(self):
        """pvector_field should create a field."""
        result = pvector_field(int)

        assert isinstance(result, _PField)

    def test_pvector_field_optional(self):
        """pvector_field should support optional parameter."""
        result = pvector_field(int, optional=True)

        assert isinstance(result, _PField)

    def test_pvector_field_with_initial(self):
        """pvector_field should support initial parameter."""
        result = pvector_field(int, initial=[1, 2, 3])

        assert result.initial is not None


class TestRestorePmapFieldPickle:
    """Tests for _restore_pmap_field_pickle function."""

    def test_restore_pmap_field_pickle_restores_map_field(self):
        """_restore_pmap_field_pickle should restore CheckedPMap field."""
        map_type = _make_pmap_field_type(str, int)
        data = {'key': 1}

        result = _restore_pmap_field_pickle(str, int, data)

        assert isinstance(result, map_type)


class TestMakePmapFieldType:
    """Tests for _make_pmap_field_type function."""

    def test_make_pmap_field_type_creates_new_type(self):
        """_make_pmap_field_type should create new CheckedPMap type."""
        result = _make_pmap_field_type(str, int)

        assert issubclass(result, CheckedPMap)

    def test_make_pmap_field_type_caches_type(self):
        """_make_pmap_field_type should cache created types."""
        result1 = _make_pmap_field_type(str, int)
        result2 = _make_pmap_field_type(str, int)

        assert result1 is result2

    def test_make_pmap_field_type_reduce_method(self):
        """_make_pmap_field_type should create type with working __reduce__."""
        map_type = _make_pmap_field_type(str, int)
        instance = map_type.create({'key': 1})

        reduce_result = instance.__reduce__()

        assert reduce_result[0] == _restore_pmap_field_pickle


class TestPmapField:
    """Tests for pmap_field function."""

    def test_pmap_field_creates_field(self):
        """pmap_field should create a field."""
        result = pmap_field(str, int)

        assert isinstance(result, _PField)

    def test_pmap_field_optional(self):
        """pmap_field should support optional parameter."""
        result = pmap_field(str, int, optional=True)

        assert isinstance(result, _PField)

    def test_pmap_field_with_invariant(self):
        """pmap_field should support invariant parameter."""
        invariant = lambda x: (True, None)
        result = pmap_field(str, int, invariant=invariant)

        assert isinstance(result, _PField)
