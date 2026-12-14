from collections import defaultdict
from functools import cached_property

from aocd import get_data
from sympy import Symbol, Matrix, solve

data = get_data(year=2026, day=7)
example = """A is at 10606,13707
B is +17,-161 from A
C is -91,+60 from D
E is at 10379,13888
G is +0,-0 from H
SHOVEL is between F and C
F is at 9960,13817
D is between E and B"""


class At:
    def __init__(self, registry: dict, position: tuple[int, int]):
        self.registry = registry
        self.position = position
        self.references = tuple()


class From:
    def __init__(self, registry: dict, reference: str, difference: tuple[int, int]):
        self.registry = registry
        self.references = (reference, )
        self.difference = difference
        self.called = False

    @cached_property
    def position(self) -> tuple[int, int]:
        x, y = self.registry[self.references[0]].position
        dx, dy = self.difference
        return x + dx, y + dy


class Between:
    def __init__(self, registry: dict, references: tuple[str, str]):
        self.registry = registry
        self.references = references
        self.called = False

    @cached_property
    def position(self) -> tuple[int, int]:
        x0, y0 = self.registry[self.references[0]].position
        x1, y1 = self.registry[self.references[1]].position
        return x0 + (x1-x0)//2, y0 + (y1-y0)//2


def parse_input(used_input: str) -> dict:
    registry = {}
    for line in used_input.splitlines():
        name, instructions = line.split(" is ")
        if instructions.startswith("at "):
            x, y = instructions.removeprefix("at ").split(",")
            registry[name] = At(registry, (int(x), int(y)))
        elif "from" in instructions:
            difference, reference = instructions.split(" from ")
            x, y = difference.split(",")
            registry[name] = From(registry, reference, (int(x), int(y)))
        elif instructions.startswith("between "):
            references = instructions.removeprefix("between ").split(" and ")
            registry[name] = Between(registry, tuple(references))
        else:
            raise RuntimeError(f"Unknown instruction format: {instructions}. This should never happen.")

    return registry


def parse_input_simpy(used_input: str) -> list:
    equations = []
    for line in used_input.splitlines():
        name, instructions = line.split(" is ")
        a = Matrix([Symbol(f"{name}_x"), Symbol(f"{name}_y")])
        if instructions.startswith("at "):
            x, y = instructions.removeprefix("at ").split(",")
            equations.append(a - Matrix([int(x), int(y)]))
        elif "from" in instructions:
            difference, reference = instructions.split(" from ")
            x, y = difference.split(",")
            b = Matrix([Symbol(f"{reference}_x"), Symbol(f"{reference}_y")])
            equations.append(b + Matrix([int(x), int(y)]) - a)
        elif instructions.startswith("between "):
            references = instructions.removeprefix("between ").split(" and ")
            b = Matrix([Symbol(f"{references[0]}_x"), Symbol(f"{references[0]}_y")])
            c = Matrix([Symbol(f"{references[1]}_x"), Symbol(f"{references[1]}_y")])
            equations.append(2*a - b - c)
        else:
            raise RuntimeError(f"Unknown instruction format: {instructions}. This should never happen.")

    return equations


def part_1(used_input: str) -> tuple[int, int]:
    registry = parse_input(used_input)
    return registry["SHOVEL"].position

def part_2(used_input: str) -> tuple[int, int]:
    equations = parse_input_simpy(used_input)
    x, y = Symbol("X_x"), Symbol("X_y")
    results = solve(equations, dict=True)
    return results[0][x], results[0][y]


assert part_1(example) == (10185, 13797)
print(part_1(data))

print(part_2(data))