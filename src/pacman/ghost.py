from pacman.board import Board

class Ghost:
    def __init__(self , row , col , color):
        self.row = row
        self.col = col
        self.color = color
        self.direction = (-1,0)

    def get_target(self, pacman_row, pacman_col, pacman_dir=(0, 0)):
        return (pacman_row, pacman_col)

    def choose_move(self, board, t_row, t_col):
        directions = [(-1, 0), (0, -1), (1, 0), (0, 1)]  # up, left, down, right
        reverse = (-self.direction[0], -self.direction[1])

        best_move = None
        best_dist = None

        for dr, dc in directions:
            if (dr, dc) == reverse:
                continue  

            new_row = self.row + dr
            new_col = self.col + dc
            if board.is_wall(new_row, new_col):
                continue

            dist = (new_row - t_row) ** 2 + (new_col - t_col) ** 2
            if best_dist is None or dist < best_dist:  
                best_dist = dist
                best_move = (dr, dc)

        # Only reverse if no other move is possible
        if best_move is None:
            if board.is_wall(self.row + reverse[0], self.col + reverse[1]):
                return (self.row, self.col)  
            best_move = reverse

        self.direction = best_move
        self.row += best_move[0]
        self.col += best_move[1]
        return (self.row, self.col)
                
class Pinky(Ghost):
    def get_target(self, pacman_row, pacman_col, pacman_dir=(0, 0)):
        dr, dc = pacman_dir  
        return (pacman_row + 4 * dr, pacman_col + 4 * dc)
    
     
class Clyde(Ghost):

    def get_target(self, pacman_row, pacman_col, pacman_dir=(0, 0)):

        distance = (self.row - pacman_row) ** 2 + (self.col - pacman_col) ** 2

        if distance >= 64:
            return (pacman_row, pacman_col)

        return (11, 1)
    

class Inky(Ghost):

    def get_target(self, pacman_row, pacman_col, pacman_dir, blinky):

        dr, dc = pacman_dir

        target_row = pacman_row + 2 * dr
        target_col = pacman_col + 2 * dc

        row_diff = target_row - blinky.row
        col_diff = target_col - blinky.col

        return (target_row + row_diff, target_col + col_diff)