import unittest

class test_part_1(unittest.TestCase):

    def test_read(self):
        with open('./traces/cc.trace', 'r') as f:
            line = f.readline()
            counter = 0
            while line:
                counter += 1
                line_values = line.strip().split(" ")
                instruction_type = int(line_values[0])
                memory_address = int(line_values[1], 16)
                if counter == 765090:
                    print(instruction_type, hex(memory_address))
                    break
                line = f.readline()

if __name__ == "__main__":
    unittest.main()