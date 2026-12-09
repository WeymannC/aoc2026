from collections import deque
from itertools import cycle

from aocd import get_data

data = get_data(year=2026, day=4)
example = """rgbrgbrgbr
?rv
o??v???y
??bg?v??
??b?????
???"""
example2 = """rro??
?g
?g???
??r?????
??g?
??
yy?v?o
???v
b?g??
?y??v?or
????r?o
??
?????
?r??v?r"""


options = "roygbv"


def parse_input(used_input: str) -> list[str]:
    return used_input.split("\n")


def instructions_fit(barcode: str, instructions: str) -> bool:
    return all(b == "?" or b == i for b, i in zip(barcode, cycle(instructions)))


def prefix_fits(barcode: str, instructions: str) -> bool:
    return all(b == "?" or b == i for b, i in zip(barcode, instructions))


def min_number_of_instructions(barcode: str) -> int:
    queue = deque(options)
    while queue:
        instructions = queue.popleft()
        if instructions_fit(barcode, instructions):
            return len(instructions)
        if prefix_fits(barcode, instructions):
            queue.extend(instructions + c for c in options)

    raise RuntimeError("No instructions found. This should never happen.")


def construct_instructions_of_given_length(barcode: str, length: int) -> str | None:
    if length >= len(barcode):
        return barcode
    instructions = ["?" for _ in range(length)]
    for i in range(length):
        possible_instructions = { c for c in barcode[i::length] }
        if len(possible_instructions) == 1:
            instructions[i] = possible_instructions.pop()
            continue
        if len(possible_instructions) == 2 and "?" in possible_instructions:
            instructions[i] = (possible_instructions - {"?"}).pop()
            continue
        return None

    return "".join(instructions)


def part_1(used_input: str) -> int:
    return sum(min_number_of_instructions(barcode) for barcode in parse_input(used_input))


def part_2(used_input: str) -> int:
    barcode = "".join(parse_input(used_input))
    for length in range(1, len(barcode) + 1):
        if (instructions := construct_instructions_of_given_length(barcode, length)) is not None:
            return len(instructions)

    raise RuntimeError("No instructions found. This should never happen.")

assert part_1(example) == 16
print(part_1(data))

assert part_2(example2) == 16
print(part_2(data))