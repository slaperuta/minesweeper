import graph as g

class Gate():
    def __init__(self, name):
        self.name = name
    def __repr__(self):
        return self.name

class Source(Gate):
    def __init__(self, name):
        super().__init__(name)

class And(Gate):
    def __init__(self):
        super().__init__("AND")

class End(Gate):
    def __init__(self):
        super().__init__("End")

circuit = g.Graph(directed=True)

in_x = circuit.add_vertex()
in_x.set_value(Source("x"))

in_y = circuit.add_vertex()
in_y.set_value(Source("y"))

and_0 = circuit.add_vertex()
and_0.set_value(And())

and_1 = circuit.add_vertex()
and_1.set_value(And())

and_2 = circuit.add_vertex()
and_2.set_value(And())

result = circuit.add_vertex()
result.set_value(End())

circuit.add_edge(in_x.get_id(), and_0.get_id())
circuit.add_edge(in_y.get_id(), and_0.get_id())

circuit.add_edge(in_x.get_id(), and_1.get_id())
circuit.add_edge(in_y.get_id(), and_1.get_id())

circuit.add_edge(and_0.get_id(), and_2.get_id())
circuit.add_edge(and_1.get_id(), and_2.get_id())

circuit.add_edge(and_2.get_id(), result.get_id())

print(circuit.get_adjacency_list())

dfs_result = g.DFS(circuit)

order = dfs_result.get_topological_ordering()
print(dfs_result.get_topological_ordering())

print(circuit.get_num_edges())

node_count = circuit.get_num_vertices()
edge_count = circuit.get_num_edges()

grid = [[None for _ in range(edge_count)] for _ in range(node_count)]

assigned_rows = [None] * circuit.get_num_vertices()
assigned_cols = [None] * circuit.get_num_edges()
n_num = 0
c_num = 0
for node in dfs_result.get_topological_ordering():
    assigned_rows[n_num] = node.get_value()
    for edge in node.get_edges():
        assigned_cols[c_num] = edge
        c_num += 1
    n_num += 1
    
print(assigned_rows)
print(assigned_cols)