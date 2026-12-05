import math
from graph import DFS, Graph

GRAPH_PATH = "graph.txt"
SIZE_PATH = "size.txt"
OUTPUT_PATH = "output.txt"

graph = Graph(load_path=GRAPH_PATH, directed=True)
dfs = DFS(graph)
ordering = dfs.get_topological_ordering()

n = len(ordering)
mapping = {ordering[i]: i for i in range(n)}

# previous -> k: node_id, v: (hops, list_of_(prev_i, prev_weighteight))
# it stores the previous paths that lead to the specified node, the weight of there final edge, and hops.
previous = [{math.inf: (0, [])} for _ in range(n)]

for i in range(n):
    node = ordering[i]
    for e in node.get_edges():
        mv = mapping[e.dst]
        w = e.weight

        # Find all eligible next edges to take
        candidates = [
            (prev_weight, hops)
            for prev_weight, (hops, _) in previous[i].items()
            if prev_weight >= w
        ]
        if not candidates:
            continue

        max_next_hops = max(hops for _, hops in candidates) + 1
        next_parents = [
            (i, prev_weight) for prev_weight, hops in candidates if hops + 1 == max_next_hops
        ]

        if w not in previous[mv]:
            previous[mv][w] = (max_next_hops, next_parents)
        else:
            cur_hops, cur_parents = previous[mv][w]
            if max_next_hops > cur_hops:
                previous[mv][w] = (max_next_hops, next_parents)
            elif max_next_hops == cur_hops:
                merged = list(dict.fromkeys(cur_parents + next_parents))
                previous[mv][w] = (cur_hops, merged)

max_next_hops = 0
end_previous = []  # each entry -> (vertex_idx, last_weight)
for i in range(n):
    for w, (hops, _) in previous[i].items():
        if w == math.inf:
            continue
        if hops > max_next_hops:
            max_next_hops = hops
            end_previous = [(i, w)]
        elif hops == max_next_hops:
            end_previous.append((i, w))


# Must explore our paths backward to find every variation with maximal number of hops.
paths = []

def dfs_paths(curr_i, curr_weight, rev_path):
    rev_path.append(ordering[curr_i])
    if curr_weight == math.inf:
        paths.append(list(reversed(rev_path)))
        rev_path.pop()
        return
    _, parents = previous[curr_i][curr_weight]
    for parent_i, parent_weight in parents:
        dfs_paths(parent_i, parent_weight, rev_path)
    rev_path.pop()

for end_i, end_w in end_previous:
    dfs_paths(end_i, end_w, [])

# output max hop count
with open(SIZE_PATH,mode="w",encoding="utf-8") as f:
    f.write(f"hop count={len(paths[0]) - 1}\nnum paths={len(paths)}")

# Builds a string of each valid path to output
s = ""
for path in paths:
    for i in range(1,len(path)):
        e = graph.find_edge(path[i-1], path[i])
        s += f"{path[i-1]},{path[i]},{e.weight}\n"
    s += "\n"
print(s)

# output list of edges
with open(OUTPUT_PATH, mode="w", encoding="utf-8") as f:
    f.write(s)