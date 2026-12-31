from adventofcode.utils import load_list
from dataclasses import dataclass
from abc import ABC, abstractmethod
from typing_extensions import Self

@dataclass
class Condition(ABC):

    value: int

    @classmethod
    @abstractmethod
    def parse(cls, raw: str) -> Self | None:
        ...

    @abstractmethod
    def evaluate(self, acc: int) -> bool:
        ...

@dataclass
class LessThan(Condition):

    @classmethod
    def parse(cls, raw: str) -> Self | None:
        split = raw.split(" < ")

        if len(split) != 2:
            return None

        return cls(int(split[1]))

    def evaluate(self, acc: int) -> bool:
        return acc < self.value

@dataclass
class GreaterThan(Condition):

    @classmethod
    def parse(cls, raw: str) -> Self | None:
        split = raw.split(" > ")

        if len(split) != 2:
            return None

        return cls(int(split[1]))

    def evaluate(self, acc: int) -> bool:
        return acc > self.value

@dataclass
class Instruction(ABC):

    value: int
    condition: Condition | None = None

    @classmethod
    @abstractmethod
    def parse(cls, raw: str) -> Self | None:
        ...

    # @staticmethod
    # def parse_value_and_condition(raw: str) -> tuple[int, Condition | None]:
    #     split = raw.split(" if ")

    #     breakpoint()

    #     if len(split) != 2:
    #         condition = None
    #     else:
    #         raw_condition = split[1]

    #         attempts = (
    #             condition_type.parse(raw_condition)
    #             for condition_type in Condition.__subclasses__()
    #         )
    #         valid_conditions = [c for c in attempts if c is not None]

    #         if not valid_conditions:
    #             raise ValueError(f"No conditions parsed: {raw}")

    #         if len(valid_conditions) > 1:
    #             raise ValueError(f"Multiple conditions parsed: {raw}")

    #         condition = valid_conditions[0]

    #     return int(split[0]), condition

    @staticmethod
    def parse_condition(raw: str) -> Condition | None:
        attempts = (
            condition_type.parse(raw)
            for condition_type in Condition.__subclasses__()
        )
        valid_conditions = [c for c in attempts if c is not None]

        if not valid_conditions:
            raise ValueError(f"No conditions parsed: {raw}")

        if len(valid_conditions) > 1:
            raise ValueError(f"Multiple conditions parsed: {raw}")

        return valid_conditions[0]

    @abstractmethod
    def _apply(self, acc: int) -> int:
        ...

    def apply(self, acc: int) -> int:
        # breakpoint()
        if self.condition is None or self.condition.evaluate(acc):
            return self._apply(acc)

        return acc

    @abstractmethod
    def _inverse(self, acc: int) -> int:
        ...

    def inverse(self, acc: int) -> int:
        # return self._inverse(acc)
        new = self._inverse(acc)

        if self.condition is None or self.condition.evaluate(acc):
            return new

        return acc

@dataclass
class Add(Instruction):

    @classmethod
    def parse(cls, raw: str) -> Self | None:
        # acc = acc, 513
        # OR
        # acc = acc, -8 if acc > 1554
        acc_and_end = raw.split(" + ")

        if len(acc_and_end) != 2:
            return None

        value_and_condition = acc_and_end[1].split(" if ")
        value = int(value_and_condition[0])

        if len(value_and_condition) != 2:
            return cls(value)

        return cls(value, cls.parse_condition(value_and_condition[1]))

    def _apply(self, acc: int) -> int:
        return acc + self.value

    def _inverse(self, acc: int) -> int:
        return acc - self.value

@dataclass
class Subtract(Instruction):

    @classmethod
    def parse(cls, raw: str) -> Self | None:
        # acc = 1538, acc
        # OR
        # acc = 2109, acc if acc > 1055
        beginning_and_acc = raw.split(" - ")

        if len(beginning_and_acc) != 2:
            return None

        beginning_and_value = beginning_and_acc[0].split(" = ")
        value = int(beginning_and_value[1])

        acc_and_condition = beginning_and_acc[1].split(" if ")

        if len(acc_and_condition) != 2:
            return cls(value)

        return cls(value, cls.parse_condition(acc_and_condition[1]))

    def _apply(self, acc: int) -> int:
        # value: 5
        # acc: 2
        # result: 3
        return self.value - acc

    def _inverse(self, acc: int) -> int:
        return acc + self.value

def parse_instruction(line: str) -> Instruction:
    attempts = (
        instruction_type.parse(line)
        for instruction_type in Instruction.__subclasses__()
    )
    valid_instructions = [i for i in attempts if i is not None]

    if not valid_instructions:
        raise ValueError(f"No instructions parsed: {line}")

    if len(valid_instructions) > 1:
        raise ValueError(f"Multiple instructions parsed: {line}")

    return valid_instructions[0]

def get_item_number(location_id: int) -> int:
    instructions = load_list(parser=parse_instruction)
    acc = location_id

    for instruction in instructions:
        # breakpoint()
        acc = instruction.apply(acc)
        print(acc)

    return acc

def get_location_ids(item_number: int) -> list[int]:
    instructions = load_list(parser=parse_instruction)
    acc = item_number

    for instruction in reversed(instructions):
        # breakpoint()
        acc = instruction.inverse(acc)

    return acc

def get_item_number(location_id: int) -> int:
    instructions = load_list(parser=parse_instruction)
    acc = location_id

    for instruction in instructions:
        # breakpoint()
        acc = instruction.apply(acc)
        print(acc)

    return acc

@dataclass
class Step:

    before: int
    after: int

@dataclass
class FullStep:

    normal: Step
    inverse: Step
    instruction: Instruction

def trace() -> list[int]:
    instructions = load_list(parser=parse_instruction)
    reversed_instructions = list(reversed(instructions))

    normal_acc = 412
    inverse_acc = 2026

    # steps = [
    #     FullStep(
    #         Step(normal_acc, instructions[0]),
    #         Step(inverse_acc, reversed_instructions[0]),
    #     )
    # ]
    normal_steps = []
    inverse_steps = []

    for instruction, reversed_instruction in zip(instructions, reversed_instructions):
        # breakpoint()
        new_normal_acc = instruction.apply(normal_acc)
        new_inverse_acc = reversed_instruction.inverse(inverse_acc)

        normal_steps.append(Step(normal_acc, new_normal_acc))
        inverse_steps.append(Step(inverse_acc, new_inverse_acc))

        normal_acc = new_normal_acc
        inverse_acc = new_inverse_acc

    return list(reversed([
        FullStep(norm, inv, inst)
        for norm, inv, inst in zip(normal_steps, reversed(inverse_steps), instructions)
    ]))


def part1() -> int:
    return get_item_number(2026)

def part2() -> int:
    # return get_item_number(2026)
    return trace()
    # return get_location_ids(2026)

# print(part1())
from pprint import pprint
pprint(part2())

# from pprint import pprint
# print([get_item_number(l) for l in [412, 415, 416, 421]])
# pprint(load_list(parser=parse_instruction))
