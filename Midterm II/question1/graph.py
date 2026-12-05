import math
import os

import matplotlib.pyplot as plt
import networkx as nx

class Edge():
    def __init__(self, src: Vertex, dst: Vertex, weight: float):
        self.src = src
        self.dst = dst
        self.weight = weight
    def __str__(self):
            return f"({self.src},{self.dst})={self.weight}"
    def __repr__(self):
        return self.__str__()
    def __lt__(self, other: Edge):
        if self.src == other.src:
            if self.dst == other.dst:
                return self.weight < other.weight
            return self.dst < other.dst
        return self.src < other.src
    def __gt__(self, other: Edge):
        if self.src == other.src:
            if self.dst == other.dst:
                return self.weight > other.weight
            return self.dst > other.dst
        return self.src > other.dst
    def __le__(self, other: Edge):
        if self.src == other.src:
            if self.dst == other.dst:
                return self.weight >= other.weight
            return self.dst <= other.dst
        return self.src <= other.dst
    def __ge__(self, other: Edge):
        if self.src == other.src:
            if self.dst == other.dst:
                return self.weight >= other.weight
            return self.dst >= other.dst
        return self.src >= other.dst
    def __eq__(self, other: Edge):
            return self.src == other.src and self.dst == other.dst and self.weight == other.weight
    def __hash__(self):
        return hash((self.src,self.dst,self.weight))

class Vertex():
    def __init__(self, identifier: int):
        self.in_edges = {}
        self.out_edges = {}
        self.identifier = identifier
    def add_edge(self, target: Vertex, weight=1):
        edge = Edge(self, target, weight)
        if edge not in self.out_edges and edge not in target.in_edges: 
            self.out_edges[target] = edge
            target.in_edges[self] = edge
    def __str__(self):
        return f"{self.identifier}"
    def __repr__(self):
        return f"{self.identifier}"
    def get_degree(self):
        return self.get_out_degree()
    def get_in_degree(self):
        return len(self.in_edges)
    def get_out_degree(self):
        return len(self.out_edges)
    def reverse(self):
        self.in_edges, self.out_edges = self.out_edges, self.in_edges
    def get_edges(self):
        return sorted(self.out_edges.values())
    def get_id(self) -> int:
        return self.identifier
    def __gt__(self, other: Vertex):
        return self.identifier > other.identifier
    def __le__(self, other: Vertex):
            return self.identifier <= other.identifier
    def __ge__(self, other: Vertex):
        return self.identifier >= other.identifier
    def __lt__(self, other: Vertex):
            return self.identifier < other.identifier
    def get_out_neighbors(self):
        l = []
        for e in self.out_edges.values():
            l.append(e.dst)
        return l

