import unittest
from dll import *


class TestDLLNode(unittest.TestCase):
    def test_init(self):
        node = DLLNode()
        self.assertIsNone(node.next)
        self.assertIsNone(node.prev)


class TestDLL(unittest.TestCase):
    def test_init(self):
        dll = DoublyLinkedList()
        self.assertIsNone(dll.head)
        self.assertIsNone(dll.tail)
        self.assertEqual(dll.length, 0)

    def test_traverse_forward(self):
        dll = DoublyLinkedList()
        n1 = DLLNode()
        n2 = DLLNode()
        n3 = DLLNode()
        dll.append(n1)
        dll.append(n2)
        dll.append(n3)
        self.assertEqual(dll._traverse_foward(dll.head),  [n3, n2, n1])

    def test_traverse_backward(self):
        dll = DoublyLinkedList()
        n1 = DLLNode()
        n2 = DLLNode()
        n3 = DLLNode()
        dll.append(n1)
        dll.append(n2)
        dll.append(n3)
        self.assertEqual(dll._traverse_backward(dll.tail), [n1, n2, n3])

    def test_no_nodes(self):
        dll = DoublyLinkedList()
        self.assertEqual(len(dll), 0)
        self.assertIsNone(dll.get_victim())
        with self.assertRaises(TypeError):
            dll.promote() # promote nothing!

    def test_one_node(self):
        dll = DoublyLinkedList()
        n1 = DLLNode()
        dll.append(n1)
        self.assertEqual(dll._traverse_foward(dll.head),  [n1])
        self.assertEqual(dll._traverse_backward(dll.tail), [n1])
        dll.promote(n1)
        self.assertEqual(dll._traverse_foward(dll.head),  [n1])
        self.assertEqual(dll._traverse_backward(dll.tail), [n1])

    def test_two_nodes(self):
        dll = DoublyLinkedList()
        n1 = DLLNode()
        n2 = DLLNode()
        dll.append(n1)
        dll.append(n2)
        self.assertEqual(dll._traverse_foward(dll.head),  [n2, n1])
        self.assertEqual(dll._traverse_backward(dll.tail), [n1, n2])
        dll.promote(n1)
        self.assertEqual(dll._traverse_foward(dll.head),  [n1, n2])
        self.assertEqual(dll._traverse_backward(dll.tail), [n2, n1])

    def test_promote(self):
        dll = DoublyLinkedList()
        n1 = DLLNode()
        n2 = DLLNode()
        n3 = DLLNode()
        n4 = DLLNode()
        n5 = DLLNode()
        dll.append(n1)
        dll.append(n2)
        dll.append(n3)
        dll.append(n4)
        dll.append(n5)
        # Promote head (list should be unchanged).
        dll.promote(n5)
        self.assertEqual(dll._traverse_foward(dll.head),  [n5, n4, n3, n2, n1])
        self.assertEqual(dll._traverse_backward(dll.tail), [n1, n2, n3, n4, n5])
        # Promote tail.
        dll.promote(n1)
        self.assertEqual(dll._traverse_foward(dll.head),  [n1, n5, n4, n3, n2])
        self.assertEqual(dll._traverse_backward(dll.tail), [n2, n3, n4, n5, n1])
        # Promote previous from head.
        dll.promote(n5)
        self.assertEqual(dll._traverse_foward(dll.head),  [n5, n1, n4, n3, n2])
        self.assertEqual(dll._traverse_backward(dll.tail), [n2, n3, n4, n1, n5])
        # Promote next to tail.
        dll.promote(n3)
        self.assertEqual(dll._traverse_foward(dll.head),  [n3, n5, n1, n4, n2])
        self.assertEqual(dll._traverse_backward(dll.tail), [n2, n4, n1, n5, n3])
        # Promote center.
        dll.promote(n1)
        self.assertEqual(dll._traverse_foward(dll.head),  [n1, n3, n5, n4, n2])
        self.assertEqual(dll._traverse_backward(dll.tail), [n2, n4, n5, n3, n1])

    def test_append_duplicate(self):
        dll = DoublyLinkedList()
        n1 = DLLNode()
        dll.append(n1)
        with self.assertRaises(DuplicateNodeError):
            dll.append(n1)


if __name__ == "__main__":
    unittest.main()