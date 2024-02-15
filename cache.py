import math
from typing import Tuple
from dll import *


class UknownCachePolicy(Exception):
    pass


class Block(DLLNode):
    """
    A Block contains data. A Block is the smallest component
    in a cache. We chose to make the Block class inherit from
    the DLLNode class. This way, a set of Blocks behaves as a
    Doubly Linked List (DLL). A DLL is a data structure
    especially useful for implementing the Last Recently Used
    (LRU) Algorithm. Having a set of Blocks behave like a DLL 
    makes it easy to pick a LRU victim.
    """
    def __init__(self) -> None:
        super().__init__()
        self.valid = 0
        self.tag = None

    def __str__(self) -> str:
        tag_id = None if not self.tag else hex(self.tag)
        return f'(valid: {self.valid}, tag: {tag_id})'


class Way():
    """
    A Way contains Blocks. Each set in the Way contains one 
    single block. As you can see, the Way class is a 
    glorified dictionary where the keys are the set-ids and
    the values are the Blocks. Conceptually, think of a Way
    as only a means of storing Blocks. Later, in the Cache
    class, you will see how the Cache connects the Ways
    together. In fact, the Cache class is able to do much of 
    the heavy lifting while barely envoking any special logic 
    of the individual Ways.
    """
    def __init__(self, num_sets: int = 0) -> None:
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


class Cache():
    """
    A Cache contains Ways. The Cache connects each Way set-by-set. It does this
    by merging all of the Way's dictionaries by key. The values associated with
    each set-id are added to a Doubly Linked List (DLL). Therefore, the keys are
    the set-ids, and the values are the DLL containing the blocks from the Ways.
    (Note: Description to be improved later).
    """
    def __init__(self) -> None:
        self.way_list = []
        self.set_dict = {}
        self.num_sets = 0
        self.set_mask = None
        self.tag_mask = None
        self.word_mask = None
        self.tag_bit_length = None
        self.set_bit_length = None
        self.word_bit_length = None

    def __str__(self) -> str:
        return self.display_cache_contents()

    def display_cache_contents(self, msg: str = "", set_id: int = 0) -> str:
        """ Very ugly code to make a very pretty graph <3 """
        CONTENT = 26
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
                new_line += ' ' * MARGIN + f"{str(block):<{CONTENT}}" + ' ' * MARGIN
            else:
                new_line += ' ' * MARGIN + ' ' * CONTENT + ' ' * MARGIN
        if done:
            return msg[:-1]
        msg += new_line + '\n'
        return self.display_cache_contents(msg, set_id + 1)

    def add_way(self, way: Way) -> None:
        """ Add ALL Ways before doing anything else! """
        self.way_list.append(way)
        self.num_sets = max(self.num_sets, len(way.lines))
        return None
    
    def connect_ways(self, set_id: int = 0):
        """ Call this method after ALL Ways are added. """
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

    def process(self, memory_address: int) -> bool:
        """ The Main Service of the Cache. """
        set_id, tag_id = self._extract_fields(memory_address)
        if self._is_hit(set_id, tag_id):
            return True
        self._exec_policy(set_id, tag_id)
        return False

    def calculate_masks(self, address_length: int, block_size: int):
        """ Call this method after ALL Ways are added. """
        self.word_bit_length = int(math.log2(block_size))
        self.set_bit_length = int(math.log2(self.num_sets)) 
        self.tag_bit_length = address_length - self.set_bit_length - self.word_bit_length
        self.tag_mask = self._create_bit_mask(address_length, self.tag_bit_length, 0)
        self.set_mask = self._create_bit_mask(address_length, self.set_bit_length, self.tag_bit_length)
        self.word_mask = None # don't really need this 

    @staticmethod
    def _create_bit_mask(address_length: int, mask_length: int, offset: int) -> int:
        mask = (1 << mask_length) - 1
        mask <<= address_length - mask_length - offset
        return mask

    def _extract_fields(self, memory_address: int) -> Tuple[int, int]:
        set_id = memory_address & self.set_mask 
        set_id >>= self.word_bit_length
        tag_id = memory_address & self.tag_mask
        tag_id >>= self.set_bit_length + self.word_bit_length
        return (set_id, tag_id)

    def _is_hit(self, set_id: int, tag_id: int) -> bool:
        cache_set = list(self.set_dict[set_id])
        for block in cache_set:
            if block.valid and block.tag == tag_id:
                return True
        return False 

    def select_policy(self, policy: str) -> Exception | None:
        """ Remember to select a policy :-) """
        if policy in ("wt", "write through"):
            self.policy = "_write_through"
        elif policy in ("wb", "write back"):
            self.policy = "_write_back"
        else:
            error_msg = "please select either 'write through', 'wt', "
            error_msg += "'write back', or 'wb' as the cache policy."
            raise UknownCachePolicy(error_msg)

    def _exec_policy(self, set_id: int, tag_id: int) -> None:
        return getattr(self, self.policy)(set_id, tag_id)

    def _write_through(self, set_id: int, tag_id: int) -> None:
        """ 
        Uses LRU to choose a victim. LRU is pretty much automatic 
        due to the DLL datastructure.
        """
        victim = self.set_dict[set_id].get_victim()
        victim.tag = tag_id
        victim.valid = 1
        self.set_dict[set_id].promote(victim)
        return None

    def _write_back(self, set_id: int, tag_id: int) -> None:
        pass


def test_cache():
    ADDRESS_LEN = 32
    BLOCK_SIZE = 4
    # In this implementation, Ways are allowed to have different number of sets.
    w0 = Way(num_sets=3)
    w1 = Way(num_sets=4) 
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

    print("\nNow Processing Random Memory Addresses. Results:")
    
    # Random Tests:
    cache.process(0xfffffffc)
    cache.process(0xfffffff4)
    cache.process(0xffffff54)
    cache.process(0xffffff44)
    print(cache)
    print("End.")

if __name__ == "__main__":
    test_cache()

