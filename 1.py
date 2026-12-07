from collections import Counter
from math import prod

from aocd import get_data

data = get_data(year=2026, day=1)
example = r"""57
57
55
57
76
78
57
45
43
78
43
76
43
78
57
45
57
76
43
43
76"""


def part_1(used_input: str) -> int:
    return prod(int(label) for label, _ in Counter(used_input.split("\n")).most_common(3))


def part_2(used_input: str) -> int:
    return prod(int(label) for label, _ in Counter(used_input.split("\n")).most_common()[:-4:-1])


print(part_1(example))
print(part_1(data))
print(part_2(example))
print(part_2(data))