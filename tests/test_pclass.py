"""Tests for pyrsistent._pclass module."""
import pickle
import pytest

from pyrsistent import PClass, field, InvariantException


# Test helper classes

class SimpleClass(PClass):
    """A simple PClass with a single field."""
    x = field()


class TypedClass(PClass):
    """A PClass with typed fields."""
    name = field(type=str)
    value = field(type=int)


class MandatoryClass(PClass):
    """A PClass with mandatory and optional fields."""
    required = field(mandatory=True)
    optional = field(initial="default")


class InvariantClass(PClass):
    """A PClass with field invariant."""
    value = field(invariant=lambda x: (x > 0, "must be positive"))


class GlobalInvariantClass(PClass):
    """A PClass with global invariant."""
    x = field()
    y = field()

    __invariant__ = lambda self: (self.x < self.y, "x must be less than y")


class SerializerClass(PClass):
    """A PClass with custom serializer."""
    value = field(serializer=lambda fmt, val: val * 2 if fmt == "double" else val)


class FactoryClass(PClass):
    """A PClass with factory function."""
    value = field(factory=lambda x: x.upper() if isinstance(x, str) else x)


class NestedClass(PClass):
    """A PClass with nested PClass field."""
    inner = field(type=SimpleClass)


# Tests for _is_pclass

def test_is_pclass_true_for_direct_subclass():
    """Test that _is_pclass returns True for direct CheckedType subclass."""
    from pyrsistent._pclass import _is_pclass
    from pyrsistent._checked_types import CheckedType
    assert _is_pclass((CheckedType,)) is True


def test_is_pclass_false_for_other_bases():
    """Test that _is_pclass returns False for other base classes."""
    from pyrsistent._pclass import _is_pclass
    assert _is_pclass((object,)) is False
    assert _is_pclass((object, type)) is False


# Tests for PClassMeta.__new__

def test_pclass_meta_creates_slots():
    """Test that PClassMeta creates proper __slots__."""
    assert hasattr(SimpleClass, '__slots__')
    assert 'x' in SimpleClass.__slots__
    assert '_pclass_frozen' in SimpleClass.__slots__


def test_pclass_meta_sets_fields():
    """Test that PClassMeta sets _pclass_fields."""
    assert hasattr(SimpleClass, '_pclass_fields')
    assert 'x' in SimpleClass._pclass_fields


def test_pclass_meta_stores_invariants():
    """Test that PClassMeta stores invariants."""
    assert hasattr(GlobalInvariantClass, '_pclass_invariants')
    assert len(GlobalInvariantClass._pclass_invariants) > 0


def test_pclass_meta_weakref_on_top_level():
    """Test that __weakref__ is added to top-level PClass (CheckedType subclass)."""
    # __weakref__ is added to PClass itself (direct CheckedType subclass),
    # not to user-defined subclasses of PClass
    assert '__weakref__' in PClass.__slots__


# Tests for PClass.__new__

def test_pclass_new_creates_instance():
    """Test basic PClass instance creation."""
    obj = SimpleClass(x=1)
    assert obj.x == 1


def test_pclass_new_with_multiple_fields():
    """Test PClass creation with multiple fields."""
    obj = TypedClass(name="test", value=42)
    assert obj.name == "test"
    assert obj.value == 42


def test_pclass_new_with_initial_value():
    """Test PClass creation uses initial value for optional fields."""
    obj = MandatoryClass(required="value")
    assert obj.required == "value"
    assert obj.optional == "default"


def test_pclass_new_missing_mandatory_field_raises():
    """Test that missing mandatory field raises InvariantException."""
    with pytest.raises(InvariantException) as exc_info:
        MandatoryClass()
    assert "MandatoryClass.required" in exc_info.value.missing_fields


def test_pclass_new_invalid_type_raises():
    """Test that invalid field type raises TypeError."""
    from pyrsistent._field_common import PTypeError
    with pytest.raises(PTypeError):
        TypedClass(name=123, value="not an int")


def test_pclass_new_extra_kwargs_raises():
    """Test that extra kwargs raises AttributeError."""
    with pytest.raises(AttributeError) as exc_info:
        SimpleClass(x=1, y=2)
    assert "y" in str(exc_info.value)


def test_pclass_new_field_invariant_failure():
    """Test that field invariant failure raises InvariantException."""
    with pytest.raises(InvariantException) as exc_info:
        InvariantClass(value=-1)
    assert "must be positive" in str(exc_info.value.invariant_errors)


