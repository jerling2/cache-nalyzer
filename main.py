import sys
from cache import Cache


def validate_input(input_file: str, cache_size: int, associativity: int, block_size: int) -> bool:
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
        print("Example: python3 main.py inputFile.txt 1024 4 64")
        sys.exit(1)

    input_file = sys.argv[1]
    cache_size = int(sys.argv[2])
    associativity = int(sys.argv[3])
    block_size = int(sys.argv[4])

    main(input_file, cache_size, associativity, block_size)




# ========================== FOR JOSEPH ==========================

ADDRESS_LEN = 32

def create_bit_mask(address_length: int, mask_length: int, offset: int) -> int:

    mask = (1 << mask_length) - 1
    mask <<= address_length - mask_length - offset
    return mask

import math
from typing import Tuple
class Cache:

    def __init__(self, num_sets: int, associativity: int, block_size: int) -> None:
        self.num_sets = num_sets
        self.associativity = associativity
        self.block_size = block_size

        word_bit_length = math.log2(block_size)
        set_bit_length = math.log2(num_sets) 
        tag_bit_length = ADDRESS_LEN - set_bit_length - word_bit_length

        self.tag_mask = create_bit_mask(ADDRESS_LEN, tag_bit_length, 0)
        self.set_mask = create_bit_mask(ADDRESS_LEN, set_bit_length, tag_bit_length)
        self.word_mask = None # don't really need this 

    """
    Extracts tag bits, set bits, and word bits from the memory address
    """
    def extract_bits(self, address: int) -> Tuple[int, int, int]:
        tag_bits = address & self.tag_mask
        set_bits = address & self.set_mask
        word_bits = address & self.word_mask

        return (tag_bits, set_bits, word_bits)