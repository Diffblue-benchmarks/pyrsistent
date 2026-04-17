import pickle
import pytest
from pyrsistent import PClass, field, InvariantException
from pyrsistent._checked_types import CheckedType
from pyrsistent._pclass import _is_pclass, PClassMeta, _check_and_set_attr, _PClassEvolver


# ---- Simple PClass definitions used across tests ----

class Point(PClass):
    x = field(mandatory=True)
    y = field(mandatory=True)


class PointWithDefault(PClass):
    x = field(initial=0)
    y = field(initial=0)


class TypedPoint(PClass):
    x = field(type=int)
    y = field(type=int)


class InvariantPoint(PClass):
    x = field(invariant=lambda v: (v >= 0, 'x must be non-negative'))
    y = field(invariant=lambda v: (v >= 0, 'y must be non-negative'))


class SerializablePoint(PClass):
    x = field(serializer=lambda fmt, v: str(v))
    y = field(serializer=lambda fmt, v: str(v))


class OptionalField(PClass):
    x = field(mandatory=True)
    y = field()


# ---- _is_pclass ----

def test_is_pclass_true_for_single_checked_type_base():
    assert _is_pclass((CheckedType,)) is True


def test_is_pclass_false_for_multiple_bases():
    assert _is_pclass((CheckedType, object)) is False


def test_is_pclass_false_for_wrong_base():
    assert _is_pclass((object,)) is False


def test_is_pclass_false_for_empty_bases():
    assert _is_pclass(()) is False


# ---- PClassMeta.__new__ ----

def test_pclassmeta_sets_slots():
    assert '_pclass_frozen' in Point.__slots__
    assert 'x' in Point.__slots__
    assert 'y' in Point.__slots__


def test_pclassmeta_adds_weakref_on_top_level():
    # PClass directly inherits from CheckedType, so it gets __weakref__
    assert '__weakref__' in PClass.__slots__


def test_pclassmeta_no_weakref_on_subclass():
    class SubPoint(Point):
        z = field()

    assert '__weakref__' not in SubPoint.__slots__


def test_pclassmeta_sets_pclass_fields():
    assert 'x' in Point._pclass_fields
    assert 'y' in Point._pclass_fields


# ---- PClass.__new__ ----

def test_pclass_creation_basic():
    p = Point(x=1, y=2)
    assert p.x == 1
    assert p.y == 2


def test_pclass_creation_with_defaults():
    p = PointWithDefault()
    assert p.x == 0
    assert p.y == 0


def test_pclass_creation_missing_mandatory_field_raises():
    with pytest.raises(InvariantException):
        Point(x=1)


def test_pclass_creation_extra_field_raises():
    with pytest.raises(AttributeError):
        Point(x=1, y=2, z=3)


def test_pclass_creation_type_check_raises():
    with pytest.raises(Exception):
        TypedPoint(x='not_int', y=2)


def test_pclass_creation_invariant_violation_raises():
    with pytest.raises(InvariantException):
        InvariantPoint(x=-1, y=0)


def test_pclass_frozen_after_creation():
    p = Point(x=1, y=2)
    assert p._pclass_frozen is True


def test_pclass_creation_with_callable_initial():
    class WithCallableDefault(PClass):
        items = field(initial=list)

    p = WithCallableDefault()
    assert p.items == []


# ---- PClass.set ----

def test_pclass_set_by_keyword():
    p = Point(x=1, y=2)
    p2 = p.set(x=10)
    assert p2.x == 10
    assert p2.y == 2


def test_pclass_set_by_positional_args():
    p = Point(x=1, y=2)
    p2 = p.set('x', 99)
    assert p2.x == 99
    assert p2.y == 2


def test_pclass_set_returns_new_instance():
    p = Point(x=1, y=2)
    p2 = p.set(x=10)
    assert p is not p2


def test_pclass_set_original_unchanged():
    p = Point(x=1, y=2)
    p.set(x=10)
    assert p.x == 1


def test_pclass_set_missing_optional_field():
    p = OptionalField(x=1)
    p2 = p.set(x=2)
    assert p2.x == 2


# ---- PClass.create ----

def test_pclass_create_from_dict():
    p = Point.create({'x': 1, 'y': 2})
    assert p.x == 1
    assert p.y == 2


def test_pclass_create_returns_same_instance_if_already_pclass():
    p = Point(x=1, y=2)
    p2 = Point.create(p)
    assert p is p2


def test_pclass_create_ignore_extra():
    p = Point.create({'x': 1, 'y': 2, 'z': 99}, ignore_extra=True)
    assert p.x == 1
    assert p.y == 2


def test_pclass_create_without_ignore_extra_raises_on_extra():
    with pytest.raises(AttributeError):
        Point.create({'x': 1, 'y': 2, 'z': 99})


# ---- PClass.serialize ----

def test_pclass_serialize_basic():
    p = SerializablePoint(x=1, y=2)
    result = p.serialize()
    assert result == {'x': '1', 'y': '2'}