def test_pclass_new_global_invariant_failure():
    """Test that global invariant failure raises InvariantException."""
    with pytest.raises(InvariantException):
        GlobalInvariantClass(x=10, y=5)


def test_pclass_new_with_factory():
    """Test PClass creation with factory function."""
    obj = FactoryClass(value="hello")
    assert obj.value == "HELLO"


def test_pclass_new_is_frozen():
    """Test that created PClass instance is frozen."""
    obj = SimpleClass(x=1)
    assert obj._pclass_frozen is True


# Tests for PClass.set

def test_pclass_set_returns_new_instance():
    """Test that set returns a new instance."""
    obj1 = SimpleClass(x=1)
    obj2 = obj1.set(x=2)
    assert obj1 is not obj2
    assert obj1.x == 1
    assert obj2.x == 2


def test_pclass_set_with_positional_args():
    """Test set with positional field name and value."""
    obj1 = SimpleClass(x=1)
    obj2 = obj1.set('x', 3)
    assert obj2.x == 3


def test_pclass_set_preserves_other_fields():
    """Test that set preserves other fields."""
    obj1 = TypedClass(name="test", value=1)
    obj2 = obj1.set(value=2)
    assert obj2.name == "test"
    assert obj2.value == 2


# Tests for PClass.create

def test_pclass_create_from_dict():
    """Test create method from dictionary."""
    obj = SimpleClass.create({"x": 42})
    assert obj.x == 42


def test_pclass_create_returns_same_instance():
    """Test that create returns same instance if already correct type."""
    obj1 = SimpleClass(x=1)
    obj2 = SimpleClass.create(obj1)
    assert obj1 is obj2


def test_pclass_create_ignore_extra():
    """Test create with ignore_extra=True."""
    obj = SimpleClass.create({"x": 1, "y": 2}, ignore_extra=True)
    assert obj.x == 1
    assert not hasattr(obj, 'y')


# Tests for PClass.serialize

def test_pclass_serialize_returns_dict():
    """Test that serialize returns a dictionary."""
    obj = SimpleClass(x=1)
    result = obj.serialize()
    assert result == {"x": 1}


def test_pclass_serialize_multiple_fields():
    """Test serialize with multiple fields."""
    obj = TypedClass(name="test", value=42)
    result = obj.serialize()
    assert result == {"name": "test", "value": 42}


def test_pclass_serialize_with_custom_serializer():
    """Test serialize with custom serializer."""
    obj = SerializerClass(value=5)
    result = obj.serialize(format="double")
    assert result == {"value": 10}


def test_pclass_serialize_with_optional_missing():
    """Test serialize doesn't include unset optional fields."""
    class OptionalFieldClass(PClass):
        required = field(mandatory=True)
        optional = field()

    obj = OptionalFieldClass(required="value")
    result = obj.serialize()
    assert "optional" not in result


# Tests for PClass.transform

def test_pclass_transform_basic():
    """Test basic transform operation."""
    obj = SimpleClass(x=1)
    result = obj.transform(['x'], lambda v: v + 1)
    assert result.x == 2


def test_pclass_transform_nested():
    """Test transform on nested PClass."""
    inner = SimpleClass(x=1)
    outer = NestedClass(inner=inner)
    result = outer.transform(['inner', 'x'], lambda v: v + 10)
    assert result.inner.x == 11


# Tests for PClass.__eq__

def test_pclass_eq_same_values():
    """Test equality for instances with same values."""
    obj1 = SimpleClass(x=1)
    obj2 = SimpleClass(x=1)
    assert obj1 == obj2


def test_pclass_eq_different_values():
    """Test inequality for instances with different values."""
    obj1 = SimpleClass(x=1)
    obj2 = SimpleClass(x=2)
    assert not (obj1 == obj2)


def test_pclass_eq_different_types():
    """Test equality returns NotImplemented for different types."""
    obj = SimpleClass(x=1)
    result = obj.__eq__("not a pclass")
    assert result is NotImplemented


def test_pclass_eq_different_pclass_types():
    """Test inequality for different PClass types."""
    class AnotherClass(PClass):
        x = field()

    obj1 = SimpleClass(x=1)
    obj2 = AnotherClass(x=1)
    result = obj1.__eq__(obj2)
    assert result is NotImplemented


# Tests for PClass.__ne__

