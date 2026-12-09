from collections import deque
from itertools import cycle
from typing import Callable

from aocd import get_data

data = get_data(year=2026, day=5)
example = """[9] [*9] [/2] [1->9] [oct] [bksp]"""


class A:
    def __init__(self, a: str):
        self.a = a

    def __call__(self, x: str) -> str:
        if x == "0":
            return self.a
        return x + self.a


class timesA:
    def __init__(self, a: str):
        self.a = int(a)

    def __call__(self, x: str) -> str:
        return str(int(x) * self.a)


class divideA:
    def __init__(self, a: str):
        self.a = int(a)

    def __call__(self, x: str) -> str:
        return str(int(x) // self.a)


class AtoB:
    def __init__(self, a: str, b: str):
        self.a = a
        self.b = b

    def __call__(self, x: str) -> str:
        return x.replace(self.a, self.b)


class Oct:
    def __call__(self, x: str) -> str:
        return oct(int(x))[2:]


class Bksp:
    def __call__(self, x: str) -> str:
        if len(x) == 1:
            return "0"
        return x[:-1]


def parse_input(used_input: str) -> list[Callable[[str], str]]:
    buttons = []
    for button in used_input.split(" "):
        button = button.strip("[]")
        if button == "oct":
            buttons.append(Oct())
        elif button == "bksp":
            buttons.append(Bksp())
        elif button.startswith("*"):
            buttons.append(timesA(button[1:]))
        elif button.startswith("/"):
            buttons.append(divideA(button[1:]))
        elif "->" in button:
            a, b = button.split("->")
            buttons.append(AtoB(a, b))
        else:
            buttons.append(A(button))
    return buttons


def get_unique_numbers_in_n_presses(buttons: list[Callable[[str], str]], n: int) -> set[str]:
    seen = {"0"}
    queue: deque[tuple[int, str, Callable[[str], str]]] = deque([(0, "0", button) for button in buttons])
    while queue:
        presses, number, button = queue.popleft()
        presses += 1
        number = button(number)
        if number in seen:
            continue
        seen.add(number)
        if presses < n:
            queue.extend([(presses, number, button) for button in buttons])

    return seen


def get_unique_numbers_shorter_than_l(buttons: list[Callable[[str], str]], l: int) -> set[str]:
    seen = {"0"}
    queue: deque[tuple[int, str, Callable[[str], str]]] = deque([(0, "0", button) for button in buttons])
    while queue:
        presses, number, button = queue.popleft()
        presses += 1
        number = button(number)
        if len(number) > l:
            continue
        if number in seen:
            continue
        seen.add(number)
        queue.extend([(presses, number, button) for button in buttons])

    return seen


def part_1(used_input: str) -> int:
    buttons = parse_input(used_input)
    return sum(int(number) for number in get_unique_numbers_in_n_presses(buttons, 3))

def part_2(used_input: str) -> int:
    buttons = parse_input(used_input)
    return sum(int(number) for number in get_unique_numbers_shorter_than_l(buttons, 4))


assert part_1(example) == 4268
print(part_1(data))

assert part_2(example) == 35332647
print(part_2(data))