class Graph():
    def __init__(self, load_path=None, directed=False):
        self.vertices = {}
        self.directed = directed

        if load_path != None:
            with open(load_path, mode="r") as f:
                lines = f.readlines()

            for line in lines:
                line_arr = line.replace("\n","").split(",")

                if len(line_arr) < 2: continue

                u = line_arr[0]
                v = line_arr[1]

                u, v = int(u), int(v)

                if len(line_arr) >= 2:
                    w = int(line_arr[2])
                else:
                    w = 1

                self.add_edge(u, v, w)

    def add_vertex(self, identifier):
        self.vertices[identifier] = Vertex(identifier)

    def add_edge(self, src: Vertex, dst: Vertex, weight:int=1):
        if src not in self.vertices:
            self.vertices[src] = Vertex(src)

        if dst not in self.vertices:
            self.vertices[dst] = Vertex(dst)

        self.vertices[src].add_edge(self.vertices[dst], weight)
        if not self.directed:
            self.vertices[dst].add_edge(self.vertices[src], weight)

    def get_vertices(self):
        return sorted(list(self.vertices.values()))
    
    def __len__(self):
        """Number of vertices in graph"""
        return len(self.vertices)
    
    def get_num_vertices(self):
        return len(self)
    
    def get_num_edges(self):
        edges = 0
        for v in self.get_vertices():
            edges += v.get_degree()
        if not self.directed:
            edges /= 2
        return int(edges)

    def reverse(self):
        if self.directed == False:
            return
        for v in self.get_vertices():
            v.reverse()

    def edge_list(self) -> str:
        s = "source,target\n"
        for v in self.get_vertices():
            v_id = v.get_id()
            edges = v.get_edges()
            for e in edges:
                e_id = e.get_id()
                s += f"{v_id},{e_id}\n"
        return s

    def get_adjacency_list(self) -> str:
        s = ""
        for v in self.get_vertices():
            s += f"node= {v.identifier}, edges= {v.get_out_neighbors()}\n"
        return s

    def draw_degree_distribution(self, open=False, save_to=None):
        degrees = {}
        for v in self.get_vertices():
            v_degree = v.get_degree()
            if v_degree not in degrees:
                degrees[v_degree] = 1
            else:
                degrees[v_degree] += 1
        x = []
        y = []
        for k,v in degrees.items():
            x.append(k)
            y.append(v)

        plt.clf()
        plt.scatter(x, y, color="red", marker="o")

        plt.title("Degree Distribution")
        plt.xlabel("Degree")
        plt.ylabel("Frequency")

        if save_to != None:
            plt.savefig(save_to)

        if save_to == None or open:
            plt.draw()
            

    def draw_cc_edge_size_distribution(self, open=False, save_to=None):
        dfs_result = DFS(self)
        edge_freq = {}
        for component in dfs_result.connected_components:
            edge_count = component.get_num_edges()
            if edge_count in edge_freq:
                edge_freq[edge_count] += 1
            else:
                edge_freq[edge_count] = 1
        x = []
        y = []
        for k,v in edge_freq.items():
            x.append(k)
            y.append(v)

        plt.clf()
        plt.scatter(x, y, color="red", marker="o")
        plt.title("Edge Distribution for Connected Components")
        plt.xlabel("Edge Count")
        plt.ylabel("Frequency")

        if save_to != None:
            plt.savefig(save_to)
        
        if save_to == None or open:
            plt.draw()

    def draw_cc_vertex_size_distribution(self, open=False, save_to=None):
        dfs_result = DFS(self)
        vertex_freq = {}
        for component in dfs_result.connected_components:
            vertex_count = component.get_num_vertices()
            if vertex_count in vertex_freq:
                vertex_freq[vertex_count] += 1
            else:
                vertex_freq[vertex_count] = 1
        x = []
        y = []
        for k,v in vertex_freq.items():
            x.append(k)
            y.append(v)

        plt.clf()
        plt.scatter(x, y, color="red", marker="o")

        plt.title("Vertex Distribution for Connected Components")
        plt.xlabel("Vertex Count")
        plt.ylabel("Frequency")

        if save_to != None:
            plt.savefig(save_to)
        
        if save_to == None or open:
            plt.draw()

    def draw_in_degree_distribution(self, open=False, save_to=None):
        degrees = {}
        for v in self.get_vertices():
            v_degree = v.get_in_degree()
            if v_degree not in degrees:
                degrees[v_degree] = 1
            else:
                degrees[v_degree] += 1
        x = []
        y = []
        for k,v in degrees.items():
            x.append(k)
            y.append(v)

        plt.clf()
        plt.scatter(x, y, color="red", marker="o")

        plt.title("In-Degree Distribution")
        plt.xlabel("In-Degree")
        plt.ylabel("Frequency")

        if save_to != None:
            plt.savefig(save_to)
        
        if save_to == None or open:
            plt.draw()

    def draw_out_degree_distribution(self, open=False, save_to=None):
        degrees = {}
        for v in self.get_vertices():
            v_degree = v.get_out_degree()
            if v_degree not in degrees:
                degrees[v_degree] = 1
            else:
                degrees[v_degree] += 1
        x = []
        y = []
        for k,v in degrees.items():
            x.append(k)
            y.append(v)

        plt.clf()
        plt.scatter(x, y, color="red", marker="o")

        plt.title("Out-Degree Distribution")
        plt.xlabel("Out-Degree")
        plt.ylabel("Frequency")

        if save_to != None:
            plt.savefig(save_to)
        
        if save_to == None or open:
            plt.draw()

    def create_meta_graph_by_file(self, file_path: str) -> Graph:

        meta_graph = Graph(directed=self.directed)
        meta_graph_mapping = {}

        with open(file_path, mode="r") as f:
            lines = f.readlines()

        for line in lines:
            meta_node_components = [int(i) for i in line.split(",")]
            title = min(meta_node_components)
            for c in meta_node_components:
                meta_graph_mapping[c] = title
            meta_graph.add_vertex(title)

        for v in self.get_vertices():
            v_mapping = meta_graph_mapping[v.get_id()]
            for e in v.get_edges():
                e_mapping = meta_graph_mapping[e.dst.get_id()]
                if v_mapping != e_mapping:
                    meta_graph.add_edge(v_mapping, e_mapping)

        return meta_graph

    def to_networkx(self):
        if self.directed:
            g = nx.DiGraph()
        else:
            g = nx.Graph()
        g.add_nodes_from([str(v) for v in self.get_vertices()])
        for v in self.get_vertices():
            for e in v.get_edges():
                g.add_edge(str(v), str(e.dst))
        return g

    def draw(self, open=False, save_to=None):
        plt.clf()
        netx = self.to_networkx()
        k_val = 5 / math.sqrt(netx.number_of_nodes())
        # pos = nx.spring_layout(netx, k=k_val, iterations=150, seed=69)
        pos = nx.forceatlas2_layout(netx)
        plt.figure(figsize=(6,6))
        nx.draw(
            netx,
            pos,
            with_labels=True,
            node_color="lightblue",
            edge_color="gray",
            node_size=1000,
            font_size=12,
            font_weight="bold",
        )
        if save_to != None:
            plt.savefig(save_to)
        
        if save_to == None or open:
            plt.draw()

    def find_edge(self, src, dst):
        try:
            return src.out_edges[dst]
        except KeyError:
            return None


