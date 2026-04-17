import pytest
from pyrsistent._immutable import immutable


def test_immutable_with_string_members():
    Point = immutable('x y', name='Point')
    p = Point(1, 2)
    assert p.x == 1
    assert p.y == 2


def test_immutable_with_comma_separated_string_members():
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
    Point = immutable('x y', name='Point')
    p = Point(1, 2)
    p2 = p.set(x=3)
    assert p2.x == 3
    assert p2.y == 2
    assert p.x == 1


def test_immutable_set_no_kwargs_returns_self():
    Point = immutable('x y', name='Point')
    p = Point(1, 2)
    p2 = p.set()
    assert p2 is p


def test_immutable_set_invalid_member_raises():
    Point = immutable('x y', name='Point')
    p = Point(1, 2)
    with pytest.raises(AttributeError):
        p.set(z=3)


def test_immutable_repr():
    Point = immutable('x y', name='Point')
    p = Point(1, 2)
    assert repr(p) == 'Point(x=1, y=2)'


def test_immutable_default_name():
    Obj = immutable('a b')
    o = Obj(1, 2)
    assert repr(o) == 'Immutable(a=1, b=2)'


def test_immutable_verbose_prints_template(capsys):
    Point = immutable('x y', name='Point', verbose=True)
    captured = capsys.readouterr()
    assert 'Point' in captured.out
    assert 'namedtuple' in captured.out


def test_immutable_with_frozen_member():
    Point = immutable('x, y, id_', name='Point')
    p = Point(1, 2, id_=17)
    assert p.id_ == 17


def test_immutable_set_non_frozen_member_with_frozen_present():
    Point = immutable('x, y, id_', name='Point')
    p = Point(1, 2, id_=17)
    p2 = p.set(x=3)
    assert p2.x == 3
    assert p2.id_ == 17


def test_immutable_set_frozen_member_raises():
    Point = immutable('x, y, id_', name='Point')
    p = Point(1, 2, id_=17)
    with pytest.raises(AttributeError) as exc_info:
        p.set(id_=18)
    assert 'frozen' in str(exc_info.value).lower() or 'id_' in str(exc_info.value)


def test_immutable_empty_members():
    Empty = immutable('', name='Empty')
    e = Empty()
    assert repr(e) == 'Empty()'


def test_immutable_empty_set_no_kwargs():
    Empty = immutable('', name='Empty')
    e = Empty()
    e2 = e.set()
    assert e2 is e


def test_immutable_set_invalid_member_empty_members():
    Empty = immutable('', name='Empty')
    e = Empty()
    with pytest.raises(AttributeError):
        e.set(x=1)


def test_immutable_multiple_frozen_members():
    Obj = immutable('a, b_, c_', name='Obj')
    o = Obj(1, 2, 3)
    with pytest.raises(AttributeError):
        o.set(b_=10)
    with pytest.raises(AttributeError):
        o.set(c_=10)
    o2 = o.set(a=99)
    assert o2.a == 99


def test_immutable_class_name_in_namespace():
    MyClass = immutable('val', name='MyClass')
    obj = MyClass(42)
    assert obj.__class__.__name__ == 'MyClass'
