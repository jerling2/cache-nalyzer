import unittest
from dll import *
from cache import *

class TestBlock(unittest.TestCase):
    def test_init(self):
        block = Block()
        self.assertIsInstance(block, DLLNode)
        self.assertIsNone(block.next)
        self.assertIsNone(block.prev)
        self.assertIsNone(block.tag)
        self.assertEqual(block.valid, 0)



if __name__ == "__main__":
    unittest.main()