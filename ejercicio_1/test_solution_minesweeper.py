"""
Unit tests for the Minesweeper neighbouring mines counter.

Tests cover:
- Basic functionality
- Edge cases (1x1, 1xN, Nx1)
- Error cases (invalid input, non-rectangular boards)
- Large boards (performance)
- Immutability (input not modified)
"""

import pytest
from solution_minesweeper import count_neighbouring_mines


class TestBasicFunctionality:
    """Test basic Minesweeper functionality."""
    
    def test_example_board(self):
        """Test the example board from the prompt."""
        board = [
            [0, 1, 0],
            [0, 0, 0],
            [1, 0, 0]
        ]
        expected = [
            [1, 9, 1],
            [2, 2, 1],
            [9, 1, 0]
        ]
        assert count_neighbouring_mines(board) == expected
    
    def test_single_mine_center(self):
        """Test board with single mine in center."""
        board = [
            [0, 0, 0],
            [0, 1, 0],
            [0, 0, 0]
        ]
        expected = [
            [1, 1, 1],
            [1, 9, 1],
            [1, 1, 1]
        ]
        assert count_neighbouring_mines(board) == expected
    
    def test_multiple_mines(self):
        """Test board with multiple mines."""
        board = [
            [1, 0, 1],
            [0, 0, 0],
            [1, 0, 1]
        ]
        expected = [
            [9, 2, 9],
            [2, 4, 2],
            [9, 2, 9]
        ]
        assert count_neighbouring_mines(board) == expected
    
    def test_all_mines(self):
        """Test board with all mines."""
        board = [
            [1, 1],
            [1, 1]
        ]
        expected = [
            [9, 9],
            [9, 9]
        ]
        assert count_neighbouring_mines(board) == expected
    
    def test_no_mines(self):
        """Test board with no mines."""
        board = [
            [0, 0, 0],
            [0, 0, 0],
            [0, 0, 0]
        ]
        expected = [
            [0, 0, 0],
            [0, 0, 0],
            [0, 0, 0]
        ]
        assert count_neighbouring_mines(board) == expected


class TestEdgeCases:
    """Test edge cases and degenerate boards."""
    
    def test_1x1_empty(self):
        """Test 1x1 board with empty cell."""
        board = [[0]]
        expected = [[0]]
        assert count_neighbouring_mines(board) == expected
    
    def test_1x1_mine(self):
        """Test 1x1 board with mine."""
        board = [[1]]
        expected = [[9]]
        assert count_neighbouring_mines(board) == expected
    
    def test_1xN_horizontal(self):
        """Test 1xN board (single row)."""
        board = [[0, 1, 0, 1, 0]]
        expected = [[1, 9, 2, 9, 1]]
        assert count_neighbouring_mines(board) == expected
    
    def test_Nx1_vertical(self):
        """Test Nx1 board (single column)."""
        board = [[0], [1], [0], [1], [0]]
        expected = [[1], [9], [2], [9], [1]]
        assert count_neighbouring_mines(board) == expected
    
    def test_empty_board(self):
        """Test empty board."""
        board = []
        expected = []
        assert count_neighbouring_mines(board) == expected
    
    def test_empty_rows(self):
        """Test board with empty rows."""
        board = [[], [], []]
        expected = [[], [], []]
        assert count_neighbouring_mines(board) == expected
    
    def test_mine_at_corner(self):
        """Test mine at corner position."""
        board = [
            [1, 0],
            [0, 0]
        ]
        expected = [
            [9, 1],
            [1, 1]
        ]
        assert count_neighbouring_mines(board) == expected
    
    def test_mine_at_edge(self):
        """Test mine at edge position."""
        board = [
            [0, 1, 0],
            [0, 0, 0]
        ]
        expected = [
            [1, 9, 1],
            [1, 1, 1]
        ]
        assert count_neighbouring_mines(board) == expected


