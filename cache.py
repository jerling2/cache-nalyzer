from dll import *


class BlockDNE(Exception):
    pass


class Block(DLLNode):    
    def __init__(self) -> None:
        super().__init__()
        self.valid = False
        self.tag = None

    def __str__(self) -> str:
        return f'(valid: {self.valid}, tag: {self.tag})'


class Way():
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

    def _add_empty_blocks(self, n: int):
        for set_id in range(n):
            self.lines[set_id] = Block()

    def _modify_block(self, set_id, tag_id):
        self.lines[set_id].tag = tag_id

    def _return_block(self, set_id) -> Block:
        return self.lines[set_id]


class Cache():
    def __init__(self) -> None:
        self.way_list = []
        self.set_dict = {}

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
    
    def proccess(self, set_id: int, tag_id: int):
        # TODO Step 1: split fields.
        is_hit = self.check_cache(set_id, tag_id)
        if is_hit:
            return True
        self.exec_policy(set_id, tag_id)
        return False

    def write_through(self, set_id, tag_id):
        victim = self.set_dict[set_id].get_victim()
        victim.tag = tag_id
        self.set_dict[set_id].promote(victim)

    def write_back(self, set_id, tag_id):
        pass

    def exec_policy(self, set_id, tag_id):
        return getattr(self, self.policy)(set_id, tag_id)


def main():
    cache = Cache()
    w1 = Way()
    w2 = Way()
    w1._add_empty_blocks(3)
    w2._add_empty_blocks(4)
    w1._modify_block(0, 1111)
    cache.add_way(w1)
    cache.add_way(w2)
    cache.connect_ways()
    cache.policy = "write_through"
    print(cache)

    
if __name__ == "__main__":
    main()
