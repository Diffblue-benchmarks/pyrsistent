import pytest
from pyrsistent._pbag import PBag, b, pbag, _add_to_counters
from pyrsistent._pmap import pmap


# _add_to_counters

def test_add_to_counters_new_element():
    counters = pmap()
    result = _add_to_counters(counters, 'a')
    assert result['a'] == 1


def test_add_to_counters_existing_element():
    counters = pmap({'a': 2})
    result = _add_to_counters(counters, 'a')
    assert result['a'] == 3


# PBag.__init__

def test_pbag_init_stores_counts():
    counts = pmap({'x': 3})
    bag = PBag(counts)
    assert bag._counts == counts


# pbag factory

def test_pbag_empty():
    bag = pbag([])
    assert len(bag) == 0


def test_pbag_from_list():
    bag = pbag([1, 2, 2, 3])
    assert bag.count(1) == 1
    assert bag.count(2) == 2
    assert bag.count(3) == 1


def test_pbag_returns_empty_singleton():
    assert pbag([]) is pbag([])


# b factory

def test_b_creates_bag():
    bag = b(1, 2, 3, 2)
    assert bag.count(1) == 1
    assert bag.count(2) == 2
    assert bag.count(3) == 1


def test_b_empty():
    bag = b()
    assert len(bag) == 0


# PBag.add

def test_add_new_element():
    bag = pbag([1])
    bag2 = bag.add(2)
    assert bag2.count(2) == 1
    assert bag2.count(1) == 1


def test_add_existing_element():
    bag = pbag([1])
    bag2 = bag.add(1)
    assert bag2.count(1) == 2


def test_add_returns_new_bag():
    bag = pbag([1])
    bag2 = bag.add(1)
    assert bag is not bag2


# PBag.update

def test_update_with_elements():
    bag = pbag([1])
    bag2 = bag.update([1, 2])
    assert bag2.count(1) == 2
    assert bag2.count(2) == 1


def test_update_with_empty_iterable():
    bag = pbag([1, 2])
    bag2 = bag.update([])
    assert bag2 is bag


def test_update_returns_new_bag_when_non_empty():
    bag = pbag([1])
    bag2 = bag.update([3])
    assert bag is not bag2


# PBag.remove

def test_remove_element_with_count_one():
    bag = pbag([1, 2])
    bag2 = bag.remove(2)
    assert 2 not in bag2
    assert bag2.count(2) == 0


def test_remove_element_with_count_greater_than_one():
    bag = pbag([1, 1, 2])
    bag2 = bag.remove(1)
    assert bag2.count(1) == 1


def test_remove_nonexistent_element_raises():
    bag = pbag([1, 2])
    with pytest.raises(KeyError):
        bag.remove(99)


def test_remove_returns_new_bag():
    bag = pbag([1, 2])
    bag2 = bag.remove(1)
    assert bag is not bag2


# PBag.count

def test_count_existing_element():
    bag = pbag([1, 1, 2])
    assert bag.count(1) == 2


def test_count_nonexistent_element():
    bag = pbag([])
    assert bag.count('non-existent') == 0


# PBag.__len__

def test_len_empty():
    bag = pbag([])
    assert len(bag) == 0


def test_len_with_duplicates():
    bag = pbag([1, 1, 2])
    assert len(bag) == 3


def test_len_no_duplicates():
    bag = pbag([1, 2, 3])
    assert len(bag) == 3


# PBag.__iter__

def test_iter_all_elements():
    bag = pbag([1, 1, 2])
    elements = sorted(bag)
    assert elements == [1, 1, 2]


def test_iter_single_element():
    bag = pbag([1, 2])
    elements = sorted(bag)
    assert elements == [1, 2]


def test_iter_empty():
    bag = pbag([])
    assert list(bag) == []


# PBag.__contains__

def test_contains_true():
    bag = pbag([1, 1, 2])
    assert 1 in bag


def test_contains_false():
    bag = pbag([1, 2])
    assert 0 not in bag


# PBag.__repr__

