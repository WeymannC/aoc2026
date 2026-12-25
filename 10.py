from collections import deque
from time import perf_counter

from aocd import get_data

data = get_data(year=2026, day=10)
example = """###################
#@#...#@....#@....#
#.#.#.#.###.#.#####
#...#.#.#.#.#.#...#
#.#####.#.#.#.#.#.#
#....S#...#S#...#S#
###################

#########################
#@..#.#@....#@..#.#@....#
#.###.#.#####.#.#.#####.#
#.....#.#...#.#.#.#.#...#
#####.#.#.###.###.#.#.###
#....S#....S#....S#....S#
#########################

#########################
#@..#...#@....#.#@......#
#.#.#.#.#.#####.#.#.#####
#.#...#.#.#.....#.#.....#
#.#######.#.###.#.#####.#
#...#...#.#...#.#.#...#.#
#.#.#.###.###.#.#.###.#.#
#.#....S#.....#S#...#..S#
#########################"""


def parse_input(used_input: str) -> list[list[list[str]]]:
    return [[[c for c in line] for line in area.splitlines()] for area in used_input.split("\n\n")]


def find_paths(start: tuple[tuple[int, int], ...], end: tuple[tuple[int, int], ...], area: list[list[str]]) -> int:
    seen = set()
    queue = deque([(0, start)])
    while queue:
        d, positions = queue.popleft()
        if positions == end:
            return d
        for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            new_positions = tuple(
                (xn, yn)
                if area[yn := y + dy][xn := x + dx] != "#"
                else (x, y)
                for x, y in positions
            )
            if new_positions in seen:
                continue
            seen.add(new_positions)
            queue.append((d+1, new_positions))

    raise RuntimeError(f"No path found from {start} to {end}")


def find_robots_and_shelters(area: list[list[str]]) -> tuple[list[tuple[int, int]], list[tuple[int, int]]]:
    robots = []
    shelters = []
    for y, line in enumerate(area):
        for x, tile in enumerate(line):
            if tile == "@":
                robots.append((x, y))
            elif tile == "S":
                shelters.append((x, y))

    return robots, shelters


def part_1(used_input: str) -> int:
    areas = parse_input(used_input)
    total = 1
    for area in areas:
        robots, shelters = find_robots_and_shelters(area)
        total *= sum(find_paths((robot,), (shelter,), area) for robot, shelter in zip(robots, shelters, strict=True))
    return total


def part_2(used_input: str) -> int:
    areas = parse_input(used_input)
    total = 1
    for area in areas:
        robots, shelters = find_robots_and_shelters(area)
        total *= find_paths(tuple(robots), tuple(shelters), area)
    return total


print("Part 1")
start = perf_counter()
assert part_1(example) == 48384
print(f"Finished first example in {perf_counter() - start} seconds")
print(part_1(data))
print(f"Finished in {perf_counter() - start} seconds")


print("Part 2")
start = perf_counter()
assert part_2(example) == 21 * 16 * 34
print(f"Finished first example in {perf_counter() - start} seconds")
print(part_2(data))
print(f"Finished in {perf_counter() - start} seconds")
