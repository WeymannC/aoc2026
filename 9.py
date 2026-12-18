from collections import deque
from copy import deepcopy
from itertools import pairwise
from time import perf_counter

from aocd import get_data

data = get_data(year=2026, day=9)
example = """...#..
......
F...F.
L..7..
......
...#.."""
example2 = """..........
.|.F..|...
..|....-..
...L.F-..J
L...#...-.
.....-...|
..7#L..|..
|.........
..||..-.-.
.........."""


def parse_input(used_input: str) -> list[list[str]]:
    return [[c for c in line] for line in used_input.splitlines()]


def compute_time(board: list[list[str]]) -> int:
    base_times = {
        "|": 2,
        "-": 3,
        "F": 5,
        "7": 7,
        "L": 11,
        "J": 13,
    }
    return sum(
        base_times[c] * (1 + 1_000 * x + y)
            for y, line in enumerate(board)
            for x, c in enumerate(line)
            if c in base_times
    )


time_example = """F-7
|#|
L-J"""
assert compute_time(parse_input(time_example)) == 50104


def fill_forced_tiles(board: list[list[str]]) -> list[list[str]]:
    max_x, max_y = len(board[0]), len(board)
    connectors = {
        ("above", "below"): "|",
        ("left", "right"): "-",
        ("below", "right"): "F",
        ("below", "left"): "7",
        ("above", "right"): "L",
        ("above", "left"): "J",
    }

    changes_made = True
    while changes_made:
        changes_made = False
        for y, line in enumerate(board):
            for x, tile in enumerate(line):
                if tile != ".":
                    continue
                direct_connections = []
                available_directions = []
                if y > 0 and (neighbor := board[y - 1][x]) in ["|", "F", "7", "."]:
                    available_directions.append("above")
                    if neighbor != ".":
                        direct_connections.append("above")
                if y < max_y - 1 and (neighbor := board[y + 1][x]) in [
                    "|",
                    "L",
                    "J",
                    ".",
                ]:
                    available_directions.append("below")
                    if neighbor != ".":
                        direct_connections.append("below")
                if x > 0 and (neighbor := board[y][x - 1]) in ["-", "F", "L", "."]:
                    available_directions.append("left")
                    if neighbor != ".":
                        direct_connections.append("left")
                if x < max_x - 1 and (neighbor := board[y][x + 1]) in [
                    "-",
                    "7",
                    "J",
                    ".",
                ]:
                    available_directions.append("right")
                    if neighbor != ".":
                        direct_connections.append("right")
                if len(direct_connections) == 2:
                    board[y][x] = connectors[tuple(sorted(direct_connections))]
                    changes_made = True
                elif len(available_directions) == 2:
                    board[y][x] = connectors[tuple(sorted(available_directions))]
                    changes_made = True

    return board


def precompute_path_segments(board: list[list[str]]) -> dict[tuple[int, int], tuple[tuple[int, int], ...]]:
    max_x, max_y = len(board[0]), len(board)
    deltas_per_connector = {
        "-": ((-1, 0), (1, 0)),
        "|": ((0, -1), (0, 1)),
        "F": ((1, 0), (0, 1)),
        "7": ((-1, 0), (0, 1)),
        "L": ((0, -1), (1, 0)),
        "J": ((0, -1), (-1, 0)),
    }
    outgoing_diff_per_connector_and_incoming_diff = {
        (-1, 0, "-"): (-1, 0),
        (-1, 0, "L"): (0, -1),
        (-1, 0, "F"): (0, 1),
        (1, 0, "-"): (1, 0),
        (1, 0, "7"): (0, 1),
        (1, 0, "J"): (0, -1),
        (0, -1, "|"): (0, -1),
        (0, -1, "7"): (-1, 0),
        (0, -1, "F"): (1, 0),
        (0, 1, "|"): (0, 1),
        (0, 1, "L"): (1, 0),
        (0, 1, "J"): (-1, 0),
    }
    segments = {}
    for y, line in enumerate(board):
        for x, tile in enumerate(line):
            if tile in deltas_per_connector:
                deltas = [
                    (dx, dy) for dx, dy in deltas_per_connector[tile]
                    if (
                        0 <= (xn := x + dx) < max_x
                        and 0 <= (yn := y + dy) < max_y
                        and board[yn][xn] != "."
                    )
                ]
                if len(deltas) == 1:
                    dx, dy = next(iter(deltas))
                    xn, yn = x + dx, y + dy
                    segment = ((x, y),)
                    tile = board[yn][xn]
                    while tile != ".":
                        next_position = (xn, yn)
                        segment = segment + (next_position,)
                        dx, dy = outgoing_diff_per_connector_and_incoming_diff[
                            dx,
                            dy,
                            tile
                        ]
                        xn, yn = xn + dx, yn + dy
                        tile = board[yn][xn]
                    segments[(x, y)] = segment
    return segments

