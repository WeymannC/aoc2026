from functools import lru_cache
from math import floor, sqrt, remainder

from aocd import get_data

data = get_data(year=2026, day=8)
example = """Seed: abcde
Password start: 60
Password length: 8"""


def parse_input(used_input: str) -> tuple[str, int, int]:
    seed = used_input.splitlines()[0].split(": ")[1]
    raw_start = used_input.splitlines()[1].split(": ")[1]
    start = int(raw_start) - 1
    raw_length = used_input.splitlines()[2].split(": ")[1]

    return seed, start, start + int(raw_length)

@lru_cache(maxsize=None)
def get_pw_character(seed: str, n: int) -> str:
    if n < len(seed):
        return seed[n]
    generated = n - len(seed)
    iteration = floor(0.5 + sqrt(0.25+2*generated))
    rest = generated - iteration*(iteration - 1)//2
    return get_pw_character(seed, 2*(iteration - 1) - rest)


def part_1(used_input: str) -> str:
    seed, start, end = parse_input(used_input)
    return "".join(get_pw_character(seed, n) for n in range(start, end))

def part_2(used_input: str) -> str:
    seed, start, end = parse_input(used_input)
    return "".join(get_pw_character(seed, n) for n in range(start + 100_000_000_000_000, end + 100_000_000_000_000))


assert part_1(example) == "dceacbed"
print(part_1(data))

assert part_2(example) == "edebcaac"
print(part_2(data))