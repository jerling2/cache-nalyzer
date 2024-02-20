import matplotlib.pyplot as plt
from typing import Tuple, List
import os

# =========== Variables =========== #
VARIABLES = {
    "l2_associativity" : ("L2 Associativity", "ways"),
    "l1_associativity" : ("L1 Associativity", "ways"),
    "l2_block_size" : ("L2 Block Size","bytes"),
    "l1_block_size" : ("L1 Block Size", "bytes"),
    "l2_cache_size" : ("L2 Cache Size", "bytes"), 
    "l1_cache_size" : ("L1 Cache Size", "bytes"), 
}

class Graph:
    def __init__(self, path: str) -> None:
        self.path = path
        self.domain = []
        self.range = []
        self.labels = []
    
    def add_domain(self, domain: Tuple[str]) -> None:
        self.domain_name, self.domain_units = domain[0], domain[1]
    
    def add_range(self, range: Tuple[str]) -> None:
        self.range_name, self.range_units = range[0], range[1]

    def add_label(self, label: str) -> None:
        self.labels.append(label)
        self.range.append([])

    def add_data(self, x: int, y: List[int]) -> None:
        self.domain.append(x)
        for i in range(len(self.labels)): 
            self.range[i].append(y[i])

    def generate_graph(self) -> None:
        plt.figure(figsize=(10, 6))
        for i in range(len(self.range)):
            plt.plot(self.domain, self.range[i], label=self.labels[i] if self.labels else None)
        plt.xlabel(f"{VARIABLES[self.domain_name][0]} ({self.domain_units})")
        plt.ylabel(f"{self.range_name} ({self.range_units})")
        plt.gca().set_xticks(self.domain)
        plt.title(f"{VARIABLES[self.domain_name][0]} against {self.range_name}")
        plt.legend()
        plt.savefig(f"{self.path}{self.domain_name}_vs_{self.range_name}".lower())
        plt.close()

def create_graph_drivers(part_number: int, outpath: str, variable: str, units: str) -> Tuple[Graph]:
    """
    Create graphs comparing the hitrate of caches and Average Memory Access Time over a domain variable
    """    
    # Create the output directory if it doesn't exist
    if not os.path.exists(outpath):
        os.makedirs(outpath)

    AMAT_graph = Graph(outpath)
    AMAT_graph.add_domain((variable, units))
    AMAT_graph.add_range(("Average Memory Access Time", "cycles"))
    AMAT_graph.add_label("AMAT")

    Hitrate_graph = Graph(outpath)
    Hitrate_graph.add_domain((variable, units))
    Hitrate_graph.add_range(("Hitrate", "%"))
    Hitrate_graph.add_label("Instruction Hit Rate")
    Hitrate_graph.add_label("Data Hit Rate")
    if part_number == 5: Hitrate_graph.add_label("L2 Hit Rate")

    return AMAT_graph, Hitrate_graph
