import pytest
from pyrsistent._pbag import PBag, b, pbag, _add_to_counters
from pyrsistent._pmap import pmap


def test_add_to_counters_new_element():
    counters = pmap()
    result = _add_to_counters(counters, 'a')
    assert result['a'] == 1


def test_add_to_counters_existing_element():
    counters = pmap({'a': 2})
    result = _add_to_counters(counters, 'a')
    assert result['a'] == 3


def test_pbag_init():
    counts = pmap({'a': 1, 'b': 2})
    bag = PBag(counts)
    assert bag._counts == counts


def test_pbag_factory_empty():
    bag = pbag([])
    assert len(bag) == 0


def test_pbag_factory_with_elements():
    bag = pbag([1, 2, 3, 1])
    assert bag.count(1) == 2
    assert bag.count(2) == 1
    assert bag.count(3) == 1


def test_b_factory():
    bag = b(1, 2, 3, 2)
    assert bag.count(1) == 1
    assert bag.count(2) == 2
    assert bag.count(3) == 1


def test_b_factory_empty():
    bag = b()
    assert len(bag) == 0


def test_add_new_element():
    bag = pbag([1])
    bag2 = bag.add(2)
    assert bag2.count(2) == 1
    assert bag2.count(1) == 1


def test_add_duplicate_element():
    bag = pbag([1])
    bag2 = bag.add(1)
    assert bag2.count(1) == 2


def test_update_with_iterable():
    bag = pbag([1])
    bag2 = bag.update([1, 2])
    assert bag2.count(1) == 2
    assert bag2.count(2) == 1


def test_update_with_empty():
    bag = pbag([1])
    bag2 = bag.update([])
    assert bag2 is bag


def test_remove_element_with_count_gt_1():
    bag = pbag([1, 1, 2])
    bag2 = bag.remove(1)
    assert bag2.count(1) == 1
    assert bag2.count(2) == 1


def test_remove_element_with_count_1():
    bag = pbag([1, 2])
    bag2 = bag.remove(2)
    assert bag2.count(2) == 0
    assert 2 not in bag2


def test_remove_nonexistent_element():
    bag = pbag([1, 2])
    with pytest.raises(KeyError):
        bag.remove(99)


def test_count_existing():
    bag = pbag([1, 1, 2])
    assert bag.count(1) == 2
    assert bag.count(2) == 1


def test_count_nonexistent():
    bag = pbag([])
    assert bag.count('x') == 0


def test_len_with_duplicates():
    bag = pbag([1, 1, 2])
    assert len(bag) == 3


def test_len_empty():
    bag = pbag([])
    assert len(bag) == 0


def test_iter_with_duplicates():
    bag = pbag([1, 1, 2])
    elements = sorted(bag)
    assert elements == [1, 1, 2]


def test_iter_empty():
    bag = pbag([])
    assert list(bag) == []


def test_iter_single():
    bag = pbag([1, 2])
    elements = sorted(bag)
    assert elements == [1, 2]


def test_contains_true():
    bag = pbag([1, 1, 2])
    assert 1 in bag
    assert 2 in bag


def test_contains_false():
    bag = pbag([1, 2])
    assert 0 not in bag


def test_repr():
    bag = pbag([1])
    r = repr(bag)
    assert r.startswith('pbag(')


def test_eq_equal():
    bag1 = pbag([0, 1, 2])
    bag2 = pbag([2, 1, 0])
    assert bag1 == bag2


def test_eq_not_equal():
    bag1 = pbag([1, 1, 2])
    bag2 = pbag([1, 2])
    assert not (bag1 == bag2)


def test_eq_type_error():
    bag = pbag([1])
    with pytest.raises(TypeError):
        bag == [1]


def test_lt_raises():
    bag1 = pbag([1])
    bag2 = pbag([2])
    with pytest.raises(TypeError):
        bag1 < bag2


def test_le_raises():
    bag1 = pbag([1])
    bag2 = pbag([2])
    with pytest.raises(TypeError):
        bag1 <= bag2


def test_gt_raises():
    bag1 = pbag([1])
    bag2 = pbag([2])
    with pytest.raises(TypeError):
        bag1 > bag2


def test_ge_raises():
    bag1 = pbag([1])
    bag2 = pbag([2])
    with pytest.raises(TypeError):
        bag1 >= bag2


def test_add_bags():
    bag1 = pbag([1, 2, 2])
    bag2 = pbag([2, 3, 3])
    result = bag1 + bag2
    assert result.count(1) == 1
    assert result.count(2) == 3
    assert result.count(3) == 2


def test_add_non_pbag_returns_not_implemented():
    bag = pbag([1])
    result = bag.__add__([1])
    assert result is NotImplemented


def test_sub_bags():
    bag1 = pbag([1, 2, 2, 2, 3])
    bag2 = pbag([2, 3, 3, 4])
    result = bag1 - bag2
    assert result.count(1) == 1
    assert result.count(2) == 2
    assert result.count(3) == 0
    assert result.count(4) == 0


def test_sub_removes_all_occurrences():
    bag1 = pbag([1, 2])
    bag2 = pbag([1, 2])
    result = bag1 - bag2
    assert len(result) == 0


def test_sub_non_pbag_returns_not_implemented():
    bag = pbag([1])
    result = bag.__sub__([1])
    assert result is NotImplemented


def test_or_union():
    bag1 = pbag([1, 2, 2, 2])
    bag2 = pbag([2, 3, 3])
    result = bag1 | bag2
    assert result.count(1) == 1
    assert result.count(2) == 3
    assert result.count(3) == 2


def test_or_non_pbag_returns_not_implemented():
    bag = pbag([1])
    result = bag.__or__([1])
    assert result is NotImplemented


def test_and_intersection():
    bag1 = pbag([1, 2, 2, 2])
    bag2 = pbag([2, 3, 3])
    result = bag1 & bag2
    assert result.count(1) == 0
    assert result.count(2) == 1
    assert result.count(3) == 0


def test_and_no_common_elements():
    bag1 = pbag([1, 2])
    bag2 = pbag([3, 4])
    result = bag1 & bag2
    assert len(result) == 0


def test_and_non_pbag_returns_not_implemented():
    bag = pbag([1])
    result = bag.__and__([1])
    assert result is NotImplemented


def test_hash():
    bag1 = pbag([1, 2])
    bag2 = pbag([2, 1])
    assert hash(bag1) == hash(bag2)


def test_hash_different_bags():
    bag1 = pbag([1, 2])
    bag2 = pbag([1, 1, 2])
    assert hash(bag1) != hash(bag2)


def test_hash_usable_as_dict_key():
    bag = pbag([1, 2])
    d = {bag: "value"}
    assert d[pbag([2, 1])] == "value"
