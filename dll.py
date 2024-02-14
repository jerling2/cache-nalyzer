#
# Doubly Linked List Datastructure
#

class NotDLLNodeError(Exception):
    pass


class DLLNode():
    def __init__(self) -> None:
        self.next = None
        self.prev = None
    
    def __str__(self) -> str:
        return str(self)


class DoublyLinkedList():
    def __init__(self) -> None:
        self.head = None
        self.tail = None
        self.length = 0

    def __len__(self) -> int:
        return self.length

    def __str__(self) -> str:
        msg = "["
        for node in self.__iter__():
            msg += str(node) + ', '
        msg = msg[:-2] # Remove last 2 characters.
        msg += "]"
        return msg
    
    def append(self, node: DLLNode) -> None:
        self._check_DDLNode(node)
        if not self.length:
            self.head = node
            self.tail = node
            self.length += 1 
            return None
        self._make_head(node)
        self.length += 1
        return None
        
    def promote(self, node: DLLNode) -> None:
        self._check_DDLNode(node)
        self._transplant(node)
        self._make_head(node)

    def get_victim(self) -> DLLNode:
        return self.tail

    def __iter__(self) -> iter:
        array = []
        node = self.head
        while node is not None:
            array.append(node)
            node = node.prev
        return iter(array)

    def _make_head(self, node: DLLNode):
        if node != self.head:
            node.next = None
            node.prev = self.head
            self.head.next = node
            self.head = node
        return None

    def _transplant(self, node) -> None:
        if node.next:
            node.next.prev = node.prev
        if node.prev:
            node.prev.next = node.next
        elif node.next:
            node.next.prev = node.prev
            self.tail = node.next
        return None

    @staticmethod
    def _check_DDLNode(node) -> Exception | None:
        if not isinstance(node, DLLNode):
            raise NotDLLNodeError("was expecting a DDLNode")
        return None
    

def test_dll():
    print('Hello from DLL.py')
    
    
if __name__ == "__main__":
    test_dll()