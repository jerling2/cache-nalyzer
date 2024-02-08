"""
    Title: Cache
    Brief:
"""

class Block():
    """
    Description:
        The Block Class defines ...
    """
    def __init__(self, tag: int) -> None:
        self.tag = tag
        self.isEmpty = True


class Way():
    """
    Description:
        The Way Class defines ...

    Usuage: 
        ...

    Class Instance Variables:
        self.
    """
    def __init__(self, num_blocks: int, tag_offset: int) -> None:
        self.num_blocks = num_blocks
        self.block_dict = {}

    def initiate(self) -> None:
        tag_number = self.tag_offset
        for n in range(self.num_blocks):
            self.block_dict[tag_number]
            tag_number += 1
            tag_number %= self.num_blocks
        return None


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
        tag_offset = 0
        num_blocks = self.num_sets
        for k in range(self.associativity):
            way = Way(num_blocks, tag_offset)
            way.initiate()
            self.way_list[k] = Way(num_blocks)
            tag_offset += 1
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