def find_closed_path(board: list[list[str]]) -> tuple[tuple[int, int], ...]:
    max_x, max_y = len(board[0]), len(board)
    final_path_length = sum(1 for line in board for tile in line if tile != "#")

    options_for_incoming_diff = {
        (-1, 0): ("-", "L", "F"),
        (1, 0): ("-", "7", "J"),
        (0, -1): ("|", "7", "F"),
        (0 , 1): ("|", "L", "J"),
    }
    precomputed_segments = precompute_path_segments(board)
    _, first_segment = precomputed_segments.popitem()
    del precomputed_segments[first_segment[-1]]
    queue: deque[tuple[tuple[int, int], ...]] = deque([first_segment])
    deltas_per_connector = {
        "-": ((-1, 0), (1, 0)),
        "|": ((0, -1), (0, 1)),
        "F": ((1, 0), (0, 1)),
        "7": ((-1, 0), (0, 1)),
        "L": ((0, -1), (1, 0)),
        "J": ((0, -1), (-1, 0)),
        ".": ((0, 1), (0, -1), (1, 0), (-1, 0)),
    }
    while queue:
        path = queue.pop()
        x, y = path[-1]
        if len(path) == final_path_length:
            x0, y0 = path[0]
            if (x-x0, y-y0) not in options_for_incoming_diff:
                continue
            return path
        options = []
        for dx, dy in deltas_per_connector[board[y][x]]:
            if not (
                    0 <= (xn := x + dx) < max_x
                    and 0 <= (yn := y + dy) < max_y
                    and (next_position := (xn, yn)) not in path
            ):
                continue
            if (next_tile := board[yn][xn]) == ".":
                options.append((next_position,))
                continue
            if next_tile not in options_for_incoming_diff[(dx, dy)]:
                continue
            if next_position in precomputed_segments:
                options.append(precomputed_segments[next_position])
                continue
            options.append((next_position,))
        forced = [
            option for option in options if
            board[option[0][1]][option[0][0]] != "."
        ]
        if len(forced) > 1:
            continue
        if len(forced) == 1:
            queue.append(path + next(iter(forced)))
            continue
        queue.extend(path + option for option in options)

    raise RuntimeError("No path found")


def fill_closed_path(board: list[list[str]], path: tuple[tuple[int, int], ...]) -> list[
    list[str]
]:
    diffs = ((x - xp, y - yp) for (xp, yp), (x, y) in
    pairwise(path[-1:] + path + path[:1]))
    connectors = {
        ((0, 1), (0, 1)): "|",
        ((0, -1), (0, -1)): "|",
        ((1, 0), (1, 0)): "-",
        ((-1, 0), (-1, 0)): "-",
        ((0, -1), (1, 0)): "F",
        ((-1, 0), (0, 1)): "F",
        ((1, 0), (0, 1)): "7",
        ((0, -1), (-1, 0)): "7",
        ((0, 1), (1, 0)): "L",
        ((-1, 0), (0, -1)): "L",
        ((1, 0), (0, -1)): "J",
        ((0, 1), (-1, 0)): "J",
    }
    for (diff_in, diff_out), position in zip(pairwise(diffs), path, strict=True):
        connector = connectors[(diff_in, diff_out)]
        x, y = position
        if board[y][x] == ".":
            board[y][x] = connector
        elif board[y][x] != connector:
            raise RuntimeError(
                f"Error on path: position {(x, y)} has {connector} on path but "
                f"{board[y][x]} on board",
            )

    return board


path_example_board = """...
.#.
..."""
path_example = ((0, 0), (1, 0), (2, 0), (2, 1), (2, 2), (1, 2), (0, 2), (0, 1))
assert fill_closed_path(parse_input(path_example_board), path_example) == parse_input(
    time_example,
)


def part_1(used_input: str) -> int:
    board = parse_input(used_input)
    board = fill_forced_tiles(board)
    return compute_time(board)


def part_2(used_input: str) -> int:
    board = parse_input(used_input)
    board = fill_forced_tiles(board)
    path = find_closed_path(board)
    board = fill_closed_path(board, path)
    return compute_time(board)


assert part_1(example) == 290521
assert part_1(example2) == 1853455
print(part_1(data))

start = perf_counter()
assert part_2(example) == 662985
print(f"Finished first example in {perf_counter() - start} seconds")
assert part_2(example2) == 2663193
print(f"Finished second example in {perf_counter() - start} seconds")
print(part_2(data))
print(f"Finished in {perf_counter() - start} seconds")
