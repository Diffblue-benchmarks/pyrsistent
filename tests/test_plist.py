import pickle
import pytest
from pyrsistent import plist, l, PList


class TestPlistFactory:
    def test_plist_empty(self):
        pl = plist()
        assert len(pl) == 0
        assert list(pl) == []

    def test_plist_from_iterable(self):
        pl = plist([1, 2, 3])
        assert list(pl) == [1, 2, 3]

    def test_plist_reverse(self):
        pl = plist([1, 2, 3], reverse=True)
        assert list(pl) == [3, 2, 1]

    def test_l_factory(self):
        pl = l(1, 2, 3)
        assert list(pl) == [1, 2, 3]

    def test_l_factory_empty(self):
        pl = l()
        assert len(pl) == 0


class TestPListNew:
    def test_plist_has_first_and_rest(self):
        pl = plist([1, 2, 3])
        assert pl.first == 1
        assert list(pl.rest) == [2, 3]


class TestPListBool:
    def test_nonempty_is_truthy(self):
        assert bool(plist([1])) is True

    def test_empty_is_falsy(self):
        assert bool(plist()) is False


class TestEmptyPList:
    def test_first_raises(self):
        with pytest.raises(AttributeError, match="Empty PList has no first"):
            plist().first

    def test_rest_returns_self(self):
        empty = plist()
        assert empty.rest is empty


class TestPListLen:
    def test_len_empty(self):
        assert len(plist()) == 0

    def test_len_nonempty(self):
        assert len(plist([1, 2, 3])) == 3


class TestPListRepr:
    def test_repr_empty(self):
        assert repr(plist()) == "plist([])"

    def test_repr_nonempty(self):
        assert repr(plist([1, 2, 3])) == "plist([1, 2, 3])"


class TestPListCons:
    def test_cons_to_empty(self):
        pl = plist().cons(1)
        assert list(pl) == [1]

    def test_cons_to_nonempty(self):
        pl = plist([1, 2]).cons(3)
        assert list(pl) == [3, 1, 2]


class TestPListMcons:
    def test_mcons_multiple(self):
        pl = plist([1, 2]).mcons([3, 4])
        assert list(pl) == [4, 3, 1, 2]

    def test_mcons_empty_iterable(self):
        pl = plist([1, 2]).mcons([])
        assert list(pl) == [1, 2]


class TestPListReverse:
    def test_reverse(self):
        pl = plist([1, 2, 3]).reverse()
        assert list(pl) == [3, 2, 1]

    def test_reverse_empty(self):
        pl = plist().reverse()
        assert list(pl) == []

    def test_reversed_builtin(self):
        pl = reversed(plist([1, 2, 3]))
        assert list(pl) == [3, 2, 1]


class TestPListSplit:
    def test_split_middle(self):
        left, right = plist([1, 2, 3, 4]).split(2)
        assert list(left) == [1, 2]
        assert list(right) == [3, 4]

    def test_split_at_zero(self):
        left, right = plist([1, 2]).split(0)
        assert list(left) == []
        assert list(right) == [1, 2]

    def test_split_beyond_end(self):
        pl = plist([1, 2])
        left, right = pl.split(5)
        assert left is pl
        assert list(right) == []


class TestPListIter:
    def test_iter(self):
        pl = plist([1, 2, 3])
        assert list(iter(pl)) == [1, 2, 3]

    def test_iter_empty(self):
        assert list(iter(plist())) == []


class TestPListLt:
    def test_lt_true(self):
        assert plist([1, 2]) < plist([1, 3])

    def test_lt_false(self):
        assert not (plist([1, 3]) < plist([1, 2]))

    def test_lt_not_implemented(self):
        result = plist([1]).__lt__([1])
        assert result is NotImplemented


class TestPListEq:
    def test_equal(self):
        assert plist([1, 2, 3]) == plist([1, 2, 3])

    def test_not_equal_different_elems(self):
        assert not (plist([1, 2]) == plist([1, 3]))

    def test_not_equal_different_length(self):
        assert not (plist([1, 2]) == plist([1, 2, 3]))

    def test_eq_not_implemented_for_non_plist(self):
        result = plist([1]).__eq__([1])
        assert result is NotImplemented

    def test_empty_lists_equal(self):
        assert plist() == plist()


class TestPListGetitem:
    def test_index_access(self):
        pl = plist([10, 20, 30])
        assert pl[0] == 10
        assert pl[1] == 20
        assert pl[2] == 30

    def test_negative_index(self):
        pl = plist([10, 20, 30])
        assert pl[-1] == 30

    def test_index_out_of_range(self):
        with pytest.raises(IndexError):
            plist([1, 2])[5]

    def test_slice_from_start(self):
        pl = plist([1, 2, 3, 4])
        result = pl[1:]
        assert list(result) == [2, 3, 4]

    def test_slice_general(self):
        pl = plist([1, 2, 3, 4])
        result = pl[0:2]
        assert list(result) == [1, 2]

    def test_invalid_index_type(self):
        with pytest.raises(TypeError):
            plist([1, 2])["a"]


class TestPListDrop:
    def test_drop_negative(self):
        with pytest.raises(IndexError):
            plist([1, 2])._drop(-1)

    def test_drop_zero(self):
        pl = plist([1, 2, 3])
        result = pl._drop(0)
        assert list(result) == [1, 2, 3]

    def test_drop_some(self):
        pl = plist([1, 2, 3])
        result = pl._drop(2)
        assert list(result) == [3]


class TestPListHash:
    def test_hash_equal_lists_same_hash(self):
        assert hash(plist([1, 2, 3])) == hash(plist([1, 2, 3]))

    def test_hash_empty(self):
        assert hash(plist()) == hash(())


class TestPListRemove:
    def test_remove_first_occurrence(self):
        pl = plist([1, 2, 1]).remove(1)
        assert list(pl) == [2, 1]

    def test_remove_not_found(self):
        with pytest.raises(ValueError, match="not found"):
            plist([1, 2, 3]).remove(99)

    def test_remove_from_middle(self):
        pl = plist([1, 2, 3]).remove(2)
        assert list(pl) == [1, 3]


class TestPListPickle:
    def test_pickle_roundtrip(self):
        pl = plist([1, 2, 3])
        restored = pickle.loads(pickle.dumps(pl))
        assert list(restored) == [1, 2, 3]

    def test_pickle_empty(self):
        pl = plist()
        restored = pickle.loads(pickle.dumps(pl))
        assert list(restored) == []
