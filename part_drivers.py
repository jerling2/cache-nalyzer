from cache import WriteThroughCache, WriteBackCache, Way, UknownCachePolicy, WayAddError, WayAllocateBlockError, MaskError
import sys

class Part2Driver:
    def __init__(self) -> None:
        self.instruction_cache = None
        self.data_cache = None
    
    def init_caches(self, num_sets, associativity, block_size, ADDRESS_LEN) -> None:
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
    
    def run(self, input_file: str, associativity: int) -> str:
        instruction_hits, data_hits, instruction_count, data_count = 0, 0, 0, 0
        with open(input_file, 'r') as f:
            line = f.readline()
            
            while line:
                line_values = line.strip().split(" ")
                instruction_type = int(line_values[0])
                memory_address = int(line_values[1], 16)

                if instruction_type == 0 or instruction_type == 1: # 0: data read, 1: data write
                    hit = self.data_cache.process(memory_address)
                    data_hits += int(hit) if instruction_type == 0 else 0
                    data_count += 1
                else: # instruction read
                    hit = self.instruction_cache.process(memory_address)
                    instruction_hits += int(hit)
                    instruction_count += 1
            
                line = f.readline()

        instruction_hit_rate = instruction_hits / instruction_count
        data_hit_rate = data_hits / data_count
        
        return (
            f"\n********* ASSOCIATIVITY LEVEL: {associativity}-way *********\n CACHE SUMMARY:\n"
            f"DATA CACHE HITS: {data_hits} ({round(data_hit_rate * 100, 2)}%)\n"
            f"INSTRUCTION CACHE HITS: {instruction_hits} ({round(instruction_hit_rate * 100, 2)}%)\n"
            f"DATA CACHE AMAT: {round(data_hit_rate + (1 - data_hit_rate) * 100, 5)}\n"
            f"INSTRUCTION CACHE AMAT: {round(instruction_hit_rate + (1-instruction_hit_rate) * 100, 5)}"
        )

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
    
    def run(self, input_file: str, associativity: int) -> str:
        instruction_hits, data_hits, instruction_count, data_count = 0, 0, 0, 0
        with open(input_file, 'r') as f:
            line = f.readline()
            
            while line:
                line_values = line.strip().split(" ")
                instruction_type = int(line_values[0])
                memory_address = int(line_values[1], 16)

                if instruction_type == 0 or instruction_type == 1: # 0: data read, 1: data write
                    hit = self.data_cache.process(memory_address, instruction_type)
                    data_hits += int(hit)
                    data_count += 1
                else: # instruction read
                    hit = self.instruction_cache.process(memory_address, 0)
                    instruction_hits += int(hit)
                    instruction_count += 1
            
                line = f.readline()

        instruction_hit_rate = instruction_hits / instruction_count
        data_hit_rate = data_hits / data_count
        
        return (
            f"\n********* ASSOCIATIVITY LEVEL: {associativity}-way *********\n CACHE SUMMARY:\n"
            f"DATA CACHE HITS: {data_hits} ({round(data_hit_rate * 100, 2)}%)\n"
            f"INSTRUCTION CACHE HITS: {instruction_hits} ({round(instruction_hit_rate * 100, 2)}%)\n"
            f"DATA CACHE AMAT: {round(data_hit_rate + (1 - data_hit_rate) * 100, 5)}\n"
            f"INSTRUCTION CACHE AMAT: {round(instruction_hit_rate + (1-instruction_hit_rate) * 100, 5)}"
        )

class Part5Driver:
    pass