"""Tests for the PBag persistent bag/multiset type."""
import pytest
from pyrsistent import pbag, b, pmap
from pyrsistent._pbag import PBag, _add_to_counters


class TestAddToCounters:
    """Tests for the _add_to_counters helper function."""

    def test_add_to_empty_counters(self):
        """Test adding an element to empty counters."""
        counters = pmap()
        result = _add_to_counters(counters, 'a')
        assert result.get('a') == 1

    def test_add_to_existing_element(self):
        """Test incrementing count of existing element."""
        counters = pmap({'a': 2})
        result = _add_to_counters(counters, 'a')
        assert result.get('a') == 3


class TestPBagInit:
    """Tests for PBag initialization."""

    def test_init_with_pmap(self):
        """Test initializing PBag with a pmap."""
        counts = pmap({1: 2, 2: 1})
        bag = PBag(counts)
        assert bag._counts is counts

    def test_init_with_empty_pmap(self):
        """Test initializing PBag with empty pmap."""
        counts = pmap()
        bag = PBag(counts)
        assert bag._counts is counts


class TestPBagAdd:
    """Tests for PBag.add method."""

    def test_add_to_empty_bag(self):
        """Test adding element to empty bag."""
        bag = pbag([])
        result = bag.add(1)
        assert result.count(1) == 1

    def test_add_to_existing_element(self):
        """Test adding duplicate element."""
        bag = pbag([1, 2])
        result = bag.add(1)
        assert result.count(1) == 2
        assert result.count(2) == 1


class TestPBagUpdate:
    """Tests for PBag.update method."""

    def test_update_with_empty_iterable(self):
        """Test update with empty iterable returns same bag."""
        bag = pbag([1, 2])
        result = bag.update([])
        assert result is bag

    def test_update_with_nonempty_iterable(self):
        """Test update with elements."""
        bag = pbag([1])
        result = bag.update([1, 2])
        assert result.count(1) == 2
        assert result.count(2) == 1

    def test_update_with_none_like_iterable(self):
        """Test update with falsy iterable."""
        bag = pbag([1, 2])
        result = bag.update(())
        assert result is bag


class TestPBagRemove:
    """Tests for PBag.remove method."""

    def test_remove_nonexistent_element_raises_keyerror(self):
        """Test removing nonexistent element raises KeyError."""
        bag = pbag([1, 2])
        with pytest.raises(KeyError):
            bag.remove(3)

    def test_remove_element_with_count_one(self):
        """Test removing element that appears once."""
        bag = pbag([1, 2])
        result = bag.remove(1)
        assert 1 not in result
        assert result.count(2) == 1

    def test_remove_element_with_count_greater_than_one(self):
        """Test removing element that appears multiple times."""
        bag = pbag([1, 1, 2])
        result = bag.remove(1)
        assert result.count(1) == 1
        assert result.count(2) == 1

    def test_remove_from_single_element_bag(self):
        """Test removing only element from bag."""
        bag = pbag([1])
        result = bag.remove(1)
        assert len(result) == 0

    def test_remove_all_instances_of_element(self):
        """Test removing all instances of an element."""
        bag = pbag([1, 1, 1, 2])
        result = bag.remove(1).remove(1).remove(1)
        assert 1 not in result
        assert result.count(2) == 1


class TestPBagCount:
    """Tests for PBag.count method."""

    def test_count_nonexistent_element(self):
        """Test counting nonexistent element returns 0."""
        bag = pbag([1, 2])
        assert bag.count(3) == 0

    def test_count_existing_element(self):
        """Test counting existing element."""
        bag = pbag([1, 1, 2])
        assert bag.count(1) == 2


class TestPBagLen:
    """Tests for PBag.__len__ method."""

    def test_len_empty_bag(self):
        """Test length of empty bag."""
        bag = pbag([])
        assert len(bag) == 0

    def test_len_with_duplicates(self):
        """Test length includes duplicates."""
        bag = pbag([1, 1, 2])
        assert len(bag) == 3


class TestPBagIter:
    """Tests for PBag.__iter__ method."""

    def test_iter_empty_bag(self):
        """Test iterating empty bag."""
        bag = pbag([])
        assert list(bag) == []

    def test_iter_with_duplicates(self):
        """Test iteration includes duplicates."""
        bag = pbag([1, 1, 2])
        result = sorted(list(bag))
        assert result == [1, 1, 2]

    def test_iter_multiple_different_elements(self):
        """Test iteration with multiple different elements."""
        bag = pbag([1, 2, 3])
        result = sorted(list(bag))
        assert result == [1, 2, 3]


class TestPBagContains:
    """Tests for PBag.__contains__ method."""

    def test_contains_existing_element(self):
        """Test element in bag."""
        bag = pbag([1, 2])
        assert 1 in bag

    def test_contains_nonexistent_element(self):
        """Test element not in bag."""
        bag = pbag([1, 2])
        assert 3 not in bag


