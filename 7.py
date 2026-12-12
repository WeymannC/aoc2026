from collections import defaultdict
from functools import cached_property

from aocd import get_data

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
        self.ready = True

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

    @property
    def ready(self) -> bool:
        if self.called:
            return False
        self.called = True
        reference_ready = self.registry[self.references[0]].ready
        self.called = False
        return reference_ready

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

    @property
    def ready(self) -> bool:
        if self.called:
            return False
        self.called = True
        reference_ready = all(self.registry[reference].ready for reference in self.references)
        self.called = False
        return reference_ready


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


class Opposite:
    def __init__(self, registry: dict, references: tuple[str, str]):
        self.registry = registry
        self.references = references
        self.called = False

    @cached_property
    def position(self) -> tuple[int, int]:
        x0, y0 = self.registry[self.references[0]].position
        x1, y1 = self.registry[self.references[1]].position
        return x0 + 2*(x1-x0), y0 + 2*(y1-y0)

    @property
    def ready(self) -> bool:
        if self.called:
            return False
        self.called = True
        reference_ready = all(self.registry[reference].ready for reference in self.references)
        self.called = False
        return reference_ready

class Node:
    def __init__(self, registry: dict):
        self.registry = registry
        self.definitions: list[At|From|Between|Opposite] = []

    @cached_property
    def position(self) -> tuple[int, int]:
        for definition in self.definitions:
            if definition.ready:
                return definition.position
        raise RuntimeError(f"Node was not ready")

    @property
    def ready(self) -> bool:
        return any(definition.ready for definition in self.definitions)


def parse_input_advanced(used_input: str) -> dict[str, Node]:
    registry = defaultdict(lambda: Node(registry))
    for line in used_input.splitlines():
        name, instructions = line.split(" is ")
        if instructions.startswith("at "):
            x, y = instructions.removeprefix("at ").split(",")
            registry[name].definitions.append(At(registry, (int(x), int(y))))
        elif "from" in instructions:
            difference, reference = instructions.split(" from ")
            x, y = difference.split(",")
            registry[name].definitions.append(From(registry, reference, (int(x), int(y))))
            registry[reference].definitions.append(From(registry, name, (-int(x), -int(y))))
        elif instructions.startswith("between "):
            references = instructions.removeprefix("between ").split(" and ")
            registry[name].definitions.append(Between(registry, tuple(references)))
            registry[references[0]].definitions.append(Opposite(registry, (references[1], name)))
            registry[references[1]].definitions.append(Opposite(registry, (references[0], name)))
        else:
            raise RuntimeError(f"Unknown instruction format: {instructions}. This should never happen.")

    return registry


def find_token(token: str, used_input: str, registry: dict) -> tuple[int, int]:
    if token in registry:
        try:
            return registry[token].position
        except KeyError:
            for reference in registry[token].references:
                find_token(reference, used_input, registry)
            return registry[token].position

    for line in used_input.splitlines():
        if token in line:
            main_reference, instructions = line.split(" is ")
            if "from" in instructions:
                difference, reference = instructions.split(" from ")
                assert reference == token
                x, y = difference.split(",")
                registry[token] = From(registry, main_reference, (-int(x), -int(y)))
            elif instructions.startswith("between "):
                references = instructions.removeprefix("between ").split(" and ")
                assert token in references
                reference = next(reference for reference in references if reference != token)
                registry[token] = Opposite(registry, (reference, main_reference))
                find_token(reference, used_input, registry)
            else:
                raise RuntimeError(
                    f"Unknown instruction format: {instructions}. This should never happen."
                )

    return registry[token].position


def part_1(used_input: str) -> tuple[int, int]:
    registry = parse_input(used_input)
    return registry["SHOVEL"].position

def part_2(used_input: str) -> tuple[int, int]:
    registry = parse_input_advanced(used_input)
    return registry["X"].position


assert part_1(example) == (10185, 13797)
print(part_1(data))

print(part_2(data))