"""Tests for the immutable function and related functionality."""

import pytest
from pyrsistent._immutable import immutable


class TestImmutableBasic:
    """Tests for basic immutable class creation."""

    def test_immutable_creates_class_with_string_members(self):
        """Test that immutable creates a class with string members."""
        Point = immutable('x, y', name='Point')
        p = Point(1, 2)
        assert p.x == 1
        assert p.y == 2

    def test_immutable_with_comma_separated_members(self):
        """Test immutable handles comma-separated member strings."""
        Point = immutable('x,y,z', name='Point')
        p = Point(1, 2, 3)
        assert p.x == 1
        assert p.y == 2
        assert p.z == 3

    def test_immutable_with_space_separated_members(self):
        """Test immutable handles space-separated member strings."""
        Point = immutable('x y z', name='Point')
        p = Point(1, 2, 3)
        assert p.x == 1
        assert p.y == 2
        assert p.z == 3

    def test_immutable_with_list_members(self):
        """Test immutable works with list of members."""
        Point = immutable(['x', 'y'], name='Point')
        p = Point(1, 2)
        assert p.x == 1
        assert p.y == 2

    def test_immutable_empty_members(self):
        """Test immutable with empty members."""
        Empty = immutable('', name='Empty')
        e = Empty()
        assert isinstance(e, tuple)

    def test_immutable_default_name(self):
        """Test immutable uses default name."""
        Cls = immutable('x, y')
        assert Cls.__name__ == 'Immutable'
        p = Cls(1, 2)
        assert p.x == 1
        assert p.y == 2

    def test_immutable_single_member(self):
        """Test immutable with single member."""
        Single = immutable('x', name='Single')
        s = Single(42)
        assert s.x == 42


class TestImmutableSet:
    """Tests for the set method of immutable classes."""

    def test_set_returns_new_instance_with_modified_field(self):
        """Test set method returns new instance with modified field."""
        Point = immutable('x, y', name='Point')
        p1 = Point(1, 2)
        p2 = p1.set(x=3)
        assert p1.x == 1
        assert p1.y == 2
        assert p2.x == 3
        assert p2.y == 2
        assert p1 is not p2

    def test_set_with_no_kwargs_returns_self(self):
        """Test set with no kwargs returns same instance."""
        Point = immutable('x, y', name='Point')
        p1 = Point(1, 2)
        p2 = p1.set()
        assert p1 is p2

    def test_set_with_multiple_fields(self):
        """Test set can modify multiple fields."""
        Point = immutable('x, y, z', name='Point')
        p1 = Point(1, 2, 3)
        p2 = p1.set(x=10, z=30)
        assert p2.x == 10
        assert p2.y == 2
        assert p2.z == 30

    def test_set_with_invalid_member_raises_error(self):
        """Test set raises error for invalid member."""
        Point = immutable('x, y', name='Point')
        p = Point(1, 2)
        with pytest.raises(AttributeError, match="'z' is not a member"):
            p.set(z=3)

    def test_set_with_multiple_invalid_members(self):
        """Test set raises error mentioning invalid members."""
        Point = immutable('x, y', name='Point')
        p = Point(1, 2)
        with pytest.raises(AttributeError, match="is not a member"):
            p.set(z=3, w=4)


class TestImmutableFrozenMembers:
    """Tests for frozen members in immutable classes."""

    def test_frozen_member_cannot_be_set(self):
        """Test that frozen members (ending with _) cannot be modified."""
        Point = immutable('x, y, id_', name='Point')
        p = Point(1, 2, id_=17)
        with pytest.raises(AttributeError, match="Cannot set frozen members id_"):
            p.set(id_=18)

    def test_frozen_member_preserves_value(self):
        """Test that frozen member value is preserved in set."""
        Point = immutable('x, y, id_', name='Point')
        p1 = Point(1, 2, id_=17)
        p2 = p1.set(x=3)
        assert p2.id_ == 17
        assert p2.x == 3
        assert p2.y == 2

    def test_multiple_frozen_members(self):
        """Test multiple frozen members."""
        Data = immutable('x, id_, y, uuid_', name='Data')
        d = Data(1, id_=10, y=2, uuid_=100)
        with pytest.raises(AttributeError, match="Cannot set frozen members"):
            d.set(id_=20)
        with pytest.raises(AttributeError, match="Cannot set frozen members"):
            d.set(uuid_=200)

    def test_frozen_and_non_frozen_same_call(self):
        """Test setting frozen member along with non-frozen raises error."""
        Point = immutable('x, y, id_', name='Point')
        p = Point(1, 2, id_=17)
        with pytest.raises(AttributeError, match="Cannot set frozen members"):
            p.set(x=5, id_=18)

    def test_non_frozen_with_underscore_in_middle(self):
        """Test that underscore in middle doesn't make member frozen."""
        Data = immutable('x_val, y_value', name='Data')
        d = Data(1, 2)
        # Neither x_val nor y_value should be frozen since only trailing _ marks frozen
        d2 = d.set(x_val=10)
        assert d2.x_val == 10


