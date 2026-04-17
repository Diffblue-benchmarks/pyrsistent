import pickle
import pytest
from pyrsistent import PClass, PClassMeta, field, InvariantException
from pyrsistent._field_common import PTypeError
from pyrsistent._checked_types import CheckedType
from pyrsistent._pclass import _is_pclass, _check_and_set_attr, _PClassEvolver, _MISSING_VALUE


# ---------------------------------------------------------------------------
# Simple PClass definitions used across many tests
# ---------------------------------------------------------------------------

class Point(PClass):
    x = field(mandatory=True)
    y = field(mandatory=True)


class PointWithDefault(PClass):
    x = field(initial=0)
    y = field(initial=0)


class TypedPoint(PClass):
    x = field(type=int, mandatory=True)
    y = field(type=int, mandatory=True)


class WithSerializer(PClass):
    value = field(serializer=lambda fmt, v: str(v))


class WithInvariant(PClass):
    value = field(invariant=lambda v: (v > 0, 'must be positive'))


# ---------------------------------------------------------------------------
# _is_pclass
# ---------------------------------------------------------------------------

def test_is_pclass_with_checked_type_base():
    assert _is_pclass((CheckedType,)) is True


def test_is_pclass_with_multiple_bases():
    assert _is_pclass((CheckedType, object)) is False


def test_is_pclass_with_empty_bases():
    assert _is_pclass(()) is False


def test_is_pclass_with_non_checked_type_base():
    assert _is_pclass((object,)) is False


# ---------------------------------------------------------------------------
# PClassMeta / PClass creation
# ---------------------------------------------------------------------------

def test_pclass_meta_creates_class():
    assert issubclass(Point, PClass)
    assert issubclass(Point, CheckedType)


def test_pclass_meta_slots_contains_fields():
    all_slots = sum(
        [list(getattr(c, '__slots__', ())) for c in type(Point).__mro__ if hasattr(c, '__slots__')],
        []
    )
    assert 'x' in Point.__slots__ or 'x' in all_slots


def test_pclass_creation_basic():
    p = Point(x=1, y=2)
    assert p.x == 1
    assert p.y == 2


def test_pclass_creation_with_defaults():
    p = PointWithDefault()
    assert p.x == 0
    assert p.y == 0


def test_pclass_creation_missing_mandatory_raises():
    with pytest.raises(InvariantException):
        Point(x=1)


def test_pclass_creation_extra_fields_raises():
    with pytest.raises(AttributeError):
        Point(x=1, y=2, z=3)


def test_pclass_creation_type_error_raises():
    with pytest.raises(PTypeError):
        TypedPoint(x='a', y=2)


def test_pclass_creation_invariant_failure_raises():
    with pytest.raises(InvariantException):
        WithInvariant(value=-1)


def test_pclass_creation_ignore_extra():
    p = Point.create({'x': 1, 'y': 2, 'z': 999}, ignore_extra=True)
    assert p.x == 1
    assert p.y == 2


# ---------------------------------------------------------------------------
# _check_and_set_attr
# ---------------------------------------------------------------------------

def test_check_and_set_attr_valid_value():
    p = object.__new__(TypedPoint)
    invariant_errors = []
    field_def = TypedPoint._pclass_fields['x']
    _check_and_set_attr(TypedPoint, field_def, 'x', 42, p, invariant_errors)
    assert p.x == 42
    assert invariant_errors == []


def test_check_and_set_attr_invariant_failure():
    p = object.__new__(WithInvariant)
    invariant_errors = []
    field_def = WithInvariant._pclass_fields['value']
    _check_and_set_attr(WithInvariant, field_def, 'value', -5, p, invariant_errors)
    assert len(invariant_errors) == 1


# ---------------------------------------------------------------------------
# PClass.set
# ---------------------------------------------------------------------------

def test_pclass_set_keyword():
    p = Point(x=1, y=2)
    p2 = p.set(x=10)
    assert p2.x == 10
    assert p2.y == 2
    assert p.x == 1  # original unchanged


