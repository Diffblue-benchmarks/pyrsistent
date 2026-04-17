import pickle
import pytest

from pyrsistent import PClass, field, InvariantException, PClassMeta
from pyrsistent._checked_types import CheckedType
from pyrsistent._pclass import _is_pclass, _check_and_set_attr, _PClassEvolver, _MISSING_VALUE


# --- Helper PClass definitions ---

class Point(PClass):
    x = field(type=int, mandatory=True)
    y = field(type=int, mandatory=True)


class Named(PClass):
    name = field(type=str, mandatory=True)


class WithDefault(PClass):
    x = field(type=int, initial=0)
    y = field(type=int, initial=10)


class WithCallableDefault(PClass):
    items = field(initial=list)


class WithInvariant(PClass):
    x = field(type=int, invariant=lambda val: (val > 0, "must be positive"))


class WithSerializer(PClass):
    x = field(type=int, serializer=lambda fmt, val: val * 2)


class OptionalField(PClass):
    x = field(type=int, mandatory=True)
    y = field(type=int)


class WithGlobalInvariant(PClass):
    x = field(type=int, mandatory=True)
    y = field(type=int, mandatory=True)

    __invariant__ = lambda self: (self.x < self.y, "x must be less than y")


# --- Tests for _is_pclass ---

def test_is_pclass_true():
    assert _is_pclass((CheckedType,)) is True


def test_is_pclass_false_multiple_bases():
    assert _is_pclass((CheckedType, object)) is False


def test_is_pclass_false_wrong_base():
    assert _is_pclass((object,)) is False


# --- Tests for PClassMeta.__new__ ---

def test_pclass_meta_creates_slots():
    assert hasattr(Point, '__slots__')
    assert 'x' in Point.__slots__
    assert 'y' in Point.__slots__
    assert '_pclass_frozen' in Point.__slots__


def test_pclass_meta_includes_weakref_on_direct_subclass():
    # __weakref__ is on PClass itself (direct subclass of CheckedType), not on further subclasses
    assert '__weakref__' in PClass.__slots__


def test_pclass_meta_sets_fields():
    assert 'x' in Point._pclass_fields
    assert 'y' in Point._pclass_fields


# --- Tests for _check_and_set_attr ---

def test_check_and_set_attr_success():
    result = object.__new__(Point)
    errors = []
    f = Point._pclass_fields['x']
    _check_and_set_attr(Point, f, 'x', 42, result, errors)
    assert result.x == 42
    assert errors == []


def test_check_and_set_attr_invariant_failure():
    result = object.__new__(WithInvariant)
    errors = []
    f = WithInvariant._pclass_fields['x']
    _check_and_set_attr(WithInvariant, f, 'x', -1, result, errors)
    assert len(errors) == 1


# --- Tests for PClass.__new__ ---

def test_pclass_new_basic():
    p = Point(x=1, y=2)
    assert p.x == 1
    assert p.y == 2


def test_pclass_new_with_default():
    w = WithDefault()
    assert w.x == 0
    assert w.y == 10


def test_pclass_new_with_callable_default():
    w = WithCallableDefault()
    assert w.items == []


def test_pclass_new_missing_mandatory():
    with pytest.raises(InvariantException) as exc_info:
        Point(x=1)
    assert 'Point.y' in exc_info.value.missing_fields


def test_pclass_new_extra_kwargs():
    with pytest.raises(AttributeError, match="are not among the specified fields"):
        Point(x=1, y=2, z=3)


def test_pclass_new_invariant_failure():
    with pytest.raises(InvariantException):
        WithInvariant(x=-5)


def test_pclass_new_global_invariant_failure():
    with pytest.raises(InvariantException):
        WithGlobalInvariant(x=10, y=5)


def test_pclass_new_global_invariant_success():
    w = WithGlobalInvariant(x=1, y=10)
    assert w.x == 1
    assert w.y == 10


