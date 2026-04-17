import pytest
from pyrsistent import pbag, b
from pyrsistent._pbag import PBag, _add_to_counters
from pyrsistent._pmap import pmap


class TestAddToCounters:
    def test_add_new_element(self):
        counters = pmap()
        result = _add_to_counters(counters, "a")
        assert result["a"] == 1

    def test_add_existing_element(self):
        counters = pmap({"a": 1})
        result = _add_to_counters(counters, "a")
        assert result["a"] == 2


class TestPBagInit:
    def test_init_with_empty_pmap(self):
        bag = PBag(pmap())
        assert len(bag) == 0

    def test_init_with_counts(self):
        bag = PBag(pmap({"a": 2, "b": 1}))
        assert bag.count("a") == 2
        assert bag.count("b") == 1


class TestPBagAdd:
    def test_add_element_to_empty_bag(self):
        bag = pbag([])
        result = bag.add(1)
        assert result.count(1) == 1

    def test_add_duplicate_element(self):
        bag = pbag([1])
        result = bag.add(1)
        assert result.count(1) == 2

    def test_add_different_element(self):
        bag = pbag([1])
        result = bag.add(2)
        assert result.count(1) == 1
        assert result.count(2) == 1


class TestPBagUpdate:
    def test_update_with_elements(self):
        bag = pbag([1])
        result = bag.update([1, 2])
        assert result.count(1) == 2
        assert result.count(2) == 1

    def test_update_with_empty_iterable(self):
        bag = pbag([1])
        result = bag.update([])
        assert result is bag

    def test_update_with_multiple_duplicates(self):
        bag = pbag([1, 2])
        result = bag.update([2, 3, 3])
        assert result.count(2) == 2
        assert result.count(3) == 2


class TestPBagRemove:
    def test_remove_element_with_count_one(self):
        bag = pbag([1, 2])
        result = bag.remove(1)
        assert 1 not in result
        assert 2 in result

    def test_remove_element_with_count_greater_than_one(self):
        bag = pbag([1, 1, 2])
        result = bag.remove(1)
        assert result.count(1) == 1
        assert result.count(2) == 1

    def test_remove_nonexistent_element_raises(self):
        bag = pbag([1, 2])
        with pytest.raises(KeyError):
            bag.remove(99)


class TestPBagCount:
    def test_count_existing_element(self):
        bag = pbag([1, 1, 2])
        assert bag.count(1) == 2

    def test_count_nonexistent_element(self):
        bag = pbag([1])
        assert bag.count(99) == 0

    def test_count_in_empty_bag(self):
        bag = pbag([])
        assert bag.count("anything") == 0


class TestPBagLen:
    def test_len_empty_bag(self):
        assert len(pbag([])) == 0

    def test_len_with_duplicates(self):
        assert len(pbag([1, 1, 2])) == 3

    def test_len_no_duplicates(self):
        assert len(pbag([1, 2, 3])) == 3


class TestPBagIter:
    def test_iter_empty(self):
        assert list(pbag([])) == []

    def test_iter_with_duplicates(self):
        result = sorted(pbag([1, 1, 2]))
        assert result == [1, 1, 2]

    def test_iter_single_element(self):
        assert list(pbag([42])) == [42]


class TestPBagContains:
    def test_contains_present_element(self):
        bag = pbag([1, 2, 3])
        assert 1 in bag

    def test_contains_absent_element(self):
        bag = pbag([1, 2])
        assert 0 not in bag

    def test_contains_in_empty_bag(self):
        bag = pbag([])
        assert 1 not in bag


class TestPBagRepr:
    def test_repr_empty(self):
        assert repr(pbag([])) == "pbag([])"

    def test_repr_single_element(self):
        assert repr(pbag([1])) == "pbag([1])"

    def test_repr_with_duplicates(self):
        r = repr(pbag([1, 1]))
        assert r == "pbag([1, 1])"


class TestPBagEq:
    def test_equal_bags(self):
        assert pbag([1, 2]) == pbag([2, 1])

    def test_unequal_bags_different_counts(self):
        assert not (pbag([1, 1, 2]) == pbag([1, 2]))

    def test_eq_raises_for_non_pbag(self):
        with pytest.raises(TypeError):
            pbag([1]) == [1]


