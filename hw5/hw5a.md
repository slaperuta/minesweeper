## Ex 5.9
### The following statements may or may not be correct. In each case, either prove it (if it is correct) or give a counterexample (if it isn’t correct). Always assume that the graph $G = (V, E)$ is undirected. Do not assume that edge weights are distinct unless this is specifically stated.

### (a) If graph $G$ has more than $|V| − 1$ edges, and there is a unique heaviest edge, then this edge cannot be part of a minimum spanning tree.

False

If that unique heaviest edge is the ONLY edge connecting to a specific vertex, then it must be a part of the MST in order for it to be fully connected.

### (b) If $G$ has a cycle with a unique heaviest edge $e$, then $e$ cannot be part of any MST.

True

If the unique heaviest edge $e$ is a part of a cycle, that means there is at least one other path that avoids taking $e$. Since $e$ is uniquely heaviest, every other edge has a lower weight, so taking one of the other paths in the cycle will be minimal.


### (c) Let $e$ be any edge of minimum weight in $G$. Then $e$ must be part of some MST.

True

If $e$ is a minimum weight edge, between vertices $(u,v)$, adding $e$ is guaranteed to be a minimal way to add either $u$ and $v$ to the MST. If there was another edge with a lower, non-equal, weight, that could add either vertex, then $e$ wouldn't be a minimum weight edge.


### (d) If the lightest edge in a graph is unique, then it must be part of every MST.

True

For a uniquely lightest edge $e$ connecting $(u,v)$, if you created a MST that connecting either $u$ and/or $v$ without using $e$, the weight of that edge would be greater than that of $e$, and thus the tree would NOT be minimal.


### (e) If e is part of some MST of G, then it must be a lightest edge across some cut of G.

True

If there was a lighter edge across the same cut of G, then the tree is not minimal, since replacing $e$ with that lighter edge would result in a tree with a lower total weight.


### (f) If $G$ has a cycle with a unique lightest edge $e$, then $e$ must be part of every MST.

False

The cycle may be bypassed entirely via edges lighter than that unique lightest edge within the cycle. Take this graph for example

![Graph Example](graph_cycle.png)

There is a cycle between vertices $ABC$ with a uniquely lightest edge $(A,B) = 2$

Yet, the MST will never contain edge $(A,B)$, as all the vertices $A, B, C$ can be connected cheaper via $D$.

![Graph Example](graph_cycle_mst.png)

### (g) The shortest-path tree computed by Dijkstra’s algorithm is necessarily an MST.

False

Say you have three vertices, a source $A$, and two others $B, C$

#### Depiction of Graph

![Graph Example](graph_ex1.png)

The edges connecting them are $(A,B) = 2, (A,C) = 3, (B,C)=2$

Dijkstras looks for the shortest path from the source, not for the smaller edge not yet added, so its shortest-path tree consists of $(A,B)$ And $(A,C)$, since taking the edge $(B,C)$ requires first going through $B$, totaling a weight of $4$ instead of the direct $3$. The total summed weight of the edges in this shortest-path tree is $5$. If you create an MST of this graph, it will consist of $(A,B)$ and $(B,C)$, with a total summed weight of $4$.

#### Only MST of Graph

![Graph Example MST](graph_ex2.png)

#### Dijkstra's shortest-path tree from source $A$ of Graph

![Graph Example MST](graph_ex3.png)