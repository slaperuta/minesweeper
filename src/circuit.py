import csv
from enum import Enum
import json
import sys
from consistency import print_consistency_results
import minesweeper as ms
from graph import DFS, Graph

VERBOSE = False

MAX_SOURCE_COUNT = 8

class CircuitMinesweeper(ms.Minesweeper):
    def __init__(self):
        super().__init__()
        self.sources = []
    # def check_consistency(self):

    #     n = len(self.sources)

    #     print(f"Sources: {self.sources}")

    #     assert n <= MAX_SOURCE_COUNT, "Too many sources to calculate consistency. Complexity scales with 2 ** sources"
    #     assert n > 0, "No sources in this circuit"

    #     for mask in range(1 << n):
    #         signal_1 = {self.sources[i] for i in range(n) if (mask >> i) & 1}
    #         signal_0 = {self.sources[i] for i in range(n) if not ((mask >> i) & 1)}

    #         for (complement, signal) in signal_1:
    #             signal.val = ms.CellType.ONE
    #             complement.val = ms.CellType.HIDDEN

    #         for (complement, signal) in signal_0:
    #             signal.val = ms.CellType.HIDDEN
    #             complement.val = ms.CellType.FOUR

    #         if VERBOSE:
    #             print(f"Searching with mask: {mask:08b}\nsignal_1: {signal_1}\nsignal_0: {signal_0}\n")
        
    #         cons = super().check_consistency()

    #         if VERBOSE:
    #             print(f"{cons}\n\n")
                      
    #         if cons["consistent"] == True:
    #             return cons

    #     return cons

class CircuitNode(Enum):
    ONE = ("1")
    SOURCE = ("x")
    AND_GATE = ("&")
    OR_GATE = ("o")
    NOT_GATE = ("!")
    XOR_GATE = ("^")

    def __init__(self, repr):
        self.repr = repr
    def __repr__(self):
        return self.repr
    def __str__(self):
        return self.repr

