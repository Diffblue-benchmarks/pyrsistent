import pytest
from pyrsistent._immutable import immutable


def test_immutable_with_string_members():
    Point = immutable('x, y', name='Point')
    p = Point(1, 2)
    assert p.x == 1
    assert p.y == 2


def test_immutable_with_list_members():
    Point = immutable(['x', 'y'], name='Point')
    p = Point(1, 2)
    assert p.x == 1
    assert p.y == 2


def test_immutable_set_returns_new_instance():
    Point = immutable('x, y', name='Point')
    p = Point(1, 2)
    p2 = p.set(x=3)
    assert p2.x == 3
    assert p2.y == 2
    assert p.x == 1


def test_immutable_set_no_kwargs_returns_self():
    Point = immutable('x, y', name='Point')
    p = Point(1, 2)
    assert p.set() is p


def test_immutable_set_invalid_member_raises():
    Point = immutable('x, y', name='Point')
    p = Point(1, 2)
    with pytest.raises(AttributeError):
        p.set(z=3)


def test_immutable_repr():
    Point = immutable('x, y', name='Point')
    p = Point(1, 2)
    assert repr(p) == 'Point(x=1, y=2)'


def test_immutable_verbose(capsys):
    Point = immutable('x, y', name='Point', verbose=True)
    captured = capsys.readouterr()
    assert 'class Point' in captured.out


def test_immutable_no_members():
    Empty = immutable('', name='Empty')
    e = Empty()
    assert e.set() is e


def test_immutable_frozen_member_cannot_be_set():
    Point = immutable('x, y, id_', name='Point')
    p = Point(1, 2, id_=17)
    with pytest.raises(AttributeError, match='Cannot set frozen members id_'):
        p.set(id_=18)


def test_immutable_frozen_member_non_frozen_can_be_set():
    Point = immutable('x, y, id_', name='Point')
    p = Point(1, 2, id_=17)
    p2 = p.set(x=3)
    assert p2.x == 3
    assert p2.id_ == 17


def test_immutable_custom_name():
    MyType = immutable('a, b', name='MyType')
    obj = MyType(10, 20)
    assert 'MyType' in repr(obj)


def test_immutable_members_with_comma_separated_string():
    T = immutable('a,b,c', name='T')
    t = T(1, 2, 3)
    assert t.a == 1
    assert t.b == 2
    assert t.c == 3
