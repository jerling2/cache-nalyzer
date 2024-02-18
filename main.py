import sys
<<<<<<< HEAD
from cache import Cache, Way

# Globals #
ADDRESS_LEN = 32

def init_cache(num_sets: int, associativity: int, block_size: int, address_length: int) -> Cache:
    cache = Cache()
    for _ in range(associativity):
        way = Way()
        way.allocate_empty_blocks(num_sets)               
        cache.add_way(way)
    cache.connect_ways()
    cache.select_policy("write through")
    cache.calculate_masks(address_length, block_size)
    return cache

def validate_input(input_file: str, cache_size: int, associativity: int, block_size: int) -> None:
=======
from cache import Cache, Way, UknownCachePolicy, WayAddError, WayAllocateBlockError, MaskError


class InvalidInputError(Exception):
    pass


# Globals #
ADDRESS_LEN = 32


def init_cache(num_sets: int, associativity: int, block_size: int, address_length: int) -> Cache:
    cache = Cache()
    for _ in range(associativity):
        way = Way()
        way.allocate_empty_blocks(num_sets)               
        cache.add_way(way)
    cache.connect_ways()
    cache.select_policy("write through")
    cache.calculate_masks(address_length, block_size)
    return cache


def validate_input(input_file: str, cache_size: str, associativity: int, block_size: str) -> None:
>>>>>>> main
    # Input checking
    try:
        cache_size = int(cache_size)
    except ValueError:
        raise InvalidInputError("InvalidInputError: cache_size should be a positive integer.")
    try:
        block_size = int(block_size)
    except ValueError:
        raise InvalidInputError("InvalidInputError: block_size should be a positive integer.")
    if not isinstance(input_file, str):
<<<<<<< HEAD
        print("Error: input_file should be a string.")
        return False
    if not isinstance(cache_size, int) or cache_size <= 0:
        print("Error: cache_size should be a positive integer.")
        return False
    if not isinstance(associativity, int) or associativity <= 0:
        print("Error: associativity should be a positive integer.")
        return False
    if not isinstance(block_size, int) or block_size <= 0:
        print("Error: block_size should be a positive integer.")
        return False
    return True


def main(input_file: str, cache_size: int, associativity: int, block_size: int) -> None:
    
    # Input checking
    if not validate_input(input_file, cache_size, associativity, block_size): return
    
    num_sets = int(cache_size / (block_size * associativity))

    # ============= Part 2 ============= #
    instruction_cache = init_cache(num_sets, associativity, block_size, ADDRESS_LEN)
    data_cache = init_cache(num_sets, associativity, block_size, ADDRESS_LEN)
=======
        raise InvalidInputError("InvalidInputError: input_file should be a string.")
    if cache_size <= 0:
        raise InvalidInputError("InvalidInputError: cache_size should be a positive integer.")
    if not isinstance(associativity, int) or associativity <= 0:
        raise InvalidInputError("InvalidInputError: associativity should be a positive integer.")
    if block_size <= 0:
        raise InvalidInputError("InvalidInputError: block_size should be a positive integer.")
    return None


def main(input_file: str, cache_size: str, associativity: int, block_size: str) -> None:

    # Input checking
    try:
        validate_input(input_file, cache_size, associativity, block_size)
    except InvalidInputError as e:
        sys.exit(e)

    cache_size = int(cache_size)
    block_size = int(block_size)
    num_sets = cache_size // (block_size * associativity)

    # ============= Part 2 ============= #
    try:
        instruction_cache = init_cache(num_sets, associativity, block_size, ADDRESS_LEN)
        data_cache = init_cache(num_sets, associativity, block_size, ADDRESS_LEN)
    except WayAddError as e:
        error_msg = f'An error occurred during {associativity}-way cache initialization. \n"{e}"'
        error_msg += '\nMake sure that: cache_size // (block_size * associativity) > 0'
        sys.exit(error_msg)
    except (WayAllocateBlockError, UknownCachePolicy, MaskError) as e:
        sys.exit(f'An error occurred during {associativity}-way cache initialization.\n"{e}"')

>>>>>>> main
    instruction_hits, data_hits, instruction_count, data_count = 0, 0, 0, 0
    with open(input_file, 'r') as f:
        line = f.readline()
        
        while line:
            line_values = line.strip().split(" ")
            instruction_type = int(line_values[0])
            memory_address = int(line_values[1], 16)

            if instruction_type == 0 or instruction_type == 1: # 0: data read, 1: data write
                hit = data_cache.process(memory_address)
                data_hits += int(hit) if instruction_type == 0 else 0
                data_count += 1
            else: # instruction read
                hit = instruction_cache.process(memory_address)
                instruction_hits += int(hit)
                instruction_count += 1
        
            line = f.readline()

    instruction_hit_rate = instruction_hits / instruction_count
    data_hit_rate = data_hits / data_count
    
    print(f"\n********* ASSOCIATIVITY LEVEL: {associativity}-way *********\n CACHE SUMMARY:\n"
          f"DATA CACHE HITS: {data_hits} ({round(data_hit_rate * 100, 2)}%)\n"
          f"INSTRUCTION CACHE HITS: {instruction_hits} ({round(instruction_hit_rate * 100, 2)}%)\n"
          f"DATA CACHE AMAT: {round(data_hit_rate + (1 - data_hit_rate) * 100, 5)}\n"
          f"INSTRUCTION CACHE AMAT: {round(instruction_hit_rate + (1-instruction_hit_rate) * 100, 5)}"
          )

if __name__ == "__main__":
    if len(sys.argv) != 4 or len(sys.argv) == 3 and sys.argv[2] == "help":
        print("Usage: python3 main.py <input_file> <cache_size> <block_size>")
<<<<<<< HEAD
        print("Example: python3 main.py traces/cc.trace 1024 4 64")
        sys.exit(1)

    input_file = sys.argv[1]
    cache_size = int(sys.argv[2])
    block_size = int(sys.argv[3])
=======
        print("Example: python3 main.py traces/cc.trace 1024 32")
        sys.exit(1)

    input_file = sys.argv[1]
    cache_size = sys.argv[2]
    block_size = sys.argv[3]
>>>>>>> main

    # Associativity testing
    associativities = [2**i for i in range(6)]
    for associativity in associativities:
        main(input_file, cache_size, associativity, block_size)
