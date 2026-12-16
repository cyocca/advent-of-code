from adventofcode.utils import load_input
from dataclasses import dataclass
from abc import abstractmethod, ABC
from typing_extensions import Self
from collections import deque

class Button(ABC):

    @classmethod
    @abstractmethod
    def parse(cls, value: str) -> Self | None:
        ...

    @abstractmethod
    def apply(self, current: int) -> int:
        ...

@dataclass
class Append(Button):

    value: int

    @classmethod
    def parse(cls, value: str) -> Self | None:
        try:
            return cls(int(value))
        except ValueError:
            return None

    def apply(self, current: int) -> int:
        return int(f"{current}{self.value}")

@dataclass
class Multiply(Button):

    value: int

    @classmethod
    def parse(cls, value: str) -> Self | None:
        if value[0] != '*':
            return None

        return cls(int(value[1:]))

    def apply(self, current: int) -> int:
        return current * self.value

@dataclass
class Divide(Button):

    value: int

    @classmethod
    def parse(cls, value: str) -> Self | None:
        if value[0] != '/':
            return None

        return cls(int(value[1:]))

    def apply(self, current: int) -> int:
        return current // self.value

@dataclass
class Replace(Button):

    original: str
    new: str

    @classmethod
    def parse(cls, value: str) -> Self | None:
        try:
            arrow_start = value.index('-')
        except ValueError:
            return None

        return cls(
            value[:arrow_start],
            # We need one passed arrow start after skipping the >
            value[arrow_start+2:],
        )

    def apply(self, current: int) -> int:
        return int(str(current).replace(self.original, self.new))

@dataclass
class Octal(Button):

    @classmethod
    def parse(cls, value: str) -> Self | None:
        if value == "oct":
            return cls()

        return None

    def apply(self, current: int) -> int:
        # The function returns a string with a '0o' prefix
        return int(oct(current)[2:])

@dataclass
class Backspace(Button):

    @classmethod
    def parse(cls, value: str) -> Self | None:
        if value == "bksp":
            return cls()

        return None

    def apply(self, current: int) -> int:
        current = str(current)

        if len(current) == 1:
            return 0

        return int(current[:-1])

def parse_button(value: str) -> Button:
    attempts = (
        # Strip the brackets
        button_type.parse(value[1:-1])
        for button_type in Button.__subclasses__()
    )
    valid_buttons = [b for b in attempts if b is not None]

    if not valid_buttons:
        raise ValueError(f"No buttons parsed: {value}")

    if len(valid_buttons) > 1:
        raise ValueError(f"Multiple buttons parsed: {value}")

    return valid_buttons[0]

def get_sum_of_numbers(max_presses: int | None = None) -> int:
    buttons = [parse_button(b) for b in load_input().split(" ")]
    numbers = set()
    queue = deque([(0, 0)])

    while queue:
        number, presses = queue.popleft()

        if max_presses is not None and presses > max_presses:
            continue

        if number in numbers:
            continue

        numbers.add(number)

        for button in buttons:
            next_number = button.apply(number)

            if len(str(next_number)) > 4:
                next_number = number

            queue.append((next_number, presses + 1))

    return sum(numbers)


def part1() -> int:
    return get_sum_of_numbers(max_presses=3)

def part2() -> int:
    return get_sum_of_numbers()

print(part1())
print(part2())
