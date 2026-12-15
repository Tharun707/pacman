from pathlib import Path

import pygame

from pacman.board import Board
from pacman.ghost import Clyde, Ghost, Inky, Pinky

LEVELS_DIR = Path(__file__).parent / "levels"

SPEED = 4
FPS = 60
TILE = 30


def load_layout(name):
    return (LEVELS_DIR / name).read_text().splitlines()


def find_tile(board, symbol):
    for r_i, row in enumerate(board.grid):
        for c_i, tile in enumerate(row):
            if tile == symbol:
                return r_i, c_i
    raise ValueError(f"'{symbol}' not found in the level")


def draw_board(board, screen):
    for r_i, row in enumerate(board.grid):
        for c_i, tile in enumerate(row):
            x = c_i * TILE
            y = r_i * TILE

            if tile == "#":
                pygame.draw.rect(screen, (0, 255, 0), (x, y, TILE, TILE))

            elif tile == ".":
                pygame.draw.circle(
                    screen, (255, 0, 0),
                    (x + TILE // 2, y + TILE // 2), 3
                )


def game_win(score, dots):
    if score == dots:
        return True
    return False


def game_lose(gr, gc, pr, pc):
    if gr == pr and gc == pc:
        return True
    return False


def collect_points(board, score, r_i, c_i):
    if board.grid[r_i][c_i] == ".":
        board.grid[r_i][c_i] = " "
        score += 1
    return score


def reset_game():

    board = Board(load_layout("level2.txt"))

    p_row, p_col = find_tile(board, "P")
    x = p_col * TILE + TILE // 2
    y = p_row * TILE + TILE // 2
    pac_dir = (0, 0)

    blinky = Ghost(1, 1, (255, 0, 0))
    pinky = Pinky(1, 19, (255, 105, 180))
    clyde = Clyde(11, 1, (255, 165, 0))
    inky = Inky(11, 21, (0, 255, 255))

    score = 0
    max_score = board.dots_count()
    move_timer = 0

    return (
        board, x, y, pac_dir, blinky, pinky,
        clyde, inky, score, max_score, move_timer
    )


def main():

    (
        board, x, y, pac_dir, blinky, pinky,
        clyde, inky, SCORE, MAX_SCORE, move_timer
    ) = reset_game()

    WIDTH = len(board.grid[0]) * TILE
    HEIGHT = len(board.grid) * TILE

    pygame.init()
    font = pygame.font.SysFont(None, 36)
    big_font = pygame.font.SysFont(None, 72)
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Pacman")
    clock = pygame.time.Clock()

    retry_rect = pygame.Rect(0, 0, 160, 50)
    retry_rect.center = (WIDTH // 2, HEIGHT // 2 + 60)

    running = True
    ended = False
    won = False
    lost = False

    while running:

        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                running = False

            if event.type == pygame.MOUSEBUTTONDOWN and (won or lost):
                if retry_rect.collidepoint(event.pos):

                    (
                        board, x, y, pac_dir, blinky, pinky,
                        clyde, inky, SCORE, MAX_SCORE, move_timer
                    ) = reset_game()

                    ended = False
                    won = False
                    lost = False

        if not ended:

            keys = pygame.key.get_pressed()

            if keys[pygame.K_LEFT]:
                pac_dir = (0, -1)
                next_x = x - SPEED
                if not board.is_wall(y // TILE, next_x // TILE):
                    x = next_x

            if keys[pygame.K_RIGHT]:
                pac_dir = (0, 1)
                next_x = x + SPEED
                if not board.is_wall(y // TILE, next_x // TILE):
                    x = next_x

            if keys[pygame.K_UP]:
                pac_dir = (-1, 0)
                next_y = y - SPEED
                if not board.is_wall(next_y // TILE, x // TILE):
                    y = next_y

            if keys[pygame.K_DOWN]:
                pac_dir = (1, 0)
                next_y = y + SPEED
                if not board.is_wall(next_y // TILE, x // TILE):
                    y = next_y

            SCORE = collect_points(board, SCORE, y // TILE, x // TILE)

            move_timer += 1

            if move_timer >= 16:

                target = blinky.get_target(y // TILE, x // TILE)
                blinky.choose_move(board, *target)

                target = pinky.get_target(y // TILE, x // TILE, pac_dir)
                pinky.choose_move(board, *target)

                target = clyde.get_target(y // TILE, x // TILE)
                clyde.choose_move(board, *target)

                target = inky.get_target(y // TILE, x // TILE, pac_dir, blinky)
                inky.choose_move(board, *target)

                move_timer = 0

            if (
                game_lose(blinky.row, blinky.col, y // TILE, x // TILE)
                or game_lose(pinky.row, pinky.col, y // TILE, x // TILE)
                or game_lose(clyde.row, clyde.col, y // TILE, x // TILE)
                or game_lose(inky.row, inky.col, y // TILE, x // TILE)
            ):
                lost = True
                ended = True

            elif game_win(SCORE, MAX_SCORE):
                won = True
                ended = True

        screen.fill((0, 0, 0))
        draw_board(board, screen)

        pygame.draw.circle(
            screen, blinky.color,
            (
                blinky.col * TILE + TILE // 2,
                blinky.row * TILE + TILE // 2
            ), 10
        )

        pygame.draw.circle(
            screen, pinky.color,
            (
                pinky.col * TILE + TILE // 2,
                pinky.row * TILE + TILE // 2
            ), 10
        )

        pygame.draw.circle(
            screen, clyde.color,
            (
                clyde.col * TILE + TILE // 2,
                clyde.row * TILE + TILE // 2
            ), 10
        )

        pygame.draw.circle(
            screen, inky.color,
            (
                inky.col * TILE + TILE // 2,
                inky.row * TILE + TILE // 2
            ), 10
        )

        pygame.draw.circle(screen, (255, 255, 0), (x, y), 10)

        score_surface = font.render(
            f"Score: {SCORE}", True, (255, 255, 255)
        )
        screen.blit(score_surface, (10, 10))

        if won:
            message = big_font.render("YOU WIN", True, (255, 255, 0))
            screen.blit(
                message,
                message.get_rect(center=(WIDTH // 2, HEIGHT // 2))
            )

        if lost:
            message = big_font.render("GAME OVER", True, (125, 135, 125))
            screen.blit(
                message,
                message.get_rect(center=(WIDTH // 2, HEIGHT // 2))
            )

        if won or lost:
            pygame.draw.rect(screen, (255, 255, 255), retry_rect)
            label = font.render("RETRY", True, (0, 0, 0))
            screen.blit(label, label.get_rect(center=retry_rect.center))

        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()


if __name__ == "__main__":
    main()