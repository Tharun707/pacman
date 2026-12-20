import unittest

import pygame

from pacman.game import TILE, Game
from pacman.main import check_retry


class TestGame(unittest.TestCase):
    def setUp(self):
        self.game = Game()

    def touch(self, now):
        game = self.game
        for ghost in game.ghosts:
            ghost.row, ghost.col = game.y // TILE, game.x // TILE
        game.update((0, 0), now)

    def test_respawn(self):
        game = self.game
        game.collect(1, 2, 0)
        self.touch(10)
        self.touch(2009)
        self.assertEqual((game.lives, game.score, game.remaining), (2, 1, 137))
        self.assertEqual(game.board.grid[1][2], " ")
        self.touch(2010)
        self.touch(4010)
        self.assertEqual((game.lives, game.result), (0, "GAME OVER"))

    def test_freeze(self):
        game = self.game
        game.x = 5 * TILE + TILE // 2
        game.y = TILE + TILE // 2
        self.touch(10)
        self.touch(100)
        self.assertEqual((game.score, len(game.disabled)), (41, 4))
        game.update((0, 0), 6010)
        self.assertFalse(game.disabled)
        self.assertEqual(game.lives, 3)
        self.touch(6760)
        self.assertEqual(game.lives, 2)

    def test_refresh(self):
        game = self.game
        game.collect(1, 5, 0)
        game.collect(1, 15, 5000)
        for t in range(6000, 6100):
            game.update((0, 0), t)
        self.assertEqual((game.power_until, game.timer), (11000, 0))

    def test_movement(self):
        game = self.game
        positions = []
        for ghost in game.ghosts:
            positions.append((ghost.row, ghost.col))

        for frame in range(16):
            game.update((0, 0), frame)

        for i, ghost in enumerate(game.ghosts):
            self.assertNotEqual((ghost.row, ghost.col), positions[i])
            self.assertFalse(game.board.is_wall(ghost.row, ghost.col))

    def test_win(self):
        game = self.game
        game.score = 138
        game.update((0, 0), 0)
        self.assertIsNone(game.result)
        for r, row in enumerate(game.board.grid):
            for c in range(len(row)):
                game.collect(r, c, 10)
        game.update((0, 0), 10)
        self.assertEqual(game.result, "YOU WIN")

    def test_retry(self):
        retry_rect = pygame.Rect(0, 0, 160, 50)
        click = pygame.event.Event(
            pygame.MOUSEBUTTONDOWN, button=1, pos=retry_rect.center
        )

        for result in ("GAME OVER", "YOU WIN"):
            game = Game()
            game.collect(1, 5, 0)
            game.lives = 1
            game.result = result

            game = check_retry(game, click, retry_rect)
            self.assertEqual(game.lives, 3)
            self.assertEqual(game.score, 0)
            self.assertEqual(game.remaining, 138)
            self.assertIsNone(game.result)
            self.assertIn((1, 5), game.cells)

    def test_click_outside_retry(self):
        game = self.game
        game.result = "GAME OVER"
        retry_rect = pygame.Rect(0, 0, 160, 50)
        click = pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=(200, 80))
        self.assertIs(check_retry(game, click, retry_rect), game)
