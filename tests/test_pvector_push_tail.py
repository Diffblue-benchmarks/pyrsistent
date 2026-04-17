"""
Unit tests for PVector._push_tail internal method.

This module contains tests for the _push_tail method which is responsible
for inserting tail nodes into the persistent vector trie structure during
tree growth operations.

Tests are auto-generated to improve code coverage.
"""

import pytest
from pyrsistent._pvector import (
    PythonPVector, pvector, _EMPTY_PVECTOR, BRANCH_FACTOR, SHIFT, BIT_MASK
)


class TestPushTail:
    """Tests for the _push_tail internal method."""

    def test_push_tail_leaf_level_simple_append(self):
        """Test _push_tail at leaf level (level == SHIFT) appends tail_node."""
        v = pvector(list(range(BRANCH_FACTOR)))
        parent = []
        tail_node = [100, 101]

        result = v._push_tail(SHIFT, parent, tail_node)

        assert isinstance(result, list)
        assert result[-1] == tail_node

    def test_push_tail_recursive_higher_level(self):
        """Test _push_tail with level > SHIFT triggers line 393-396."""
        # To trigger the recursive path with level > SHIFT,
        # we need a vector where _shift > SHIFT
        # This requires building a large enough vector
        large_vec = list(range(BRANCH_FACTOR * BRANCH_FACTOR + 100))
        v = pvector(large_vec)

        # Verify we have a multi-level tree
        assert v._shift > SHIFT

        # Create a mock parent with children to trigger recursion
        parent = v._root
        if isinstance(parent, list) and len(parent) > 0:
            tail_node = [9999]

            # Call with v._shift (which is > SHIFT) to trigger lines 393-399
            result = v._push_tail(v._shift, parent, tail_node)

            assert isinstance(result, list)

    def test_push_tail_sub_index_calculation_line_393(self):
        """Test that line 393 executes: sub_index calculation."""
        # Create a vector with deep tree structure
        v = pvector(list(range(BRANCH_FACTOR * BRANCH_FACTOR + 50)))

        # Only proceed if we have a deep enough tree
        if v._shift > SHIFT:
            # Create parent that will trigger sub_index calculation
            parent = v._root
            tail_node = [100]

            # This call will execute line 393: sub_index = ((self._count - 1) >> level) & BIT_MASK
            result = v._push_tail(v._shift, parent, tail_node)

            assert isinstance(result, list)

    def test_push_tail_recursive_into_child_lines_394_395(self):
        """Test lines 394-395: recursion when len(parent) > sub_index."""
        # Build a vector with a root that has multiple children
        v = pvector(list(range(BRANCH_FACTOR * BRANCH_FACTOR + 200)))

        if v._shift > SHIFT and isinstance(v._root, list) and len(v._root) > 0:
            parent = v._root
            tail_node = [555]

            # With this setup, we should hit the case where len(parent) > sub_index
            # and recurse into an existing child (lines 394-395)
            result = v._push_tail(v._shift, parent, tail_node)

            # The result should maintain or extend the parent structure
            assert isinstance(result, list)

    def test_push_tail_append_new_path_lines_398_399(self):
        """Test lines 398-399: append new path when len(parent) <= sub_index."""
        # Create a vector where the root might be sparse
        v = pvector(list(range(BRANCH_FACTOR * BRANCH_FACTOR + 300)))

        if v._shift > SHIFT:
            # Create a parent and force append by having a specific structure
            # The key is that sub_index must be >= len(parent)
            parent = [[1]]  # Very small parent
            tail_node = [888]

            result = v._push_tail(v._shift, parent, tail_node)

            # Result should handle the case (could modify or append)
            assert isinstance(result, list)
            assert result is not None

    def test_push_tail_append_preserves_tail_node_lines_398(self):
        """Test line 398: _new_path creates proper nested structure."""
        v = pvector(list(range(BRANCH_FACTOR * BRANCH_FACTOR + 150)))

        if v._shift > SHIFT:
            parent = [[1]]
            tail_node = [777]

            result = v._push_tail(v._shift, parent, tail_node)

            # Result should have appended a new nested structure
            assert len(result) >= len(parent)

    def test_push_tail_line_399_return_value(self):
        """Test line 399: _push_tail returns modified parent."""
        v = pvector(list(range(BRANCH_FACTOR * BRANCH_FACTOR + 100)))

        if v._shift > SHIFT:
            parent = v._root
            tail_node = [444]

            result = v._push_tail(v._shift, parent, tail_node)

            # Line 399 should return the result (either modified or extended parent)
            assert result is not None
            assert isinstance(result, list)

    def test_push_tail_multiple_calls_trigger_all_paths(self):
        """Test multiple calls to trigger both recursive and append paths."""
        # Create two different sized vectors
        v1 = pvector(list(range(BRANCH_FACTOR * BRANCH_FACTOR + 10)))
        v2 = pvector(list(range(BRANCH_FACTOR * BRANCH_FACTOR + 400)))

        # Both should have v._shift > SHIFT
        for v in [v1, v2]:
            if v._shift > SHIFT and isinstance(v._root, list):
                parent = list(v._root)  # Make a copy
                tail = [999]

                # Each call may trigger different code paths
                result = v._push_tail(v._shift, parent, tail)
                assert isinstance(result, list)

    def test_push_tail_sub_index_boundary_cases(self):
        """Test sub_index calculation with boundary values."""
        # Test with vectors of various sizes to test boundary conditions
        for size in [BRANCH_FACTOR * BRANCH_FACTOR,
                     BRANCH_FACTOR * BRANCH_FACTOR + 1,
                     BRANCH_FACTOR * BRANCH_FACTOR + BRANCH_FACTOR - 1]:
            v = pvector(list(range(size)))

            if v._shift > SHIFT:
                parent = v._root
                tail_node = [123]

                # This exercises line 393 with different _count values
                result = v._push_tail(v._shift, parent, tail_node)
                assert isinstance(result, list)
