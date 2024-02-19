from cache import WriteThroughCache, WriteBackCache, Way, UknownCachePolicy, WayAddError, WayAllocateBlockError, MaskError
import sys

class Part2Driver:
    def __init__(self) -> None:
        self.instruction_cache = None
        self.data_cache = None
    
    def init_caches(self, associativity: int, ADDRESS_LEN: int) -> None:
        cache_size = 1024
        block_size = 32
        num_sets = cache_size // (block_size * associativity)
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
        instruction_hits, data_hits, instruction_accesses, data_accesses = 0, 0, 0, 0
        with open(input_file, 'r') as f:
            line = f.readline()
            
            while line:
                line_values = line.strip().split(" ")
                instruction_type = int(line_values[0])
                memory_address = int(line_values[1], 16)

                if instruction_type == 0 or instruction_type == 1: # 0: data read, 1: data write
                    hit = self.data_cache.process(memory_address)
                    data_hits += int(hit) if instruction_type == 0 else 0
                    data_accesses += 1
                else: # instruction read
                    hit = self.instruction_cache.process(memory_address)
                    instruction_hits += int(hit)
                    instruction_accesses += 1
            
                line = f.readline()

        instruction_hit_rate = instruction_hits / instruction_accesses
        data_hit_rate = data_hits / data_accesses
        total_hit_rate = (instruction_hits + data_hits) / (instruction_accesses + data_accesses)
        
        return (
            f"\n********* ASSOCIATIVITY LEVEL: {associativity}-way *********\n CACHE SUMMARY:\n"
            f"DATA CACHE HITS: {data_hits} ({round(data_hit_rate * 100, 2)}%)\n"
            f"INSTRUCTION CACHE HITS: {instruction_hits} ({round(instruction_hit_rate * 100, 2)}%)\n"
            f"CACHE AMAT: {round(total_hit_rate + (1 - total_hit_rate) * 100, 5)}\n"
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

        instruction_hit_rate = instruction_hits / instruction_accesses
        data_hit_rate = data_hits / data_accesses
        total_hit_rate = (instruction_hits + data_hits) / (instruction_accesses + data_accesses)

        return (
            f"\n********* ASSOCIATIVITY LEVEL: {associativity}-way *********\n CACHE SUMMARY:\n"
            f"DATA CACHE HITS: {data_hits} ({round(data_hit_rate * 100, 2)}%)\n"
            f"INSTRUCTION CACHE HITS: {instruction_hits} ({round(instruction_hit_rate * 100, 2)}%)\n"
            f"CACHE AMAT: {round(total_hit_rate + (1 - total_hit_rate) * 100, 5)}\n"
        )

class Part5Driver(Part4Driver):
    def __init__(self) -> None:
        super().__init__()
        self.shared_cache = None
    
    def init_caches(self, associativity: int, ADDRESS_LEN: int) -> None:
        l1_cache_size, l2_cache_size = 1024, 16384
        l1_block_size, l2_block_size = 32, 128
        l1_num_sets = l1_cache_size // (l1_block_size * 2)
        l2_num_sets = l2_cache_size // (l2_block_size * associativity)
        try:
            self.instruction_cache = self._init_cache(l1_num_sets, 2, l1_block_size, ADDRESS_LEN)
            self.data_cache = self._init_cache(l1_num_sets, 2, l1_block_size, ADDRESS_LEN)
            self.shared_cache = self._init_cache(l2_num_sets, associativity, l2_block_size, ADDRESS_LEN)
        except WayAddError as e:
            error_msg = f'An error occurred during {associativity}-way cache initialization. \n"{e}"'
            error_msg += '\nMake sure that: cache_size // (block_size * associativity) > 0'
            sys.exit(error_msg)
        except (WayAllocateBlockError, UknownCachePolicy, MaskError) as e:
            sys.exit(f'An error occurred during {associativity}-way cache initialization.\n"{e}"')
      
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
                
        instruction_hit_rate = instruction_hits / instruction_accesses
        data_hit_rate = data_hits / data_accesses
        l2_hit_rate = l2_hits / l2_accesses
        total_hit_rate = (instruction_hits + data_hits) / (instruction_accesses + data_accesses)
        AMAT = 1 + (1-total_hit_rate) * (10 + (1-l2_hit_rate)*100)
        return (
            f"\n********* ASSOCIATIVITY LEVEL: {associativity}-way *********\n CACHE SUMMARY:\n"
            f"DATA CACHE HITS: {data_hits} ({round(data_hit_rate * 100, 2)}%)\n"
            f"INSTRUCTION CACHE HITS: {instruction_hits} ({round(instruction_hit_rate * 100, 2)}%)\n"
            f"L2 CACHE HITS: {l2_hits} ({round(l2_hit_rate * 100, 2)}%)\n"
            f"CACHE AMAT: {round(AMAT, 5)}\n"
        )