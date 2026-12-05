import math


GRAPH_PATH = "graph.txt"
SIZE_PATH = "size.txt"
IO_PATH = "io.txt"
OUTPUT_PATH = "mst.txt"

def union(sets, a, b):
    ar = find(sets,a)
    br = find(sets,b)
    sets[ar] = sets[br]

def find(sets, a):
    if sets[a] == a:
        return a
    else:
        f = find(sets, sets[a])
        sets[a] = f
        return f

max_i = 0
read_count = 0
write_count = 0

with open(GRAPH_PATH, mode="r") as f:

    # Get number of vertices
    for line in f:
        arr = line.split(",")
        u = arr[0]
        v = arr[1]
        max_i = max(max_i, int(u), int(v))
        del u, v, arr

    # This is the union-find ds taking up our memory
    sets = [i for i in range(0,max_i+1)]

    f.seek(0)
    read_count += 1

    total_weight = 0
    edges = 0

    with open(OUTPUT_PATH, mode="w", encoding="utf-8") as wf:
        
        for i in range(0,max_i-1):
            min_u = None
            min_v = None
            min_w = math.inf
            read_count += 1
            for line in f:
                arr = line.split(",")
                u = int(arr[0])
                v = int(arr[1])
                w = int(arr[2])
                if find(sets,u) != find(sets,v) and w < min_w:
                    min_u = u
                    min_v = v
                    min_w = w
                del line, arr, u, v, w
            f.seek(0)
            if min_u == None:
                raise ValueError
            union(sets, min_u, min_v)
            total_weight += min_w
            edges += 1
            wf.write(f"{min_u},{min_v},{min_w}\n")
            write_count += 1

with open(SIZE_PATH, mode="w", encoding="utf-8") as iof:
    iof.write(f"vertices={edges+1}\nedges={edges}\ntotal weight={total_weight}")

with open(IO_PATH, mode="w", encoding="utf-8") as iof:
    iof.write(f"reads={read_count}\nwrites={write_count}")