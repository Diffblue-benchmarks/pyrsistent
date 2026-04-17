import pytest
from pyrsistent._immutable import immutable


def test_immutable_creates_class_from_string_members():
    Point = immutable('x, y', name='Point')
    p = Point(1, 2)
    assert p.x == 1
    assert p.y == 2


def test_immutable_creates_class_from_list_members():
    Point = immutable(['x', 'y'], name='Point')
    p = Point(1, 2)
    assert p.x == 1
    assert p.y == 2


def test_immutable_set_returns_new_instance_with_updated_field():
    Point = immutable('x, y', name='Point')
    p = Point(1, 2)
    p2 = p.set(x=3)
    assert p2.x == 3
    assert p2.y == 2


def test_immutable_set_with_no_kwargs_returns_self():
    Point = immutable('x, y', name='Point')
    p = Point(1, 2)
    assert p.set() is p


def test_immutable_set_raises_on_unknown_member():
    Point = immutable('x, y', name='Point')
    p = Point(1, 2)
    with pytest.raises(AttributeError):
        p.set(z=5)


def test_immutable_repr_uses_class_name():
    Point = immutable('x, y', name='Point')
    p = Point(1, 2)
    assert repr(p) == 'Point(x=1, y=2)'


def test_immutable_verbose_prints_template(capsys):
    Point = immutable('x, y', name='Point', verbose=True)
    captured = capsys.readouterr()
    assert 'class Point' in captured.out


def test_immutable_default_name_is_immutable():
    Cls = immutable('a, b')
    obj = Cls(1, 2)
    assert repr(obj) == 'Immutable(a=1, b=2)'


def test_immutable_frozen_member_cannot_be_set():
    Point = immutable('x, y, id_', name='Point')
    p = Point(1, 2, id_=17)
    with pytest.raises(AttributeError, match='frozen members'):
        p.set(id_=18)


def test_immutable_frozen_member_other_fields_can_be_set():
    Point = immutable('x, y, id_', name='Point')
    p = Point(1, 2, id_=17)
    p2 = p.set(x=3)
    assert p2.x == 3
    assert p2.id_ == 17


def test_immutable_no_frozen_members_set_works_normally():
    Point = immutable('x, y', name='Point')
    p = Point(1, 2)
    p2 = p.set(x=10)
    assert p2.x == 10


def test_immutable_empty_members_string():
    Empty = immutable('', name='Empty')
    obj = Empty()
    assert repr(obj) == 'Empty()'


def test_immutable_set_on_empty_members_returns_self():
    Empty = immutable('', name='Empty')
    obj = Empty()
    assert obj.set() is obj


def test_immutable_inheriting_class_preserves_repr():
    class PositivePoint(immutable('x, y')):
        __slots__ = tuple()

        def __new__(cls, x, y):
            if x > 0 and y > 0:
                return super().__new__(cls, x, y)
            raise ValueError('Coordinates must be positive!')

    p = PositivePoint(1, 2)
    p2 = p.set(x=3)
    assert p2.x == 3
    assert p2.y == 2
    assert 'PositivePoint' in repr(p)


def test_immutable_multiple_frozen_members():
    Point = immutable('x, y, id_, version_', name='Point')
    p = Point(1, 2, id_=1, version_=1)
    with pytest.raises(AttributeError, match='frozen members'):
        p.set(id_=2)
    with pytest.raises(AttributeError, match='frozen members'):
        p.set(version_=2)


def test_immutable_members_with_commas_parsed_correctly():
    Point = immutable('x,y,z', name='Point')
    p = Point(1, 2, 3)
    assert p.x == 1
    assert p.y == 2
    assert p.z == 3
