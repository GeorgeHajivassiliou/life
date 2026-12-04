# Life

Conway's Game of Life in Python, drawn with pygame. The current version of the project only displays preset patterns. Interactivity coming soon.

## Introduction

The Game of Life is a simple cellular automaton governed by four rules [[1]](https://en.wikipedia.org/wiki/Conway%27s_Game_of_Life):

1. Any live cell with fewer than two live neighbours dies, as if by underpopulation.
2. Any live cell with two or three live neighbours lives on to the next generation.
3. Any live cell with more than three live neighbours dies, as if by overpopulation.
4. Any dead cell with exactly three live neighbours becomes a live cell, as if by reproduction.

Many interesting behaviours appear, with a simple example being the glider:

![Glider](docs/glider_example.gif)

<sub>Glider animation by RodrigoCamargo, <a href="https://commons.wikimedia.org/wiki/File:Game_of_life_animated_glider.gif">public domain</a>.</sub>

## Prerequisites

- [uv](https://docs.astral.sh/uv/getting-started/installation/)
- Python 3.13+ (uv can install it for you: `uv python install 3.13`)

## Running it

```sh
uv sync
uv run life
```

A pygame window will pop up. It will simulate a user adding a glider pattern and clicking `start`, at which point you should see a glider moving diagonally up the screen.

## Development

```sh
uv run pytest
uv run ruff check
uv run mypy src tests
```
