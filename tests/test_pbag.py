import pytest
from pyrsistent import pbag, b


def test_pbag_empty():
    s = pbag([])
    assert len(s) == 0


def test_pbag_from_iterable():
    s = pbag([1, 2, 3, 1])
    assert s.count(1) == 2
    assert s.count(2) == 1
    assert s.count(3) == 1


def test_b_constructor():
    s = b(1, 2, 3, 2)
    assert s.count(2) == 2
    assert s.count(1) == 1


def test_b_empty():
    s = b()
    assert len(s) == 0


def test_add_new_element():
    s = pbag([1])
    s2 = s.add(2)
    assert s2.count(2) == 1
    assert s.count(2) == 0


def test_add_existing_element():
    s = pbag([1])
    s2 = s.add(1)
    assert s2.count(1) == 2


def test_update_with_elements():
    s = pbag([1])
    s2 = s.update([1, 2])
    assert s2.count(1) == 2
    assert s2.count(2) == 1


def test_update_with_empty():
    s = pbag([1])
    s2 = s.update([])
    assert s2 is s


def test_remove_element_once():
    s = pbag([1, 1, 2])
    s2 = s.remove(1)
    assert s2.count(1) == 1


def test_remove_last_occurrence():
    s = pbag([1, 1, 2])
    s2 = s.remove(2)
    assert 2 not in s2


def test_remove_nonexistent_raises():
    s = pbag([1, 2])
    with pytest.raises(KeyError):
        s.remove(99)


def test_count_nonexistent():
    s = pbag([1, 2])
    assert s.count(99) == 0


def test_count_existing():
    s = pbag([1, 1, 2])
    assert s.count(1) == 2


def test_len():
    s = pbag([1, 1, 2])
    assert len(s) == 3


def test_iter():
    s = pbag([1, 1, 2])
    elements = sorted(list(s))
    assert elements == [1, 1, 2]


def test_contains_true():
    s = pbag([1, 1, 2])
    assert 1 in s


def test_contains_false():
    s = pbag([1, 2])
    assert 0 not in s


def test_repr():
    s = pbag([1])
    assert repr(s) == "pbag([1])"


def test_eq_equal():
    assert pbag([0, 1, 2]) == pbag([2, 1, 0])


def test_eq_not_equal():
    assert not (pbag([1, 1, 2]) == pbag([1, 2]))


def test_eq_wrong_type():
    with pytest.raises(TypeError):
        pbag([1, 2]) == [1, 2]


def test_lt_raises():
    with pytest.raises(TypeError):
        pbag([1]) < pbag([2])


def test_le_raises():
    with pytest.raises(TypeError):
        pbag([1]) <= pbag([2])


def test_gt_raises():
    with pytest.raises(TypeError):
        pbag([1]) > pbag([2])


def test_ge_raises():
    with pytest.raises(TypeError):
        pbag([1]) >= pbag([2])


def test_add_bags():
    s = pbag([1, 2, 2]) + pbag([2, 3, 3])
    assert s.count(2) == 3
    assert s.count(3) == 2
    assert s.count(1) == 1


def test_add_bag_with_non_pbag_returns_not_implemented():
    result = pbag([1]).__add__([1, 2])
    assert result is NotImplemented


def test_sub_bags():
    s = pbag([1, 2, 2, 2, 3]) - pbag([2, 3, 3, 4])
    assert s.count(1) == 1
    assert s.count(2) == 2
    assert s.count(3) == 0


def test_sub_bag_with_non_pbag_returns_not_implemented():
    result = pbag([1]).__sub__([1])
    assert result is NotImplemented


def test_or_bags():
    s = pbag([1, 2, 2, 2]) | pbag([2, 3, 3])
    assert s.count(1) == 1
    assert s.count(2) == 3
    assert s.count(3) == 2


def test_or_bag_with_non_pbag_returns_not_implemented():
    result = pbag([1]).__or__([1])
    assert result is NotImplemented


def test_and_bags():
    s = pbag([1, 2, 2, 2]) & pbag([2, 3, 3])
    assert s.count(2) == 1
    assert 1 not in s
    assert 3 not in s


def test_and_bag_with_non_pbag_returns_not_implemented():
    result = pbag([1]).__and__([1])
    assert result is NotImplemented


def test_hash():
    s1 = pbag([1, 2])
    s2 = pbag([2, 1])
    assert hash(s1) == hash(s2)


def test_hash_usable_as_dict_key():
    m = {pbag([1, 2]): "found"}
    assert m[pbag([2, 1])] == "found"
