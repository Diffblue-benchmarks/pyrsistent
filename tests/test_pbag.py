"""Tests for pyrsistent PBag (persistent bag/multiset) implementation."""
import pytest
from pyrsistent import pbag, b, pmap


class TestPBagConstruction:
    """Tests for PBag construction via factory functions."""

    def test_pbag_empty(self):
        """Test creating an empty pbag."""
        bag = pbag([])
        assert len(bag) == 0

    def test_pbag_with_elements(self):
        """Test creating a pbag with elements."""
        bag = pbag([1, 2, 3, 1])
        assert len(bag) == 4
        assert bag.count(1) == 2
        assert bag.count(2) == 1
        assert bag.count(3) == 1

    def test_b_factory_function(self):
        """Test the b() factory function."""
        bag = b(1, 2, 3, 2)
        assert len(bag) == 4
        assert bag.count(2) == 2

    def test_b_empty(self):
        """Test the b() factory function with no args."""
        bag = b()
        assert len(bag) == 0


class TestPBagAdd:
    """Tests for PBag.add method."""

    def test_add_to_empty(self):
        """Test adding an element to an empty bag."""
        bag = pbag([])
        new_bag = bag.add(1)
        assert len(new_bag) == 1
        assert new_bag.count(1) == 1
        # Original bag unchanged
        assert len(bag) == 0

    def test_add_duplicate(self):
        """Test adding a duplicate element."""
        bag = pbag([1])
        new_bag = bag.add(1)
        assert len(new_bag) == 2
        assert new_bag.count(1) == 2

    def test_add_new_element(self):
        """Test adding a new element."""
        bag = pbag([1])
        new_bag = bag.add(2)
        assert len(new_bag) == 2
        assert new_bag.count(1) == 1
        assert new_bag.count(2) == 1


class TestPBagUpdate:
    """Tests for PBag.update method."""

    def test_update_with_elements(self):
        """Test updating a bag with multiple elements."""
        bag = pbag([1])
        new_bag = bag.update([1, 2])
        assert len(new_bag) == 3
        assert new_bag.count(1) == 2
        assert new_bag.count(2) == 1

    def test_update_with_empty(self):
        """Test updating a bag with empty iterable returns same bag."""
        bag = pbag([1, 2])
        new_bag = bag.update([])
        assert new_bag is bag

    def test_update_empty_bag(self):
        """Test updating an empty bag."""
        bag = pbag([])
        new_bag = bag.update([1, 2, 3])
        assert len(new_bag) == 3


class TestPBagRemove:
    """Tests for PBag.remove method."""

    def test_remove_one_of_many(self):
        """Test removing one instance of a repeated element."""
        bag = pbag([1, 1, 2])
        new_bag = bag.remove(1)
        assert new_bag.count(1) == 1
        assert new_bag.count(2) == 1
        assert len(new_bag) == 2

    def test_remove_last_instance(self):
        """Test removing the last instance of an element."""
        bag = pbag([1, 1, 2])
        new_bag = bag.remove(2)
        assert new_bag.count(1) == 2
        assert new_bag.count(2) == 0
        assert 2 not in new_bag
        assert len(new_bag) == 2

    def test_remove_nonexistent(self):
        """Test removing a non-existent element raises KeyError."""
        bag = pbag([1, 2])
        with pytest.raises(KeyError):
            bag.remove(3)


class TestPBagCount:
    """Tests for PBag.count method."""

    def test_count_nonexistent(self):
        """Test counting a non-existent element returns 0."""
        bag = pbag([])
        assert bag.count('non-existent') == 0

    def test_count_existing(self):
        """Test counting an existing element."""
        bag = pbag([1, 1, 2])
        assert bag.count(1) == 2
        assert bag.count(2) == 1


class TestPBagLen:
    """Tests for PBag.__len__ method."""

    def test_len_empty(self):
        """Test length of empty bag."""
        bag = pbag([])
        assert len(bag) == 0

    def test_len_with_duplicates(self):
        """Test length includes duplicates."""
        bag = pbag([1, 1, 2])
        assert len(bag) == 3


class TestPBagIter:
    """Tests for PBag.__iter__ method."""

    def test_iter_empty(self):
        """Test iterating empty bag."""
        bag = pbag([])
        assert list(bag) == []

    def test_iter_with_duplicates(self):
        """Test iterating bag with duplicates yields all elements."""
        bag = pbag([1, 1, 2])
        elements = list(bag)
        assert len(elements) == 3
        assert elements.count(1) == 2
        assert elements.count(2) == 1

    def test_iter_single_elements(self):
        """Test iterating bag with single elements."""
        bag = pbag([1, 2])
        elements = list(bag)
        assert len(elements) == 2
        assert 1 in elements
        assert 2 in elements


class TestPBagContains:
    """Tests for PBag.__contains__ method."""

    def test_contains_existing(self):
        """Test checking if an existing element is in the bag."""
        bag = pbag([1, 1, 2])
        assert 1 in bag
        assert 2 in bag

    def test_contains_nonexistent(self):
        """Test checking if a non-existent element is in the bag."""
        bag = pbag([1, 2])
        assert 0 not in bag


