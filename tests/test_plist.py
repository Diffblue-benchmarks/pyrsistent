import pickle
import pytest
from pyrsistent._plist import PList, _EmptyPList, _PListBuilder, _PListBase, plist, l, _EMPTY_PLIST


# --- plist factory ---

def test_plist_empty():
    pl = plist()
    assert list(pl) == []


def test_plist_from_iterable():
    pl = plist([1, 2, 3])
    assert list(pl) == [1, 2, 3]


def test_plist_reverse_false():
    pl = plist([1, 2, 3], reverse=False)
    assert list(pl) == [1, 2, 3]


def test_plist_reverse_true():
    pl = plist([1, 2, 3], reverse=True)
    assert list(pl) == [3, 2, 1]


# --- l factory ---

def test_l_empty():
    pl = l()
    assert list(pl) == []


def test_l_elements():
    pl = l(1, 2, 3)
    assert list(pl) == [1, 2, 3]


# --- PList.__new__ ---

def test_plist_new_creates_instance():
    pl = PList(1, _EMPTY_PLIST)
    assert pl.first == 1
    assert pl.rest is _EMPTY_PLIST


def test_plist_new_nested():
    inner = PList(2, _EMPTY_PLIST)
    outer = PList(1, inner)
    assert outer.first == 1
    assert outer.rest.first == 2


# --- PList.__bool__ ---

def test_plist_bool_true():
    pl = PList(1, _EMPTY_PLIST)
    assert bool(pl) is True


def test_plist_nonzero_true():
    pl = PList(1, _EMPTY_PLIST)
    assert pl.__nonzero__() is True


# --- _EmptyPList.__bool__ ---

def test_empty_plist_bool_false():
    assert bool(_EMPTY_PLIST) is False


def test_empty_plist_nonzero_false():
    assert _EMPTY_PLIST.__nonzero__() is False


# --- _EmptyPList.first ---

def test_empty_plist_first_raises():
    with pytest.raises(AttributeError, match="Empty PList has no first"):
        _ = _EMPTY_PLIST.first


# --- _EmptyPList.rest ---

def test_empty_plist_rest_returns_self():
    assert _EMPTY_PLIST.rest is _EMPTY_PLIST


# --- _PListBase.__len__ ---

def test_len_empty():
    assert len(plist()) == 0


def test_len_nonempty():
    assert len(plist([1, 2, 3])) == 3


# --- _PListBase.__repr__ ---

def test_repr():
    pl = plist([1, 2, 3])
    assert repr(pl) == "plist([1, 2, 3])"


def test_str():
    pl = plist([1, 2])
    assert str(pl) == "plist([1, 2])"


# --- _PListBase.__iter__ ---

def test_iter_empty():
    assert list(plist()) == []


def test_iter_nonempty():
    assert list(plist([10, 20, 30])) == [10, 20, 30]


# --- _PListBase.cons ---

def test_cons_to_empty():
    pl = plist().cons(1)
    assert list(pl) == [1]


def test_cons_prepends():
    pl = plist([1, 2]).cons(3)
    assert list(pl) == [3, 1, 2]


# --- _PListBase.mcons ---

def test_mcons_empty_iterable():
    pl = plist([1, 2])
    result = pl.mcons([])
    assert list(result) == [1, 2]


def test_mcons_reverses_iterable():
    pl = plist([1, 2])
    result = pl.mcons([3, 4])
    assert list(result) == [4, 3, 1, 2]


# --- _PListBase.reverse ---

def test_reverse_empty():
    assert list(plist().reverse()) == []


def test_reverse_nonempty():
    assert list(plist([1, 2, 3]).reverse()) == [3, 2, 1]


def test_reversed_builtin():
    pl = plist([1, 2, 3])
    assert list(reversed(pl)) == [3, 2, 1]


# --- _PListBase.split ---

def test_split_in_middle():
    left, right = plist([1, 2, 3, 4]).split(2)
    assert list(left) == [1, 2]
    assert list(right) == [3, 4]


def test_split_at_zero():
    left, right = plist([1, 2, 3]).split(0)
    assert list(left) == []
    assert list(right) == [1, 2, 3]


def test_split_beyond_length():
    original = plist([1, 2])
    left, right = original.split(10)
    assert left is original
    assert list(right) == []


def test_split_at_length():
    left, right = plist([1, 2, 3]).split(3)
    assert list(left) == [1, 2, 3]
    assert list(right) == []


# --- _PListBase.__lt__ ---

