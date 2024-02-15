#
# Doubly Linked List Datastructure
#


class NotDLLNodeError(Exception):
    pass


class DuplicateNodeError(Exception):
    pass


class BrokenNodeError(Exception):
    pass


class DLLNode():
    def __init__(self, debug=None) -> None:
        self.next = None
        self.prev = None
        self.debug = debug

    def __str__(self) -> str:
        return self.debug


class DoublyLinkedList():
    def __init__(self) -> None:
        self.head = None
        self.tail = None
        self.length = 0
        self.seen = set()

    def __len__(self) -> int:
        return self.length

    def __str__(self) -> str:
        msg = "["
        for node in self.__iter__():
            msg += str(node) + ', '
        msg = msg[:-2] # Remove last 2 characters.
        msg += "]"
        return msg
    
    def _traverse_foward(self, node: DLLNode, array: list = None):
        """ Call with head """
        if array is None:
            array = []
        if node is None:
            return array
        array.append(node)
        return self._traverse_foward(node.prev, array)

    def _traverse_backward(self, node: DLLNode, array: list = None):
        if array is None:
            array = []
        """ Call with tail """
        if node is None:
            return array
        array.append(node)
        return self._traverse_backward(node.next, array)
    
    def append(self, node: DLLNode) -> None:
        self._check_DDLNode(node)
        self._check_if_seen(node)
        self.seen.add(node)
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

    def _transplant(self, node) -> Exception | None:
        if node == self.head:
            return None
        if node.next:
            node.next.prev = node.prev
        if node.prev:
            node.prev.next = node.next
        elif node == self.tail and node.next:
            node.next.prev = None
            self.tail = node.next
        else:
            raise BrokenNodeError('this node is contradictory')
        return None

    @staticmethod
    def _check_DDLNode(node) -> Exception | None:
        if not isinstance(node, DLLNode):
            raise NotDLLNodeError("was expecting a DDLNode")
        return None
    
    def _check_if_seen(self, node) -> Exception | None:
        if node in self.seen:
            raise DuplicateNodeError("dll cannot contain duplicate nodes")
        return None