class DFS():
    def __init__(self, graph: Graph):
        self.__visited = {}
        self.__in_progress = {}
        self.__pre = {}
        self.__post = {}
        self.visit_order = []
        self.__time = 0
        self.__vertices = graph.get_vertices()
        self.connected_components = []
        self.cycle = False
        self.__topological_ordering = []

        for v in self.__vertices:
            self.__visited[v] = False
            self.__in_progress[v] = False

        self.__connected_component_count = 0

        for v in self.__vertices:
            if not self.__visited[v]:
                self.__current_component = Graph(directed=graph.directed)
                self.__connected_component_count += 1
                self.__explore(v)
                self.connected_components.append(self.__current_component)
        self.__topological_ordering.reverse()

    def __get_time(self):
        self.__time += 1
        return self.__time

    def __explore(self, v: Vertex):
        self.__visited[v] = True
        self.__in_progress[v] = True
        self.visit_order.append(v)
        self.__pre[v] = self.__get_time()

        for e in v.get_edges():
            self.__current_component.add_edge(v,e.dst)
            if self.__in_progress[e.dst]:
                self.cycle = True
            if not self.__visited[e.dst]:
                self.__explore(e.dst)

        self.__post[v] = self.__get_time()
        self.__in_progress[v] = False
        self.__topological_ordering.append(v)

    def get_timestamps(self):
        retval = {}
        for v in self.__vertices:
            retval[v] = (self.__pre[v], self.__post[v])
        return retval

    def get_visit_order(self):
        return self.visit_order

    def get_connected_component_count(self):
        return self.__connected_component_count

    def get_topological_ordering(self):
        if self.cycle:
            return None
        else:
            return self.__topological_ordering