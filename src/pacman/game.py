from pathlib import Path

from pacman.board import Board
from pacman.ghost import Clyde, Ghost, Inky, Pinky

TILE = 30
SPEED = 4
GRACE_MS = 2000

LEVELS_DIR = Path(__file__).parent / "levels"

LEVELS = ["level2.txt", "relay.txt", "orbit.txt"]

MOVE_FRAMES = [16, 13, 10]
POWER_MS = [6000, 5000, 4000]


def load_layout(name):
    return (LEVELS_DIR / name).read_text().splitlines()


def find_tile(board, symbol):
    for r_i, row in enumerate(board.grid):
        for c_i, tile in enumerate(row):
            if tile == symbol:
                return r_i, c_i

    raise ValueError(f"'{symbol}' not found in the level")


class Game:

    def __init__(self):
        self.score = 0
        self.lives = 3
        self.level = 1

        self.load_level()

    def load_level(self):

        index = self.level - 1

        self.board = Board(load_layout(LEVELS[index]))
        self.move_frames = MOVE_FRAMES[index]
        self.remaining = self.board.dots_count()
        self.result = None

        self.cells = [(1, 5), (1, 15), (11, 5), (11, 19)]

        self.spawn = find_tile(self.board, "P")
        self.safe_until = 0

        self.reset_positions()

    def next_level(self, now):

        if self.result == "LEVEL CLEAR":
            self.level += 1
            self.load_level()
            self.safe_until = now + GRACE_MS

    def reset_positions(self):

        p_row, p_col = self.spawn

        self.x = p_col * TILE + TILE // 2
        self.y = p_row * TILE + TILE // 2

        self.pac_dir = (0, 0)
        self.timer = 0
        self.power_until = 0

        self.blinky = Ghost(1, 1, (255, 75, 75))
        pinky = Pinky(1, 19, (255, 105, 180))
        clyde = Clyde(11, 1, (255, 165, 0))
        inky = Inky(11, 21, (0, 225, 255))

        self.ghosts = [self.blinky, pinky, clyde, inky]
        self.disabled = []

    def respawn(self, now):

        self.reset_positions()
        self.safe_until = now + GRACE_MS

    def move_player(self, direction):

        if direction == (0, 0):
            return

        self.pac_dir = direction

        dr, dc = direction

        next_x = self.x + dc * SPEED
        next_y = self.y + dr * SPEED

        if not self.board.is_wall(next_y // TILE, next_x // TILE):
            self.x = next_x
            self.y = next_y

    def collect(self, row, col, now):

        if self.board.grid[row][col] != ".":
            return

        self.board.grid[row][col] = " "
        self.score += 1
        self.remaining -= 1

        if (row, col) in self.cells:
            self.cells.remove((row, col))
            self.power_until = now + POWER_MS[self.level - 1]

    def move_ghosts(self, row, col):

        for ghost in self.ghosts:

            if isinstance(ghost, Inky):
                target = ghost.get_target(
                    row, col, self.pac_dir, self.blinky
                )
            else:
                target = ghost.get_target(row, col, self.pac_dir)

            ghost.previous = (ghost.row, ghost.col)
            ghost.choose_move(self.board, *target)

    def collision(self, row, col, now):

        for ghost in self.ghosts:

            if (ghost.row, ghost.col) != (row, col):
                continue

            if now < self.power_until:

                if ghost not in self.disabled:
                    self.disabled.append(ghost)
                    self.score += 10

            elif now >= self.safe_until:

                self.lives -= 1

                if self.lives == 0:
                    self.result = "GAME OVER"
                else:
                    self.respawn(now)

                return True

        return False

    def update(self, direction, now):

        if self.result:
            return

        if self.power_until > 0 and now >= self.power_until:
            self.power_until = 0
            self.disabled.clear()
            self.safe_until = now + 750

        self.move_player(direction)

        row = self.y // TILE
        col = self.x // TILE

        self.collect(row, col, now)

        if self.collision(row, col, now):
            return

        if now >= self.power_until:

            self.timer += 1

            if self.timer >= self.move_frames:

                self.timer = 0
                self.move_ghosts(row, col)

                if self.collision(row, col, now):
                    return

        if self.remaining == 0:

            if self.level == len(LEVELS):
                self.result = "YOU WIN"
            else:
                self.result = "LEVEL CLEAR"