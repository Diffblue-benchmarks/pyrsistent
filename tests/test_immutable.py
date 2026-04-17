import pytest
from pyrsistent._immutable import immutable


class TestImmutableCreation:
    def test_create_with_string_members(self):
        Point = immutable('x, y', name='Point')
        p = Point(1, 2)
        assert p.x == 1
        assert p.y == 2

    def test_create_with_space_separated_string(self):
        Point = immutable('x y', name='Point')
        p = Point(3, 4)
        assert p.x == 3
        assert p.y == 4

    def test_create_with_list_members(self):
        Point = immutable(['x', 'y'], name='Point')
        p = Point(5, 6)
        assert p.x == 5
        assert p.y == 6

    def test_create_with_empty_members(self):
        Empty = immutable('', name='Empty')
        e = Empty()
        assert repr(e) == 'Empty()'

    def test_create_with_default_name(self):
        Cls = immutable('a, b')
        obj = Cls(10, 20)
        assert obj.a == 10
        assert obj.b == 20


class TestImmutableRepr:
    def test_repr_uses_class_name(self):
        Point = immutable('x, y', name='Point')
        p = Point(1, 2)
        assert repr(p) == 'Point(x=1, y=2)'

    def test_repr_with_subclass(self):
        class MyPoint(immutable('x, y')):
            __slots__ = tuple()

        p = MyPoint(7, 8)
        assert 'MyPoint' in repr(p)


class TestImmutableSet:
    def test_set_returns_new_instance(self):
        Point = immutable('x, y', name='Point')
        p = Point(1, 2)
        p2 = p.set(x=3)
        assert p2.x == 3
        assert p2.y == 2
        assert p.x == 1

    def test_set_with_no_args_returns_self(self):
        Point = immutable('x, y', name='Point')
        p = Point(1, 2)
        p2 = p.set()
        assert p is p2

    def test_set_invalid_member_raises(self):
        Point = immutable('x, y', name='Point')
        p = Point(1, 2)
        with pytest.raises(AttributeError, match="is not a member"):
            p.set(z=5)


class TestFrozenMembers:
    def test_frozen_member_cannot_be_set(self):
        Point = immutable('x, y, id_', name='Point')
        p = Point(1, 2, id_=17)
        with pytest.raises(AttributeError, match="Cannot set frozen members"):
            p.set(id_=18)

    def test_non_frozen_members_can_be_set_with_frozen_present(self):
        Point = immutable('x, y, id_', name='Point')
        p = Point(1, 2, id_=17)
        p2 = p.set(x=3)
        assert p2.x == 3
        assert p2.id_ == 17

    def test_frozen_member_preserved_on_set(self):
        Point = immutable('x, y, id_', name='Point')
        p = Point(1, 2, id_=17)
        p2 = p.set(x=10, y=20)
        assert p2.id_ == 17

    def test_multiple_frozen_members(self):
        Cls = immutable('a, b_, c_', name='Cls')
        obj = Cls(1, 2, 3)
        with pytest.raises(AttributeError, match="Cannot set frozen members"):
            obj.set(b_=99)

    def test_no_frozen_members_returns_empty_string(self):
        Point = immutable('x, y', name='Point')
        p = Point(1, 2)
        p2 = p.set(x=5)
        assert p2.x == 5


class TestVerbose:
    def test_verbose_prints_template(self, capsys):
        immutable('x, y', name='Point', verbose=True)
        captured = capsys.readouterr()
        assert 'class Point' in captured.out

    def test_verbose_false_no_output(self, capsys):
        immutable('x, y', name='Point', verbose=False)
        captured = capsys.readouterr()
        assert captured.out == ''


class TestSyntaxError:
    def test_invalid_member_name_raises_syntax_error(self):
        with pytest.raises((SyntaxError, ValueError)):
            immutable('class, def', name='Bad')


class TestReturnValue:
    def test_returns_class(self):
        Point = immutable('x, y', name='Point')
        assert isinstance(Point, type)

    def test_returned_class_has_correct_name(self):
        Point = immutable('x, y', name='Point')
        assert Point.__name__ == 'Point'
