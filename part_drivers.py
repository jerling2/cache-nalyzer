from cache import WriteThroughCache, WriteBackCache, Way, UknownCachePolicy, WayAddError, WayAllocateBlockError, MaskError
from typing import Tuple, List
import sys

class Part2Driver:
    def __init__(self) -> None:
        self.instruction_cache = None
        self.data_cache = None
        self.associativity = 0
        self.data = {}


    def set_associativity(self, associativity: int) -> None:
        self.associativity = associativity

    def generate_cache_parameters(self, variable: str, variable_value: int) -> Tuple[int]:
        """
        Generate the paramenters cache_size, block_size, and num_sets for cache initalization.
        Returns tuple (block_size, num_sets, associativity)
        """
        cache_size, block_size, associativity = 1024, 32, 1 # defaults

        if variable == "l1_cache_size":
            cache_size = variable_value
        elif variable == "l1_block_size":
            block_size = variable_value
        else:
            associativity = variable_value
    
        num_sets = cache_size // (block_size * associativity)

        self.set_associativity(associativity) # Store for use in output
        return (block_size, num_sets, associativity)

    def init_caches(self, variable: str, variable_value: int, ADDRESS_LEN: int) -> None:
        """
        Initialize the caches used by the driver. Modify the optional variable if it's passed in. 
        Ex: optional_value = ("L1_block_size", 248)
        """
        block_size, num_sets, associativity = self.generate_cache_parameters(variable, variable_value)
        try:
            self.instruction_cache = self._init_cache(num_sets, associativity, block_size, ADDRESS_LEN)
            self.data_cache = self._init_cache(num_sets, associativity, block_size, ADDRESS_LEN)
        except WayAddError as e:
            error_msg = f'An error occurred during {associativity}-way cache initialization. \n"{e}"'
            error_msg += '\nMake sure that: cache_size // (block_size * associativity) > 0'
            sys.exit(error_msg)
        except (WayAllocateBlockError, UknownCachePolicy, MaskError) as e:
            sys.exit(f'An error occurred during {associativity}-way cache initialization.\n"{e}"')

    def _init_cache(self, num_sets: int, associativity: int, block_size: int, address_length: int) -> None:
        cache = WriteThroughCache()
        for _ in range(associativity):
            way = Way()
            way.allocate_empty_blocks(num_sets)               
            cache.add_way(way)
        cache.connect_ways()
        cache.calculate_masks(address_length, block_size)
        return cache
    
    def store_data(self, instruction_hits:int, instruction_accesses: int, data_hits: int, data_accesses: int) -> None:
        self.data["instruction_hits"] = instruction_hits
        self.data["instruction_accesses"] = instruction_accesses
        self.data["data_hits"] = data_hits
        self.data["data_accesses"] = data_accesses
        self.data["instruction_hit_rate"] = (instruction_hits / instruction_accesses)
        self.data["data_hit_rate"] = (data_hits / data_accesses)
        self.data["total_hit_rate"] = (instruction_hits + data_hits) / (instruction_accesses + data_accesses)
        self.data["AMAT"] = self.data["total_hit_rate"] + (1 - self.data["total_hit_rate"]) * 100
    
    def generate_output(self, associativity: int) -> str:
        
        instruction_hit_rate = round(self.data["instruction_hit_rate"] * 100, 2)
        data_hit_rate = round(self.data["data_hit_rate"] * 100, 2)
        AMAT = round(self.data["AMAT"], 5)

        return (
            f"\n********* ASSOCIATIVITY LEVEL: {associativity}-way *********\n CACHE SUMMARY:\n"
            f"DATA CACHE ACCESSES: {self.data['data_accesses']}\n"
            f"DATA CACHE HITS: {self.data['data_hits']} ({data_hit_rate}%)\n"
            f"DATA CACHE MISSES: {self.data['data_accesses'] - self.data['data_hits']}\n"
            f"INSTRUCTION CACHE ACCESSES: {self.data['instruction_accesses']}\n"
            f"INSTRUCTION CACHE HITS: {self.data['instruction_hits']} ({instruction_hit_rate}%)\n"
            f"INSTRUCTION CACHE MISSES: {self.data['instruction_accesses'] - self.data['instruction_hits']}\n"
            f"CACHE AMAT: {AMAT}\n"
        )


    def run(self, input_file: str, associativity: int) -> str:
        instruction_hits, data_hits, instruction_accesses, data_accesses = 0, 0, 0, 0

        with open(input_file, 'r') as f:
            line = f.readline()
            while line:
                line_values = line.strip().split(" ")
                instruction_type = int(line_values[0])
                memory_address = int(line_values[1], 16)

                if instruction_type == 0 or instruction_type == 1: # 0: data read, 1: data write
                    hit = self.data_cache.process(memory_address, instruction_type)
                    data_hits += int(hit)
                    data_accesses += 1
                else: # instruction read
                    hit = self.instruction_cache.process(memory_address, 0)
                    instruction_hits += int(hit)
                    instruction_accesses += 1
                line = f.readline()

        self.store_data(instruction_hits, instruction_accesses, data_hits, data_accesses)
        return self.generate_output(associativity)

    def clear(self) -> None:
        self.instruction_cache = None
        self.data_cache = None
        self.data = {}

class Part4Driver(Part2Driver):
    def __init__(self) -> None:
        super().__init__()


    def _init_cache(self, num_sets: int, associativity: int, block_size: int, address_length: int) -> None:
        cache = WriteBackCache()
        for _ in range(associativity):
            way = Way()
            way.allocate_empty_blocks(num_sets)               
            cache.add_way(way)
        cache.connect_ways()
        cache.calculate_masks(address_length, block_size)
        return cache  