def test_lt_less():
    assert plist([1, 2]) < plist([1, 3])


def test_lt_equal():
    assert not (plist([1, 2]) < plist([1, 2]))


def test_lt_not_plist():
    result = plist([1, 2]).__lt__([1, 3])
    assert result is NotImplemented


# --- _PListBase.__eq__ ---

def test_eq_equal():
    assert plist([1, 2, 3]) == plist([1, 2, 3])


def test_eq_not_equal_elements():
    assert not (plist([1, 2]) == plist([1, 3]))


def test_eq_different_lengths():
    assert not (plist([1, 2]) == plist([1, 2, 3]))


def test_eq_empty():
    assert plist() == plist()


def test_eq_not_plist():
    result = plist([1, 2]).__eq__([1, 2])
    assert result is NotImplemented


# --- _PListBase.__getitem__ ---

def test_getitem_positive_index():
    pl = plist([10, 20, 30])
    assert pl[0] == 10
    assert pl[1] == 20
    assert pl[2] == 30


def test_getitem_negative_index():
    pl = plist([10, 20, 30])
    assert pl[-1] == 30
    assert pl[-3] == 10


def test_getitem_out_of_range():
    pl = plist([1, 2, 3])
    with pytest.raises(IndexError, match="PList index out of range"):
        _ = pl[5]


def test_getitem_non_integral_raises():
    pl = plist([1, 2, 3])
    with pytest.raises(TypeError, match="cannot be interpreted as an index"):
        _ = pl["a"]


def test_getitem_slice_start_only():
    pl = plist([1, 2, 3, 4])
    result = pl[2:]
    assert list(result) == [3, 4]


def test_getitem_slice_full():
    pl = plist([1, 2, 3, 4])
    result = pl[1:3]
    assert list(result) == [2, 3]


def test_getitem_slice_step():
    pl = plist([1, 2, 3, 4])
    result = pl[::2]
    assert list(result) == [1, 3]


# --- _PListBase._drop ---

def test_drop_zero():
    pl = plist([1, 2, 3])
    assert pl._drop(0).first == 1


def test_drop_some():
    pl = plist([1, 2, 3])
    assert pl._drop(2).first == 3


def test_drop_negative_raises():
    pl = plist([1, 2, 3])
    with pytest.raises(IndexError, match="PList index out of range"):
        pl._drop(-1)


# --- _PListBase.__hash__ ---

def test_hash_same_list():
    pl1 = plist([1, 2, 3])
    pl2 = plist([1, 2, 3])
    assert hash(pl1) == hash(pl2)


def test_hash_empty():
    assert hash(plist()) == hash(tuple())


def test_hash_usable_as_dict_key():
    pl = plist([1, 2])
    d = {pl: "value"}
    assert d[pl] == "value"


# --- _PListBase.remove ---

def test_remove_first_element():
    result = plist([1, 2, 3]).remove(1)
    assert list(result) == [2, 3]


def test_remove_middle_element():
    result = plist([1, 2, 3]).remove(2)
    assert list(result) == [1, 3]


def test_remove_last_element():
    result = plist([1, 2, 3]).remove(3)
    assert list(result) == [1, 2]


def test_remove_first_occurrence_only():
    result = plist([1, 2, 1]).remove(1)
    assert list(result) == [2, 1]


def test_remove_not_found():
    with pytest.raises(ValueError, match="not found in PList"):
        plist([1, 2, 3]).remove(99)


# --- _PListBase.__reduce__ (pickle) ---

def test_pickle_roundtrip():
    pl = plist([1, 2, 3])
    data = pickle.dumps(pl)
    restored = pickle.loads(data)
    assert restored == pl


def test_pickle_empty():
    pl = plist()
    data = pickle.dumps(pl)
    restored = pickle.loads(data)
    assert restored == pl


# --- _PListBuilder ---

def test_builder_build_empty():
    builder = _PListBuilder()
    result = builder.build()
    assert result is _EMPTY_PLIST


def test_builder_append_elem():
    builder = _PListBuilder()
    builder.append_elem(1)
    builder.append_elem(2)
    builder.append_elem(3)
    result = builder.build()
    assert list(result) == [1, 2, 3]


def test_builder_append_plist():
    pl = plist([3, 4])
    builder = _PListBuilder()
    builder.append_plist(pl)
    result = builder.build()
    assert result is pl


def test_builder_append_elem_multiple():
    builder = _PListBuilder()
    for i in range(5):
        builder.append_elem(i)
    assert list(builder.build()) == [0, 1, 2, 3, 4]
