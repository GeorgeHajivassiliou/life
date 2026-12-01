import copy

import pytest

from life.core import game


def _matrix_to_game_state(matrix: list[list[bool]]) -> game.GameState:
    positive_coordinates = set()
    for y in range(len(matrix)):
        for x in range(len(matrix[y])):
            if matrix[y][x]:
                positive_coordinates.add(game.Coordinates(x, y))
    dimensions = (len(matrix[0]), len(matrix))
    return game.GameState(frozenset(positive_coordinates), dimensions)


class TestGame:
    _TEST_CASES = (
        pytest.param(
            {
                "provided": [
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
                "provided": [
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
                "provided": [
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
                "provided": [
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
                "provided": [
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
                "provided": [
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
    def game_state(self, test_case):
        return _matrix_to_game_state(test_case["provided"])

    @pytest.fixture
    def use_case(self, game_state):
        result = game.build_game(game_state.dimensions)
        for coordinates in game_state.positive_coordinates:
            result.handle(game.ToggleCell(coordinates))
        return result

    @pytest.fixture
    def expected(self, test_case):
        return _matrix_to_game_state(test_case["expected"])

    def test_handle(self, use_case, expected):
        use_case.handle(game.Tick())
        assert use_case.get_state() == expected

    def test_invalid_command(self):
        use_case = game.build_game((2, 2))
        with pytest.raises(TypeError, match="Invalid Command: None"):
            use_case.handle(None)  # type: ignore[arg-type]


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

    def test_toggle(self, grid):
        expected = {
            (0, 0): False,
            (1, 0): False,
            (0, 1): True,
            (1, 1): False,
        }
        expected[(0, 0)] = True

        grid.toggle(game.Coordinates(0, 0))
        observed = {(c[0]): c[1].value for c in grid.items()}
        assert observed == expected
