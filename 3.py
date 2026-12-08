from aocd import get_data


data = get_data(year=2026, day=3)


def get_dimensions_and_tree_coordinates(used_input: str) -> tuple[int, int, set[tuple[int, int]]]:
    lines = used_input.split("\n")
    max_y = len(lines)
    max_x = len(lines[0])
    return max_x, max_y, { (x, y) for y, line in enumerate(lines) for x, char in enumerate(line) if char == "#" }


def part_1(used_input: str) -> int:
    max_x, max_y, trees = get_dimensions_and_tree_coordinates(used_input)
    squares = 0

    for x, y in trees:
        max_size = min(max_x-x, max_y-y)
        for size in range(1, max_size):
            if all(corner in trees for corner in [(x + size, y + size), (x + size, y), (x, y + size)]):
                squares += 1

    return squares


def part_2(used_input: str) -> int:
    _, _, trees = get_dimensions_and_tree_coordinates(used_input)
    squares = 0

    while trees:
        x, y = trees.pop()
        for xp, yp in trees:
            dx, dy = xp - x, yp - y
            if all(corner in trees for corner in [(x - dy, y + dx), (x - dy + dx, y + dx + dy)]):
                squares += 1

    return squares

assert part_1("""#...#
.....
.....
.....
#...#
""") == 1
assert part_1(""".#..#
.....
.....
.#..#
.....
""") == 1
assert part_1(""".....
.....
.##..
.##..
.....
""") == 1
assert part_1("""#.###
.##.#
##.##
.#.#.
.##.#
""") == 1
assert part_1("""#..#
.##.
.##.
#..#
""") == 2
assert part_1("""#...#
.....
..#.#
.....
#.#.#
""") == 2
assert part_1("""#...#..
.......
..#...#
.......
#...#..
.......
..#...#
""") == 2
assert part_1(""".##..
.##.#
.....
#.##.
..##.
""") == 2
assert part_1("""#.#.#
.....
#.#.#
.....
#.#.#
""") == 5
assert part_1("""#####
#####
#####
#####
#####
""") == 30
print(part_1(data))

assert part_2("""#...#
.....
.....
.....
#...#
""") == 1
assert part_2(""".#...
....#
.....
#....
...#.
""") == 1
assert part_2("""..#..
.....
#...#
.....
..#..
""") == 1
assert part_2("""....#..
.......
#......
.......
......#
.......
..#....
""") == 1
assert part_2("""#..#..#
.......
.......
#..#..#
.......
.......
#..#..#
""") == 6
assert part_2("""..#....
....#..
.#....#
...#...
#....#.
..#....
....#..
""") == 6
assert part_2("""#.###
.##.#
##.##
.#.#.
.##.#
""") == 5
assert part_2("""#######
#######
#######
#######
#######
#######
#######
""") == 196
print(part_2(data))