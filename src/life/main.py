import time

import pygame

from life.adapters import pygame_plotter
from life.core import game, grids


def main():

    width = 40
    height = 20
    plotter = pygame_plotter.build_plotter(dimensions=(width, height), grid_spacing=20)
    gd = grids.Grid((width + 2, height + 2))

    for c in [
        (3, 2),
        (4, 3),
        (2, 4),
        (3, 4),
        (4, 4),
    ]:
        cell = grids.Cell(grids.Coordinates(*c), True)
        gd.set(cell)
    plotter.plot(gd)
    _ = pygame.event.get()
    use_case = game.Game(gd)
    running = True
    while running:
        time.sleep(0.05)
        use_case.update()
        updated_grid = use_case.get_grid()

        plotter.plot(updated_grid)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
    pygame.quit()


if __name__ == "__main__":
    main()
