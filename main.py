import sys
from part_drivers import Part2Driver, Part4Driver, Part5Driver

class InvalidInputError(Exception):
    pass

# Globals #
ADDRESS_LEN = 32


def validate_input(input_file: str, part_number: str) -> None:
    # Input checking
    try:
        part_number = int(part_number)
    except:
        raise InvalidInputError("InvalidInputError: part_number should be a positive integer.")
    if part_number not in [2, 4, 5]:
        raise InvalidInputError("InvalidInputError: part_number should be 2, 4, or 5.")
    if not isinstance(input_file, str):
        raise InvalidInputError("InvalidInputError: input_file should be a string.")
    return None


def main(input_file: str, part_number: str) -> None:

    # Input checking
    try:
        validate_input(input_file, part_number)
    except InvalidInputError as e:
        sys.exit(e)

    part_number = int(part_number)

    if part_number == 2:
        driver = Part2Driver()
        associativity_levels = [1, 2, 4, 8, 16, 32]
        for associativity in associativity_levels:
            driver.init_caches(associativity, ADDRESS_LEN)
            print(driver.run(input_file, associativity))

    elif part_number == 4:
        driver = Part4Driver()
        associativity_levels = [1, 2, 4, 8, 16, 32]
        for associativity in associativity_levels:
            driver.init_caches(associativity, ADDRESS_LEN)
            print(driver.run(input_file, associativity))
    else:
        driver = Part5Driver()
        associativity_levels = [1, 4, 16, 32, 64, 128]
        for associativity in associativity_levels:
            driver.init_caches(associativity, ADDRESS_LEN)
            print(driver.run(input_file, associativity))

    return None

if __name__ == "__main__":
    if len(sys.argv) != 3 or len(sys.argv) == 3 and sys.argv[2] == "help":
        print("Usage: python3 main.py <input_file> <part_number>")
        print("Example: python3 main.py traces/cc.trace 2")
        sys.exit(1)

    input_file = sys.argv[1]
    part_number = sys.argv[2]

    main(input_file, part_number)
