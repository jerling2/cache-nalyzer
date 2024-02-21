import unittest
from cache import *


class TestBlock(unittest.TestCase):
    def test_init(self):
        block = Block()
        self.assertIsInstance(block, DLLNode)
        self.assertIsNone(block.tag)
        self.assertEqual(block.valid, 0)


class TestWay(unittest.TestCase):
    def test_init(self):
        way = Way()
        self.assertEqual(way.lines, {})
        
    def test_adding_blocks(self):
        way = Way()
        way.allocate_empty_blocks(0)
        self.assertEqual(len(way.lines), 0)
        keys = [key for key in way.lines]
        self.assertEqual(keys, [])
        way.allocate_empty_blocks(5)
        self.assertEqual(len(way.lines), 5)
        keys = [key for key in way.lines]
        self.assertEqual(keys, [0, 1, 2, 3, 4])
        with self.assertRaises(WayAllocateBlockError):
            # Cannot allocate more blocks after already allocating blocks.
            way.allocate_empty_blocks(3)

    def test_negative_block_error(self):
        way = Way()
        with self.assertRaises(WayAllocateBlockError):
            way.allocate_empty_blocks(-1)


class TestCache(unittest.TestCase):
    def test_init(self):
        cache = Cache()
        self.assertEqual(cache.way_list, [])
        self.assertEqual(cache.set_dict, {})
        self.assertEqual(cache.num_sets, 0)
        self.assertIsNone(cache.set_mask)
        self.assertIsNone(cache.tag_mask)
        self.assertIsNone(cache.word_mask)
        self.assertIsNone(cache.tag_bit_length)
        self.assertIsNone(cache.set_bit_length)
        self.assertIsNone(cache.word_bit_length)

    def test_add_way(self):
        w1 = Way()
        w2 = Way()
        w1.allocate_empty_blocks(5)
        w2.allocate_empty_blocks(3)
        cache = Cache()
        cache.add_way(w1)
        cache.add_way(w2)
        self.assertEqual(cache.way_list, [w1, w2])
        self.assertEqual(cache.num_sets, 5)

    def test_connect_ways(self):
        w1 = Way()
        w2 = Way()
        w3 = Way()
        w1.allocate_empty_blocks(1)
        w2.allocate_empty_blocks(2)
        w3.allocate_empty_blocks(3)
        cache = Cache()
        cache.add_way(w1)
        cache.add_way(w2)
        cache.add_way(w3)
        cache.connect_ways()
        self.assertEqual(len(cache.set_dict), 3)
        keys = [key for key in cache.set_dict]
        self.assertEqual(keys, [0, 1, 2])
        self.assertEqual(len(cache.set_dict[0]), 3)
        self.assertEqual(len(cache.set_dict[1]), 2)
        self.assertEqual(len(cache.set_dict[2]), 1)

    def test_calculate_masks(self):
        ADDRESS_LEN = 32
        BLOCK_SIZE = 4
        w1 = Way()
        w2 = Way()
        w1.allocate_empty_blocks(8)
        w2.allocate_empty_blocks(4)
        cache = Cache()
        cache.add_way(w1)
        cache.add_way(w2)
        cache.calculate_masks(ADDRESS_LEN, BLOCK_SIZE)
        self.assertEqual(cache.tag_mask, 0xFFFFFFE0)
        self.assertEqual(cache.set_mask, 0b11100)

    def test_caculate_masks_odd(self):
        ADDRESS_LEN = 32
        BLOCK_SIZE = 4
        w1 = Way()
        w1.allocate_empty_blocks(20)
        cache = Cache()
        cache.add_way(w1)
        cache.calculate_masks(ADDRESS_LEN, BLOCK_SIZE)
        self.assertEqual(cache.tag_mask, 0xFFFFFF80)
        self.assertEqual(cache.set_mask, 0b1111100)

    def test_valid_select_policy(self):
        cache = Cache()
        cache.select_policy('wb')
        
    def test_invalid_select_policy(self):
        cache = Cache()
        with self.assertRaises(UknownCachePolicy):
            cache.select_policy('go fast')