class Part5Driver(Part4Driver):
    def __init__(self) -> None:
        super().__init__()
        self.shared_cache = None

    def generate_cache_parameters(self, variable: str, variable_value: int) -> List[Tuple[int]]:
    
        l1_cache_size, l1_block_size, l1_associativity = 1024, 32, 2
        l2_cache_size, l2_block_size, l2_associativity = 16384, 128, 1

        if variable == "l1_cache_size":
            l1_cache_size = variable_value
        elif variable == "l1_block_size":
            l1_block_size = variable_value
        elif variable == "l1_associativity":
            l1_associativity = variable_value
        elif variable == "l2_cache_size":
            l2_cache_size = variable_value
        elif variable == "l2_block_size":
            l2_block_size = variable_value
        elif variable == "l2_associativity":
            l2_associativity = variable_value
    
        l1_num_sets = l1_cache_size // (l1_block_size * l1_associativity)
        l2_num_sets = l2_cache_size // (l2_block_size * l2_associativity)
        self.set_associativity(l2_associativity)
        return ([(l1_block_size, l1_num_sets, l1_associativity), (l2_block_size, l2_num_sets, l2_associativity)])
    
    def init_caches(self, variable: str, variable_value: int, ADDRESS_LEN: int) -> None:
        cache_data = self.generate_cache_parameters(variable, variable_value)
        l1_block_size, l1_num_sets, l1_associativity = cache_data[0]
        l2_block_size, l2_num_sets, l2_associativity = cache_data[1]
        try:
            self.instruction_cache = self._init_cache(l1_num_sets, l1_associativity, l1_block_size, ADDRESS_LEN)
            self.data_cache = self._init_cache(l1_num_sets, l1_associativity, l1_block_size, ADDRESS_LEN)
            self.shared_cache = self._init_cache(l2_num_sets, l2_associativity, l2_block_size, ADDRESS_LEN)
        except WayAddError as e:
            error_msg = f'An error occurred during {l2_associativity}-way cache initialization. \n"{e}"'
            error_msg += '\nMake sure that: cache_size // (block_size * l2_associativity) > 0'
            sys.exit(error_msg)
        except (WayAllocateBlockError, UknownCachePolicy, MaskError) as e:
            sys.exit(f'An error occurred during {l2_associativity}-way cache initialization.\n"{e}"')
    
    def store_data(self, instruction_hits: int, instruction_accesses: int, data_hits: int, data_accesses: int, l2_hits: int, l2_accesses: int) -> None:
        super().store_data(instruction_hits, instruction_accesses, data_hits, data_accesses)
        self.data["l2_hits"] = l2_hits
        self.data["l2_accesses"] = l2_accesses
        self.data["l2_hit_rate"] = l2_hits / l2_accesses
        self.data["AMAT"] = 1 + (1-self.data["total_hit_rate"]) * (10 + (1-self.data["l2_hit_rate"]))*100

    def generate_output(self, associativity: int) -> str:
        instruction_hit_rate = round(self.data["instruction_hit_rate"] * 100, 2)
        data_hit_rate = round(self.data["data_hit_rate"] * 100, 2)
        l2_hit_rate = round(self.data["l2_hit_rate"] * 100, 2)
        AMAT = round(self.data["AMAT"], 5)

        return (
            f"\n********* ASSOCIATIVITY LEVEL: {associativity}-way *********\n CACHE SUMMARY:\n"
            f"DATA CACHE ACCESSES: {self.data['data_accesses']}\n"
            f"DATA CACHE HITS: {self.data['data_hits']} ({data_hit_rate}%)\n"
            f"DATA CACHE MISSES: {self.data['data_accesses'] - self.data['data_hits']}\n"
            f"INSTRUCTION CACHE ACCESSES: {self.data['instruction_accesses']}\n"
            f"INSTRUCTION CACHE HITS: {self.data['instruction_hits']} ({instruction_hit_rate}%)\n"
            f"INSTRUCTION CACHE MISSES: {self.data['instruction_accesses'] - self.data['instruction_hits']}\n"
            f"L2 CACHE ACCESSES: {self.data['l2_accesses']}\n"
            f"L2 CACHE HITS: {self.data['l2_hits']} ({l2_hit_rate}%)\n"
            f"L2 CACHE MISSES: {self.data['l2_accesses'] - self.data['l2_hits']} ({l2_hit_rate}%)\n"
            f"CACHE AMAT: {AMAT}\n"
        )
    
    def run(self, input_file: str, associativity: int) -> str:
        instruction_hits, data_hits, instruction_accesses, data_accesses = 0, 0, 0, 0
        l2_accesses, l2_hits = 0, 0

        with open(input_file, 'r') as f:
            line = f.readline()
            
            while line:
                line_values = line.strip().split(" ")
                instruction_type = int(line_values[0])
                memory_address = int(line_values[1], 16)

                if instruction_type == 0 or instruction_type == 1: # 0: data read, 1: data write
                    hit = self.data_cache.process(memory_address, instruction_type)
                    if not hit:
                        l2_hit = self.shared_cache.process(memory_address, instruction_type)
                        l2_accesses += 1
                        l2_hits += int(l2_hit)
                    data_hits += int(hit)
                    data_accesses += 1
                else: # instruction read
                    hit = self.instruction_cache.process(memory_address, 0)
                    if not hit:
                        l2_hit = self.shared_cache.process(memory_address, instruction_type)
                        l2_hits += int(l2_hit)
                        l2_accesses += 1
                    instruction_hits += int(hit)
                    instruction_accesses += 1
            
                line = f.readline()
        self.store_data(instruction_hits, instruction_accesses, data_hits, data_accesses, l2_hits, l2_accesses)
        return self.generate_output(associativity)
    
    def clear(self) -> None:
        super().clear()
        self.shared_cache = None