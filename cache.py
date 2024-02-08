"""
    Title: Cache
    Brief:
"""
import time


class BlockDNE(Exception):
    pass


class Block():
    """
    Description:
        The Block Class defines ...
    """
    def __init__(self) -> None:
        self.tag = None
        self.has_value = False
        self.time = None

    def __str__(self) -> str:
        tag_msg = self.tag if self.tag else '---'
        val_msg = 'True' if self.has_value else '---'
        time_msg = self.time if self.time else '---'
        msg = f"{tag_msg:<{7}}"
        msg += f"{val_msg:^{3}}"
        msg += f"{val_msg:>{7}}"
        return msg
    

class Way():
    """
    Description:
        The Way Class defines ...

    Usuage: 
        ...

    Class Instance Variables:
        self.
    """
    def __init__(self, num_sets: int) -> None:
        self.num_sets = num_sets
        self.block_dict = {}
        self.victim = None

    def __str__(self) -> None:
        msg_width = 30
        l_align = 5
        r_align = msg_width - l_align
        msg = f"{'Way':^{msg_width}}" + '\n'
        msg += '-'*msg_width + '\n'
        msg += f"{'Set:':<{l_align}}"
        tag_val_time_msg = f"{'tag:':<{6}}"
        tag_val_time_msg += f"{'val:':^{6}}"
        tag_val_time_msg += f"{'time:':>{6}}"
        msg += f"{tag_val_time_msg:>{r_align}}"
        msg += '\n'
        for set_bits in self.block_dict:
            block = self.block_dict[set_bits]
            msg += f"{' ' + str(set_bits):<{l_align}}"
            msg += f"{str(block):>{r_align}}"
            msg += '\n'
        return msg

    def fill_with_empty_blocks(self) -> None:
        # Remember: KeyValue=set_bits aka num_blocks.
        for n in range(self.num_sets):
            self.block_dict[n] = Block()

    def get_block(self, set_bits: int) -> Block:
        return self.block_dict[set_bits]

    def write_block(self, set_bits: int, tag_bits: int) -> None:
        """
        Brief:
        """
        block = self.get_block(set_bits)
        block.tag = tag_bits
        block.isEmpty = False
        block.time = time.time()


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
        self.way_list = []

    def create_ways(self) -> None:
        """
        Brief: Create k-ways depending on the cache's associativity.
               Each Way contains blocks equivalent to the number of sets.
        """
        for _ in range(self.associativity):
            way = Way(self.num_sets)
            way.fill_with_empty_blocks()
            print(way)
            self.way_list.append(way)
        return None
        
    def get_line(self, set_bits: int) -> list[Block]:
        """
        Brief: Using set_bits, get k-blocks from k-ways
        """
        block_list = []
        for way in self.way_list:
            block = way.get_block(set_bits)
            block_list.append(block)
        return block_list

    def get_block(self, tag_bits: int, cache_line: list[Block]) -> Block:
        """
        Brief: with a blocks loaded into the block_list, select the right block.
        """
        for block in cache_line:
            if tag_bits == block.tag:
                return block
        raise BlockDNE("Expected to find a block here.")


def main():
    print("running main ...")
    cache = Cache(num_sets=5, associativity=2, block_size=32)
    cache.create_ways()
    print("done.")

if __name__ == "__main__":
    main()
    