def test_pclass_set_positional():
    p = Point(x=1, y=2)
    p2 = p.set('x', 99)
    assert p2.x == 99
    assert p2.y == 2


def test_pclass_set_returns_new_instance():
    p = Point(x=1, y=2)
    p2 = p.set(x=1)
    assert p is not p2


# ---------------------------------------------------------------------------
# PClass.create
# ---------------------------------------------------------------------------

def test_pclass_create_from_dict():
    p = Point.create({'x': 3, 'y': 4})
    assert p.x == 3
    assert p.y == 4


def test_pclass_create_returns_same_instance_if_already_pclass():
    p = Point(x=1, y=2)
    p2 = Point.create(p)
    assert p is p2


def test_pclass_create_ignore_extra():
    p = Point.create({'x': 1, 'y': 2, 'extra': 'ignored'}, ignore_extra=True)
    assert p.x == 1
    assert p.y == 2


# ---------------------------------------------------------------------------
# PClass.serialize
# ---------------------------------------------------------------------------

def test_pclass_serialize_basic():
    p = Point(x=1, y=2)
    d = p.serialize()
    assert d == {'x': 1, 'y': 2}


def test_pclass_serialize_with_custom_serializer():
    w = WithSerializer(value=42)
    d = w.serialize()
    assert d == {'value': '42'}


def test_pclass_serialize_missing_optional_field_not_included():
    class Opt(PClass):
        x = field()
        y = field()
    o = Opt(x=1)
    d = o.serialize()
    assert 'x' in d
    assert 'y' not in d


# ---------------------------------------------------------------------------
# PClass.transform
# ---------------------------------------------------------------------------

def test_pclass_transform():
    p = Point(x=1, y=2)
    p2 = p.transform(['x'], lambda v: v + 10)
    assert p2.x == 11
    assert p2.y == 2


# ---------------------------------------------------------------------------
# PClass.__eq__ / __ne__
# ---------------------------------------------------------------------------

def test_pclass_eq_same_values():
    p1 = Point(x=1, y=2)
    p2 = Point(x=1, y=2)
    assert p1 == p2


def test_pclass_eq_different_values():
    p1 = Point(x=1, y=2)
    p2 = Point(x=1, y=3)
    assert not (p1 == p2)


def test_pclass_eq_different_type():
    p = Point(x=1, y=2)
    assert p.__eq__('not a point') is NotImplemented


def test_pclass_ne_different_values():
    p1 = Point(x=1, y=2)
    p2 = Point(x=1, y=3)
    assert p1 != p2


def test_pclass_ne_same_values():
    p1 = Point(x=1, y=2)
    p2 = Point(x=1, y=2)
    assert not (p1 != p2)


# ---------------------------------------------------------------------------
# PClass.__hash__
# ---------------------------------------------------------------------------

def test_pclass_hash_equal_instances_same_hash():
    p1 = Point(x=1, y=2)
    p2 = Point(x=1, y=2)
    assert hash(p1) == hash(p2)


def test_pclass_hash_usable_in_set():
    p1 = Point(x=1, y=2)
    p2 = Point(x=1, y=2)
    s = {p1, p2}
    assert len(s) == 1


# ---------------------------------------------------------------------------
# PClass.__setattr__ / __delattr__
# ---------------------------------------------------------------------------

def test_pclass_setattr_frozen_raises():
    p = Point(x=1, y=2)
    with pytest.raises(AttributeError):
        p.x = 99


def test_pclass_delattr_raises():
    p = Point(x=1, y=2)
    with pytest.raises(AttributeError):
        del p.x


# ---------------------------------------------------------------------------
# PClass._to_dict
# ---------------------------------------------------------------------------

def test_pclass_to_dict():
    p = Point(x=5, y=6)
    d = p._to_dict()
    assert d == {'x': 5, 'y': 6}


