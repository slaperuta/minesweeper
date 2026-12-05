# Problem 3.2

Run the DFS-based topological ordering algorithm on the following graph. Whenever you have
a choice of vertices to explore, always pick the one that is alphabetically first.

Classify each edge as a tree edge, forward edge, back
edge, or cross edge, and give the pre and post number of each vertex.

## Problem 3.2a

![Graph A](3.2a.png)

DFS: $A \rightarrow B \rightarrow C \rightarrow D \rightarrow H \rightarrow G \rightarrow F \rightarrow E$

![Graph A Marked](3.2amarked.png)

Key:
- Green = Tree Edge
- Blue = Forward Edge
- Red = Back Edge

## Problem 3.2b

![Graph B](3.2b.png)

DFS: $A \rightarrow B \rightarrow F \rightarrow C \rightarrow D \rightarrow E \rightarrow H \rightarrow G$

![Graph B](3.2bmarked.png)

Key:
- Green = Tree Edge
- Blue = Forward Edge
- Red = Back Edge
- Pink = Cross Edge