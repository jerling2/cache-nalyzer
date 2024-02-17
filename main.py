import sys
from cache import Cache, Way

# Globals #
ADDRESS_LEN = 32

def execute_instruction(cache: Cache, instruction_type: int, memory_address: int) -> int:
    # 0 (data read), 1 (write), 2(instruction read)
    hit = cache.process(memory_address)
    if hit and (instruction_type == 0 or instruction_type == 2):
        return 1
    return 0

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
    # Input checking
    if not isinstance(input_file, str):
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
    cache = init_cache(num_sets, associativity, block_size, ADDRESS_LEN)
    hits, line_count = 0, 0

    with open(input_file, 'r') as f:
        line = f.readline()
        while line:
            line_count += 1
            line_values = line.strip().split(" ")
            instruction_type = int(line_values[0])
            memory_address = int(line_values[1], 16)
            hits += execute_instruction(cache, instruction_type, memory_address)
            line = f.readline()

    print(f"(PART 1) CACHE HIT RATE SUMMARY:\n TOTAL HITS: {hits}\n"
          f"TOTAL MISSES: {line_count - hits}\n"
          f"CACHE HIT RATE: {round(hits/ line_count, 5) * 100}%"
          )

if __name__ == "__main__":
    if len(sys.argv) != 5 or len(sys.argv) == 3 and sys.argv[2] == "help":
        print("Usage: python3 main.py <input_file> <cache_size> <associativity> <block_size>")
        print("Example: python3 main.py traces/cc.trace 1024 4 64")
        sys.exit(1)

    input_file = sys.argv[1]
    cache_size = int(sys.argv[2])
    associativity = int(sys.argv[3])
    block_size = int(sys.argv[4])
    main(input_file, cache_size, associativity, block_size)