def test_repr_non_empty():
    bag = pbag([1])
    r = repr(bag)
    assert r.startswith('pbag(')


def test_repr_empty():
    bag = pbag([])
    assert repr(bag) == 'pbag([])'


# PBag.__eq__

def test_eq_same_elements():
    assert pbag([0, 1, 2]) == pbag([2, 1, 0])


def test_eq_different_counts():
    assert not (pbag([1, 1, 2]) == pbag([1, 2]))


def test_eq_non_pbag_raises():
    bag = pbag([1, 2])
    with pytest.raises(TypeError):
        bag == [1, 2]


# PBag.__lt__

def test_lt_raises():
    bag = pbag([1, 2])
    with pytest.raises(TypeError):
        bag < pbag([1])


def test_le_raises():
    bag = pbag([1, 2])
    with pytest.raises(TypeError):
        bag <= pbag([1])


def test_gt_raises():
    bag = pbag([1, 2])
    with pytest.raises(TypeError):
        bag > pbag([1])


def test_ge_raises():
    bag = pbag([1, 2])
    with pytest.raises(TypeError):
        bag >= pbag([1])


# PBag.__add__

def test_add_operator_combines():
    result = pbag([1, 2, 2]) + pbag([2, 3, 3])
    assert result.count(1) == 1
    assert result.count(2) == 3
    assert result.count(3) == 2


def test_add_operator_with_non_pbag():
    bag = pbag([1, 2])
    assert bag.__add__([1, 2]) is NotImplemented


def test_add_operator_disjoint():
    result = pbag([1]) + pbag([2])
    assert result.count(1) == 1
    assert result.count(2) == 1


# PBag.__sub__

def test_sub_operator_removes():
    result = pbag([1, 2, 2, 2, 3]) - pbag([2, 3, 3, 4])
    assert result.count(1) == 1
    assert result.count(2) == 2
    assert result.count(3) == 0


def test_sub_operator_removes_element_completely():
    result = pbag([1, 2]) - pbag([1])
    assert 1 not in result
    assert result.count(2) == 1


def test_sub_operator_with_non_pbag():
    bag = pbag([1, 2])
    assert bag.__sub__([1]) is NotImplemented


def test_sub_operator_extra_in_other():
    result = pbag([1]) - pbag([1, 1])
    assert result.count(1) == 0


# PBag.__or__

def test_or_operator_union():
    result = pbag([1, 2, 2, 2]) | pbag([2, 3, 3])
    assert result.count(1) == 1
    assert result.count(2) == 3
    assert result.count(3) == 2


def test_or_operator_with_non_pbag():
    bag = pbag([1, 2])
    assert bag.__or__([1]) is NotImplemented


def test_or_operator_disjoint():
    result = pbag([1]) | pbag([2])
    assert result.count(1) == 1
    assert result.count(2) == 1


# PBag.__and__

def test_and_operator_intersection():
    result = pbag([1, 2, 2, 2]) & pbag([2, 3, 3])
    assert result.count(2) == 1
    assert result.count(1) == 0
    assert result.count(3) == 0


def test_and_operator_with_non_pbag():
    bag = pbag([1, 2])
    assert bag.__and__([1]) is NotImplemented


def test_and_operator_no_common():
    result = pbag([1]) & pbag([2])
    assert len(result) == 0


def test_and_operator_multiple_common():
    result = pbag([1, 1, 2]) & pbag([1, 1, 1, 2, 2])
    assert result.count(1) == 2
    assert result.count(2) == 1


# PBag.__hash__

def test_hash_equal_bags_same_hash():
    bag1 = pbag([1, 2, 2])
    bag2 = pbag([2, 1, 2])
    assert hash(bag1) == hash(bag2)


def test_hash_usable_as_dict_key():
    bag = pbag([1, 2])
    d = {bag: 'value'}
    assert d[pbag([2, 1])] == 'value'


def test_hash_different_bags_likely_different():
    bag1 = pbag([1, 1, 2])
    bag2 = pbag([1, 2])
    assert hash(bag1) != hash(bag2)