def test_pclass_serialize_plain_field():
    p = Point(x=1, y=2)
    result = p.serialize()
    assert result == {'x': 1, 'y': 2}


def test_pclass_serialize_missing_optional_field():
    p = OptionalField(x=1)
    result = p.serialize()
    assert 'x' in result
    assert 'y' not in result


# ---- PClass.transform ----

def test_pclass_transform():
    p = Point(x=1, y=2)
    p2 = p.transform(['x'], lambda v: v + 10)
    assert p2.x == 11
    assert p2.y == 2


# ---- PClass.__eq__ ----

def test_pclass_eq_equal_instances():
    p1 = Point(x=1, y=2)
    p2 = Point(x=1, y=2)
    assert p1 == p2


def test_pclass_eq_different_values():
    p1 = Point(x=1, y=2)
    p2 = Point(x=1, y=3)
    assert p1 != p2


def test_pclass_eq_different_types():
    p = Point(x=1, y=2)
    result = p.__eq__("not a point")
    assert result is NotImplemented


def test_pclass_eq_same_type_different_class():
    class AnotherPoint(PClass):
        x = field(mandatory=True)
        y = field(mandatory=True)

    p1 = Point(x=1, y=2)
    p2 = AnotherPoint(x=1, y=2)
    assert p1 != p2


# ---- PClass.__ne__ ----

def test_pclass_ne_same_values():
    p1 = Point(x=1, y=2)
    p2 = Point(x=1, y=2)
    assert not (p1 != p2)


def test_pclass_ne_different_values():
    p1 = Point(x=1, y=2)
    p2 = Point(x=1, y=3)
    assert p1 != p2


# ---- PClass.__hash__ ----

def test_pclass_hash_equal_instances():
    p1 = Point(x=1, y=2)
    p2 = Point(x=1, y=2)
    assert hash(p1) == hash(p2)


def test_pclass_hash_usable_in_set():
    p1 = Point(x=1, y=2)
    p2 = Point(x=1, y=2)
    s = {p1, p2}
    assert len(s) == 1


def test_pclass_hash_different_values():
    p1 = Point(x=1, y=2)
    p2 = Point(x=3, y=4)
    assert hash(p1) != hash(p2)


# ---- PClass.__setattr__ ----

def test_pclass_setattr_raises_when_frozen():
    p = Point(x=1, y=2)
    with pytest.raises(AttributeError):
        p.x = 10


def test_pclass_setattr_allowed_before_frozen():
    # Internal mechanism: during __new__ frozen is not yet set
    # We test by verifying that the object is immutable after creation
    p = Point(x=1, y=2)
    assert p._pclass_frozen is True
    with pytest.raises(AttributeError):
        p.y = 5


# ---- PClass.__delattr__ ----

def test_pclass_delattr_raises():
    p = Point(x=1, y=2)
    with pytest.raises(AttributeError):
        del p.x


# ---- PClass._to_dict ----

def test_pclass_to_dict():
    p = Point(x=1, y=2)
    d = p._to_dict()
    assert d == {'x': 1, 'y': 2}


def test_pclass_to_dict_excludes_missing_fields():
    p = OptionalField(x=1)
    d = p._to_dict()
    assert 'x' in d
    assert 'y' not in d


# ---- PClass.__repr__ ----

def test_pclass_repr():
    p = Point(x=1, y=2)
    r = repr(p)
    assert 'Point' in r
    assert 'x=1' in r
    assert 'y=2' in r


# ---- PClass.__reduce__ (pickling) ----

def test_pclass_pickle_roundtrip():
    p = Point(x=1, y=2)
    pickled = pickle.dumps(p)
    restored = pickle.loads(pickled)
    assert restored == p


def test_pclass_pickle_roundtrip_with_defaults():
    p = PointWithDefault(x=5, y=6)
    restored = pickle.loads(pickle.dumps(p))
    assert restored.x == 5
    assert restored.y == 6


# ---- PClass.evolver ----

def test_pclass_evolver_returns_evolver():
    p = Point(x=1, y=2)
    e = p.evolver()
    assert isinstance(e, _PClassEvolver)


def test_pclass_evolver_persistent_no_change():
    p = Point(x=1, y=2)
    e = p.evolver()
    assert e.persistent() is p


# ---- PClass.remove ----

def test_pclass_remove_optional_field():
    p = OptionalField(x=1, y=42)
    p2 = p.remove('y')
    assert not hasattr(p2, 'y') or getattr(p2, 'y', None) is None


def test_pclass_remove_nonexistent_field_raises():
    p = OptionalField(x=1)
    with pytest.raises(AttributeError):
        p.remove('y')


# ---- _PClassEvolver.__init__ ----

