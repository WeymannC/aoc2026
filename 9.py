from collections import deque
from copy import deepcopy
from itertools import combinations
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


def fill_tiles(board: list[list[str]], only_forced: bool = True) -> list[list[str]]:
    max_x, max_y = len(board[0]), len(board)
    connectors = {
        ("above", "below"): "|",
        ("left", "right"): "-",
        ("below", "right"): "F",
        ("below", "left"): "7",
        ("above", "right"): "L",
        ("above", "left"): "J",
    }
    damaged_tiles = [
        (x, y)
        for y, line in enumerate(board)
        for x, tile in enumerate(line)
        if tile == "."
    ]
    final_path_length = sum(1 for line in board for tile in line if tile != "#")

    changes_made = True
    while changes_made:
        changes_made = False
        queue: deque[tuple[int, list[list[str]]]] = deque([(0, board)])
        while queue:
            i, board = queue.pop()
            if i >= len(damaged_tiles):
                continue
            check_loop = i == len(damaged_tiles) - 1
            x, y = damaged_tiles[i]
            if board[y][x] != ".":
                queue.append((i+1, board))
                continue

            forced_directions = []
            available_directions = []
            if y > 0 and (neighbor := board[y - 1][x]) in ["|", "F", "7", "."]:
                available_directions.append("above")
                if neighbor != ".":
                    forced_directions.append("above")
            if y < max_y - 1 and (neighbor := board[y + 1][x]) in [
                "|",
                "L",
                "J",
                ".",
            ]:
                available_directions.append("below")
                if neighbor != ".":
                    forced_directions.append("below")
            if x > 0 and (neighbor := board[y][x - 1]) in ["-", "F", "L", "."]:
                available_directions.append("left")
                if neighbor != ".":
                    forced_directions.append("left")
            if x < max_x - 1 and (neighbor := board[y][x + 1]) in [
                "-",
                "7",
                "J",
                ".",
            ]:
                available_directions.append("right")
                if neighbor != ".":
                    forced_directions.append("right")

            if len(forced_directions) > 2:
                continue
            if len(available_directions) < 2:
                continue
            if len(forced_directions) == 2:
                board[y][x] = connectors[tuple(sorted(forced_directions))]
                changes_made = True
                if 0 < check_closed_path(board, start=(x, y)) < final_path_length:
                    continue
                if check_loop and check_closed_path(board) == final_path_length:
                    return board
                queue.append((i+1, board))
                continue
            if len(available_directions) == 2:
                board[y][x] = connectors[tuple(sorted(available_directions))]
                changes_made = True
                if check_loop and check_closed_path(board) == final_path_length:
                    return board
                queue.append((i+1, board))
                continue
            if only_forced:
                queue.append((i+1, board))
                continue
            if len(forced_directions) == 1:
                forced_direction = next(iter(forced_directions))
                other_directions = [
                    direction
                    for direction in available_directions
                    if direction != forced_direction
                ]
                possible_connectors = [
                    connectors[tuple(sorted([forced_direction, other_direction]))]
                    for other_direction in other_directions
                ]
            else:
                possible_connectors = [
                    connectors[tuple(sorted(combination))]
                    for combination in combinations(available_directions, 2)
                ]
            for connector in possible_connectors:
                next_board = deepcopy(board)
                next_board[y][x] = connector
                if check_loop and check_closed_path(next_board) == final_path_length:
                    return next_board
                queue.append((i + 1, next_board))

    return board


def check_closed_path(board: list[list[str]], start: tuple[int, int] = (0, 0)) -> int:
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

    deltas_per_connector = {
        "-": ((-1, 0), (1, 0)),
        "|": ((0, -1), (0, 1)),
        "F": ((1, 0), (0, 1)),
        "7": ((-1, 0), (0, 1)),
        "L": ((0, -1), (1, 0)),
        "J": ((0, -1), (-1, 0)),
        ".": ((0, 1), (0, -1), (1, 0), (-1, 0)),
    }
    x, y = start
    path = ((x, y),)
    (dxp, dyp), (dx, dy) = deltas_per_connector[board[y][x]]
    end = (x+dxp, y+dyp)
    xn, yn = x + dx, y + dy
    tile = board[yn][xn]
    while tile != ".":
        next_position = (xn, yn)
        path = path + (next_position,)
        if next_position == end:
            return len(path)
        dx, dy = outgoing_diff_per_connector_and_incoming_diff[
            dx,
            dy,
            tile
        ]
        xn, yn = xn + dx, yn + dy
        tile = board[yn][xn]

    return 0


assert check_closed_path(parse_input(time_example))


def part_1(used_input: str) -> int:
    board = parse_input(used_input)
    board = fill_tiles(board)
    return compute_time(board)


def part_2(used_input: str) -> int:
    board = parse_input(used_input)
    board = fill_tiles(board)
    board = fill_tiles(board, only_forced=False)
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
