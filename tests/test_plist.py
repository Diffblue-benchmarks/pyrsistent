import pickle
import pytest
from pyrsistent._plist import plist, l, PList, _EmptyPList, _PListBuilder, _EMPTY_PLIST


# _PListBuilder tests

def test_plist_builder_init():
    builder = _PListBuilder()
    assert builder._head is _EMPTY_PLIST
    assert builder._tail is _EMPTY_PLIST


def test_plist_builder_append_elem():
    builder = _PListBuilder()
    result = builder.append_elem(1)
    assert result.first == 1


def test_plist_builder_append_elem_multiple():
    builder = _PListBuilder()
    builder.append_elem(1)
    builder.append_elem(2)
    result = builder.build()
    assert list(result) == [1, 2]


def test_plist_builder_append_plist():
    pl = plist([3, 4])
    builder = _PListBuilder()
    result = builder.append_plist(pl)
    assert list(result) == [3, 4]


def test_plist_builder_build_empty():
    builder = _PListBuilder()
    result = builder.build()
    assert result is _EMPTY_PLIST


def test_plist_builder_build_nonempty():
    builder = _PListBuilder()
    builder.append_elem(42)
    result = builder.build()
    assert result.first == 42


# PList.__new__ tests

def test_plist_new():
    pl = PList(1, _EMPTY_PLIST)
    assert pl.first == 1
    assert pl.rest is _EMPTY_PLIST


def test_plist_bool_true():
    pl = plist([1])
    assert bool(pl) is True


def test_plist_bool_false():
    assert bool(_EMPTY_PLIST) is False


# _EmptyPList tests

def test_empty_plist_bool():
    assert bool(_EMPTY_PLIST) is False


def test_empty_plist_first_raises():
    with pytest.raises(AttributeError):
        _ = _EMPTY_PLIST.first


def test_empty_plist_rest_returns_self():
    assert _EMPTY_PLIST.rest is _EMPTY_PLIST


# plist() factory function tests

def test_plist_empty():
    pl = plist()
    assert bool(pl) is False


def test_plist_from_iterable():
    pl = plist([1, 2, 3])
    assert list(pl) == [1, 2, 3]


def test_plist_reverse():
    pl = plist([1, 2, 3], reverse=True)
    assert list(pl) == [3, 2, 1]


def test_plist_repr():
    pl = plist([1, 2, 3])
    assert repr(pl) == "plist([1, 2, 3])"


# l() factory function tests

def test_l_creates_plist():
    pl = l(1, 2, 3)
    assert list(pl) == [1, 2, 3]


def test_l_empty():
    pl = l()
    assert bool(pl) is False


# _PListBase.__reduce__ (pickle support)

def test_plist_pickle():
    pl = plist([1, 2, 3])
    dumped = pickle.dumps(pl)
    loaded = pickle.loads(dumped)
    assert list(loaded) == [1, 2, 3]


# __len__ tests

def test_plist_len_empty():
    assert len(plist()) == 0


def test_plist_len_nonempty():
    assert len(plist([1, 2, 3])) == 3


# cons / mcons tests

def test_cons():
    pl = plist([1, 2])
    result = pl.cons(3)
    assert list(result) == [3, 1, 2]


def test_mcons():
    pl = plist([1, 2])
    result = pl.mcons([3, 4])
    assert list(result) == [4, 3, 1, 2]


def test_mcons_empty_iterable():
    pl = plist([1, 2])
    result = pl.mcons([])
    assert list(result) == [1, 2]


# reverse tests

def test_reverse():
    pl = plist([1, 2, 3])
    assert list(pl.reverse()) == [3, 2, 1]


def test_reversed_builtin():
    pl = plist([1, 2, 3])
    assert list(reversed(pl)) == [3, 2, 1]


def test_reverse_empty():
    pl = plist()
    assert list(pl.reverse()) == []


# split tests

def test_split():
    pl = plist([1, 2, 3, 4])
    left, right = pl.split(2)
    assert list(left) == [1, 2]
    assert list(right) == [3, 4]


def test_split_at_zero():
    pl = plist([1, 2, 3])
    left, right = pl.split(0)
    assert list(left) == []
    assert list(right) == [1, 2, 3]


def test_split_beyond_length():
    pl = plist([1, 2])
    left, right = pl.split(10)
    assert list(left) == [1, 2]
    assert list(right) == []


# __iter__ tests

def test_iter():
    pl = plist([10, 20, 30])
    assert list(pl) == [10, 20, 30]


def test_iter_empty():
    assert list(plist()) == []


# __lt__ tests

def test_lt():
    assert plist([1, 2]) < plist([1, 3])


def test_lt_not_implemented_for_other_types():
    result = plist([1, 2]).__lt__([1, 2])
    assert result is NotImplemented


# __eq__ tests

def test_eq_same():
    assert plist([1, 2, 3]) == plist([1, 2, 3])


def test_eq_different():
    assert plist([1, 2]) != plist([1, 3])


def test_eq_different_lengths():
    assert plist([1, 2]) != plist([1, 2, 3])


def test_eq_not_implemented_for_other_types():
    result = plist([1, 2]).__eq__([1, 2])
    assert result is NotImplemented


def test_eq_empty():
    assert plist() == plist()


def test_eq_one_empty():
    assert plist([1]) != plist()


# __getitem__ tests

def test_getitem_index():
    pl = plist([10, 20, 30])
    assert pl[0] == 10
    assert pl[1] == 20
    assert pl[2] == 30


def test_getitem_negative_index():
    pl = plist([10, 20, 30])
    assert pl[-1] == 30


def test_getitem_out_of_range():
    pl = plist([1, 2])
    with pytest.raises(IndexError):
        _ = pl[5]


def test_getitem_invalid_type():
    pl = plist([1, 2, 3])
    with pytest.raises(TypeError):
        _ = pl["a"]


def test_getitem_slice_with_start():
    pl = plist([1, 2, 3, 4])
    assert list(pl[2:]) == [3, 4]


def test_getitem_slice_general():
    pl = plist([1, 2, 3, 4])
    assert list(pl[1:3]) == [2, 3]


# _drop tests

def test_drop_negative():
    pl = plist([1, 2, 3])
    with pytest.raises(IndexError):
        pl._drop(-1)


def test_drop_zero():
    pl = plist([1, 2, 3])
    assert pl._drop(0).first == 1


def test_drop_count():
    pl = plist([1, 2, 3])
    assert pl._drop(2).first == 3


# __hash__ tests

def test_hash():
    pl = plist([1, 2, 3])
    assert hash(pl) == hash(tuple([1, 2, 3]))


def test_hash_empty():
    assert hash(plist()) == hash(tuple())


# remove tests

def test_remove_first():
    pl = plist([1, 2, 1])
    result = pl.remove(1)
    assert list(result) == [2, 1]


def test_remove_middle():
    pl = plist([1, 2, 3])
    result = pl.remove(2)
    assert list(result) == [1, 3]


def test_remove_not_found():
    pl = plist([1, 2, 3])
    with pytest.raises(ValueError):
        pl.remove(99)


def test_remove_last():
    pl = plist([1, 2, 3])
    result = pl.remove(3)
    assert list(result) == [1, 2]
