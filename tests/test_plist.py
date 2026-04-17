import pickle
import pytest
from pyrsistent._plist import plist, l, PList, _EmptyPList, _PListBuilder, _EMPTY_PLIST


# --- _PListBuilder tests ---

def test_plist_builder_init():
    builder = _PListBuilder()
    assert builder._head is _EMPTY_PLIST
    assert builder._tail is _EMPTY_PLIST


def test_plist_builder_append_elem_single():
    builder = _PListBuilder()
    result = builder.append_elem(1)
    assert list(result) == [1]


def test_plist_builder_append_elem_multiple():
    builder = _PListBuilder()
    builder.append_elem(1)
    builder.append_elem(2)
    result = builder.build()
    assert list(result) == [1, 2]


def test_plist_builder_append_plist():
    builder = _PListBuilder()
    pl = plist([3, 4])
    builder.append_plist(pl)
    result = builder.build()
    assert list(result) == [3, 4]


def test_plist_builder_build_empty():
    builder = _PListBuilder()
    result = builder.build()
    assert result is _EMPTY_PLIST


def test_plist_builder_build_after_appends():
    builder = _PListBuilder()
    builder.append_elem(10)
    builder.append_elem(20)
    result = builder.build()
    assert list(result) == [10, 20]


# --- plist factory function tests ---

def test_plist_empty():
    pl = plist()
    assert list(pl) == []


def test_plist_from_list():
    pl = plist([1, 2, 3])
    assert list(pl) == [1, 2, 3]


def test_plist_reverse():
    pl = plist([1, 2, 3], reverse=True)
    assert list(pl) == [3, 2, 1]


def test_plist_from_generator():
    pl = plist(x for x in range(3))
    assert list(pl) == [0, 1, 2]


# --- l factory function tests ---

def test_l_creates_plist():
    pl = l(1, 2, 3)
    assert list(pl) == [1, 2, 3]


def test_l_empty():
    pl = l()
    assert list(pl) == []


# --- PList.__new__ tests ---

def test_plist_new_creates_instance():
    pl = PList(1, _EMPTY_PLIST)
    assert pl.first == 1
    assert pl.rest is _EMPTY_PLIST


def test_plist_new_nested():
    inner = PList(2, _EMPTY_PLIST)
    outer = PList(1, inner)
    assert outer.first == 1
    assert outer.rest.first == 2


# --- PList.__bool__ tests ---

def test_plist_bool_true():
    pl = plist([1])
    assert bool(pl) is True


def test_plist_bool_false_empty():
    pl = plist([])
    assert bool(pl) is False


# --- _EmptyPList tests ---

def test_empty_plist_bool_false():
    assert bool(_EMPTY_PLIST) is False


def test_empty_plist_first_raises():
    with pytest.raises(AttributeError):
        _ = _EMPTY_PLIST.first


def test_empty_plist_rest_returns_self():
    assert _EMPTY_PLIST.rest is _EMPTY_PLIST


# --- __reduce__ (pickling) tests ---

def test_plist_pickle_roundtrip():
    pl = plist([1, 2, 3])
    pickled = pickle.dumps(pl)
    restored = pickle.loads(pickled)
    assert list(restored) == [1, 2, 3]


def test_empty_plist_pickle_roundtrip():
    pl = plist([])
    pickled = pickle.dumps(pl)
    restored = pickle.loads(pickled)
    assert list(restored) == []


# --- __len__ tests ---

def test_plist_len_empty():
    assert len(plist()) == 0


def test_plist_len_nonempty():
    assert len(plist([1, 2, 3])) == 3


def test_plist_len_single():
    assert len(plist([42])) == 1


# --- __repr__ tests ---

def test_plist_repr():
    pl = plist([1, 2, 3])
    assert repr(pl) == "plist([1, 2, 3])"


def test_plist_repr_empty():
    pl = plist()
    assert repr(pl) == "plist([])"


def test_plist_str():
    pl = plist([1, 2])
    assert str(pl) == "plist([1, 2])"


# --- cons tests ---

def test_cons_on_empty():
    pl = plist()
    result = pl.cons(1)
    assert list(result) == [1]


def test_cons_on_nonempty():
    pl = plist([1, 2])
    result = pl.cons(3)
    assert list(result) == [3, 1, 2]


# --- mcons tests ---

def test_mcons_basic():
    pl = plist([1, 2])
    result = pl.mcons([3, 4])
    assert list(result) == [4, 3, 1, 2]


def test_mcons_empty_iterable():
    pl = plist([1, 2])
    result = pl.mcons([])
    assert list(result) == [1, 2]


def test_mcons_on_empty_plist():
    pl = plist()
    result = pl.mcons([1, 2])
    assert list(result) == [2, 1]


# --- reverse tests ---