class TestWriteThroughCace(unittest.TestCase):

    def test_init(self):
        wt_cache = WriteThroughCache()
        self.assertEqual(wt_cache.policy, "_write_through")

    def test_write_through(self):
        ADDRESS_LEN = 32
        BLOCK_SIZE = 4
        w0 = Way()
        w1 = Way()
        w0.allocate_empty_blocks(3) 
        w1.allocate_empty_blocks(4)
        wt_cache = WriteThroughCache()
        wt_cache.add_way(w0)
        wt_cache.add_way(w1)
        wt_cache.connect_ways()
        wt_cache.calculate_masks(ADDRESS_LEN, BLOCK_SIZE)
        
        # NOTE: w0 is initially the head of the DLL since it the first to be added to the wt_cache.
        # Tag Length: 28 , Set Length: 2 , Word Length: 2

        # Tag (hex): FFFFFFF, Set (bin): 11, Word (bin): 00
        hit = wt_cache.process(0xfffffffc, 0)
        
        # Block: (Way 1, Set 3)
        self.assertEqual(wt_cache.way_list[1].lines[3].tag, 0xfffffff)
        self.assertFalse(hit)

        # Tag (hex): FFFFFFF, Set (bin): 11, Word (bin): 00
        hit = wt_cache.process(0xfffffffc, 0)
        
        # Block: (Way 1, Set 3) - Hit!
        self.assertEqual(wt_cache.way_list[1].lines[3].tag, 0xfffffff)
        self.assertTrue(hit)

        # Tag (hex): FFFFFFF, Set (bin): 01, Word (bin): 00 
        hit =  wt_cache.process(0xfffffff4, 0)

        # Block: (Way 0, Set 1)
        self.assertEqual(wt_cache.way_list[0].lines[1].tag, 0xfffffff)
        self.assertFalse(hit)

        # Tag (hex): FFFFFF5, Set (bin): 01, Word (bin): 00
        hit = wt_cache.process(0xffffff54, 0)
        
        # Block: (Way 1, Set 1)
        self.assertEqual(wt_cache.way_list[1].lines[1].tag, 0xffffff5)
        self.assertFalse(hit)
        
        # Tag (hex): FFFFFF4, Set (bin): 01, Word (bin): 00
        hit = wt_cache.process(0xffffff44, 0)
        
        # Block: (Way 0, Set 1) - LRU replacement policy!
        self.assertEqual(wt_cache.way_list[0].lines[1].tag, 0xffffff4)
        self.assertFalse(hit)

        # Tag (hex): FFFFFF4, Set (bin): 01, Word (bin): 00
        hit = wt_cache.process(0xffffff44, 0)
        
        # Block: (Way 0, Set 1) - Hit!
        self.assertEqual(wt_cache.way_list[0].lines[1].tag, 0xffffff4)
        self.assertTrue(hit)

    def test_write_through_odd(self):
        ADDRESS_LEN = 32
        BLOCK_SIZE = 2
        w0 = Way()
        w1 = Way()
        w0.allocate_empty_blocks(3) 
        w1.allocate_empty_blocks(5) #< not a power of 2!
        wt_cache = WriteThroughCache()
        wt_cache.add_way(w0)
        wt_cache.add_way(w1)
        wt_cache.connect_ways()
        wt_cache.calculate_masks(ADDRESS_LEN, BLOCK_SIZE)
        
        # NOTE: w0 is initially the head of the DLL since it the first to be added to the wt_cache.
        # Tag Length: 28 , Set Length: 3 , Word Length: 1

        # Tag (hex): FFFFFFF, Set (bin): 000, Word (bin): 0
        hit = wt_cache.process(0xfffffff0, 0)
        
        # Block: (Way 0, Set 0)
        self.assertEqual(wt_cache.way_list[0].lines[0].tag, 0xfffffff)
        self.assertFalse(hit)
        
        # Tag (hex): FFFFFFF, Set (bin): 000, Word (bin): 0
        hit = wt_cache.process(0xfffffff0, 0)
        
        # Block: (Way 0, Set 0) - Hit!
        self.assertEqual(wt_cache.way_list[0].lines[0].tag, 0xfffffff)
        self.assertTrue(hit)

        # Tag (hex): FFFFFF1, Set (bin): 000, Word (bin): 0
        hit = wt_cache.process(0xffffff10, 0)
        
        # Block: (Way 1, Set 0)
        self.assertEqual(wt_cache.way_list[1].lines[0].tag, 0xffffff1)
        self.assertFalse(hit)

        # Tag (hex): FFFFFF2, Set (bin): 000, Word (bin): 0
        hit = wt_cache.process(0xffffff20, 0)
        
        # Block: (Way 0, Set 0) - LRU replacement policy!
        self.assertEqual(wt_cache.way_list[0].lines[0].tag, 0xffffff2)
        self.assertFalse(hit)

        # Tag (hex): FFFFFFF, Set (bin): 100, Word (bin): 0
        hit = wt_cache.process(0xfffffff8, 0)

        # Block: (Way 1, Set 5)
        self.assertEqual(wt_cache.way_list[1].lines[4].tag, 0xfffffff)
        self.assertFalse(hit)

        # Tag (hex): FFFFFF1, Set (bin): 100, Word (bin): 0
        hit = wt_cache.process(0xffffff18, 0)

        # Block: (Way 1, Set 5) - LRU replacement policy!
        self.assertEqual(wt_cache.way_list[1].lines[4].tag, 0xffffff1)
        self.assertFalse(hit)

        # Tag (hex): FFFFFF1, Set (bin): 100, Word (bin): 0
        hit = wt_cache.process(0xffffff18, 0)

        # Block: (Way 1, Set 5) - Hit!
        self.assertEqual(wt_cache.way_list[1].lines[4].tag, 0xffffff1)
        self.assertTrue(hit)     

        # Tag (hex): FFFFFFF, Set (bin): 111, Word (bin): 0
        hit = wt_cache.process(0xfffffffe, 0)

        # Block: (Way 0, Set 2) - Notice the set = 7 mod 5 = 2.
        self.assertEqual(wt_cache.way_list[0].lines[2].tag, 0xfffffff)
        self.assertFalse(hit)

        # Tag (hex): FFFFFFF, Set (bin): 111, Word (bin): 0
        hit = wt_cache.process(0xfffffffe, 0)

        # Block: (Way 0, Set 2) - Hit!
        self.assertEqual(wt_cache.way_list[0].lines[2].tag, 0xfffffff)
        self.assertTrue(hit)