class TestPBagRepr:
    """Tests for PBag.__repr__ method."""

    def test_repr_empty(self):
        """Test repr of empty bag."""
        bag = pbag([])
        assert repr(bag) == "pbag([])"

    def test_repr_with_elements(self):
        """Test repr of bag with elements."""
        bag = pbag([1])
        assert repr(bag) == "pbag([1])"


class TestPBagEquality:
    """Tests for PBag.__eq__ method."""

    def test_equal_bags(self):
        """Test equality of equivalent bags."""
        bag1 = pbag([2, 1, 0])
        bag2 = pbag([0, 1, 2])
        assert bag1 == bag2

    def test_unequal_bags_different_counts(self):
        """Test inequality when counts differ."""
        bag1 = pbag([1, 1, 2])
        bag2 = pbag([1, 2])
        assert not (bag1 == bag2)

    def test_eq_with_non_pbag(self):
        """Test equality comparison with non-PBag raises TypeError."""
        bag = pbag([1, 2])
        with pytest.raises(TypeError):
            bag == [1, 2]


class TestPBagOrdering:
    """Tests for PBag ordering methods."""

    def test_lt_raises_typeerror(self):
        """Test that less-than comparison raises TypeError."""
        bag1 = pbag([1, 2])
        bag2 = pbag([2, 3])
        with pytest.raises(TypeError, match='PBags are not orderable'):
            bag1 < bag2


class TestPBagAddition:
    """Tests for PBag.__add__ method."""

    def test_add_bags(self):
        """Test combining two bags."""
        bag1 = pbag([1, 2, 2])
        bag2 = pbag([2, 3, 3])
        result = bag1 + bag2
        assert result.count(1) == 1
        assert result.count(2) == 3
        assert result.count(3) == 2

    def test_add_with_non_pbag(self):
        """Test adding with non-PBag returns NotImplemented."""
        bag = pbag([1, 2])
        result = bag.__add__([3, 4])
        assert result is NotImplemented


class TestPBagSubtraction:
    """Tests for PBag.__sub__ method."""

    def test_sub_bags(self):
        """Test subtracting one bag from another."""
        bag1 = pbag([1, 2, 2, 2, 3])
        bag2 = pbag([2, 3, 3, 4])
        result = bag1 - bag2
        assert result.count(1) == 1
        assert result.count(2) == 2
        assert result.count(3) == 0
        assert 3 not in result

    def test_sub_with_non_pbag(self):
        """Test subtracting with non-PBag returns NotImplemented."""
        bag = pbag([1, 2])
        result = bag.__sub__([1])
        assert result is NotImplemented

    def test_sub_removes_element_completely(self):
        """Test subtraction removing element completely when count goes to zero."""
        bag1 = pbag([1, 2])
        bag2 = pbag([2, 2, 2])
        result = bag1 - bag2
        assert result.count(1) == 1
        assert 2 not in result


class TestPBagUnion:
    """Tests for PBag.__or__ method."""

    def test_union_bags(self):
        """Test union of two bags (keeps max count)."""
        bag1 = pbag([1, 2, 2, 2])
        bag2 = pbag([2, 3, 3])
        result = bag1 | bag2
        assert result.count(1) == 1
        assert result.count(2) == 3
        assert result.count(3) == 2

    def test_union_with_non_pbag(self):
        """Test union with non-PBag returns NotImplemented."""
        bag = pbag([1, 2])
        result = bag.__or__([3])
        assert result is NotImplemented


class TestPBagIntersection:
    """Tests for PBag.__and__ method."""

    def test_intersection_bags(self):
        """Test intersection of two bags (keeps min count)."""
        bag1 = pbag([1, 2, 2, 2])
        bag2 = pbag([2, 3, 3])
        result = bag1 & bag2
        assert 1 not in result
        assert result.count(2) == 1
        assert 3 not in result

    def test_intersection_with_non_pbag(self):
        """Test intersection with non-PBag returns NotImplemented."""
        bag = pbag([1, 2])
        result = bag.__and__([1])
        assert result is NotImplemented

    def test_intersection_empty_result(self):
        """Test intersection resulting in empty bag."""
        bag1 = pbag([1, 2])
        bag2 = pbag([3, 4])
        result = bag1 & bag2
        assert len(result) == 0


class TestPBagHash:
    """Tests for PBag.__hash__ method."""

    def test_hash_usable_as_dict_key(self):
        """Test PBag can be used as dictionary key."""
        m = {pbag([1, 2]): "it's here!"}
        assert m[pbag([2, 1])] == "it's here!"

    def test_hash_different_for_different_bags(self):
        """Test different bags have different hashes (usually)."""
        bag1 = pbag([1, 2])
        bag2 = pbag([1, 1, 2])
        assert bag2 not in {bag1: "test"}

    def test_hash_same_for_equal_bags(self):
        """Test equal bags have same hash."""
        bag1 = pbag([1, 2])
        bag2 = pbag([2, 1])
        assert hash(bag1) == hash(bag2)
