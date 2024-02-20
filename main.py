import sys
import part_drivers
from graphs import Graph, create_graph_drivers

class InvalidInputError(Exception):
    pass

def validate_input(input_file: str, part_number: str) -> None:
    # Input checking
    try:
        part_number = int(part_number)
    except:
        raise InvalidInputError("InvalidInputError: part_number should be a positive integer.")
    if part_number not in [2, 4, 5]:
        raise InvalidInputError("InvalidInputError: part_number should be 2, 4, or 5.")
    if not isinstance(input_file, str):
        raise InvalidInputError("InvalidInputError: input_file should be a string.")
    return None

def main(input_file: str, part_number: str) -> None:

    # Input checking
    try:
        validate_input(input_file, part_number)
    except InvalidInputError as e:
        sys.exit(e)

    part_number = int(part_number)
    ADDRESS_LEN = 32
    associativity_levels = [1, 2, 4, 8, 16, 32] if part_number != 5 else [1, 4, 16, 32, 64, 128]
    driver = getattr(part_drivers, f"Part{part_number}Driver")()
    output_file_path = "graphs/"
    AMAT_graph, Hitrate_graph = create_graph_drivers(part_number, output_file_path)

    for associativity in associativity_levels:
        # Process instructions
        driver.init_caches(associativity, ADDRESS_LEN)
        output = driver.run(input_file, associativity)
        print(output)
        # Generate graphs
        AMAT_graph.add_data(associativity, [driver.data["AMAT"]])
        hitrates = [driver.data["instruction_hit_rate"], driver.data["data_hit_rate"]]
        if part_number == 5: hitrates.append(driver.data["l2_hit_rate"])
        Hitrate_graph.add_data(associativity, hitrates)
        driver.clear()

    Hitrate_graph.generate_graph()
    AMAT_graph.generate_graph()
    return None

if __name__ == "__main__":
    if len(sys.argv) != 3 or len(sys.argv) == 3 and sys.argv[2] == "help":
        print("Usage: python3 main.py <input_file> <part_number>")
        print("Example: python3 main.py traces/cc.trace 2")
        sys.exit(1)

    input_file = sys.argv[1]
    part_number = sys.argv[2]

    main(input_file, part_number)
