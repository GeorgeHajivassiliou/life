import copy
import itertools
from collections.abc import Iterable

import pytest

from life.core import game


def _sparse_to_dense(matrix: list[list[bool]]):
    for y in range(len(matrix)):
        for x in range(len(matrix[y])):
            value = matrix[y][x]
            if value:
                yield (x, y)


def _make_grid(alive_cells: Iterable[tuple]):
    grid = game.Grid((3, 3))
    for coordinates in alive_cells:
        cell = game.Cell(game.Coordinates(*coordinates), True)
        grid.set(cell)

    return grid


class TestGame:
    _TEST_CASES = (
        pytest.param(
            {
                "alive_cells": [
                    [False, False, True],
                    [False, True, False],
                    [False, False, True],
                ],
                "expected": [
                    [False, False, False],
                    [False, True, True],
                    [False, False, False],
                ],
            },
            id="Two neighbours;stay alive",
        ),
        pytest.param(
            {
                "alive_cells": [
                    [False, False, True],
                    [False, False, True],
                    [False, False, True],
                ],
                "expected": [
                    [False, False, False],
                    [False, True, True],
                    [False, False, False],
                ],
            },
            id="Three neighbours;comes alive",
        ),
        pytest.param(
            {
                "alive_cells": [
                    [True, False, True],
                    [False, True, False],
                    [True, False, True],
                ],
                "expected": [
                    [False, True, False],
                    [True, False, True],
                    [False, True, False],
                ],
            },
            id="Overpopulation",
        ),
        pytest.param(
            {
                "alive_cells": [
                    [False, False, False],
                    [False, False, False],
                    [False, False, False],
                ],
                "expected": [[False] * 3] * 3,
            },
            id="All dead; stay dead",
        ),
        pytest.param(
            {
                "alive_cells": [
                    [False, False, False],
                    [False, True, False],
                    [False, False, False],
                ],
                "expected": [[False] * 3] * 3,
            },
            id="lonely cell dies",
        ),
        pytest.param(
            {
                "alive_cells": [
                    [False, True, False],
                    [False, True, False],
                    [False, True, False],
                ],
                "expected": [
                    [False, False, False],
                    [True, True, True],
                    [False, False, False],
                ],
            },
            id="blinker",
        ),
    )

    @pytest.fixture(params=_TEST_CASES)
    def test_case(self, request):
        return request.param

    @pytest.fixture()
    def alive_cells(self, test_case):
        sparse = test_case["alive_cells"]
        result = list(_sparse_to_dense(sparse))
        print(list(result))
        return result

    @pytest.fixture
    def grid(self, alive_cells):
        result = _make_grid(alive_cells)
        return result

    @pytest.fixture
    def expected(self, test_case):
        matrix = test_case["expected"]
        result = list(itertools.chain(*matrix))
        return result

    def test_update(self, grid, expected):
        use_case = game.Game(grid)
        use_case.update()
        updated_grid = use_case.get_grid()
        observed = [cell.value for cell in updated_grid.values()]
        assert observed == expected

    def test_oscillate(self):
        state_A = [
            [False, True, False],
            [False, True, False],
            [False, True, False],
        ]

        state_B = [
            [False, False, False],
            [True, True, True],
            [False, False, False],
        ]

        grid = _make_grid(_sparse_to_dense(state_A))
        use_case = game.Game(grid)
        use_case.update()

        updated_grid = use_case.get_grid()
        observed = [cell.value for cell in updated_grid.values()]
        expected = list(itertools.chain(*state_B))
        assert observed == expected

        use_case.update()

        updated_grid = use_case.get_grid()
        observed = [cell.value for cell in updated_grid.values()]
        expected = list(itertools.chain(*state_A))
        assert observed == expected


class TestGrid:
    @pytest.fixture
    def grid(self):
        result = game.Grid((2, 2))
        cell = game.Cell(game.Coordinates(0, 1), True)
        result.set(cell)
        return result

    def test_get_values(self, grid):
        expected = [False, False, True, False]
        observed = [c.value for c in grid.values()]
        assert observed == expected

    def test_get_items(self, grid):
        expected = [((0, 0), False), ((1, 0), False), ((0, 1), True), ((1, 1), False)]
        observed = [((c[0]), c[1].value) for c in grid.items()]
        assert observed == expected

    def test_equality(self, grid):
        assert grid == copy.deepcopy(grid)
        assert grid != game.Grid((2, 2))
        assert grid != None