class Circuit(Graph):
    def __init__(self):
        self.dfs = None
        super().__init__()
    def add_node(self, name: str, node_type:CircuitNode):
        self.dfs = None
        return super().add_node(name=name, payload=node_type)
    def add_edge(self, src, dst):
        self.dfs = None
        super().add_edge(src, dst, True)
    def validate_circuit(self):
        if self.dfs == None:
            self.dfs = DFS(self)
        assert self.dfs.cycle == False, "Cycle detected in circuit"
        for node in self.nodes.values():
            node_type = node.payload
            if node_type == CircuitNode.ONE:
                assert len(node.in_edges) + len(node.out_edges) >= 1, "Hardwired one must have at least 1 input or output"
            elif node_type == CircuitNode.SOURCE:
                assert len(node.in_edges) == 0, "Sources cannot have any inputs"
                assert len(node.out_edges) >= 1, "Sources must have at least one output"
            elif node_type == CircuitNode.NOT_GATE:
                assert len(node.in_edges) == 1, "Not gates must have strictly 1 input"
            elif node_type == CircuitNode.AND_GATE or node_type == CircuitNode.OR_GATE or node_type == CircuitNode.XOR_GATE:
                assert len(node.in_edges) == 2, "And/Or/Xor Gates must have strictly 2 inputs"
                assert len(node.out_edges) >= 1, "Gates must have at least 1 output"

    def gen_2d_arrangement(self):
        in_c = 0
        inputs = {}
        out_c = 0
        outputs = {}
        if self.dfs == None:
            self.dfs = DFS(self) 

        for n in self.dfs.ordering:
            node = self.nodes[n]
            inputs[node] = []
            in_edge_c = len(node.in_edges)
            if in_edge_c == 0: in_edge_c = 1
            for i in range(0,in_edge_c):
                inputs[node].append(in_c)
                in_c += 1

            # outputs[node] = []
            # out_edge_c = len(node.out_edges)
            # if out_edge_c == 0: out_edge_c = 1
            # for i in range(0,out_edge_c):
            #     outputs[node].append(out_c)
            #     out_c += 1

            outputs[node] = out_c
            out_c += 1

        self.grid = [[None] * in_c for _ in range(out_c)]
        for n in self.dfs.ordering:
            node = self.nodes[n]

            if len(inputs[node]) > 1:
                for c, i in enumerate(inputs[node]):
                    # for j in outputs[node]:
                    j = outputs[node]
                    self.grid[j][i] = f"{str(node.payload)}{c}"
            else:
                for i in inputs[node]:
                    # for j in outputs[node]:
                    j = outputs[node]
                    self.grid[j][i] = str(node.payload)

        for n in self.dfs.ordering:
            node = self.nodes[n]
            for edge in node.out_edges:
                src = (inputs[node][0], outputs[node])
                
                if(len(inputs[edge]) == 1):
                    dst = (inputs[edge][0], outputs[edge])
                else:
                    dst = (inputs[edge].pop(0), outputs[edge])
                self.connect_wires(src, dst)

        if VERBOSE:
            s = ""
            for r in self.grid:
                s += f"{r}\n"
            print(f"Found 2d arrangement:\n{s}")

    

    def connect_wires(self, src, dst):
        HORIZONTAL_CONNECTIONS = {
            "|" : "+",
            "+" : "+",
            "L" : "T",
        }
        ELBOW_CONNECTIONS = {
            "-" : "T"
        }
        VERTICAL_CONNECTIONS = {
            "-" : "+",
        }
        src_x, src_y = src
        dst_x, dst_y = dst
        for i in range(src_x+1, dst_x):
            self.grid[src_y][i] = HORIZONTAL_CONNECTIONS.get(self.grid[src_y][i], "-")

        self.grid[src_y][dst_x] = ELBOW_CONNECTIONS.get(self.grid[src_y][dst_x], "L")

        for i in range(src_y+1, dst_y):
            self.grid[i][dst_x] = VERTICAL_CONNECTIONS.get(self.grid[i][dst_x], "|")

    def save_grid(self):
        with open("grid.csv", "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerows(self.grid)


    def check_consistency(self):
        sources = []
        for node in self.nodes.values():
            if node.payload == CircuitNode.SOURCE: sources.append(node)

        n = len(sources)
        assert n <= 8, "Too many sources to check circuit"
        source_signals = {}

        if self.dfs == None:
            self.dfs = DFS(self)
        
        end_node = self.nodes[self.dfs.ordering[-1]]

        def check_node(node):
            in_edges = node.in_edges
            if node.payload == CircuitNode.SOURCE:
                return source_signals[node]
            elif node.payload == CircuitNode.OR_GATE:
                return check_node(in_edges[0]) or check_node(in_edges[1])
            elif node.payload == CircuitNode.XOR_GATE:
                return check_node(in_edges[0]) ^ check_node(in_edges[1])
            elif node.payload == CircuitNode.AND_GATE:
                return check_node(in_edges[0]) and check_node(in_edges[1])
            elif node.payload == CircuitNode.ONE:
                return check_node(in_edges[0]) == True
            else:
                raise ValueError

        for mask in range(1 << n):
            signal_1 = {sources[i] for i in range(n) if (mask >> i) & 1}
            signal_0 = {sources[i] for i in range(n) if not ((mask >> i) & 1)}
            for s_1 in signal_1:
                source_signals[s_1] = True
            for s_0 in signal_0:
                source_signals[s_0] = False

            if check_node(end_node) == True:
                return True

        return False


    def grid_to_minesweeper(self, save_to):
        board = CircuitMinesweeper()
        X_DIMENSION = 327
        Y_DIMENSION = 213

        GADGETS = {
            "&0": "spaced_and.mswpr",
            "+": "crossover.mswpr",
            "L": "elbow.mswpr",
            "-": "wire_r.mswpr",
            "|": "wire_d.mswpr",
            "1": "one.mswpr",
            "x": "source.mswpr",
            "T": "t.mswpr",
            "o0" : "or.mswpr",
            "!" : "not.mswpr",
            "^0" : "spaced_xor.mswpr",
        }

        for x in range(0, len(self.grid[0])):
            for y in range(len(self.grid)):
                g = GADGETS.get(self.grid[y][x])
                if g is not None:
                    filename = f"gates/mswpr/{g}"
                    board.paste(ms.load_board(filename), x * X_DIMENSION, y * Y_DIMENSION)
                if self.grid[y][x] == "x":
                    s_x, s_y = (x * X_DIMENSION) + 325, (y * Y_DIMENSION) + 106
                    board.sources.append((board.get(s_x, s_y), board.get(s_x+1, s_y)))

        board.save_board(f"{save_to}.mswpr")
        board.export_to_img(f"{save_to}.png")

        return board


def parse_file_to_graph(path: str) -> Circuit:

    circuit = Circuit()
    variables = {}

    with open(path, mode="r", encoding="utf-8") as f:
        lines = f.readlines()
        for line_num, line in enumerate(lines):

            line = line.replace("\n","")
            equality = line.split("=")
            assert len(equality) == 2, f"Line {line_num}: {line}\nImproperly formed equation"

            left_side = equality[0].replace(" ","")

            assert len(left_side) > 0, f"Line {line_num}: {line}\nEmpty left side"
            right_side = equality[1]

            assert left_side not in variables, f"Line {line_num}: {line}\nVariable {left_side} already declared"

            equation = right_side.split(" ")
            for v in equation:
                if v == "":
                    equation.remove(v)

            assert left_side != "1" or len(equation) == 1, f"Line {line_num}: {line}\n1 is a set signal, cannot be used as a variable name"

            assert len(equation) < 4, f"Line {line_num}: {line}\nToo many values on right side"

            assert len(equation) > 0, f"Line {line_num}: {line}\nNo values on right side"

            if len(equation) == 3:
                # Check AND, OR, XOR
                op1 = equation[0]
                operation = equation[1]
                op2 = equation[2]

                for i in [op1, op2]:
                    if i not in variables:
                        variables[i] = circuit.add_node(i, CircuitNode.SOURCE)

                if operation == "AND":
                    gate = circuit.add_node(f"AND-{line_num}", CircuitNode.AND_GATE)
                elif operation == "OR":
                    gate = circuit.add_node(f"OR-{line_num}", CircuitNode.OR_GATE)
                elif operation == "XOR":
                    gate = gate = circuit.add_node(f"XOR-{line_num}", CircuitNode.XOR_GATE)
                else:
                    raise ValueError(f"Line {line_num}: {line}\nInvalid operation {operation}")

                variables[left_side] = gate
                circuit.add_edge(variables[op1], gate)
                circuit.add_edge(variables[op2], gate)

            elif len(equation) == 2:
                # Check NOT
                if equation[0] == "NOT":
                    var_name = equation[1]
                    if var_name not in variables:
                        variables[var_name] = circuit.add_node(var_name, CircuitNode.SOURCE)
                    notg = circuit.add_node(f"NOT-{line_num}", CircuitNode.NOT_GATE)
                    variables[left_side] = notg
                    circuit.add_edge(variables[var_name], notg)

            elif len(equation) == 1:
                # Check 1
                assert left_side == "1", f"Line {line_num}: {line}\nLeft side must be 1 for this equation to be valid"
                var_name = equation[0]
                if var_name not in variables:
                    variables[var_name] = circuit.add_node(var_name, CircuitNode.SOURCE)
                if "1" not in variables:
                    variables["1"] = circuit.add_node("1", CircuitNode.ONE)
                circuit.add_edge(variables[var_name], variables["1"])
            
        return circuit

def clean_json(obj):
    if isinstance(obj, dict):
        return {
            (",".join(str(x) for x in k) if isinstance(k, tuple) else k): clean_json(v)
            for k, v in obj.items()
        }
    if isinstance(obj, list):
        return [clean_json(item) for item in obj]
    if isinstance(obj, tuple):
        return [clean_json(item) for item in obj]
    return obj

def transformation(path, output_path):
    circuit = parse_file_to_graph(path)
    circuit.validate_circuit()
    original_consistency = circuit.check_consistency()
    print(f"Original circuit consistency: {original_consistency}")
    
    circuit.gen_2d_arrangement()
    ms = circuit.grid_to_minesweeper(save_to=output_path)

    cons = ms.check_consistency()
    with open(f"{output_path}.json", mode="w+", encoding="utf-8") as f:
        json.dump(clean_json(cons), f)
    print(f"Minesweeper consistency: {cons["consistent"]}")

def test_junction():
    path = "multitest/in/or.txt"
    circuit = parse_file_to_graph(path)
    circuit.validate_circuit()
    circuit.gen_2d_arrangement()

if __name__ == "__main__":

    # test_junction()

    if len(sys.argv) < 2: 
        print("Usage: python circuit.py <circuit_path> <optional: output_path>")
        sys.exit(1)

    if len(sys.argv) > 2:
        out = sys.argv[2]
    else:
        out = "circuit"
    transformation(sys.argv[1], out)
    