def test_pclass_new_frozen():
    p = Point(x=1, y=2)
    assert p._pclass_frozen is True


def test_pclass_new_override_default():
    w = WithDefault(x=99, y=88)
    assert w.x == 99
    assert w.y == 88


# --- Tests for PClass.set ---

def test_pclass_set_kwargs():
    p = Point(x=1, y=2)
    p2 = p.set(x=10)
    assert p2.x == 10
    assert p2.y == 2


def test_pclass_set_args():
    p = Point(x=1, y=2)
    p2 = p.set('x', 10)
    assert p2.x == 10
    assert p2.y == 2


def test_pclass_set_preserves_original():
    p = Point(x=1, y=2)
    p.set(x=10)
    assert p.x == 1


def test_pclass_set_multiple():
    p = Point(x=1, y=2)
    p2 = p.set(x=10, y=20)
    assert p2.x == 10
    assert p2.y == 20


def test_pclass_set_with_optional_field():
    o = OptionalField(x=1)
    o2 = o.set(y=5)
    assert o2.x == 1
    assert o2.y == 5


# --- Tests for PClass.create ---

def test_pclass_create_from_dict():
    p = Point.create({'x': 1, 'y': 2})
    assert p.x == 1
    assert p.y == 2


def test_pclass_create_returns_same_if_already_instance():
    p = Point(x=1, y=2)
    p2 = Point.create(p)
    assert p is p2


def test_pclass_create_ignore_extra():
    p = Point.create({'x': 1, 'y': 2, 'z': 3}, ignore_extra=True)
    assert p.x == 1
    assert p.y == 2


# --- Tests for PClass.serialize ---

def test_pclass_serialize():
    p = Point(x=1, y=2)
    s = p.serialize()
    assert s == {'x': 1, 'y': 2}


def test_pclass_serialize_custom_serializer():
    w = WithSerializer(x=5)
    s = w.serialize()
    assert s == {'x': 10}


def test_pclass_serialize_with_optional_missing():
    o = OptionalField(x=1)
    s = o.serialize()
    assert s == {'x': 1}


# --- Tests for PClass.transform ---

def test_pclass_transform():
    p = Point(x=1, y=2)
    p2 = p.transform(['x'], 10)
    assert p2.x == 10
    assert p2.y == 2


# --- Tests for PClass.__eq__ ---

def test_pclass_eq_same_values():
    p1 = Point(x=1, y=2)
    p2 = Point(x=1, y=2)
    assert p1 == p2


def test_pclass_eq_different_values():
    p1 = Point(x=1, y=2)
    p2 = Point(x=3, y=4)
    assert not (p1 == p2)


def test_pclass_eq_different_types():
    p = Point(x=1, y=2)
    result = p.__eq__("not a point")
    assert result is NotImplemented


# --- Tests for PClass.__ne__ ---

def test_pclass_ne_different():
    p1 = Point(x=1, y=2)
    p2 = Point(x=3, y=4)
    assert p1 != p2


def test_pclass_ne_same():
    p1 = Point(x=1, y=2)
    p2 = Point(x=1, y=2)
    assert not (p1 != p2)


# --- Tests for PClass.__hash__ ---

def test_pclass_hash_equal_objects_same_hash():
    p1 = Point(x=1, y=2)
    p2 = Point(x=1, y=2)
    assert hash(p1) == hash(p2)


def test_pclass_hash_usable_in_set():
    p1 = Point(x=1, y=2)
    p2 = Point(x=1, y=2)
    s = {p1, p2}
    assert len(s) == 1


# --- Tests for PClass.__setattr__ ---

def test_pclass_setattr_raises_when_frozen():
    p = Point(x=1, y=2)
    with pytest.raises(AttributeError, match="Can't set attribute"):
        p.x = 10


# --- Tests for PClass.__delattr__ ---