def test_pclass_to_dict_excludes_missing_optional():
    class Opt(PClass):
        x = field()
        y = field()
    o = Opt(x=1)
    d = o._to_dict()
    assert d == {'x': 1}


# ---------------------------------------------------------------------------
# PClass.__repr__
# ---------------------------------------------------------------------------

def test_pclass_repr():
    p = Point(x=1, y=2)
    r = repr(p)
    assert 'Point' in r
    assert 'x=1' in r
    assert 'y=2' in r


# ---------------------------------------------------------------------------
# PClass.__reduce__ (pickling)
# ---------------------------------------------------------------------------

def test_pclass_pickle_roundtrip():
    p = Point(x=7, y=8)
    data = pickle.dumps(p)
    p2 = pickle.loads(data)
    assert p2 == p


# ---------------------------------------------------------------------------
# PClass.evolver
# ---------------------------------------------------------------------------

def test_pclass_evolver_returns_evolver():
    p = Point(x=1, y=2)
    e = p.evolver()
    assert isinstance(e, _PClassEvolver)


def test_pclass_evolver_persistent_no_change():
    p = Point(x=1, y=2)
    e = p.evolver()
    assert e.persistent() is p


def test_pclass_evolver_persistent_with_change():
    p = Point(x=1, y=2)
    e = p.evolver()
    e.set('x', 10)
    p2 = e.persistent()
    assert p2.x == 10
    assert p2.y == 2


# ---------------------------------------------------------------------------
# PClass.remove
# ---------------------------------------------------------------------------

def test_pclass_remove_field():
    class Opt(PClass):
        x = field()
        y = field()
    o = Opt(x=1, y=2)
    o2 = o.remove('x')
    assert not hasattr(o2, 'x') or getattr(o2, 'x', _MISSING_VALUE) is _MISSING_VALUE


def test_pclass_remove_nonexistent_raises():
    p = Point(x=1, y=2)
    with pytest.raises(AttributeError):
        p.remove('z')


# ---------------------------------------------------------------------------
# _PClassEvolver
# ---------------------------------------------------------------------------

def test_evolver_getitem():
    p = Point(x=1, y=2)
    e = p.evolver()
    assert e['x'] == 1
    assert e['y'] == 2


def test_evolver_set_marks_dirty():
    p = Point(x=1, y=2)
    e = p.evolver()
    result = e.set('x', 5)
    assert result is e
    assert e._pclass_evolver_data_is_dirty is True
    assert e._pclass_evolver_data['x'] == 5


def test_evolver_set_same_value_not_dirty():
    p = Point(x=1, y=2)
    e = p.evolver()
    e.set('x', 1)
    assert e._pclass_evolver_data_is_dirty is False


def test_evolver_setitem():
    p = Point(x=1, y=2)
    e = p.evolver()
    e['x'] = 99
    assert e['x'] == 99


def test_evolver_remove_existing():
    class Opt(PClass):
        x = field()
        y = field()
    o = Opt(x=1, y=2)
    e = o.evolver()
    result = e.remove('x')
    assert result is e
    assert 'x' not in e._pclass_evolver_data


def test_evolver_remove_nonexistent_raises():
    p = Point(x=1, y=2)
    e = p.evolver()
    with pytest.raises(AttributeError):
        e.remove('z')


def test_evolver_delitem():
    class Opt(PClass):
        x = field()
        y = field()
    o = Opt(x=1, y=2)
    e = o.evolver()
    del e['x']
    assert 'x' not in e._pclass_evolver_data


def test_evolver_setattr_non_slot():
    p = Point(x=1, y=2)
    e = p.evolver()
    e.x = 42
    assert e['x'] == 42


def test_evolver_setattr_slot():
    p = Point(x=1, y=2)
    e = p.evolver()
    # Setting a slot attribute should work normally
    e._pclass_evolver_data_is_dirty = True
    assert e._pclass_evolver_data_is_dirty is True


def test_evolver_getattr():
    p = Point(x=10, y=20)
    e = p.evolver()
    assert e.x == 10
    assert e.y == 20
