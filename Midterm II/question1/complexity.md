Ordering of the nodes (DFS): O(V + E)

Iterate each node, iterating all out edges: O(V + E)

Check all previous parents for each node: O(V^2)

Backwards DFS: O(V + E)

TOTAL => O(V^2 + E)