def test_pclass_delattr_raises():
    p = Point(x=1, y=2)
    with pytest.raises(AttributeError, match="Can't delete attribute"):
        del p.x


# --- Tests for PClass._to_dict ---

def test_pclass_to_dict():
    p = Point(x=1, y=2)
    d = p._to_dict()
    assert d == {'x': 1, 'y': 2}


def test_pclass_to_dict_with_missing():
    o = OptionalField(x=1)
    d = o._to_dict()
    assert d == {'x': 1}


# --- Tests for PClass.__repr__ ---

def test_pclass_repr():
    p = Point(x=1, y=2)
    r = repr(p)
    assert r == "Point(x=1, y=2)"


def test_pclass_repr_string_field():
    n = Named(name="hello")
    r = repr(n)
    assert r == "Named(name='hello')"


# --- Tests for PClass.__reduce__ (pickling) ---

def test_pclass_pickle_roundtrip():
    p = Point(x=1, y=2)
    data = pickle.dumps(p)
    p2 = pickle.loads(data)
    assert p == p2
    assert p2.x == 1
    assert p2.y == 2


def test_pclass_pickle_optional_field():
    o = OptionalField(x=5)
    data = pickle.dumps(o)
    o2 = pickle.loads(data)
    assert o2.x == 5


# --- Tests for PClass.evolver ---

def test_pclass_evolver_basic():
    p = Point(x=1, y=2)
    e = p.evolver()
    assert isinstance(e, _PClassEvolver)
    assert e['x'] == 1
    assert e['y'] == 2


# --- Tests for PClass.remove ---

def test_pclass_remove():
    o = OptionalField(x=1, y=2)
    o2 = o.remove('y')
    assert o2.x == 1
    assert not hasattr(o2, 'y') or getattr(o2, 'y', _MISSING_VALUE) is _MISSING_VALUE


# --- Tests for _PClassEvolver ---

def test_evolver_init():
    p = Point(x=1, y=2)
    e = _PClassEvolver(p, {'x': 1, 'y': 2})
    assert e['x'] == 1
    assert e['y'] == 2


def test_evolver_getitem():
    p = Point(x=1, y=2)
    e = p.evolver()
    assert e['x'] == 1


def test_evolver_set():
    p = Point(x=1, y=2)
    e = p.evolver()
    result = e.set('x', 10)
    assert result is e
    assert e['x'] == 10


def test_evolver_set_same_value_not_dirty():
    p = Point(x=1, y=2)
    e = p.evolver()
    e.set('x', 1)
    result = e.persistent()
    assert result is p


def test_evolver_setitem():
    p = Point(x=1, y=2)
    e = p.evolver()
    e['x'] = 10
    assert e['x'] == 10


def test_evolver_remove():
    o = OptionalField(x=1, y=2)
    e = o.evolver()
    result = e.remove('y')
    assert result is e
    assert 'y' not in e._pclass_evolver_data


def test_evolver_remove_nonexistent():
    o = OptionalField(x=1, y=2)
    e = o.evolver()
    with pytest.raises(AttributeError):
        e.remove('z')


def test_evolver_delitem():
    o = OptionalField(x=1, y=2)
    e = o.evolver()
    del e['y']
    assert 'y' not in e._pclass_evolver_data


def test_evolver_persistent_dirty():
    p = Point(x=1, y=2)
    e = p.evolver()
    e.set('x', 10)
    p2 = e.persistent()
    assert p2.x == 10
    assert p2.y == 2
    assert p2 is not p


def test_evolver_persistent_not_dirty():
    p = Point(x=1, y=2)
    e = p.evolver()
    p2 = e.persistent()
    assert p2 is p


def test_evolver_setattr():
    p = Point(x=1, y=2)
    e = p.evolver()
    e.x = 10
    assert e['x'] == 10


def test_evolver_getattr():
    p = Point(x=1, y=2)
    e = p.evolver()
    assert e.x == 1
    assert e.y == 2
