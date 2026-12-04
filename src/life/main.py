import time
from collections.abc import Iterable

import pygame

from life.adapters import pygame_plotter
from life.core import game


class DummyController:
    """
    Simulates the user clicking on cells to form a preselected pattern
    and then running the game for n ticks.
    """

    def __init__(self, pattern: Iterable[tuple[int, int]], n=40):
        self._pattern = pattern
        self._n = n

    def get(self):

        script = self._build_script()
        clock = pygame.time.Clock()
        next_due = time.monotonic()

        while True:
            if self._quit_was_passed():
                break

            if time.monotonic() >= next_due and len(script) > 0:
                delay, command = script.pop(0)
                yield command
                next_due += delay

            clock.tick(30)

    def _build_script(self):

        toggle_commands = [game.ToggleCell(game.Coordinates(*c)) for c in self._pattern]
        result = [(0.3, cmd) for cmd in toggle_commands] + [
            (0.1, game.Tick())
        ] * self._n
        return result

    def _quit_was_passed(self):
        return any(event.type == pygame.QUIT for event in pygame.event.get())


def main():

    width = 40
    height = 20
    plotter = pygame_plotter.build_plotter(dimensions=(width, height), grid_spacing=20)
    use_case = game.build_game((width + 2, height + 2))
    glider_coordinates = (
        (3, 2),
        (4, 3),
        (2, 4),
        (3, 4),
        (4, 4),
    )
    controller = DummyController(glider_coordinates)

    for command in controller.get():
        use_case.handle(command)
        updated_grid = use_case.get_state()
        plotter.plot(updated_grid)

    pygame.quit()


if __name__ == "__main__":
    main()