class TestPBagLt:
    def test_lt_raises(self):
        with pytest.raises(TypeError):
            pbag([1]) < pbag([2])

    def test_le_raises(self):
        with pytest.raises(TypeError):
            pbag([1]) <= pbag([2])

    def test_gt_raises(self):
        with pytest.raises(TypeError):
            pbag([1]) > pbag([2])

    def test_ge_raises(self):
        with pytest.raises(TypeError):
            pbag([1]) >= pbag([2])


class TestPBagAdd_Op:
    def test_add_two_bags(self):
        result = pbag([1, 2, 2]) + pbag([2, 3, 3])
        assert result.count(1) == 1
        assert result.count(2) == 3
        assert result.count(3) == 2

    def test_add_empty_bags(self):
        result = pbag([]) + pbag([])
        assert len(result) == 0

    def test_add_with_non_pbag_returns_not_implemented(self):
        result = pbag([1]).__add__([1])
        assert result is NotImplemented


class TestPBagSub:
    def test_sub_basic(self):
        result = pbag([1, 2, 2, 2, 3]) - pbag([2, 3, 3, 4])
        assert result.count(1) == 1
        assert result.count(2) == 2
        assert result.count(3) == 0

    def test_sub_removes_element_entirely(self):
        result = pbag([1, 2]) - pbag([2, 2])
        assert 2 not in result
        assert result.count(1) == 1

    def test_sub_with_non_pbag_returns_not_implemented(self):
        result = pbag([1]).__sub__([1])
        assert result is NotImplemented

    def test_sub_empty_from_bag(self):
        result = pbag([1, 2]) - pbag([])
        assert result.count(1) == 1
        assert result.count(2) == 1


class TestPBagOr:
    def test_or_union(self):
        result = pbag([1, 2, 2, 2]) | pbag([2, 3, 3])
        assert result.count(1) == 1
        assert result.count(2) == 3
        assert result.count(3) == 2

    def test_or_with_disjoint(self):
        result = pbag([1]) | pbag([2])
        assert result.count(1) == 1
        assert result.count(2) == 1

    def test_or_with_non_pbag_returns_not_implemented(self):
        result = pbag([1]).__or__([1])
        assert result is NotImplemented


class TestPBagAnd:
    def test_and_intersection(self):
        result = pbag([1, 2, 2, 2]) & pbag([2, 3, 3])
        assert result.count(1) == 0
        assert result.count(2) == 1
        assert result.count(3) == 0

    def test_and_with_no_overlap(self):
        result = pbag([1]) & pbag([2])
        assert len(result) == 0

    def test_and_with_non_pbag_returns_not_implemented(self):
        result = pbag([1]).__and__([1])
        assert result is NotImplemented


class TestPBagHash:
    def test_hash_equal_bags_have_same_hash(self):
        assert hash(pbag([1, 2])) == hash(pbag([2, 1]))

    def test_hash_different_bags_likely_different_hash(self):
        # Not guaranteed but very likely for different bags
        h1 = hash(pbag([1, 2]))
        h2 = hash(pbag([1, 1, 2]))
        # Just ensure hash is callable and returns int
        assert isinstance(h1, int)
        assert isinstance(h2, int)

    def test_usable_as_dict_key(self):
        d = {pbag([1, 2]): "value"}
        assert d[pbag([2, 1])] == "value"


class TestBFactory:
    def test_b_creates_bag(self):
        bag = b(1, 2, 3, 2)
        assert bag.count(1) == 1
        assert bag.count(2) == 2
        assert bag.count(3) == 1

    def test_b_empty(self):
        bag = b()
        assert len(bag) == 0


class TestPbagFactory:
    def test_pbag_from_list(self):
        bag = pbag([1, 2, 3, 2])
        assert bag.count(2) == 2
        assert len(bag) == 4

    def test_pbag_empty_list(self):
        bag = pbag([])
        assert len(bag) == 0

    def test_pbag_from_tuple(self):
        bag = pbag((1, 1, 2))
        assert bag.count(1) == 2
        assert bag.count(2) == 1