class TestErrorCases:
    """Test error cases and input validation."""
    
    def test_non_list_input(self):
        """Test that non-list input raises TypeError."""
        with pytest.raises(TypeError, match="board must be a list"):
            count_neighbouring_mines("not a list")
        
        with pytest.raises(TypeError, match="board must be a list"):
            count_neighbouring_mines(42)
    
    def test_non_rectangular_board(self):
        """Test that non-rectangular board raises ValueError."""
        board = [
            [0, 1, 0],
            [0, 1]  # Different length
        ]
        with pytest.raises(ValueError, match="must be rectangular"):
            count_neighbouring_mines(board)
    
    def test_invalid_cell_value_negative(self):
        """Test that negative values raise ValueError."""
        board = [[-1, 0], [0, 0]]
        with pytest.raises(ValueError, match="must be 0 or 1"):
            count_neighbouring_mines(board)
    
    def test_invalid_cell_value_positive(self):
        """Test that values > 1 raise ValueError."""
        board = [[2, 0], [0, 0]]
        with pytest.raises(ValueError, match="must be 0 or 1"):
            count_neighbouring_mines(board)
    
    def test_invalid_cell_value_float(self):
        """Test that float values raise ValueError."""
        board = [[0.5, 0], [0, 0]]
        with pytest.raises(ValueError, match="must be an integer"):
            count_neighbouring_mines(board)
    
    def test_invalid_cell_value_string(self):
        """Test that string values raise ValueError."""
        board = [["1", 0], [0, 0]]
        with pytest.raises(ValueError, match="must be an integer"):
            count_neighbouring_mines(board)
    
    def test_row_not_list(self):
        """Test that rows must be lists."""
        board = [0, 1, 0]  # Not a list of lists
        with pytest.raises(TypeError, match="must be a list"):
            count_neighbouring_mines(board)
    
    def test_large_board_exceeds_limit(self):
        """Test that boards exceeding size limit raise ValueError."""
        # Create a board that exceeds 10M cells (e.g., 4000x3000 = 12M)
        board = [[0] * 4000 for _ in range(3000)]
        with pytest.raises(ValueError, match="exceeds maximum allowed"):
            count_neighbouring_mines(board)


class TestImmutability:
    """Test that input board is not modified."""
    
    def test_input_not_modified(self):
        """Test that the input board is not modified."""
        board = [
            [0, 1, 0],
            [0, 0, 0],
            [1, 0, 0]
        ]
        original = [row[:] for row in board]  # Deep copy
        count_neighbouring_mines(board)
        assert board == original
    
    def test_input_not_modified_large(self):
        """Test immutability with larger board."""
        board = [[0] * 100 for _ in range(100)]
        original = [row[:] for row in board]
        count_neighbouring_mines(board)
        assert board == original


class TestPerformance:
    """Test performance with large boards."""
    
    def test_large_board_1000x1000(self):
        """Test performance with 1000x1000 board."""
        board = [[0] * 1000 for _ in range(1000)]
        # Add some mines
        board[0][0] = 1
        board[999][999] = 1
        board[500][500] = 1
        
        result = count_neighbouring_mines(board)
        
        # Verify result structure
        assert len(result) == 1000
        assert all(len(row) == 1000 for row in result)
        
        # Verify specific mines
        assert result[0][0] == 9
        assert result[999][999] == 9
        assert result[500][500] == 9
    
    def test_medium_board_100x100(self):
        """Test performance with 100x100 board."""
        board = [[0] * 100 for _ in range(100)]
        # Add mines in a pattern
        for i in range(0, 100, 10):
            board[i][i] = 1
        
        result = count_neighbouring_mines(board)
        
        assert len(result) == 100
        assert all(len(row) == 100 for row in result)
        
        # Verify mines are at correct positions
        for i in range(0, 100, 10):
            assert result[i][i] == 9


class TestComplexScenarios:
    """Test complex scenarios."""
    
    def test_adjacent_mines(self):
        """Test multiple adjacent mines."""
        board = [
            [1, 1, 1],
            [1, 0, 1],
            [1, 1, 1]
        ]
        expected = [
            [9, 9, 9],
            [9, 8, 9],
            [9, 9, 9]
        ]
        assert count_neighbouring_mines(board) == expected
    
    def test_checkerboard_pattern(self):
        """Test checkerboard pattern of mines."""
        board = [
            [1, 0, 1, 0],
            [0, 1, 0, 1],
            [1, 0, 1, 0]
        ]
        result = count_neighbouring_mines(board)
        # Verify structure
        assert len(result) == 3
        assert all(len(row) == 4 for row in result)
        # Verify mines are 9
        assert result[0][0] == 9
        assert result[0][2] == 9
        assert result[1][1] == 9
        assert result[1][3] == 9
        assert result[2][0] == 9
        assert result[2][2] == 9

