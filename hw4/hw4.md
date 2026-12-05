## Ex 4.13
You are given a set of cities, along with the pattern of highways between them, in the form of an undirected graph $G = (V, E)$. Each stretch of highway $e ∈ E$ connects two of the cities, and you know its length in miles, $l_e$. You want to get from city $s$ to city $t$. There’s one problem: your car can only hold enough gas to cover $L$ miles. There are gas stations in each city, but not between cities. Therefore, you can only take a route if every one of its edges has length $l_e ≤ L$. 

### (a) Given the limitation on your car’s fuel tank capacity, show how to determine in linear time whether there is a feasible route from $s$ to $t$.

Perform BFS on the graph, with the following modification: Before adding a neighboring vertex to the queue, check the length of the edge from the current node to this neighbor. If the length > fuel tank, then skip adding it to the queue, and DO NOT mark it as visited. Also we can ignore any recording of the number of edges we traverse since we are only looking for a path, not the shortest one.



#### Original Pseudocode (Figure 4.3)
```python
for all u ∈ V :
    dist(u) = ∞

dist(s) = 0
Q = [s] (queue containing just s)
while Q is not empty:
    u = eject(Q)
    for all edges (u, v) ∈ E:
        if dist(v) = ∞:
            inject(Q, v)
            dist(v) = dist(u) + 1
```

#### Modified Pseudocode
```python
for all u ∈ V :
    visited(u) = false # changed from a numerical dist array to a bool visited one

dist(s) = 0
Q = [s] (queue containing just s)
while Q is not empty:
    u = eject(Q)
    for all edges (u, v) ∈ E:
        if visited(v) == false and l(u,v) <= fuel_tank_capacity:
        # checking if not visited and the edge is within our tank's capacity
            inject(Q, v)
```

BFS takes $O(|V| + |E|)$ time, so this modfied algorithm has the same linear runtime.

### (b) You are now planning to buy a new car, and you want to know the minimum fuel tank capacity that is needed to travel from $s$ to $t$. Give an $O((|V|+|E|) * log(|V|))$ algorithm to determine this.

The minimum fuel tank capacity from $s$ to $t$ is equivalent to the path with the lowest maximum edge weight. If we modify dijkstra's algorithm to record the max edge length instead of the total distance, we can find this min.

#### Original Pseudocode (Figure 4.8)
```python
for all u ∈ V :
    dist(u) = ∞
    prev(u) = nil
dist(s) = 0

H = makequeue(V) (using dist-values as keys)
while H is not empty:
    u = deletemin(H)
    for all edges (u, v) ∈ E:
    if dist(v) > dist(u) + l(u, v):
        dist(v) = dist(u) + l(u, v)
        prev(v) = u
        decreasekey(H, v)
```

#### Modified Pseudocode
```python
for all u ∈ V :
    max_edge(u) = ∞ # changed dist -> max_edge
    prev(u) = nil
max_edge(s) = 0 # max edge from the src is still 0

H = makequeue(V) (using dist-values as keys)
while H is not empty:
    u = deletemin(H)
    for all edges (u, v) ∈ E:
    if max_edge(v) > max(max_edge(u), l(u,v)):
        # changed to check maximum (existing known max edge || edge to reach this new path)
        max_edge(v) = max(max_edge(u), l(u,v))
        prev(v) = u
        decreasekey(H, v)
```

Instead of comparing the current edge length to the edge length to the neighbor + the currently known shortest path to that neighbor, we compare it to the currently known maximum edge along to the shortest known path to that neighbor.

The runtime of Dijkstra's is $O((|V|+|E|) * log(|V|))$ using a binary heap, so this modified algorithm has the same runtime.