from adventofcode.utils import load_list
from dataclasses import dataclass
from typing_extensions import Self

@dataclass
class PasswordGenerator:

    password: str
    start: int
    length: int

    step: int = 1

    @classmethod
    def parse(cls, lines: str) -> Self:
        return cls(
            password=lines[0][1],
            start=int(lines[1][1]),
            length=int(lines[2][1]),
        )

    def get_password(self) -> str | None:
        start = self.start - 1
        password = self.password[start:start + self.length]

        if len(password) < self.length:
            return None

        return password

    def tick(self) -> Self:
        addition = self.password[self.step - 1:self.step * 2 - 1]

        return type(self)(
            password=self.password + addition[::-1],
            start=self.start,
            length=self.length,
            step=self.step + 1,
        )

def part1() -> str:
    generator = PasswordGenerator.parse(load_list(parser=lambda line: line.split(": ")))

    while generator.get_password() is None:
        # print(generator)
        generator = generator.tick()

    return generator.get_password()


print(part1())