def test_pclass_ne_same_values():
    """Test not-equal for instances with same values."""
    obj1 = SimpleClass(x=1)
    obj2 = SimpleClass(x=1)
    assert not (obj1 != obj2)


def test_pclass_ne_different_values():
    """Test not-equal for instances with different values."""
    obj1 = SimpleClass(x=1)
    obj2 = SimpleClass(x=2)
    assert obj1 != obj2


# Tests for PClass.__hash__

def test_pclass_hash_same_values():
    """Test that instances with same values have same hash."""
    obj1 = SimpleClass(x=1)
    obj2 = SimpleClass(x=1)
    assert hash(obj1) == hash(obj2)


def test_pclass_hash_usable_in_set():
    """Test that PClass instances can be used in sets."""
    obj1 = SimpleClass(x=1)
    obj2 = SimpleClass(x=2)
    s = {obj1, obj2}
    assert len(s) == 2


def test_pclass_hash_usable_as_dict_key():
    """Test that PClass instances can be used as dict keys."""
    obj = SimpleClass(x=1)
    d = {obj: "value"}
    assert d[obj] == "value"


# Tests for PClass.__setattr__

def test_pclass_setattr_raises_when_frozen():
    """Test that setattr raises AttributeError when frozen."""
    obj = SimpleClass(x=1)
    with pytest.raises(AttributeError) as exc_info:
        obj.x = 2
    assert "Can't set attribute" in str(exc_info.value)


# Tests for PClass.__delattr__

def test_pclass_delattr_raises():
    """Test that delattr raises AttributeError."""
    obj = SimpleClass(x=1)
    with pytest.raises(AttributeError) as exc_info:
        del obj.x
    assert "Can't delete attribute" in str(exc_info.value)
    assert "use remove()" in str(exc_info.value)


# Tests for PClass._to_dict

def test_pclass_to_dict():
    """Test _to_dict returns dictionary of field values."""
    obj = TypedClass(name="test", value=42)
    result = obj._to_dict()
    assert result == {"name": "test", "value": 42}


# Tests for PClass.__repr__

def test_pclass_repr():
    """Test __repr__ format."""
    obj = SimpleClass(x=1)
    result = repr(obj)
    assert "SimpleClass" in result
    assert "x=1" in result


def test_pclass_repr_multiple_fields():
    """Test __repr__ with multiple fields."""
    obj = TypedClass(name="test", value=42)
    result = repr(obj)
    assert "TypedClass" in result


# Tests for PClass.__reduce__

def test_pclass_reduce_pickle_roundtrip():
    """Test that PClass instances can be pickled and unpickled."""
    obj = SimpleClass(x=42)
    pickled = pickle.dumps(obj)
    unpickled = pickle.loads(pickled)
    assert unpickled == obj
    assert unpickled.x == 42


def test_pclass_reduce_pickle_complex():
    """Test pickle with multiple fields."""
    obj = TypedClass(name="test", value=42)
    pickled = pickle.dumps(obj)
    unpickled = pickle.loads(pickled)
    assert unpickled == obj


# Tests for PClass.evolver

def test_pclass_evolver_returns_evolver():
    """Test that evolver returns an evolver object."""
    obj = SimpleClass(x=1)
    evolver = obj.evolver()
    assert evolver is not None


def test_pclass_evolver_modifications():
    """Test using evolver for modifications."""
    obj = SimpleClass(x=1)
    evolver = obj.evolver()
    evolver['x'] = 2
    result = evolver.persistent()
    assert result.x == 2
    assert obj.x == 1


# Tests for PClass.remove

def test_pclass_remove_field():
    """Test removing a field with default value."""
    class RemovableClass(PClass):
        required = field(mandatory=True)
        optional = field()

    obj = RemovableClass(required="value", optional="present")
    result = obj.remove('optional')
    assert not hasattr(result, 'optional') or getattr(result, 'optional', None) is None


def test_pclass_remove_raises_for_nonexistent():
    """Test that remove raises for nonexistent field."""
    obj = SimpleClass(x=1)
    with pytest.raises(AttributeError):
        obj.remove('nonexistent')


# Tests for _PClassEvolver

def test_evolver_init():
    """Test evolver initialization."""
    obj = SimpleClass(x=1)
    evolver = obj.evolver()
    assert evolver['x'] == 1


def test_evolver_getitem():
    """Test evolver __getitem__."""
    obj = TypedClass(name="test", value=42)
    evolver = obj.evolver()
    assert evolver['name'] == "test"
    assert evolver['value'] == 42


