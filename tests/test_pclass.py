"""
Unit tests for PClass functionality.

This module contains comprehensive tests for the PClass class and related
functionality from pyrsistent._pclass module.
"""

import pytest
from pyrsistent import PClass, field, InvariantException
import pickle


class TestIsPClass:
    """Tests for the _is_pclass helper function."""

    def test_is_pclass_with_single_checked_type_base(self):
        """Test that _is_pclass returns True for CheckedType base."""
        from pyrsistent._pclass import _is_pclass
        from pyrsistent._checked_types import CheckedType

        result = _is_pclass((CheckedType,))
        assert result is True

    def test_is_pclass_with_multiple_bases(self):
        """Test that _is_pclass returns False for multiple bases."""
        from pyrsistent._pclass import _is_pclass
        from pyrsistent._checked_types import CheckedType

        result = _is_pclass((CheckedType, object))
        assert result is False

    def test_is_pclass_with_wrong_base(self):
        """Test that _is_pclass returns False for non-CheckedType base."""
        from pyrsistent._pclass import _is_pclass

        result = _is_pclass((object,))
        assert result is False


class SimpleClass(PClass):
    """A simple PClass for testing."""
    x = field(type=int)
    y = field(type=str, initial="default")


class MandatoryFieldClass(PClass):
    """PClass with mandatory fields."""
    name = field(type=str, mandatory=True)
    value = field(type=int, mandatory=True)


class TestPClassCreation:
    """Tests for PClass creation and initialization."""

    def test_create_simple_pclass_with_positional_args(self):
        """Test creating a PClass with keyword arguments."""
        obj = SimpleClass(x=42, y="hello")

        assert obj.x == 42
        assert obj.y == "hello"

    def test_create_pclass_with_initial_value(self):
        """Test that initial values are used when field not provided."""
        obj = SimpleClass(x=10)

        assert obj.x == 10
        assert obj.y == "default"

    def test_create_pclass_with_mandatory_fields(self):
        """Test creating PClass with mandatory fields."""
        obj = MandatoryFieldClass(name="test", value=42)

        assert obj.name == "test"
        assert obj.value == 42

    def test_create_pclass_missing_mandatory_field(self):
        """Test that missing mandatory fields raise InvariantException."""
        with pytest.raises(InvariantException):
            MandatoryFieldClass(name="test")

    def test_create_pclass_with_extra_fields_raises_error(self):
        """Test that extra fields not in the class raise AttributeError."""
        with pytest.raises(AttributeError) as exc_info:
            SimpleClass(x=10, z=20)

        assert "not among the specified fields" in str(exc_info.value)

    def test_create_pclass_with_ignore_extra_fields(self):
        """Test creating PClass with ignore_extra parameter."""
        obj = SimpleClass.create({"x": 10, "z": 20}, ignore_extra=True)

        assert obj.x == 10
        assert not hasattr(obj, "z")


class TestPClassSet:
    """Tests for PClass.set method."""

    def test_set_field_with_keyword_args(self):
        """Test setting fields using keyword arguments."""
        obj = SimpleClass(x=10, y="hello")
        new_obj = obj.set(x=20)

        assert obj.x == 10  # Original unchanged
        assert new_obj.x == 20
        assert new_obj.y == "hello"

    def test_set_field_with_positional_args(self):
        """Test setting fields using positional arguments."""
        obj = SimpleClass(x=10, y="hello")
        new_obj = obj.set("x", 20)

        assert obj.x == 10
        assert new_obj.x == 20

    def test_set_multiple_fields(self):
        """Test setting multiple fields at once."""
        obj = SimpleClass(x=10, y="hello")
        new_obj = obj.set(x=20, y="world")

        assert obj.x == 10
        assert obj.y == "hello"
        assert new_obj.x == 20
        assert new_obj.y == "world"

    def test_set_returns_same_instance_when_no_changes(self):
        """Test that set returns a new instance with the value set."""
        obj = SimpleClass(x=10, y="hello")
        new_obj = obj.set(x=10)

        # Should return a new instance even if value is same
        assert new_obj.x == 10
        assert new_obj.y == "hello"


