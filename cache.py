import math
from typing import Tuple
from dll import *


class UknownCachePolicy(Exception):
    pass


class WayAllocateBlockError(Exception):
    pass


class WayAddError(Exception):
    pass


class MaskError(Exception):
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
        self.dirty = 0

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
    def __init__(self) -> None:
        self.lines = {}

    def __str__(self) -> str:
        msg = "Way Contents:"
        msg += "\n"
        for set_id in self.lines:
            msg += str(set_id) + ":" + " "*4
            msg += str(self.lines[set_id])
            msg += "\n"
        return msg

    def allocate_empty_blocks(self, n: int):
        if len(self.lines) != 0:
            error_msg = "WayAllocateBlockError: "
            error_msg += "cannot allocate more blocks "
            error_msg += "after already allocating blocks"
            raise WayAllocateBlockError(error_msg)
        if n < 0:
            raise WayAllocateBlockError("cannot add negative empty blocks")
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
        if len(way.lines) == 0:
            error_msg = "WayAddError: "
            error_msg += "cannot add a 'zero block' Way to the cache"
            raise WayAddError(error_msg)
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

    def process(self, memory_address: int, instruction_type: int = None) -> bool:
        """ The Main Service of the Cache. """
        set_id, tag_id = self._extract_fields(memory_address)
        return self._exec_policy(set_id, tag_id, instruction_type)

    def calculate_masks(self, address_length: int, block_size: int):
        """ Call this method after ALL Ways are added. """
        if not (block_size or self.num_sets):
            raise MaskError('MaskError: block_size or num_sets cannot be zero')
        self.word_bit_length = int(math.ceil(math.log2(block_size)))
        self.set_bit_length = int(math.ceil(math.log2(self.num_sets)))
        self.tag_bit_length = address_length - self.set_bit_length - self.word_bit_length
        self.tag_mask = self._create_bit_mask(address_length, self.tag_bit_length, 0)
        self.set_mask = self._create_bit_mask(address_length, self.set_bit_length, self.tag_bit_length)
        self.word_mask = None # don't really need this 

    @staticmethod
    def _create_bit_mask(address_length: int, mask_length: int, offset: int) -> int:
        """
        1. Create a binary number of all 1s with length of mask_length.
        2. Add (address_length - mask_length - offset) # of 0s to right side.
        """
        mask = (1 << mask_length) - 1
        mask <<= address_length - mask_length - offset 
        return mask

    def _extract_fields(self, memory_address: int) -> Tuple[int, int]:
        set_id = memory_address & self.set_mask 
        set_id >>= self.word_bit_length
        set_id %= self.num_sets  #< incase num_set is not a power of 2.
        tag_id = memory_address & self.tag_mask
        tag_id >>= self.set_bit_length + self.word_bit_length
        return (set_id, tag_id)

    def _is_hit(self, set_id: int, tag_id: int) -> bool:
        the_set = list(self.set_dict[set_id])
        for block in the_set:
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
            error_msg = "UknownCachePolicyError: "
            error_msg += "please select either 'write through', 'wt', "
            error_msg += "'write back', or 'wb' as the cache policy."
            raise UknownCachePolicy(error_msg)

    def _exec_policy(self, set_id: int, tag_id: int, instruction_type: int = None) -> None:
        return getattr(self, self.policy)(set_id, tag_id, instruction_type)

    def _write_through(self, set_id: int, tag_id: int, instruction_type: int = None) -> bool:
        """ 
        Case 1 - Cache hit:
            return cache hit
        Case 2 - Cache miss:
            modify victim and return cache miss.
        """
        HIT, MISS = True, False  #< Pseudonames
        if self._is_hit(set_id, tag_id):
            return HIT if instruction_type == 0 else MISS # all writes are considered misses
        victim = self.set_dict[set_id].get_victim()
        victim.tag = tag_id
        victim.valid = 1
        self.set_dict[set_id].promote(victim)
        return MISS

    def _write_back(self, set_id: int, tag_id: int, instruction_type: int) -> bool:
        """ 
        Case 1 - Cache hit and instruction type = data write:
            mark block as dirty and return cache hit
        Case 2 - Cache hit and instruction type != data write:
            do not modify block dirtiness and return cache hit
        -*-*-
        Cases 3 and 4 modifies the victim block by 
        changing its tag, valid bit and priority.
        -*-*-
        Case 3 - No cache hit and instruction type = data write and block is clean:
            mark block as dirty and return cache hit
        Case 4 - No cache hit and instruction type != data write:
            mark block as clean and return cache miss
        """
        HIT, MISS, DATA_WRITE = True, False, 1  #< Pseudonames
        is_hit = self._is_hit(set_id, tag_id)
        if is_hit and instruction_type == DATA_WRITE:
            block = self.set_dict[set_id]
            block.dirty = 1
            return HIT
        elif is_hit and instruction_type != DATA_WRITE:
            return HIT
        victim = self.set_dict[set_id].get_victim()
        victim.tag = tag_id
        victim.valid = 1
        self.set_dict[set_id].promote(victim)
        if instruction_type == DATA_WRITE and not victim.dirty:
            victim.dirty = 1
            return HIT 
        if instruction_type != DATA_WRITE:
            victim.dirty = 0
        return MISS


class WriteThroughCache(Cache):

    def __init__(self) -> None:
        super().__init__()
        self.select_policy("wt")
        

class WriteBackCache(Cache):

    def __init__(self) -> None:
        super().__init__()
        self.select_policy("wb")
    