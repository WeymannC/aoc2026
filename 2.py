from collections import Counter
from itertools import pairwise

from aocd import get_data

data = get_data(year=2026, day=2)


waypoints = "roygbv"


def distance_to_next(start: str, end: str) -> int:
    raw_distance = waypoints.index(end) - waypoints.index(start)
    return (raw_distance - 1) % len(waypoints) + 1

def part_1(used_input: str) -> int:
    return sum(distance_to_next(start, end) for start, end in pairwise("r" + used_input))


def part_2(used_input: str) -> int:
    available_instructions = Counter(used_input)
    current_position = "r"
    total_distance = 0
    while available_instructions:
        next_instruction = max(available_instructions, key=lambda x: distance_to_next(current_position, x))
        total_distance += 6 * (available_instructions[next_instruction] - 1) + distance_to_next(current_position, next_instruction)
        del available_instructions[next_instruction]
        current_position = next_instruction
    return total_distance

assert part_1("obbvb") == 16
assert part_1("roygbv") == 11
assert part_1("vbgyor") == 30
assert part_1("vvvvvv") == 35
print(part_1(data))

assert part_2("rybryb") == 32
assert part_2("vrvbvg") == 33
assert part_2("groovyyoyo") == 55
assert part_2("roygbvroygbvroygbv") == 103
print(part_2(data))