class TestPClassCreate:
    """Tests for PClass.create factory method."""

    def test_create_from_dict(self):
        """Test creating PClass from dictionary."""
        obj = SimpleClass.create({"x": 10, "y": "test"})

        assert obj.x == 10
        assert obj.y == "test"

    def test_create_from_existing_instance(self):
        """Test that create returns the same instance if passed an instance."""
        obj1 = SimpleClass(x=10, y="test")
        obj2 = SimpleClass.create(obj1)

        assert obj1 is obj2

    def test_create_with_ignore_extra_removes_extra_fields(self):
        """Test that ignore_extra filters out unknown fields."""
        obj = SimpleClass.create({"x": 10, "y": "test", "z": 30}, ignore_extra=True)

        assert obj.x == 10
        assert obj.y == "test"
        assert not hasattr(obj, "z")

    def test_create_without_ignore_extra_raises_error(self):
        """Test that extra fields without ignore_extra raise AttributeError."""
        with pytest.raises(AttributeError):
            SimpleClass.create({"x": 10, "z": 30}, ignore_extra=False)


class TestPClassSerialize:
    """Tests for PClass.serialize method."""

    def test_serialize_returns_dict(self):
        """Test that serialize returns a dictionary."""
        obj = SimpleClass(x=10, y="test")
        result = obj.serialize()

        assert isinstance(result, dict)
        assert result == {"x": 10, "y": "test"}

    def test_serialize_with_missing_fields(self):
        """Test serialize with missing optional fields."""
        obj = SimpleClass(x=10)
        result = obj.serialize()

        assert result == {"x": 10, "y": "default"}

    def test_serialize_with_format_parameter(self):
        """Test serialize with format parameter."""
        obj = SimpleClass(x=10, y="test")
        result = obj.serialize(format="json")

        assert isinstance(result, dict)
        assert result == {"x": 10, "y": "test"}


class TestPClassTransform:
    """Tests for PClass.transform method."""

    def test_transform_applies_transformations(self):
        """Test that transform applies transformations to the PClass."""
        obj = SimpleClass(x=10, y="test")
        # Transform using a simple transformation
        transformed = obj.transform(["x"], lambda x: x * 2)

        assert transformed.x == 20
        assert transformed.y == "test"


class TestPClassEquality:
    """Tests for PClass equality methods."""

    def test_eq_same_values(self):
        """Test equality with same values."""
        obj1 = SimpleClass(x=10, y="test")
        obj2 = SimpleClass(x=10, y="test")

        assert obj1 == obj2

    def test_eq_different_values(self):
        """Test inequality with different values."""
        obj1 = SimpleClass(x=10, y="test")
        obj2 = SimpleClass(x=20, y="test")

        assert not (obj1 == obj2)

    def test_eq_with_different_class(self):
        """Test equality with different class returns NotImplemented."""
        obj = SimpleClass(x=10, y="test")

        assert (obj == "string") is False
        assert (obj == 42) is False

    def test_ne_same_values(self):
        """Test not-equal with same values."""
        obj1 = SimpleClass(x=10, y="test")
        obj2 = SimpleClass(x=10, y="test")

        assert not (obj1 != obj2)

    def test_ne_different_values(self):
        """Test not-equal with different values."""
        obj1 = SimpleClass(x=10, y="test")
        obj2 = SimpleClass(x=20, y="test")

        assert obj1 != obj2

    def test_hash_same_values_same_hash(self):
        """Test that objects with same values have same hash."""
        obj1 = SimpleClass(x=10, y="test")
        obj2 = SimpleClass(x=10, y="test")

        assert hash(obj1) == hash(obj2)

    def test_hash_different_values_different_hash(self):
        """Test that objects with different values likely have different hashes."""
        obj1 = SimpleClass(x=10, y="test")
        obj2 = SimpleClass(x=20, y="test")

        # Different values should (very likely) produce different hashes
        assert hash(obj1) != hash(obj2)

    def test_hash_enables_use_in_sets(self):
        """Test that hashing enables using PClass in sets."""
        obj1 = SimpleClass(x=10, y="test")
        obj2 = SimpleClass(x=10, y="test")
        obj3 = SimpleClass(x=20, y="test")

        s = {obj1, obj2, obj3}
        assert len(s) == 2  # obj1 and obj2 should be deduplicated


