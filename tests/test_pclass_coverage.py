import pickle
import pytest
from pyrsistent import PClass, field


# ---- Simple test classes ----

class Point(PClass):
    x = field(mandatory=True)
    y = field(mandatory=True)


class PointWithDefault(PClass):
    x = field(initial=0)
    y = field(initial=0)


class PointOptional(PClass):
    x = field()
    y = field()


class TypedPoint(PClass):
    x = field(type=int, mandatory=True)
    y = field(type=int, mandatory=True)


# ---- _is_pclass ----

def test_is_pclass_direct():
    # PClass itself should be the top-level, direct child classes are pclasses
    from pyrsistent._checked_types import CheckedType
    from pyrsistent._pclass import _is_pclass
    assert _is_pclass((CheckedType,)) is True


def test_is_pclass_false_for_multiple_bases():
    from pyrsistent._pclass import _is_pclass
    assert _is_pclass((object, object)) is False


def test_is_pclass_false_for_empty():
    from pyrsistent._pclass import _is_pclass
    assert _is_pclass(()) is False


# ---- PClassMeta.__new__ ----

def test_pclass_meta_sets_slots():
    assert '_pclass_frozen' in Point.__slots__
    assert 'x' in Point.__slots__
    assert 'y' in Point.__slots__


def test_pclass_meta_weakref_only_on_top_level():
    # __weakref__ is added to the direct CheckedType subclass (PClass), not its subclasses
    assert '__weakref__' in PClass.__slots__
    assert '__weakref__' not in Point.__slots__


# ---- PClass.__new__ ----

def test_create_basic():
    p = Point(x=1, y=2)
    assert p.x == 1
    assert p.y == 2


def test_create_with_defaults():
    p = PointWithDefault()
    assert p.x == 0
    assert p.y == 0


def test_create_missing_mandatory_raises():
    with pytest.raises(Exception):
        Point(x=1)


def test_create_unknown_field_raises():
    with pytest.raises(AttributeError):
        Point(x=1, y=2, z=3)


def test_create_type_error():
    with pytest.raises(Exception):
        TypedPoint(x='not_int', y=2)


def test_frozen_after_creation():
    p = Point(x=1, y=2)
    assert p._pclass_frozen is True


def test_setattr_raises_after_frozen():
    p = Point(x=1, y=2)
    with pytest.raises(AttributeError):
        p.x = 10


def test_delattr_raises():
    p = Point(x=1, y=2)
    with pytest.raises(AttributeError):
        del p.x


# ---- PClass.set ----

def test_set_keyword():
    p = Point(x=1, y=2)
    p2 = p.set(x=10)
    assert p2.x == 10
    assert p2.y == 2
    assert p.x == 1


def test_set_positional():
    p = Point(x=1, y=2)
    p2 = p.set('x', 99)
    assert p2.x == 99


def test_set_returns_new_instance():
    p = Point(x=1, y=2)
    p2 = p.set(x=2)
    assert p is not p2


# ---- PClass.create ----

def test_create_classmethod_from_dict():
    p = Point.create({'x': 1, 'y': 2})
    assert p.x == 1
    assert p.y == 2


def test_create_classmethod_from_instance():
    p = Point(x=1, y=2)
    p2 = Point.create(p)
    assert p2 is p


def test_create_classmethod_ignore_extra():
    p = Point.create({'x': 1, 'y': 2, 'z': 999}, ignore_extra=True)
    assert p.x == 1
    assert p.y == 2


# ---- PClass.serialize ----

def test_serialize_basic():
    p = PointOptional(x=1, y=2)
    s = p.serialize()
    assert s == {'x': 1, 'y': 2}


def test_serialize_with_missing_optional():
    p = PointOptional(x=1)
    s = p.serialize()
    assert s == {'x': 1}


def test_serialize_empty():
    p = PointOptional()
    s = p.serialize()
    assert s == {}


# ---- PClass.transform ----

def test_transform():
    p = PointOptional(x=1, y=2)
    p2 = p.transform(['x'], lambda v: v + 10)
    assert p2.x == 11


# ---- PClass.__eq__ / __ne__ ----

def test_eq_same_values():
    p1 = Point(x=1, y=2)
    p2 = Point(x=1, y=2)
    assert p1 == p2


