"""
    Title: Cache
    Brief:
"""

# NOTE: I should probably ininiate the ways and fill them with *empty* blocks. That seems more realistic.

class Block():
    """
    Description:
        The Block Class defines ...
    """
    def __init__(self, tag: int) -> None:
        self.tag = tag
        # NOTE: isEmpty starts as False because I'm creating blocks when data is written to cache.
        self.isEmpty = False


class Way():
    """
    Description:
        The Way Class defines ...

    Usuage: 
        ...

    Class Instance Variables:
        self.
    """
    def __init__(self, num_blocks: int) -> None:
        self.num_blocks = num_blocks
        self.block_dict = {}

    def set_block(self, set_bits: int, tag_bits: int) -> None:
        """
        Brief:
        """
        self.block_dict[set_bits] = Block(tag_bits)


class Cache():
    """
    Description:
        The Cache Class defines ...
    Usuage: 
        ...
    Class Instance Variables:
        self.
    """
    def __init__(self, num_sets: int, associativity: int, block_size: int) -> None:
        self.num_sets = num_sets
        self.associativity = associativity
        self.block_size = block_size
        self.way_list = None

    def create_ways(self) -> None:
        """
        Brief: Create k-ways depending on the cache's associativity.
               Each Way contains blocks equivalent to the number of sets.
        """
        num_blocks = self.num_sets
        for k in range(self.associativity):
            way = Way(num_blocks)
            self.way_list[k] = Way(num_blocks)
        return None
        
    def get_blocks_from_ways(self, set_bits: int) -> list[Block]:
        """
        Brief: 
        """
        block_list = []
        for way in self.way_list:
            block = way.get_block(set_bits)
            block_list.append(block)
        return block_list
    
    def get_block(self, tag_bits: int, set_bits: int) -> Block:
        """
        Brief: 
        """
        block_list = self.get_blocks_from_ways(set_bits)
        for block in block_list:
            if block.tag == tag_bits:
                return block

    def set_block(self, tag_bits: int, set_bits: int) -> None:
        """
        Brief: 
        """
        for way in self.way_list:
            if way.isBlockEmpty(set_bits):
                way.set_block(set_bits, tag_bits)


def main():
    cache = Cache(num_sets=10, associativity=2, block_size=32)


if __name__ == "__main__":
    main()