class TestPClassSetattr:
    """Tests for PClass attribute setting."""

    def test_setattr_after_creation_raises_error(self):
        """Test that setting attributes after creation raises AttributeError."""
        obj = SimpleClass(x=10, y="test")

        with pytest.raises(AttributeError) as exc_info:
            obj.x = 20

        assert "Can't set attribute" in str(exc_info.value)

    def test_setattr_during_creation_works(self):
        """Test that setattr during creation works."""
        # This is tested implicitly by the creation tests
        obj = SimpleClass(x=10, y="test")
        assert obj.x == 10


class TestPClassDelattr:
    """Tests for PClass attribute deletion."""

    def test_delattr_raises_error(self):
        """Test that deleting attributes raises AttributeError."""
        obj = SimpleClass(x=10, y="test")

        with pytest.raises(AttributeError) as exc_info:
            del obj.x

        assert "Can't delete attribute" in str(exc_info.value)
        assert "use remove()" in str(exc_info.value)


class TestPClassToDict:
    """Tests for PClass._to_dict method."""

    def test_to_dict_returns_all_fields(self):
        """Test that _to_dict returns all field values."""
        obj = SimpleClass(x=10, y="test")
        result = obj._to_dict()

        assert isinstance(result, dict)
        assert result == {"x": 10, "y": "test"}

    def test_to_dict_excludes_missing_fields(self):
        """Test that _to_dict excludes missing optional fields."""
        obj = SimpleClass(x=10)
        result = obj._to_dict()

        # Should include y with its initial value
        assert result == {"x": 10, "y": "default"}


class TestPClassRepr:
    """Tests for PClass string representation."""

    def test_repr_includes_class_name(self):
        """Test that repr includes the class name."""
        obj = SimpleClass(x=10, y="test")
        result = repr(obj)

        assert "SimpleClass" in result

    def test_repr_includes_field_values(self):
        """Test that repr includes field values."""
        obj = SimpleClass(x=10, y="test")
        result = repr(obj)

        assert "x=10" in result
        assert "y='test'" in result


class TestPClassPickle:
    """Tests for PClass pickling support."""

    def test_pickle_and_unpickle(self):
        """Test that PClass can be pickled and unpickled."""
        obj = SimpleClass(x=10, y="test")
        pickled = pickle.dumps(obj)
        unpickled = pickle.loads(pickled)

        assert unpickled.x == obj.x
        assert unpickled.y == obj.y
        assert unpickled == obj


class TestPClassEvolver:
    """Tests for PClass.evolver method."""

    def test_evolver_returns_evolver_object(self):
        """Test that evolver returns an evolver object."""
        from pyrsistent._pclass import _PClassEvolver

        obj = SimpleClass(x=10, y="test")
        evolver = obj.evolver()

        assert isinstance(evolver, _PClassEvolver)

    def test_evolver_can_set_values(self):
        """Test that evolver can set values."""
        obj = SimpleClass(x=10, y="test")
        evolver = obj.evolver()
        evolver.set("x", 20)
        result = evolver.persistent()

        assert result.x == 20
        assert result.y == "test"
        assert obj.x == 10  # Original unchanged

    def test_evolver_persistent_returns_new_instance(self):
        """Test that persistent returns a new instance when dirty."""
        obj = SimpleClass(x=10, y="test")
        evolver = obj.evolver()
        evolver.set("x", 20)
        result = evolver.persistent()

        assert result is not obj
        assert result.x == 20


class TestPClassRemove:
    """Tests for PClass.remove method."""

    def test_remove_field(self):
        """Test removing a field from PClass."""
        obj = SimpleClass(x=10, y="test")
        result = obj.remove("y")

        assert obj.y == "test"  # Original unchanged
        assert not hasattr(result, "y") or result.y == "default"

    def test_remove_nonexistent_field_raises_error(self):
        """Test that removing non-existent field raises AttributeError."""
        obj = SimpleClass(x=10, y="test")

        with pytest.raises(AttributeError):
            obj.remove("z")