class TestPBagRepr:
    """Tests for PBag.__repr__ method."""

    def test_repr_empty_bag(self):
        """Test repr of empty bag."""
        bag = pbag([])
        assert repr(bag) == "pbag([])"

    def test_repr_with_elements(self):
        """Test repr includes elements."""
        bag = pbag([1, 2])
        assert "pbag(" in repr(bag)
        assert "1" in repr(bag)
        assert "2" in repr(bag)


class TestPBagEq:
    """Tests for PBag.__eq__ method."""

    def test_eq_same_counts(self):
        """Test equality with same element counts."""
        bag1 = pbag([1, 2, 2])
        bag2 = pbag([2, 1, 2])
        assert bag1 == bag2

    def test_eq_different_counts(self):
        """Test inequality with different counts."""
        bag1 = pbag([1, 1, 2])
        bag2 = pbag([1, 2])
        assert bag1 != bag2

    def test_eq_with_non_pbag_raises_typeerror(self):
        """Test equality with non-PBag raises TypeError."""
        bag = pbag([1])
        with pytest.raises(TypeError):
            bag == [1]

    def test_eq_empty_bags(self):
        """Test empty bags are equal."""
        bag1 = pbag([])
        bag2 = pbag([])
        assert bag1 == bag2


class TestPBagOrdering:
    """Tests for PBag ordering operations."""

    def test_lt_raises_typeerror(self):
        """Test less-than raises TypeError."""
        bag1 = pbag([1])
        bag2 = pbag([2])
        with pytest.raises(TypeError):
            bag1 < bag2

    def test_le_raises_typeerror(self):
        """Test less-than-equal raises TypeError."""
        bag1 = pbag([1])
        bag2 = pbag([2])
        with pytest.raises(TypeError):
            bag1 <= bag2

    def test_gt_raises_typeerror(self):
        """Test greater-than raises TypeError."""
        bag1 = pbag([1])
        bag2 = pbag([2])
        with pytest.raises(TypeError):
            bag1 > bag2

    def test_ge_raises_typeerror(self):
        """Test greater-than-equal raises TypeError."""
        bag1 = pbag([1])
        bag2 = pbag([2])
        with pytest.raises(TypeError):
            bag1 >= bag2


class TestPBagAddOperator:
    """Tests for PBag.__add__ (union) operation."""

    def test_add_two_bags(self):
        """Test adding two bags combines counts."""
        bag1 = pbag([1, 2, 2])
        bag2 = pbag([2, 3, 3])
        result = bag1 + bag2
        assert result.count(1) == 1
        assert result.count(2) == 3
        assert result.count(3) == 2

    def test_add_with_non_pbag_returns_notimplemented(self):
        """Test adding non-PBag returns NotImplemented."""
        bag = pbag([1])
        result = bag.__add__([1, 2])
        assert result is NotImplemented

    def test_add_empty_bags(self):
        """Test adding empty bags."""
        bag1 = pbag([])
        bag2 = pbag([])
        result = bag1 + bag2
        assert len(result) == 0


class TestPBagSub:
    """Tests for PBag.__sub__ (difference) operation."""

    def test_sub_removes_elements(self):
        """Test subtracting bag removes elements."""
        bag1 = pbag([1, 2, 2, 2, 3])
        bag2 = pbag([2, 3, 3, 4])
        result = bag1 - bag2
        assert result.count(1) == 1
        assert result.count(2) == 2
        assert result.count(3) == 0

    def test_sub_with_non_pbag_returns_notimplemented(self):
        """Test subtracting non-PBag returns NotImplemented."""
        bag = pbag([1])
        result = bag.__sub__([1])
        assert result is NotImplemented

    def test_sub_removes_element_not_in_result(self):
        """Test subtraction removes element completely."""
        bag1 = pbag([1, 2])
        bag2 = pbag([2, 3])
        result = bag1 - bag2
        assert 2 not in result
        assert result.count(1) == 1

    def test_sub_result_uses_evolver_remove(self):
        """Test subtraction path that removes element."""
        bag1 = pbag([1, 2, 2])
        bag2 = pbag([2, 2])
        result = bag1 - bag2
        assert 2 not in result
        assert result.count(1) == 1


class TestPBagOr:
    """Tests for PBag.__or__ (union) operation."""

    def test_or_keeps_max_count(self):
        """Test union keeps maximum count of each element."""
        bag1 = pbag([1, 2, 2, 2])
        bag2 = pbag([2, 3, 3])
        result = bag1 | bag2
        assert result.count(1) == 1
        assert result.count(2) == 3
        assert result.count(3) == 2

    def test_or_with_non_pbag_returns_notimplemented(self):
        """Test union with non-PBag returns NotImplemented."""
        bag = pbag([1])
        result = bag.__or__([1])
        assert result is NotImplemented

    def test_or_empty_bags(self):
        """Test union of empty bags."""
        bag1 = pbag([])
        bag2 = pbag([])
        result = bag1 | bag2
        assert len(result) == 0

    def test_or_with_different_elements(self):
        """Test union with completely different elements."""
        bag1 = pbag([1, 2])
        bag2 = pbag([3, 4])
        result = bag1 | bag2
        assert result.count(1) == 1
        assert result.count(2) == 1
        assert result.count(3) == 1
        assert result.count(4) == 1


