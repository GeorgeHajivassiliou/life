import dataclasses
from collections.abc import Iterable
from typing import NamedTuple, Protocol


class Coordinates(NamedTuple):
    x: int
    y: int


class Cell(NamedTuple):
    coordinates: Coordinates
    value: bool


class Grid:
    """
    Cell container. Cells accessed by coordinate tuple (x,y).
    Unset coordinates return a dead Cell
    """

    def __init__(self, dimensions: tuple[int, int]):
        self._dimensions = dimensions
        self.__store: dict[Coordinates, Cell] = {}

    def get(self, cell_coordinates: Coordinates) -> Cell:
        result = self.__store.get(cell_coordinates, Cell(cell_coordinates, False))
        return result

    def set(self, cell: Cell):
        self.__store[cell.coordinates] = cell

    def toggle(self, coordinates: Coordinates):
        cell = self.get(coordinates)
        updated_cell = Cell(cell.coordinates, not cell.value)
        self.set(updated_cell)

    def items(self) -> Iterable[tuple[Coordinates, Cell]]:
        for coordinates in self.keys():
            yield (coordinates, self.get(coordinates))

    def values(self) -> Iterable[Cell]:
        for coordinates in self.keys():
            yield self.get(coordinates)

    def keys(self) -> Iterable[Coordinates]:
        for y in range(self._dimensions[1]):
            for x in range(self._dimensions[0]):
                result = Coordinates(x, y)
                yield result

    @property
    def dimensions(self):
        return self._dimensions

    def __eq__(self, other):
        if not isinstance(other, Grid):
            return NotImplemented

        if self.dimensions != other.dimensions:
            return False

        return all(a == b for a, b in zip(self.items(), other.items(), strict=True))


class _NeighbourCalculator:
    def calculate(
        self,
        src: Coordinates,
    ) -> Iterable[Coordinates]:
        for dx, dy in self._displacements():
            neighbour = Coordinates(src.x + dx, src.y + dy)
            yield neighbour

    def _displacements(self) -> Iterable[tuple]:
        for dx in [-1, 0, 1]:
            for dy in [-1, 0, 1]:
                if (dx, dy) == (0, 0):
                    continue
                yield dx, dy


class _StateCalculator:
    def calculate(self, alive: bool, alive_neighbours: int):

        if alive:
            state = self._stay_alive(alive_neighbours)
        else:
            state = self._come_alive(alive_neighbours)

        return state

    def _stay_alive(self, alive_neighbours):
        return alive_neighbours in (2, 3)

    def _come_alive(self, alive_neighbours):
        return alive_neighbours == 3


class Tick:
    pass


@dataclasses.dataclass
class ToggleCell:
    coordinates: Coordinates


Command = Tick | ToggleCell

PositiveCoordinates = frozenset[Coordinates]


@dataclasses.dataclass(frozen=True)
class GameState:
    positive_coordinates: PositiveCoordinates
    dimensions: tuple[int, int]


def serialise(grid: Grid) -> GameState:
    return GameState(
        frozenset(c.coordinates for c in grid.values() if c.value), grid.dimensions
    )


class Game(Protocol):
    def handle(self, command: Command) -> None: ...

    def get_state(self) -> GameState: ...


class _Game:
    def __init__(self, grid: Grid):
        self._grid = grid

    def handle(self, command: Command):
        if isinstance(command, Tick):
            self._tick()
        elif isinstance(command, ToggleCell):
            self._grid.toggle(command.coordinates)
        else:
            msg = f"Invalid Command: {command!r}"
            raise TypeError(msg)

    def _tick(self):
        updated_cells = self._get_updated_cells()
        self._add_cells_to_grid(updated_cells)

    def _get_updated_cells(self):
        result = []
        for cell in self._grid.values():
            updated_cell = self._update_cell(cell)
            result.append(updated_cell)

        return result

    def _add_cells_to_grid(self, cells: Iterable[Cell]):
        for cell in cells:
            self._grid.set(cell)

    def _update_cell(self, cell: Cell) -> Cell:
        neighbour_coordinates = _NeighbourCalculator().calculate(cell.coordinates)
        alive_neighbours = self._count_alive_neighbours(neighbour_coordinates)
        new_value = _StateCalculator().calculate(cell.value, alive_neighbours)
        updated_cell = Cell(cell.coordinates, new_value)
        return updated_cell

    def _count_alive_neighbours(
        self, neighbour_coordinates: Iterable[Coordinates]
    ) -> int:

        neighbours = [self._grid.get(neighbour) for neighbour in neighbour_coordinates]
        result = sum(neighbour.value for neighbour in neighbours)
        return result

    def get_state(self) -> GameState:
        return serialise(self._grid)


def build_game(dimensions: tuple[int, int]) -> Game:
    grid = Grid(dimensions)
    result = _Game(grid)
    return result
