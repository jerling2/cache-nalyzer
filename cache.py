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
        msg = "Cache Contents:"
        msg += "\n"
        set_id = 0
        while True:
            msg += str(set_id) + ":" + " " * 4
            escape = True
            for i in range(len(self.way_list)):
                block = self.way_list[i].lines.get(set_id, False)
                if block:
                    msg += f"W{i}:" + str(block) + " " * 4
                    escape = False
            msg += "\n"
            if escape:
                msg = msg[:-8]
                break
            set_id += 1
        return msg

    def add_way(self, way: Way):
        self.way_list.append(way)

    def connect_ways(self):
        set_id = 0
        while True:
            escape = True
            dll = DoublyLinkedList()
            dll.capacity = 0
            for way in self.way_list:
                block = way.lines.get(set_id, False)
                if block:
                    dll.capacity += 1
                    dll.append(block)
                    escape = False
            if escape:
                break
            self.set_dict[set_id] = dll
            set_id += 1


def main():
    cache = Cache()
    w1 = Way()
    w2 = Way()
    w1._add_empty_blocks(4)
    w2._add_empty_blocks(4)
    w1._modify_block(0, 1111)
    cache.add_way(w1)
    cache.add_way(w2)
    print(cache)
    cache.connect_ways()

    print("Before:")
    print(cache.set_dict[0])
    test_block = w1._return_block(0)
    cache.set_dict[0].promote(test_block)
    print("After:")
    print(cache.set_dict[0])

    


if __name__ == "__main__":
    main()
    
