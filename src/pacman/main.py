from math import cos, pi, sin

import pygame

from pacman.game import TILE, Game
from pacman.sound import Audio

FPS = 60
BAR = 54


def center(row, col):

    x = col * TILE + TILE // 2
    y = row * TILE + TILE // 2 + BAR

    return x, y


def read_direction():

    keys = pygame.key.get_pressed()

    if keys[pygame.K_LEFT]:
        return (0, -1)

    if keys[pygame.K_RIGHT]:
        return (0, 1)

    if keys[pygame.K_UP]:
        return (-1, 0)

    if keys[pygame.K_DOWN]:
        return (1, 0)

    return (0, 0)


def check_retry(game, event, retry_rect):

    if game.result and event.type == pygame.MOUSEBUTTONDOWN:

        if event.button == 1 and retry_rect.collidepoint(event.pos):

            if game.result == "LEVEL CLEAR":
                game.next_level(pygame.time.get_ticks())
            else:
                return Game()

    return game


def draw_board(screen, game, now):

    colors = ["#245885", "#65449a", "#147669"]

    color = colors[game.level - 1]

    for r_i, row in enumerate(game.board.grid):

        for c_i, tile in enumerate(row):

            x, y = center(r_i, c_i)

            if tile == "#":

                rect = pygame.Rect(
                    x - TILE // 2,
                    y - TILE // 2,
                    TILE,
                    TILE
                )

                pygame.draw.rect(
                    screen, color, rect, border_radius=5
                )

                pygame.draw.rect(
                    screen,
                    "#162441",
                    rect.inflate(-4, -4),
                    border_radius=4
                )

            elif (r_i, c_i) in game.cells:

                size = 9 + int(2 * sin(now / 130))

                pygame.draw.circle(
                    screen, "#55ffed", (x, y), size, 2
                )

                pygame.draw.circle(
                    screen, "white", (x, y), 4
                )

            elif tile == ".":

                pygame.draw.circle(
                    screen, "#ffdfb2", (x, y), 3
                )


