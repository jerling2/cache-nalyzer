import argparse
import sys
import part_drivers
from graphs import create_graph_drivers, VARIABLES
from typing import List

class InvalidInputError(Exception):
    pass

class CustomHelpParser(argparse.ArgumentParser):
    def print_help(self):
        custom_help_message = (f"--input_file: Input file\n"
        f"--part_number: Part number\n"
        f"--domain_values: List of Domain values\n"
        f"--domain: Domain name\n"
        f"--units: Units\n"
        f"\nExample usage:\n"
        f"python3 main.py traces/cc.trace 2 --domain_values 1 2 4 8 16 32 --domain l1_associativity --units ways\n"
        f"OR default (associativity):\n"
        f"python3 main.py traces/cc.trace 5\n"
        f"\nPossible domain selections:\n")

        for key, value in VARIABLES.items():
            custom_help_message += f"{key}: {value}\n"
        
        print(custom_help_message)

def validate_input(input_file: str, part_number: str, domain: str, domain_units:str, domain_values: List[int]) -> None:
    # Input checking
    try:
        part_number = int(part_number)
    except:
        raise InvalidInputError("InvalidInputError: part_number should be a positive integer.")
    if part_number not in [2, 4, 5]:
        raise InvalidInputError("InvalidInputError: part_number should be 2, 4, or 5.")
    if not isinstance(input_file, str):
        raise InvalidInputError("InvalidInputError: input_file should be a string.")
    if domain not in VARIABLES:
        raise InvalidInputError("InvalidInputError: Please select a valid domain.")
    if not isinstance(domain_units, str):
        raise InvalidInputError("InvalidInputError: domain_units should be a string.")
    for var in domain_values:
        try:
            var = int(var)
        except:
            raise InvalidInputError("InvalidInputError: All values in the domain list must be integers")
        if var <= 0:
            raise InvalidInputError("InvalidInputError: All values in the domain list must be greater than 0.")
    return None

def main(input_file: str, part_number: str, domain: str, domain_units: str, domain_values: List[int]) -> None:

    # Input checking
    try:
        validate_input(input_file, part_number, domain, domain_units, domain_values)
    except InvalidInputError as e:
        sys.exit(e)

    part_number = int(part_number)
    ADDRESS_LEN = 32

    driver = getattr(part_drivers, f"Part{part_number}Driver")()
    output_file_path = "graphs/"
    AMAT_graph, Hitrate_graph = create_graph_drivers(part_number, output_file_path, domain, domain_units)

    for value in domain_values:
        # Process instructions
        driver.init_caches(domain, value, ADDRESS_LEN)
        output = driver.run(input_file, driver.associativity)
        print(output)
        # Generate graphs
        AMAT_graph.add_data(value, [driver.data["AMAT"]])
        hitrates = [driver.data["instruction_hit_rate"], driver.data["data_hit_rate"]]
        if part_number == 5: hitrates.append(driver.data["l2_hit_rate"])
        Hitrate_graph.add_data(value, hitrates)
        driver.clear()

    Hitrate_graph.generate_graph()
    AMAT_graph.generate_graph()
    return None


if __name__ == "__main__":
    parser = CustomHelpParser(description='Process input for cache simulation.')
    parser.add_argument('input_file', type=str, help='Input file')
    parser.add_argument('part_number', type=int, help='Part number')
    parser.add_argument('--domain_values', type=int, nargs='+', default=None, help='List of Domain values')
    parser.add_argument('--domain', type=str, default=None, help='Domain name')
    parser.add_argument('--units', type=str, default=None, help='Units')

    args = parser.parse_args()

    # If any of the optional arguments are provided, all must be provided
    if (args.domain_values is None) != (args.domain is None) or (args.domain is None) != (args.units is None):
        parser.error("All or none of domain_values, domain, and units must be provided")
    
    if args.part_number not in [2, 4, 5]:
        parser.error("Select a valid part number (2, 4, or 5).")

    # DEFAULT Domain is associativity
    if args.domain_values is None:
        args.domain_values = [1, 2, 4, 8, 16, 32] if args.part_number != 5 else [1, 4, 16, 32, 64, 128]
    if args.domain is None:
        args.domain = "l1_associativity" if args.part_number != 5 else "l2_associativity"
    if args.units is None:
        args.units = "ways"

    main(args.input_file, args.part_number, args.domain, args.units, args.domain_values)
