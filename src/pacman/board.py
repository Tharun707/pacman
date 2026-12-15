class Board:

    def __init__(self, layout):

        
        if not layout or len(layout[0]) == 0:
            raise ValueError("Layout cannot be empty")

        width = len(layout[0])

        
        for row in layout:
            if len(row) != width:
                raise ValueError("All rows must have the same length")

        self.grid = [list(row) for row in layout]

    def is_wall(self, row, col) -> bool:

        
        if row >= len(self.grid) or row < 0:
            return True

        if col >= len(self.grid[0]) or col < 0:
            return True

       
        return self.grid[row][col] == "#"

    def dots_count(self) -> int:

        count = 0

        for row in self.grid:
            count += row.count(".")

        return count