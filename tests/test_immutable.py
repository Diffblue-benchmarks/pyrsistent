"""Tests for pyrsistent._immutable module."""
import pytest
from pyrsistent._immutable import immutable


class TestImmutable:
    """Tests for the immutable function."""

    def test_immutable_with_string_members_comma_separated(self):
        """Test creating immutable class with comma-separated string members."""
        Point = immutable('x, y', name='Point')
        p = Point(1, 2)

        assert p.x == 1
        assert p.y == 2

    def test_immutable_with_string_members_space_separated(self):
        """Test creating immutable class with space-separated string members."""
        Point = immutable('x y', name='Point')
        p = Point(3, 4)

        assert p.x == 3
        assert p.y == 4

    def test_immutable_with_list_members(self):
        """Test creating immutable class with list of members."""
        Point = immutable(['x', 'y'], name='Point')
        p = Point(5, 6)

        assert p.x == 5
        assert p.y == 6

    def test_immutable_set_method_creates_new_instance(self):
        """Test that set() creates a new instance with updated values."""
        Point = immutable('x, y', name='Point')
        p = Point(1, 2)
        p2 = p.set(x=10)

        assert p.x == 1
        assert p2.x == 10
        assert p2.y == 2
        assert p is not p2

    def test_immutable_set_with_no_kwargs_returns_self(self):
        """Test that set() with no arguments returns same instance."""
        Point = immutable('x, y', name='Point')
        p = Point(1, 2)
        p2 = p.set()

        assert p is p2

    def test_immutable_set_raises_for_invalid_member(self):
        """Test that set() raises AttributeError for non-existent member."""
        Point = immutable('x, y', name='Point')
        p = Point(1, 2)

        with pytest.raises(AttributeError, match="'z' is not a member"):
            p.set(z=3)

    def test_immutable_repr(self):
        """Test that repr shows custom class name."""
        Point = immutable('x, y', name='Point')
        p = Point(1, 2)

        assert repr(p) == 'Point(x=1, y=2)'

    def test_immutable_with_no_members(self):
        """Test creating immutable class with no members."""
        Empty = immutable('', name='Empty')
        e = Empty()

        assert repr(e) == 'Empty()'

    def test_immutable_verbose_output(self, capsys):
        """Test that verbose=True prints the template."""
        Point = immutable('x, y', name='Point', verbose=True)
        captured = capsys.readouterr()

        assert 'class Point' in captured.out
        assert 'def set(self' in captured.out

    def test_immutable_default_name(self):
        """Test that default name is 'Immutable'."""
        ImmutableClass = immutable('a, b')
        i = ImmutableClass(1, 2)

        assert repr(i) == 'Immutable(a=1, b=2)'


class TestFrozenMembers:
    """Tests for frozen member functionality."""

    def test_frozen_member_cannot_be_updated(self):
        """Test that frozen members (trailing underscore) cannot be set."""
        Point = immutable('x, y, id_', name='Point')
        p = Point(1, 2, id_=17)

        with pytest.raises(AttributeError, match="Cannot set frozen members id_"):
            p.set(id_=18)

    def test_frozen_member_allows_other_updates(self):
        """Test that non-frozen members can still be updated."""
        Point = immutable('x, y, id_', name='Point')
        p = Point(1, 2, id_=17)
        p2 = p.set(x=3)

        assert p2.x == 3
        assert p2.y == 2
        assert p2.id_ == 17

    def test_multiple_frozen_members(self):
        """Test with multiple frozen members."""
        Record = immutable('data, id_, timestamp_', name='Record')
        r = Record('test', id_=1, timestamp_=100)

        with pytest.raises(AttributeError, match="Cannot set frozen members"):
            r.set(id_=2)

        with pytest.raises(AttributeError, match="Cannot set frozen members"):
            r.set(timestamp_=200)

        r2 = r.set(data='updated')
        assert r2.data == 'updated'
        assert r2.id_ == 1
        assert r2.timestamp_ == 100

    def test_only_frozen_members(self):
        """Test immutable with only frozen members."""
        Constant = immutable('id_, value_', name='Constant')
        c = Constant(id_=1, value_=42)

        with pytest.raises(AttributeError, match="Cannot set frozen members"):
            c.set(id_=2)

        with pytest.raises(AttributeError, match="Cannot set frozen members"):
            c.set(value_=100)


class TestInheritance:
    """Tests for inheritance from immutable classes."""

    def test_subclass_can_override_new(self):
        """Test that subclasses can override __new__ for validation."""
        class PositivePoint(immutable('x, y')):
            __slots__ = tuple()

            def __new__(cls, x, y):
                if x > 0 and y > 0:
                    return super(PositivePoint, cls).__new__(cls, x, y)
                raise ValueError('Coordinates must be positive!')

        p = PositivePoint(1, 2)
        assert p.x == 1
        assert p.y == 2

        with pytest.raises(ValueError, match='Coordinates must be positive'):
            PositivePoint(-1, 2)

    def test_subclass_set_uses_subclass_new(self):
        """Test that set() on subclass uses the subclass __new__."""
        class PositivePoint(immutable('x, y')):
            __slots__ = tuple()

            def __new__(cls, x, y):
                if x > 0 and y > 0:
                    return super(PositivePoint, cls).__new__(cls, x, y)
                raise ValueError('Coordinates must be positive!')

        p = PositivePoint(1, 2)
        p2 = p.set(x=3)
        assert p2.x == 3
        assert isinstance(p2, PositivePoint)

        with pytest.raises(ValueError, match='Coordinates must be positive'):
            p.set(y=-3)

    def test_subclass_repr_shows_subclass_name(self):
        """Test that repr shows subclass name, not base name."""
        class MyPoint(immutable('x, y')):
            __slots__ = tuple()

        p = MyPoint(1, 2)
        assert 'MyPoint' in repr(p)