def draw_ghosts(screen, game, now):

    for ghost in game.ghosts:

        if ghost in game.disabled:
            continue

        x, y = center(ghost.row, ghost.col)

        # Smooth movement
        if hasattr(ghost, "previous"):

            old_row, old_col = ghost.previous
            old_x, old_y = center(old_row, old_col)

            progress = min(1, (game.timer + 1) / 5)

            x = round(old_x + (x - old_x) * progress)
            y = round(old_y + (y - old_y) * progress)

        color = ghost.color

        if now < game.power_until:

            color = (35, 65, 230)

            if game.power_until - now < 1500:

                if (now // 200) % 2 == 0:
                    color = (240, 240, 255)

        # Head
        pygame.draw.circle(
            screen, color, (x, y - 1), 12
        )

        # Body
        pygame.draw.rect(
            screen, color, (x - 12, y - 1, 25, 10)
        )

        # Wavy bottom
        points = [(x - 12, y + 7)]

        for i in range(25):

            px = x - 12 + i
            py = y + 10 + 2 * sin(i * pi / 4 + now / 120)

            points.append((px, round(py)))

        points.append((x + 12, y + 7))

        pygame.draw.polygon(screen, color, points)

        dr, dc = ghost.direction

        # Left eye
        pygame.draw.ellipse(
            screen,
            (255, 255, 255),
            (x - 9, y - 7, 8, 10)
        )

        # Right eye
        pygame.draw.ellipse(
            screen,
            (255, 255, 255),
            (x + 1, y - 7, 8, 10)
        )

        # Pupils
        pygame.draw.circle(
            screen,
            (20, 85, 180),
            (x - 5 + dc * 2, y - 2 + dr * 2),
            3
        )

        pygame.draw.circle(
            screen,
            (20, 85, 180),
            (x + 5 + dc * 2, y - 2 + dr * 2),
            3
        )


def draw_player(screen, game, now):

    x = game.x
    y = game.y + BAR

    radius = 13

    dr, dc = game.pac_dir

    if dc == 1:
        angle = 0

    elif dc == -1:
        angle = pi

    elif dr == -1:
        angle = -pi / 2

    elif dr == 1:
        angle = pi / 2

    else:
        angle = 0

    # Mouth animation
    mouth = 0.08 + 0.55 * abs(sin(now / 100))

    points = [(x, y)]

    for i in range(61):

        a = angle + mouth + (2 * pi - 2 * mouth) * i / 60

        px = x + radius * cos(a)
        py = y + radius * sin(a)

        points.append((round(px), round(py)))

    pygame.draw.polygon(screen, (255, 255, 0), points)

    if now < game.safe_until:

        size = 16 + int(2 * sin(now / 80))

        pygame.draw.circle(
            screen, "white", (x, y), size, 2
        )

def main():

    pygame.mixer.pre_init(
        44100, -16, 1, 512, allowedchanges=0
    )

    pygame.init()

    audio = Audio()
    game = Game()

    width = len(game.board.grid[0]) * TILE
    height = len(game.board.grid) * TILE + BAR

    screen = pygame.display.set_mode((width, height))

    pygame.display.set_caption("Maze Pulse")

    clock = pygame.time.Clock()

    font = pygame.font.SysFont(None, 25)
    big_font = pygame.font.SysFont(None, 50)

    retry = pygame.Rect(0, 0, 160, 42)
    retry.center = (width // 2, height // 2 + 34)

    burst = None
    running = True

    while running:

        now = pygame.time.get_ticks()

        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                running = False

            if event.type == pygame.KEYDOWN:

                if event.key == pygame.K_m:
                    audio.toggle()

            game = check_retry(game, event, retry)

        lives = game.lives
        score = game.score
        power = game.power_until
        result = game.result

        pos = (game.x, game.y + BAR)

        game.update(read_direction(), now)

        # Sound effects
        if game.lives < lives:

            audio.play("hit")
            burst = (pos, now)

        elif game.result and not result:
            audio.play("clear")

        elif game.power_until > power:
            audio.play("freeze")

        elif game.score >= score + 10:
            audio.play("tag")

        elif game.score > score:
            audio.play("dot")

        screen.fill("#071325")

        draw_board(screen, game, now)
        draw_ghosts(screen, game, now)

        if game.lives > 0:
            draw_player(screen, game, now)

        # Death animation
        if burst:

            point, start = burst

            if now - start < 420:

                radius = 5 + (now - start) // 10

                pygame.draw.circle(
                    screen, "#ff8c63", point, radius, 2
                )

            else:
                burst = None

        # Score and lives
        status = (
            f"Level {game.level}/3    "
            f"Score {game.score}    "
            f"Lives {game.lives}    "
            f"Left {game.remaining}"
        )

        if now < game.power_until:

            time_left = game.power_until - now
            seconds = (time_left + 999) // 1000

            status += f"    Freeze {seconds}s"

        elif now < game.safe_until:
            status += "    Shield"

        score_surface = font.render(status, True, "white")

        screen.blit(score_surface, (14, 18))

        if audio.enabled:
            label = "M  Mute"
        else:
            label = "M  Sound off"

        sound_surface = font.render(label, True, "#83f5da")

        screen.blit(sound_surface, (width - 112, 18))

        if game.result:

            panel = pygame.Rect(0, 0, 340, 144)
            panel.center = screen.get_rect().center

            pygame.draw.rect(
                screen, "#071325", panel, border_radius=14
            )

            pygame.draw.rect(
                screen, "#83f5da", panel, 2, border_radius=14
            )

            message = big_font.render(
                game.result, True, "white"
            )

            screen.blit(
                message,
                message.get_rect(
                    center=(width // 2, height // 2 - 25)
                )
            )

            pygame.draw.rect(
                screen, "#83f5da", retry, border_radius=8
            )

            if game.result == "LEVEL CLEAR":
                button = "NEXT LEVEL"
            else:
                button = "RETRY"

            label = font.render(button, True, "#071325")

            screen.blit(
                label, label.get_rect(center=retry.center)
            )

        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()


if __name__ == "__main__":
    main()