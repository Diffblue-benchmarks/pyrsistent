import os
import pytest

# Force Python implementation so PythonPVector._push_tail is exercised
os.environ['PYRSISTENT_NO_C_EXTENSION'] = '1'

from pyrsistent._pvector import (
    PythonPVector,
    python_pvector,
    SHIFT,
    BIT_MASK,
)


def test_push_tail_recurse_into_existing_child_direct():
    # Directly exercises lines 393-396: level > SHIFT and parent has child at sub_index
    # count=1 → sub_index = ((1-1) >> (SHIFT*2)) & BIT_MASK = 0
    # parent=[child_subtree] has len=1 > sub_index=0 → recurse
    child_subtree = [[10, 20], [30, 40]]
    pv = PythonPVector(1, SHIFT * 2, [child_subtree], [])
    tail_node = [50, 60]

    result = pv._push_tail(SHIFT * 2, [child_subtree], tail_node)

    # Recursive call: _push_tail(SHIFT, child_subtree, tail_node)
    # level==SHIFT → appends tail_node to child_subtree copy
    assert len(result) == 1
    assert result[0] == [[10, 20], [30, 40], [50, 60]]


def test_push_tail_new_path_for_missing_child_direct():
    # Directly exercises lines 398-399: level > SHIFT and parent lacks child at sub_index
    # count=1025 → sub_index = ((1025-1) >> (SHIFT*2)) & BIT_MASK = (1024>>10)&31 = 1
    # parent has only 1 child (index 0), so len=1 is NOT > sub_index=1 → new path
    first_subtree = [[list(range(32)) for _ in range(32)]]
    pv = PythonPVector(1025, SHIFT * 2, [first_subtree], [])
    tail_node = [99] * 32

    result = pv._push_tail(SHIFT * 2, [first_subtree], tail_node)

    # new_path(SHIFT, tail_node) = [tail_node] (since SHIFT != 0 → [_new_path(0, tn)] = [tn])
    assert len(result) == 2
    assert result[0] is first_subtree
    assert result[1] == [tail_node]


def test_push_tail_recurse_via_large_vector_append():
    # Integration test: building a >1056-element vector causes _push_tail to be
    # called with level=SHIFT*2 and an existing child (lines 393-396)
    n = 1120
    pv = python_pvector(range(n))

    assert len(pv) == n
    assert pv[0] == 0
    assert pv[n - 1] == n - 1
    assert pv.tolist() == list(range(n))


def test_push_tail_new_path_via_large_vector_append():
    # Integration test: building a >2080-element vector causes _push_tail to be
    # called with level=SHIFT*2 and a missing child (lines 398-399)
    n = 2100
    pv = python_pvector(range(n))

    assert len(pv) == n
    assert pv[0] == 0
    assert pv[n - 1] == n - 1
    assert pv.tolist() == list(range(n))


def test_push_tail_recurse_boundary_at_1057_elements():
    # At exactly the element count where shift first becomes SHIFT*2,
    # subsequent pushes must recurse into existing children (lines 393-396)
    pv = python_pvector(range(1057))
    assert len(pv) == 1057
    assert pv[1056] == 1056


def test_push_tail_new_path_boundary_at_2081_elements():
    # At count=2081, _push_tail creates a 3rd second-level subtree (lines 398-399)
    pv = python_pvector(range(2081))
    assert len(pv) == 2081
    assert pv[2080] == 2080
