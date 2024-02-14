import math
from typing import Tuple
from dll import *


class BlockDNE(Exception):
    pass


class UknownCachePolicy(Exception):
    pass


class Block(DLLNode):    
    def __init__(self) -> None:
        super().__init__()
        self.valid = False
        self.tag = None

    def __str__(self) -> str:
        tag_id = None if not self.tag else hex(self.tag)
        return f'(valid: {self.valid}, tag: {tag_id})'


class Way():
    def __init__(self, num_sets: int) -> None:
        self.lines = {}
        self._add_empty_blocks(num_sets)

    def __str__(self) -> str:
        msg = "Way Contents:"
        msg += "\n"
        for set_id in self.lines:
            msg += str(set_id) + ":" + " "*4
            msg += str(self.lines[set_id])
            msg += "\n"
        return msg

    def _add_empty_blocks(self, n: int):
        for set_id in range(n):
            self.lines[set_id] = Block()

    def _modify_block(self, set_id, tag_id):
        self.lines[set_id].tag = tag_id
        self.lines[set_id].valid = True

    def _return_block(self, set_id) -> Block:
        return self.lines[set_id]


class Cache():
    def __init__(self) -> None:
        self.way_list = []
        self.set_dict = {}
        self.num_sets = 0
        self.tag_mask = None
        self.set_mask = None
        self.word_mask = None
    
    def calculate_masks(self, address_length: int, block_size: int):
        word_bit_length = int(math.log2(block_size))
        set_bit_length = int(math.log2(self.num_sets)) 
        tag_bit_length = address_length - set_bit_length - word_bit_length
        self.tag_mask = create_bit_mask(address_length, tag_bit_length, 0)
        self.set_mask = create_bit_mask(address_length, set_bit_length, tag_bit_length)
        self.word_mask = None # don't really need this 

    def __str__(self) -> str:
        return self.display_cache_contents()

    def display_cache_contents(self, msg="", set_id=0) -> str:
        CONTENT = 25
        MARGIN = 4
        done = True
        if msg == "":
            center = len(self.way_list) * CONTENT + len(self.way_list) * 2 * MARGIN
            msg += "-*" * (center//2) + '\n'
            msg += f"{'Cache Contents':^{center}}" + '\n'
            msg += "*-" * (center//2) + '\n'
            msg += f"{'set':<{MARGIN}}"
            way_header = [' ' * MARGIN + f"{'Way ' + str(i):^{CONTENT}}" for i in range(len(self.way_list))]
            msg += f"{' ' * MARGIN}".join(way_header) + '\n'
        new_line = f"{str(set_id) + ':':<{MARGIN}}"
        for way in self.way_list:
            block = way.lines.get(set_id, False)
            if block:
                done = False
                new_line += ' ' * MARGIN + f"{str(block):^{CONTENT}}" + ' ' * MARGIN
            else:
                new_line += ' ' * MARGIN + ' ' * CONTENT + ' ' * MARGIN
        if done:
            return msg[:-1]
        msg += new_line + '\n'
        return self.display_cache_contents(msg, set_id + 1)

    def add_way(self, way: Way):
        self.way_list.append(way)
        self.num_sets = max(self.num_sets, len(way.lines))
    
    def connect_ways(self, set_id: int = 0):
        done = True
        dll = DoublyLinkedList()
        for way in self.way_list:
            block = way.lines.get(set_id, False)
            if block:
                dll.append(block)
                done = False
        if done:
            return None
        self.set_dict[set_id] = dll
        return self.connect_ways(set_id + 1)

    def check_cache(self, set_id: int, tag_id: int):
        cache_set = list(self.set_dict[set_id])
        for block in cache_set:
            if block.valid and block.tag == tag_id:
                return True
        return False 
    
    def proccess(self, memory_address: int):
        # TODO: These masks do not work properly yet.
        set_id = memory_address & self.set_mask
        tag_id = memory_address & self.tag_mask
        is_hit = self.check_cache(set_id, tag_id)
        if is_hit:
            return True
        print(set_id, tag_id)
        # self.exec_policy(set_id, tag_id)
        return False

    def write_through(self, set_id, tag_id):
        victim = self.set_dict[set_id].get_victim()
        victim.tag = tag_id
        self.set_dict[set_id].promote(victim)

    def write_back(self, set_id, tag_id):
        pass

    def select_policy(self, policy):
        if policy in ("wt", "write through"):
            self.exec_policy = "write_through"
        elif policy in ("wb", "write back"):
            self.exec_policy = "write_back"
        else:
            error_msg = "please select either 'write through', 'wt', "
            error_msg += "'write back', or 'wb' as the cache policy."
            raise UknownCachePolicy(error_msg)

    def exec_policy(self, set_id, tag_id):
        return getattr(self, self.policy)(set_id, tag_id)


def create_bit_mask(address_length: int, mask_length: int, offset: int) -> int:
    # From Ryan.
    mask = (1 << mask_length) - 1
    mask <<= address_length - mask_length - offset
    return mask


def test_cache():
    ADDRESS_LEN = 32
    BLOCK_SIZE = 4
    # In this implementation, Ways are allowed to have different number of sets.
    w0 = Way(num_sets=3)
    w1 = Way(num_sets=4) 
    w0._modify_block(set_id=0, tag_id=0x111)  #< Force modify block in W0.
    cache = Cache()
    cache.add_way(w0)
    cache.add_way(w1)
    # Use Doubly Linked List to connect each Way's corresponding sets together.
    cache.connect_ways()
    cache.select_policy("write through")
    # Display Cache's Contents
    print(cache)
    # Display Cache's Masks
    print()
    print(f"{'Caclulating Masks':^{66}}")
    print(f"{'-'*17:^{66}}")
    print(f"Address Length: {ADDRESS_LEN}, Block Size: {BLOCK_SIZE}, Num Sets: {cache.num_sets}")
    cache.calculate_masks(ADDRESS_LEN, BLOCK_SIZE)
    print(f"Set Mask (Bin): {bin(cache.set_mask)}, Tag Mask (hex): {hex(cache.tag_mask)}, Word Mask: {cache.word_mask}")
    print("End.")
    
    # TEST:
    # cache.proccess(0xfffffff4)

if __name__ == "__main__":
    test_cache()

