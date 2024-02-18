import sys
from part_drivers import Part2Driver, Part4Driver, Part5Driver

class InvalidInputError(Exception):
    pass

# Globals #
ADDRESS_LEN = 32


def validate_input(input_file: str, cache_size: str, associativity: int, block_size: str, part_number: str) -> None:
    # Input checking
    try:
        cache_size = int(cache_size)
    except ValueError:
        raise InvalidInputError("InvalidInputError: cache_size should be a positive integer.")
    try:
        block_size = int(block_size)
    except ValueError:
        raise InvalidInputError("InvalidInputError: block_size should be a positive integer.")
    try:
        part_number = int(part_number)
    except:
        raise InvalidInputError("InvalidInputError: part_number should be a positive integer.")
    if part_number not in [2, 4, 5]:
        raise InvalidInputError("InvalidInputError: part_number should be 2, 4, or 5.")
    if not isinstance(input_file, str):
        raise InvalidInputError("InvalidInputError: input_file should be a string.")
    if cache_size <= 0:
        raise InvalidInputError("InvalidInputError: cache_size should be a positive integer.")
    if not isinstance(associativity, int) or associativity <= 0:
        raise InvalidInputError("InvalidInputError: associativity should be a positive integer.")
    if block_size <= 0:
        raise InvalidInputError("InvalidInputError: block_size should be a positive integer.")
    return None


def main(input_file: str, cache_size: str, associativity: int, block_size: str, part_number: str) -> None:

    # Input checking
    try:
        validate_input(input_file, cache_size, associativity, block_size, part_number)
    except InvalidInputError as e:
        sys.exit(e)

    cache_size = int(cache_size)
    block_size = int(block_size)
    num_sets = cache_size // (block_size * associativity)
    part_number = int(part_number)
    driver = None

    if part_number == 2:
        driver = Part2Driver()
    elif part_number == 4:
        driver = Part4Driver()
    else:
        driver = Part5Driver()

    driver.init_caches(num_sets, associativity, block_size, ADDRESS_LEN)
    output = driver.run(input_file, associativity)
    print(output)
    return None

if __name__ == "__main__":
    if len(sys.argv) != 5 or len(sys.argv) == 4 and sys.argv[3] == "help":
        print("Usage: python3 main.py <input_file> <cache_size> <block_size> <part_number>")
        print("Example: python3 main.py traces/cc.trace 1024 32 2")
        sys.exit(1)

    input_file = sys.argv[1]
    cache_size = sys.argv[2]
    block_size = sys.argv[3]
    part_number = sys.argv[4]

    # Associativity testing
    associativity_levels = [2**i for i in range(6)]
    for associativity in associativity_levels:
        main(input_file, cache_size, associativity, block_size, part_number)
