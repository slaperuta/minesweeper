
import random
import string


def generate_random_string(length=12):
    characters = string.ascii_letters + string.digits
    return ''.join(random.choices(characters, k=length))

class Node():
    def __init__(self, identifier, name, payload=None):
        self.out_edges = []
        self.in_edges = []
        self.__id = identifier
        self.name = name
        self.payload = payload
    def __repr__(self):
        return self.__id
    def __str__(self):
        return self.name

class Graph():
    def __init__(self):
        self.nodes = {}

    def add_node(self, name="Node", payload=None) -> Node:
        while True:
            identifier = generate_random_string(length=6)
            if identifier not in self.nodes.keys(): break
        node = Node(identifier=identifier, name=name, payload=payload)
        self.nodes[identifier] = node
        return node

    def add_edge(self, src, dst, force_duplicate=False):
        if type(src) == str:
            src_val = self.nodes[src]
        elif type(src) == Node:
            src_val = src
        else:
            raise TypeError

        if type(src) == str:
            dst_val = self.nodes[dst]
        elif type(src) == Node:
            dst_val = dst
        else:
            raise TypeError
        
        if force_duplicate or dst not in src.out_edges:
            src.out_edges.append(dst)
            dst.in_edges.append(src)

    def get_node_list(self) -> str:
        s = ""
        for n in self.nodes.values():
            s += f"{n}\n"
        return s

    def get_adjacency_list(self) -> str:
        s = ""
        for n in self.nodes:
            s += f"id={n}, name={self.nodes[n].name}, out_edges({len(self.nodes[n].out_edges)})={self.nodes[n].out_edges}, in_edges({len(self.nodes[n].in_edges)})={self.nodes[n].in_edges}\n"
        return s

    def topo_sort(self) -> list:
        return DFS(self).ordering

class DFS():
    def __init__(self, graph: Graph):
        self.graph = graph
        self.visited = {}
        self.ordering = []
        self.call_stack = {}
        self.cycle = False
        for n in graph.nodes:
            self.visited[n] = False
            self.call_stack[n] = False
        for n in graph.nodes:
            self.explore(n)
        if self.cycle == False:
            self.ordering.reverse()
        else:
            self.ordering = []
    def explore(self, node_id):
        if self.call_stack[node_id] == True:
            self.cycle = True
        if self.visited[node_id]:
            return
        self.call_stack[node_id] = True
        self.visited[node_id] = True
        for e in self.graph.nodes[node_id].out_edges:
            self.explore(repr(e))
        self.ordering.append(node_id)
        self.call_stack[node_id] = False