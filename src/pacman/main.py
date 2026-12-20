import pygame

from pacman.game import TILE, Game

FPS = 60
BAR = 42


def center(row, col):
    return col * TILE + TILE // 2, BAR + row * TILE + TILE // 2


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


def draw(screen, game, now, font, big_font, retry):
    screen.fill((10, 14, 25))
    for r, row in enumerate(game.board.grid):
        for c, tile in enumerate(row):
            if tile == "#":
                rect = (c * TILE, BAR + r * TILE, TILE, TILE)
                pygame.draw.rect(screen, (33, 75, 108), rect)
            elif (r, c) in game.cells:
                pygame.draw.circle(screen, "cyan", center(r, c), 9, 3)
            elif tile == ".":
                pygame.draw.circle(screen, "white", center(r, c), 3)

    frozen = now < game.power_until
    for ghost in game.ghosts:
        if ghost in game.disabled:
            continue
        color = "cyan" if frozen else ghost.color
        pygame.draw.circle(screen, color, center(ghost.row, ghost.col), 10)

    pos = (game.x, game.y + BAR)
    pygame.draw.circle(screen, "gold", pos, 10)
    if now < game.safe_until:
        pygame.draw.circle(screen, "white", pos, 14, 2)

    status = f"Score {game.score}    Lives {game.lives}    Left {game.remaining}"
    if frozen:
        status += f"    Freeze {(game.power_until - now + 999) // 1000}s"
    elif now < game.safe_until:
        status += "    Shield"
    screen.blit(font.render(status, True, "white"), (12, 9))

    if game.result:
        message = big_font.render(game.result, True, "white", (10, 14, 25))
        screen.blit(message, message.get_rect(center=screen.get_rect().center))
        pygame.draw.rect(screen, "white", retry)
        label = font.render("RETRY", True, "black")
        screen.blit(label, label.get_rect(center=retry.center))


def main():
    pygame.init()
    game = Game()
    width = len(game.board.grid[0]) * TILE
    height = len(game.board.grid) * TILE + BAR
    screen = pygame.display.set_mode((width, height))
    pygame.display.set_caption("Maze Pulse")
    clock = pygame.time.Clock()
    font = pygame.font.SysFont(None, 30)
    big_font = pygame.font.SysFont(None, 68)
    retry = pygame.Rect(0, 0, 160, 50)
    retry.center = (width // 2, height // 2 + 65)

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.MOUSEBUTTONDOWN and game.result:
                if event.button == 1 and retry.collidepoint(event.pos):
                    game = Game()

        now = pygame.time.get_ticks()
        game.update(read_direction(), now)
        draw(screen, game, now, font, big_font, retry)
        pygame.display.flip()
        clock.tick(FPS)
    pygame.quit()


if __name__ == "__main__":
    main()