def test_eq_different_values():
    p1 = Point(x=1, y=2)
    p2 = Point(x=1, y=3)
    assert p1 != p2


def test_eq_different_type():
    p = Point(x=1, y=2)
    result = p.__eq__("not a Point")
    assert result is NotImplemented


def test_ne_same_values():
    p1 = Point(x=1, y=2)
    p2 = Point(x=1, y=2)
    assert not (p1 != p2)


def test_ne_different_values():
    p1 = Point(x=1, y=2)
    p2 = Point(x=3, y=2)
    assert p1 != p2


# ---- PClass.__hash__ ----

def test_hash_consistency():
    p = Point(x=1, y=2)
    assert hash(p) == hash(p)


def test_hash_equal_objects():
    p1 = Point(x=1, y=2)
    p2 = Point(x=1, y=2)
    assert hash(p1) == hash(p2)


def test_hash_in_set():
    p1 = Point(x=1, y=2)
    p2 = Point(x=1, y=2)
    s = {p1, p2}
    assert len(s) == 1


# ---- PClass._to_dict ----

def test_to_dict():
    p = PointOptional(x=10, y=20)
    d = p._to_dict()
    assert d == {'x': 10, 'y': 20}


def test_to_dict_partial():
    p = PointOptional(x=5)
    d = p._to_dict()
    assert d == {'x': 5}


# ---- PClass.__repr__ ----

def test_repr():
    p = Point(x=1, y=2)
    r = repr(p)
    assert 'Point' in r
    assert 'x=1' in r
    assert 'y=2' in r


# ---- PClass.__reduce__ (pickle) ----

def test_pickle_roundtrip():
    p = Point(x=1, y=2)
    data = pickle.dumps(p)
    p2 = pickle.loads(data)
    assert p2 == p


# ---- PClass.evolver ----

def test_evolver_returns_evolver():
    p = Point(x=1, y=2)
    e = p.evolver()
    assert e is not None


def test_evolver_getitem():
    p = Point(x=1, y=2)
    e = p.evolver()
    assert e['x'] == 1


def test_evolver_set():
    p = Point(x=1, y=2)
    e = p.evolver()
    e.set('x', 10)
    p2 = e.persistent()
    assert p2.x == 10


def test_evolver_setitem():
    p = Point(x=1, y=2)
    e = p.evolver()
    e['x'] = 99
    assert e.persistent().x == 99


def test_evolver_setattr():
    p = Point(x=1, y=2)
    e = p.evolver()
    e.x = 42
    assert e.persistent().x == 42


def test_evolver_getattr():
    p = Point(x=1, y=2)
    e = p.evolver()
    assert e.x == 1


def test_evolver_persistent_no_change():
    p = Point(x=1, y=2)
    e = p.evolver()
    p2 = e.persistent()
    assert p2 is p


def test_evolver_persistent_with_change():
    p = Point(x=1, y=2)
    e = p.evolver()
    e['y'] = 99
    p2 = e.persistent()
    assert p2.y == 99
    assert p2 is not p


# ---- PClass.remove ----

def test_remove_optional_field():
    p = PointOptional(x=1, y=2)
    p2 = p.remove('x')
    assert not hasattr(p2, 'x') or getattr(p2, 'x', None) is None


def test_remove_nonexistent_raises():
    p = PointOptional(x=1)
    with pytest.raises(AttributeError):
        p.remove('z')


# ---- _PClassEvolver.remove ----

def test_evolver_remove():
    p = PointOptional(x=1, y=2)
    e = p.evolver()
    e.remove('x')
    p2 = e.persistent()
    assert 'x' not in p2._to_dict()


def test_evolver_delitem():
    p = PointOptional(x=1, y=2)
    e = p.evolver()
    del e['x']
    p2 = e.persistent()
    assert 'x' not in p2._to_dict()


def test_evolver_remove_nonexistent_raises():
    p = PointOptional(x=1, y=2)
    e = p.evolver()
    with pytest.raises(AttributeError):
        e.remove('z')


# ---- invariant on field ----

def test_field_invariant_violation():
    class PositivePoint(PClass):
        x = field(invariant=lambda v: (v > 0, 'x must be positive'))

    with pytest.raises(Exception):
        PositivePoint(x=-1)
