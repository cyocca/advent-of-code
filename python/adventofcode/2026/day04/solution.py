from adventofcode.utils import load_list, load_input

def get_new_instruction(barcode: str, instruction: str) -> str | None:
    # We can keep the instruction if it matches.
    # Question marks match anything.
    if barcode in {instruction, "?"}:
        return instruction

    # If the instruction doesn't match and it"s a question mark,
    # it "materializes" into the barcode value.
    if instruction == "?":
        return barcode

    # We have a mismatch, this solution doesn't work
    return None

def repeat_instructions(barcode: str, instructions: str) -> bool:
    offset = 0

    while offset < len(barcode):
        instructions = [
            get_new_instruction(barcode[offset + i], c)
            for i, c in enumerate(instructions)
            if offset + i < len(barcode)
        ]

        # We failed to match at this length
        if any(i is None for i in instructions):
            return False

        offset += len(instructions)

    return True

def get_fewest_instructions(barcode: str) -> int:
    for length in range(1, len(barcode)):
        # The first match wins, since we want the shortest.
        if repeat_instructions(barcode, barcode[:length]):
            return length

    # We didn't match at any shorter length - the full barcode is certainly a match
    return len(barcode)

def part1() -> int:
    return sum(get_fewest_instructions(b) for b in load_list())

def part2() -> int:
    return get_fewest_instructions(load_input().replace("\n", ""))

print(part1())
print(part2())