class TestImmutableRepr:
    """Tests for immutable class representation."""

    def test_repr_shows_class_name(self):
        """Test repr uses class name not ImmutableBase."""
        Point = immutable('x, y', name='Point')
        p = Point(1, 2)
        repr_str = repr(p)
        assert 'Point' in repr_str
        assert 'ImmutableBase' not in repr_str
        assert 'x=1' in repr_str or '1' in repr_str
        assert 'y=2' in repr_str or '2' in repr_str

    def test_repr_custom_class_name(self):
        """Test repr with custom class name."""
        Vector = immutable('a, b', name='Vector')
        v = Vector(3, 4)
        repr_str = repr(v)
        assert 'Vector' in repr_str
        assert 'ImmutableBase' not in repr_str


class TestImmutableInheritance:
    """Tests for using immutable as a base class."""

    def test_inherit_from_immutable(self):
        """Test inheriting from immutable class."""
        BasePoint = immutable('x, y')

        class Point(BasePoint):
            __slots__ = tuple()

        p = Point(1, 2)
        assert p.x == 1
        assert p.y == 2

    def test_inherited_set_method_works(self):
        """Test set method works on inherited class."""
        BasePoint = immutable('x, y')

        class Point(BasePoint):
            __slots__ = tuple()

        p1 = Point(1, 2)
        p2 = p1.set(x=3)
        assert isinstance(p2, Point)
        assert p2.x == 3
        assert p2.y == 2

    def test_override_in_subclass(self):
        """Test custom __new__ in subclass."""
        BasePoint = immutable('x, y')

        class PositivePoint(BasePoint):
            __slots__ = tuple()

            def __new__(cls, x, y):
                if x > 0 and y > 0:
                    return super(PositivePoint, cls).__new__(cls, x, y)
                raise ValueError('Coordinates must be positive!')

        p = PositivePoint(1, 2)
        assert p.x == 1
        assert p.y == 2

        with pytest.raises(ValueError, match='Coordinates must be positive!'):
            PositivePoint(-1, 2)


class TestImmutableVerbose:
    """Tests for verbose mode."""

    def test_verbose_true_prints_template(self, capsys):
        """Test verbose mode prints the generated template."""
        immutable('x, y', name='Point', verbose=True)
        captured = capsys.readouterr()
        assert 'class Point' in captured.out
        assert 'namedtuple' in captured.out
        assert 'def set' in captured.out

    def test_verbose_false_no_print(self, capsys):
        """Test verbose mode off doesn't print."""
        immutable('x, y', name='Point', verbose=False)
        captured = capsys.readouterr()
        assert captured.out == ''


class TestImmutableErrorHandling:
    """Tests for error handling in immutable."""

    def test_invalid_class_name_raises_syntax_error(self):
        """Test invalid class name raises SyntaxError."""
        with pytest.raises(SyntaxError):
            immutable('x, y', name='123Invalid')

    def test_invalid_member_name_raises_error(self):
        """Test invalid member name raises ValueError."""
        with pytest.raises(ValueError):
            immutable('x, 123invalid', name='Point')


class TestImmutableEdgeCases:
    """Tests for edge cases."""

    def test_members_with_extra_whitespace(self):
        """Test members string with extra whitespace."""
        Point = immutable('  x  ,  y  ,  z  ', name='Point')
        p = Point(1, 2, 3)
        assert p.x == 1
        assert p.y == 2
        assert p.z == 3

    def test_empty_tuple_creation(self):
        """Test creating empty immutable class."""
        Empty = immutable('', name='Empty')
        e1 = Empty()
        e2 = Empty()
        assert e1 == e2

    def test_many_members(self):
        """Test immutable with many members."""
        members = ', '.join(f'm{i}' for i in range(20))
        Cls = immutable(members, name='Many')
        values = tuple(range(20))
        obj = Cls(*values)
        for i in range(20):
            assert getattr(obj, f'm{i}') == i

    def test_special_characters_in_repr(self):
        """Test repr handles special values."""
        Data = immutable('value', name='Data')
        d = Data("test'string")
        repr_str = repr(d)
        assert 'Data' in repr_str