def test_evolver_init():
    p = Point(x=1, y=2)
    e = _PClassEvolver(p, {'x': 1, 'y': 2})
    assert e._pclass_evolver_original is p
    assert e._pclass_evolver_data == {'x': 1, 'y': 2}
    assert e._pclass_evolver_data_is_dirty is False
    assert e._factory_fields == set()


# ---- _PClassEvolver.__getitem__ ----

def test_evolver_getitem():
    p = Point(x=1, y=2)
    e = p.evolver()
    assert e['x'] == 1
    assert e['y'] == 2


# ---- _PClassEvolver.set ----

def test_evolver_set_marks_dirty():
    p = Point(x=1, y=2)
    e = p.evolver()
    e.set('x', 10)
    assert e._pclass_evolver_data_is_dirty is True
    assert e['x'] == 10


def test_evolver_set_same_value_not_dirty():
    p = Point(x=1, y=2)
    e = p.evolver()
    e.set('x', 1)
    assert e._pclass_evolver_data_is_dirty is False


def test_evolver_set_returns_self():
    p = Point(x=1, y=2)
    e = p.evolver()
    result = e.set('x', 10)
    assert result is e


def test_evolver_set_adds_to_factory_fields():
    p = Point(x=1, y=2)
    e = p.evolver()
    e.set('x', 10)
    assert 'x' in e._factory_fields


# ---- _PClassEvolver.__setitem__ ----

def test_evolver_setitem():
    p = Point(x=1, y=2)
    e = p.evolver()
    e['x'] = 99
    assert e['x'] == 99


# ---- _PClassEvolver.remove ----

def test_evolver_remove_existing_field():
    p = OptionalField(x=1, y=42)
    e = p.evolver()
    result = e.remove('y')
    assert result is e
    assert 'y' not in e._pclass_evolver_data


def test_evolver_remove_nonexistent_field_raises():
    p = Point(x=1, y=2)
    e = p.evolver()
    e.remove('x')
    with pytest.raises(AttributeError):
        e.remove('x')


def test_evolver_remove_marks_dirty():
    p = OptionalField(x=1, y=42)
    e = p.evolver()
    e.remove('y')
    assert e._pclass_evolver_data_is_dirty is True


def test_evolver_remove_discards_from_factory_fields():
    p = OptionalField(x=1, y=42)
    e = p.evolver()
    e.set('y', 99)
    assert 'y' in e._factory_fields
    e.remove('y')
    assert 'y' not in e._factory_fields


# ---- _PClassEvolver.__delitem__ ----

def test_evolver_delitem():
    p = OptionalField(x=1, y=42)
    e = p.evolver()
    del e['y']
    assert 'y' not in e._pclass_evolver_data


# ---- _PClassEvolver.persistent ----

def test_evolver_persistent_with_changes():
    p = Point(x=1, y=2)
    e = p.evolver()
    e.set('x', 10)
    p2 = e.persistent()
    assert p2.x == 10
    assert p2.y == 2
    assert p2 is not p


def test_evolver_persistent_without_changes_returns_original():
    p = Point(x=1, y=2)
    e = p.evolver()
    assert e.persistent() is p


# ---- _PClassEvolver.__setattr__ ----

def test_evolver_setattr_for_slot():
    p = Point(x=1, y=2)
    e = p.evolver()
    # Setting an internal slot attribute should work normally
    e._pclass_evolver_data_is_dirty = True
    assert e._pclass_evolver_data_is_dirty is True


def test_evolver_setattr_for_non_slot_delegates_to_set():
    p = Point(x=1, y=2)
    e = p.evolver()
    e.x = 99
    assert e['x'] == 99


# ---- _PClassEvolver.__getattr__ ----

def test_evolver_getattr_delegates_to_getitem():
    p = Point(x=1, y=2)
    e = p.evolver()
    assert e.x == 1
    assert e.y == 2


def test_evolver_getattr_missing_raises():
    p = Point(x=1, y=2)
    e = p.evolver()
    with pytest.raises(KeyError):
        _ = e.nonexistent


# ---- Integration tests ----

def test_pclass_full_workflow():
    p1 = Point(x=1, y=2)
    p2 = p1.set(x=10)
    p3 = p2.set(y=20)
    assert p1.x == 1
    assert p1.y == 2
    assert p2.x == 10
    assert p2.y == 2
    assert p3.x == 10
    assert p3.y == 20


def test_pclass_evolver_full_workflow():
    p = Point(x=1, y=2)
    e = p.evolver()
    e['x'] = 10
    e['y'] = 20
    p2 = e.persistent()
    assert p2.x == 10
    assert p2.y == 20
    assert p.x == 1


def test_pclass_equality_after_set():
    p1 = Point(x=1, y=2)
    p2 = p1.set(x=1)
    assert p1 == p2


def test_pclass_can_be_used_as_dict_key():
    p1 = Point(x=1, y=2)
    p2 = Point(x=3, y=4)
    d = {p1: 'a', p2: 'b'}
    assert d[p1] == 'a'
    assert d[p2] == 'b'
