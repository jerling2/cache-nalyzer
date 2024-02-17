import sys
# ====================== debug for now ====================== #
# from cache import Cache

class Cache:
    def __init__(self, arg1, arg2, arg3) -> None:
        pass

    def execute_instruction(self, instruction_type, memory_address) -> None:
        print(f"{instruction_type} {memory_address}")
# ====================== debug for now ====================== #


def main(input_file: str, cache_size: int, associativity: int, block_size: int) -> None:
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
    
    num_sets = cache_size / (block_size * associativity)
    cache = Cache(num_sets, associativity, block_size)

    with open(input_file, 'r') as f:
        line = f.readline()
        while line:
            line_values = line.strip().split(" ")
            instruction_type = int(line_values[0])
            memory_address = hex(int(line_values[1], 16))
            print(memory_address)
            cache.execute_instruction(instruction_type, memory_address)
            line = f.readline()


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
