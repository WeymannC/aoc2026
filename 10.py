from collections import deque, defaultdict
from heapq import heappush, heappop
from math import inf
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


def get_distances(start: tuple[tuple[int, int], ...], area: list[list[str]]) -> dict[tuple[int, int], int]:
    distances = {}
    queue = deque([(0, s) for s in start])
    while queue:
        d, (x, y) = queue.popleft()
        distances[(x, y)] = d
        for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            if area[yn := y + dy][xn := x + dx] != "#" and (xn, yn) not in distances:
                queue.append((d+1, (xn, yn)))

    return distances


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


def find_paths_broadcast(start: tuple[tuple[int, int], ...], end: tuple[tuple[int, int], ...], area: list[list[str]], distances: dict[tuple[int, int], int]) -> int:
    seen = defaultdict(lambda: inf)
    seen[start] = 0
    queue = []
    heappush(queue, (0, 0, start))
    while queue:
        priority, d, positions = heappop(queue)
        if positions == end:
            return d
        if d > seen[positions]:
            continue
        for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            new_positions = tuple(
                (xn, yn)
                if area[yn := y + dy][xn := x + dx] != "#"
                else (x, y)
                for x, y in positions
            )
            if new_positions == positions:
                continue
            new_d = d + 1
            if new_d >= seen[new_positions]:
                continue
            seen[new_positions] = new_d
            min_remaining_moves = max(distances[position] for position in new_positions)
            heappush(queue,(new_d + min_remaining_moves, new_d, new_positions))

    raise RuntimeError(f"No path found from {start} to {end}")


def part_1(used_input: str) -> int:
    areas = parse_input(used_input)
    total = 1
    for area in areas:
        robots, shelters = find_robots_and_shelters(area)
        distances = get_distances(tuple(shelters), area)
        total *= sum(distances[robot] for robot in robots)
    return total


def part_2(used_input: str) -> int:
    areas = parse_input(used_input)
    total = 1
    for area in areas:
        robots, shelters = find_robots_and_shelters(area)
        distances = get_distances(tuple(shelters), area)
        total *= find_paths_broadcast(tuple(robots), tuple(shelters), area, distances)
        print("Area done!")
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