class TestPBagAnd:
    """Tests for PBag.__and__ (intersection) operation."""

    def test_and_keeps_min_count(self):
        """Test intersection keeps minimum count of common elements."""
        bag1 = pbag([1, 2, 2, 2])
        bag2 = pbag([2, 3, 3])
        result = bag1 & bag2
        assert result.count(2) == 1
        assert 1 not in result
        assert 3 not in result

    def test_and_with_non_pbag_returns_notimplemented(self):
        """Test intersection with non-PBag returns NotImplemented."""
        bag = pbag([1])
        result = bag.__and__([1])
        assert result is NotImplemented

    def test_and_no_common_elements(self):
        """Test intersection with no common elements."""
        bag1 = pbag([1, 2])
        bag2 = pbag([3, 4])
        result = bag1 & bag2
        assert len(result) == 0

    def test_and_empty_bag(self):
        """Test intersection with empty bag."""
        bag1 = pbag([1, 2])
        bag2 = pbag([])
        result = bag1 & bag2
        assert len(result) == 0


class TestPBagHash:
    """Tests for PBag.__hash__ method."""

    def test_hash_equal_bags_same_hash(self):
        """Test equal bags have same hash."""
        bag1 = pbag([1, 2])
        bag2 = pbag([2, 1])
        assert hash(bag1) == hash(bag2)

    def test_hash_can_be_used_as_dict_key(self):
        """Test bag can be used as dict key."""
        bag = pbag([1, 2])
        d = {bag: "value"}
        assert d[pbag([2, 1])] == "value"

    def test_hash_different_bags_likely_different_hash(self):
        """Test different bags likely have different hash."""
        bag1 = pbag([1, 1, 2])
        bag2 = pbag([1, 2])
        # Note: Different bags can have same hash, but unlikely
        # We just verify they both produce hashes
        hash(bag1)
        hash(bag2)


class TestPBagFactoryB:
    """Tests for the b() factory function."""

    def test_b_creates_bag_with_args(self):
        """Test b() creates bag from arguments."""
        result = b(1, 2, 3, 2)
        assert result.count(1) == 1
        assert result.count(2) == 2
        assert result.count(3) == 1

    def test_b_empty(self):
        """Test b() with no arguments."""
        result = b()
        assert len(result) == 0


class TestPBagFactoryPbag:
    """Tests for the pbag() factory function."""

    def test_pbag_from_list(self):
        """Test pbag() from list."""
        result = pbag([1, 2, 3, 2])
        assert result.count(1) == 1
        assert result.count(2) == 2
        assert result.count(3) == 1

    def test_pbag_empty_returns_empty_pbag(self):
        """Test pbag() with empty iterable returns singleton."""
        result1 = pbag([])
        result2 = pbag(())
        assert len(result1) == 0
        assert len(result2) == 0
        assert result1._counts is result2._counts

    def test_pbag_from_generator(self):
        """Test pbag() from generator."""
        gen = (x for x in [1, 2, 1])
        result = pbag(gen)
        assert result.count(1) == 2
        assert result.count(2) == 1

    def test_pbag_with_strings(self):
        """Test pbag() with string elements."""
        result = pbag(['a', 'b', 'a'])
        assert result.count('a') == 2
        assert result.count('b') == 1


class TestPBagIntegration:
    """Integration tests combining multiple operations."""

    def test_add_update_remove_sequence(self):
        """Test sequence of add, update, remove operations."""
        bag = pbag([1])
        bag = bag.add(1)
        bag = bag.update([2, 2])
        bag = bag.remove(1)
        assert bag.count(1) == 1
        assert bag.count(2) == 2

    def test_bag_operations_preserve_immutability(self):
        """Test that operations don't modify original bag."""
        original = pbag([1, 2])
        modified = original.add(3)
        assert 3 not in original
        assert 3 in modified

    def test_complex_multiset_operations(self):
        """Test complex combinations of set operations."""
        bag1 = pbag([1, 2, 2])
        bag2 = pbag([2, 3, 3])
        bag3 = pbag([1, 3])

        union = bag1 + bag2
        difference = union - bag3

        # union has: 1 (count 1), 2 (count 3), 3 (count 2)
        # subtracting [1, 3]: removes 1 once, removes 3 once
        assert difference.count(1) == 0
        assert difference.count(2) == 3
        assert difference.count(3) == 1
