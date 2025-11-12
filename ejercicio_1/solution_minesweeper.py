# Python 3.11.6
"""
Minesweeper Neighbouring Mines Counter

This module implements the count_neighbouring_mines function that processes
a 2D board matrix and returns a matrix where:
- Cells with mines (1) are mapped to 9
- Empty cells (0) contain the count of neighbouring mines (0-8)
"""

def count_neighbouring_mines(board: list) -> list:
    """
    Count neighbouring mines for each cell in a Minesweeper board.
    
    Args:
        board: A 2D list representing the board where:
               - 0 represents an empty cell
               - 1 represents a mine
    
    Returns:
        A 2D list of the same dimensions where:
        - Cells with mines (1) are mapped to 9
        - Empty cells (0) contain the count of neighbouring mines (0-8)
    
    Raises:
        ValueError: If the board is not rectangular, contains invalid values,
                   or exceeds size limits
        TypeError: If board is not a list
    
    Examples:
        >>> count_neighbouring_mines([[0, 1, 0], [0, 0, 0], [1, 0, 0]])
        [[1, 9, 1], [2, 2, 1], [9, 1, 0]]
    """
    # Maximum board size to prevent OOM (10M cells)
    MAX_BOARD_SIZE = 10_000_000
    
    # Validate input type
    if not isinstance(board, list):
        raise TypeError("board must be a list")
    
    # Handle empty board
    if not board:
        return []
    
    # Validate that all rows are lists BEFORE accessing board[0] as a list
    for i, row in enumerate(board):
        if not isinstance(row, list):
            raise TypeError(f"Row {i} must be a list")
    
    # Validate rectangular structure and values
    if not board[0]:
        # All rows are empty
        if all(not row for row in board):
            return [[] for _ in board]
        raise ValueError("Board must be rectangular (all rows must have the same length)")
    
    num_rows = len(board)
    num_cols = len(board[0])
    
    # Check if all rows have the same length
    for i, row in enumerate(board):
        if len(row) != num_cols:
            raise ValueError(
                f"Board must be rectangular: row {i} has length {len(row)}, "
                f"expected {num_cols}"
            )
    
    # Check board size limit
    total_cells = num_rows * num_cols
    if total_cells > MAX_BOARD_SIZE:
        raise ValueError(
            f"Board size ({total_cells} cells) exceeds maximum allowed "
            f"({MAX_BOARD_SIZE} cells)"
        )
    
    # Validate cell values (only 0 or 1 allowed)
    for i, row in enumerate(board):
        for j, cell in enumerate(row):
            if not isinstance(cell, int):
                raise ValueError(
                    f"Cell at position ({i}, {j}) must be an integer, got {type(cell).__name__}"
                )
            if cell not in (0, 1):
                raise ValueError(
                    f"Cell at position ({i}, {j}) must be 0 or 1, got {cell}"
                )
    
    # Initialize result matrix (immutable - create new matrix)
    result = [[0 for _ in range(num_cols)] for _ in range(num_rows)]
    
    # Define 8 possible neighbour offsets
    neighbour_offsets = [
        (-1, -1), (-1, 0), (-1, 1),  # Top row
        (0, -1),           (0, 1),   # Middle row (left, right)
        (1, -1),  (1, 0),  (1, 1)    # Bottom row
    ]
    
    # Process each cell
    for i in range(num_rows):
        for j in range(num_cols):
            # If current cell is a mine, set to 9
            if board[i][j] == 1:
                result[i][j] = 9
            else:
                # Count neighbouring mines
                mine_count = 0
                for di, dj in neighbour_offsets:
                    ni, nj = i + di, j + dj
                    # Check if neighbour is within bounds
                    if 0 <= ni < num_rows and 0 <= nj < num_cols:
                        if board[ni][nj] == 1:
                            mine_count += 1
                result[i][j] = mine_count
    
    return result