def test_evolver_set():
    """Test evolver set method."""
    obj = SimpleClass(x=1)
    evolver = obj.evolver()
    result = evolver.set('x', 2)
    assert result is evolver  # Returns self for chaining
    assert evolver['x'] == 2


def test_evolver_setitem():
    """Test evolver __setitem__."""
    obj = SimpleClass(x=1)
    evolver = obj.evolver()
    evolver['x'] = 2
    assert evolver['x'] == 2


def test_evolver_set_same_value():
    """Test evolver set with same value doesn't mark dirty."""
    obj = SimpleClass(x=1)
    evolver = obj.evolver()
    evolver.set('x', 1)  # Same value
    result = evolver.persistent()
    assert result is obj  # Should return same object since not dirty


def test_evolver_remove():
    """Test evolver remove method."""
    class RemovableClass(PClass):
        x = field()
        y = field()

    obj = RemovableClass(x=1, y=2)
    evolver = obj.evolver()
    result = evolver.remove('y')
    assert result is evolver  # Returns self for chaining


def test_evolver_remove_raises_for_nonexistent():
    """Test evolver remove raises for nonexistent key."""
    obj = SimpleClass(x=1)
    evolver = obj.evolver()
    with pytest.raises(AttributeError):
        evolver.remove('nonexistent')


def test_evolver_delitem():
    """Test evolver __delitem__."""
    class RemovableClass(PClass):
        x = field()
        y = field()

    obj = RemovableClass(x=1, y=2)
    evolver = obj.evolver()
    del evolver['y']
    result = evolver.persistent()
    assert result.x == 1


def test_evolver_persistent_unchanged():
    """Test evolver persistent returns original if unchanged."""
    obj = SimpleClass(x=1)
    evolver = obj.evolver()
    result = evolver.persistent()
    assert result is obj


def test_evolver_persistent_changed():
    """Test evolver persistent returns new instance if changed."""
    obj = SimpleClass(x=1)
    evolver = obj.evolver()
    evolver['x'] = 2
    result = evolver.persistent()
    assert result is not obj
    assert result.x == 2


def test_evolver_setattr():
    """Test evolver __setattr__ for field access."""
    obj = SimpleClass(x=1)
    evolver = obj.evolver()
    evolver.x = 2
    assert evolver['x'] == 2


def test_evolver_getattr():
    """Test evolver __getattr__ for field access."""
    obj = SimpleClass(x=1)
    evolver = obj.evolver()
    assert evolver.x == 1


# Tests for _check_and_set_attr

def test_check_and_set_attr_valid():
    """Test _check_and_set_attr with valid value."""
    obj = TypedClass(name="test", value=42)
    assert obj.name == "test"


def test_check_and_set_attr_invalid_type():
    """Test _check_and_set_attr with invalid type raises."""
    from pyrsistent._field_common import PTypeError
    with pytest.raises(PTypeError):
        TypedClass(name=123, value="not int")


def test_check_and_set_attr_invariant_failure():
    """Test _check_and_set_attr records invariant errors."""
    with pytest.raises(InvariantException) as exc_info:
        InvariantClass(value=-5)
    assert len(exc_info.value.invariant_errors) > 0


# Additional edge cases

def test_pclass_callable_initial():
    """Test PClass with callable initial value."""
    call_count = [0]

    def make_list():
        call_count[0] += 1
        return []

    class CallableInitialClass(PClass):
        items = field(initial=make_list)

    obj1 = CallableInitialClass()
    obj2 = CallableInitialClass()
    assert call_count[0] == 2  # Called twice for two instances
    assert obj1.items == []


def test_pclass_inheritance():
    """Test PClass inheritance."""
    class BaseClass(PClass):
        x = field()

    class DerivedClass(BaseClass):
        y = field()

    obj = DerivedClass(x=1, y=2)
    assert obj.x == 1
    assert obj.y == 2


def test_pclass_with_none_value():
    """Test PClass field with None value."""
    from pyrsistent import optional

    class NullableClass(PClass):
        value = field(type=optional(int))

    obj = NullableClass(value=None)
    assert obj.value is None


def test_pclass_factory_fields_parameter():
    """Test that _factory_fields parameter works correctly."""
    obj1 = FactoryClass(value="hello")
    # Using set, the factory should be applied to the new value
    obj2 = obj1.set(value="world")
    assert obj2.value == "WORLD"