class TestWriteBackCache(unittest.TestCase):

    def test_init(self):
        wb_cache = WriteBackCache()
        self.assertEqual(wb_cache.policy, "_write_back")
    
    def test_processing(self):
        ADDRESS_LEN = 32
        BLOCK_SIZE = 4
        w0 = Way()
        w1 = Way()
        w0.allocate_empty_blocks(4) 
        w1.allocate_empty_blocks(4)
        wb_cache = WriteBackCache()
        wb_cache.add_way(w0)
        wb_cache.add_way(w1)
        wb_cache.connect_ways()
        wb_cache.calculate_masks(ADDRESS_LEN, BLOCK_SIZE)

        # Tag (hex): FFFFFFF, Set (bin): 000, Word (bin): 0
        hit = wb_cache.process(0xfffffff0, 1)
        
        # Block: (Way 0, Set 0)
        self.assertEqual(wb_cache.way_list[0].lines[0].tag, 0xfffffff)
        self.assertEqual(wb_cache.way_list[0].lines[0].dirty, 1) # First write => dirty
        self.assertTrue(hit) # Non-dirty write misses are true (see Part 4)

        # Tag (hex): FFFFFF0, Set (bin): 000, Word (bin): 0
        hit = wb_cache.process(0xffffff00, 1)
    
        # Block: (Way 1, Set 0) - Hit (non-dirty write)
        self.assertEqual(wb_cache.way_list[1].lines[0].tag, 0xffffff0)
        self.assertTrue(hit)

        # Tag (hex): FFFFFF1, Set (bin): 000, Word (bin): 0
        hit = wb_cache.process(0xffffff10, 1)
    
        # Block: (Way 0, Set 0) - Miss (dirty write)
        self.assertEqual(wb_cache.way_list[0].lines[0].tag, 0xffffff1)
        self.assertNotEqual(wb_cache.way_list[0].lines[0].tag, 0xfffffff)
        self.assertEqual(wb_cache.way_list[0].lines[0].dirty, 1)
        self.assertFalse(hit)

        # Tag (hex): FFFFFF1, Set (bin): 000, Word (bin): 0
        hit = wb_cache.process(0xffffff10, 0)

        # Block: (Way 0, Set 0) - Hit (read)
        self.assertTrue(hit)

        # Tag (hex): FFFFFF2, Set (bin): 000, Word (bin): 0
        hit = wb_cache.process(0xffffff20, 0)

        # Block: (Way 0, Set 0) - Miss (dirty read)
        self.assertEqual(wb_cache.way_list[1].lines[0].tag, 0xffffff2)
        self.assertEqual(wb_cache.way_list[1].lines[0].dirty, 0)
        self.assertFalse(hit)

if __name__ == "__main__":
    unittest.main()