def test_reverse_basic():
    pl = plist([1, 2, 3])
    assert list(pl.reverse()) == [3, 2, 1]


def test_reverse_empty():
    pl = plist()
    assert list(pl.reverse()) == []


def test_reverse_single():
    pl = plist([42])
    assert list(pl.reverse()) == [42]


def test_reversed_builtin():
    pl = plist([1, 2, 3])
    assert list(reversed(pl)) == [3, 2, 1]


# --- split tests ---

def test_split_middle():
    pl = plist([1, 2, 3, 4])
    left, right = pl.split(2)
    assert list(left) == [1, 2]
    assert list(right) == [3, 4]


def test_split_at_zero():
    pl = plist([1, 2, 3])
    left, right = pl.split(0)
    assert list(left) == []
    assert list(right) == [1, 2, 3]


def test_split_beyond_end():
    pl = plist([1, 2])
    left, right = pl.split(10)
    assert list(left) == [1, 2]
    assert list(right) == []


def test_split_at_length():
    pl = plist([1, 2, 3])
    left, right = pl.split(3)
    assert list(left) == [1, 2, 3]
    assert list(right) == []


# --- __iter__ tests ---

def test_iter_empty():
    pl = plist()
    assert list(pl) == []


def test_iter_nonempty():
    pl = plist([1, 2, 3])
    items = list(pl)
    assert items == [1, 2, 3]


# --- __lt__ tests ---

def test_lt_less():
    assert plist([1, 2]) < plist([1, 3])


def test_lt_equal():
    assert not (plist([1, 2]) < plist([1, 2]))


def test_lt_greater():
    assert not (plist([2]) < plist([1]))


def test_lt_not_implemented_for_non_plist():
    result = plist([1]).__lt__([1])
    assert result is NotImplemented


# --- __eq__ tests ---

def test_eq_same_elements():
    assert plist([1, 2, 3]) == plist([1, 2, 3])


def test_eq_different_elements():
    assert not (plist([1, 2]) == plist([1, 3]))


def test_eq_different_lengths():
    assert not (plist([1, 2]) == plist([1, 2, 3]))


def test_eq_both_empty():
    assert plist() == plist()


def test_eq_not_implemented_for_non_plist():
    result = plist([1]).__eq__([1])
    assert result is NotImplemented


# --- __getitem__ tests ---

def test_getitem_basic():
    pl = plist([10, 20, 30])
    assert pl[0] == 10
    assert pl[1] == 20
    assert pl[2] == 30


def test_getitem_negative():
    pl = plist([10, 20, 30])
    assert pl[-1] == 30
    assert pl[-2] == 20


def test_getitem_out_of_range():
    pl = plist([1, 2])
    with pytest.raises(IndexError):
        _ = pl[5]


def test_getitem_non_integral_raises():
    pl = plist([1, 2])
    with pytest.raises(TypeError):
        _ = pl["a"]


def test_getitem_slice_with_start_only():
    pl = plist([1, 2, 3, 4])
    result = pl[2:]
    assert list(result) == [3, 4]


def test_getitem_slice_general():
    pl = plist([1, 2, 3, 4])
    result = pl[1:3]
    assert list(result) == [2, 3]


def test_getitem_slice_with_step():
    pl = plist([1, 2, 3, 4])
    result = pl[::2]
    assert list(result) == [1, 3]


# --- _drop tests ---

def test_drop_zero():
    pl = plist([1, 2, 3])
    result = pl._drop(0)
    assert list(result) == [1, 2, 3]


def test_drop_positive():
    pl = plist([1, 2, 3])
    result = pl._drop(1)
    assert list(result) == [2, 3]


def test_drop_negative_raises():
    pl = plist([1, 2, 3])
    with pytest.raises(IndexError):
        pl._drop(-1)


# --- __hash__ tests ---

def test_hash_same_lists():
    pl1 = plist([1, 2, 3])
    pl2 = plist([1, 2, 3])
    assert hash(pl1) == hash(pl2)


def test_hash_in_set():
    pl = plist([1, 2])
    s = {pl}
    assert pl in s


def test_hash_empty():
    pl = plist()
    assert hash(pl) == hash(tuple())


# --- remove tests ---

def test_remove_first_occurrence():
    pl = plist([1, 2, 1])
    result = pl.remove(1)
    assert list(result) == [2, 1]


def test_remove_only_element():
    pl = plist([5])
    result = pl.remove(5)
    assert list(result) == []


def test_remove_not_found():
    pl = plist([1, 2, 3])
    with pytest.raises(ValueError):
        pl.remove(99)


def test_remove_middle():
    pl = plist([1, 2, 3])
    result = pl.remove(2)
    assert list(result) == [1, 3]


def test_remove_last():
    pl = plist([1, 2, 3])
    result = pl.remove(3)
    assert list(result) == [1, 2]