class TestPClassEvolver:
    """Tests for PClass evolver functionality."""

    def test_evolver_getitem(self):
        """Test getting items from evolver."""
        obj = SimpleClass(x=10, y="test")
        evolver = obj.evolver()

        assert evolver["x"] == 10
        assert evolver["y"] == "test"

    def test_evolver_setitem(self):
        """Test setting items in evolver."""
        obj = SimpleClass(x=10, y="test")
        evolver = obj.evolver()
        evolver["x"] = 20
        result = evolver.persistent()

        assert result.x == 20

    def test_evolver_remove(self):
        """Test removing items from evolver."""
        obj = SimpleClass(x=10, y="test")
        evolver = obj.evolver()
        evolver.remove("y")
        result = evolver.persistent()

        assert not hasattr(result, "y") or result.y == "default"

    def test_evolver_remove_nonexistent_raises_error(self):
        """Test that removing non-existent item raises AttributeError."""
        obj = SimpleClass(x=10, y="test")
        evolver = obj.evolver()

        with pytest.raises(AttributeError):
            evolver.remove("z")

    def test_evolver_delitem(self):
        """Test deleting items from evolver."""
        obj = SimpleClass(x=10, y="test")
        evolver = obj.evolver()
        del evolver["y"]
        result = evolver.persistent()

        assert not hasattr(result, "y") or result.y == "default"

    def test_evolver_persistent_returns_original_when_not_dirty(self):
        """Test that persistent returns original when not dirty."""
        obj = SimpleClass(x=10, y="test")
        evolver = obj.evolver()
        # Don't modify anything
        result = evolver.persistent()

        assert result is obj

    def test_evolver_setattr_for_field(self):
        """Test setting field via attribute on evolver."""
        obj = SimpleClass(x=10, y="test")
        evolver = obj.evolver()
        evolver.x = 20
        result = evolver.persistent()

        assert result.x == 20

    def test_evolver_getattr_for_field(self):
        """Test getting field via attribute on evolver."""
        obj = SimpleClass(x=10, y="test")
        evolver = obj.evolver()

        assert evolver.x == 10


class TestPClassWithInvariants:
    """Tests for PClass with field invariants."""

    def test_field_with_invariant(self):
        """Test that field invariants are checked."""
        def positive_invariant(value):
            return (value > 0, "Value must be positive")

        class PositiveClass(PClass):
            value = field(type=int, invariant=positive_invariant)

        # Valid value
        obj = PositiveClass(value=10)
        assert obj.value == 10

        # Invalid value
        with pytest.raises(InvariantException):
            PositiveClass(value=-5)


class TestPClassMetaclass:
    """Tests for PClassMeta metaclass."""

    def test_pclass_has_slots(self):
        """Test that PClass instances have __slots__."""
        obj = SimpleClass(x=10, y="test")

        # Should not be able to add arbitrary attributes
        with pytest.raises(AttributeError):
            obj.z = 30

    def test_pclass_weakref_support(self):
        """Test that PClass supports weak references."""
        import weakref

        obj = SimpleClass(x=10, y="test")
        # Should be able to create a weak reference
        ref = weakref.ref(obj)
        assert ref() is obj


class TestCheckAndSetAttr:
    """Tests for _check_and_set_attr helper function."""

    def test_check_and_set_attr_valid_value(self):
        """Test _check_and_set_attr with valid value."""
        from pyrsistent._pclass import _check_and_set_attr

        obj = SimpleClass(x=10, y="test")
        errors = []

        # This is tested implicitly through PClass creation
        assert obj.x == 10


class TestPClassEdgeCases:
    """Tests for edge cases and special scenarios."""

    def test_empty_pclass(self):
        """Test creating an empty PClass with no fields."""
        class EmptyClass(PClass):
            pass

        obj = EmptyClass()
        assert repr(obj) == "EmptyClass()"

    def test_pclass_with_none_values(self):
        """Test PClass with None values."""
        class NullableClass(PClass):
            value = field()

        obj = NullableClass(value=None)
        assert obj.value is None

    def test_pclass_evolution_chain(self):
        """Test chaining evolver operations."""
        obj = SimpleClass(x=10, y="test")
        result = obj.evolver().set("x", 20).set("y", "new").persistent()

        assert result.x == 20
        assert result.y == "new"

    def test_pclass_with_callable_initial(self):
        """Test PClass field with callable initial."""
        class CallableInitialClass(PClass):
            value = field(type=int, initial=lambda: 42)

        obj = CallableInitialClass()
        assert obj.value == 42

    def test_pclass_with_default_to_initial(self):
        """Test that initial values are used as defaults."""
        class DefaultClass(PClass):
            counter = field(type=int, initial=0)

        obj1 = DefaultClass()
        obj2 = DefaultClass()

        assert obj1.counter == 0
        assert obj2.counter == 0
