import sys
from cache import Cache

def main(inputFile: str, cacheSize: int, associativity: int, blockSize: int) -> None:

    # Input checking
    if not isinstance(inputFile, str):
        print("Error: inputFile should be a string.")
        return
    if not isinstance(cacheSize, int) or cacheSize <= 0:
        print("Error: cacheSize should be a positive integer.")
        return
    if not isinstance(associativity, int) or associativity <= 0:
        print("Error: associativity should be a positive integer.")
        return
    if not isinstance(blockSize, int) or blockSize <= 0:
        print("Error: blockSize should be a positive integer.")
        return

    numSets = cacheSize / (blockSize * associativity)
    cache = Cache(numSets, associativity, blockSize)

    with open(inputFile, 'r') as f:
        line = f.readline()
        while line:
            lineValues = line.strip().split(" ")
            instructionType = int(lineValues[0])
            memoryAddress = hex(int(lineValues[1], 16))
            print(memoryAddress)
            Cache.executeInstruction(instructionType, memoryAddress)
            line = f.readline()


if __name__ == "__main__":

    if len(sys.argv) != 5 or len(sys.argv) == 3 and sys.argv[2] == "help":
        print("Usage: python3 main.py <inputFile> <cacheSize> <associativity> <blockSize>")
        print("Example: python3 main.py inputFile.txt 1024 4 64")
        sys.exit(1)

    inputFile = sys.argv[1]
    cacheSize = int(sys.argv[2])
    associativity = int(sys.argv[3])
    blockSize = int(sys.argv[4])

    main(inputFile, cacheSize, associativity, blockSize)
