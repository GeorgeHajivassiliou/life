import time

import pygame

from life.adapters import pygame_plotter
from life.core import game, grids


def main():

    dimensions = (40, 20)
    plotter = pygame_plotter.build_plotter(dimensions=(40, 20), grid_spacing=20)
    gd = grids.Grid(dimensions)

    for c in [
        (5, 5),
        (6, 5),
        (7, 5),
        (10, 10),
        (20, 7),
        (20, 8),
    ]:
        cell = grids.Cell(grids.Coordinates(*c), True)
        gd.set(cell)
    plotter.plot(gd)
    _ = pygame.event.get()
    use_case = game.Game(gd)
    running = True
    while running:
        time.sleep(0.1)
        use_case.update()
        updated_grid = use_case.get_grid()

        plotter.plot(updated_grid)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
    pygame.quit()


if __name__ == "__main__":
    main()
