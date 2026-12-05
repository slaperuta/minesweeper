# 6.30


## Part A
![Tree](tree.png)

Red marks each mutation

## Part B

For each node, look at its two children.

Starting at the root with recursive calls, we start at the root but then as the functions return we build up the internal nodes from the leaves up.

For each position in the sequence, take the union of the children's values at the two positions.

You could represent this with 4 bits, where each bit represents either A, G, T, C, and 1 means its possible in this position, and 0 means its not. So we can represent the possibility sets for all positions with 4 * k bits, and take the union by using bitwise OR.

Once we fill every possible value in the internal nodes, we can pass over all nodes again to pick our final values.

Starting at the root, Look at the possible options in each position. If there is one option in the set, pick that one. If there are multiple pick any. Now use a function call for each child and pass the chosen string down to the children. For each position, if the passed down, parent-chosen value is in the set of possible options, choose that one. If it is not, choose any other character in the possible set. Repeat this for each internal node.

Doing this will minimize the amount of mutations as we go down the tree. If the two children of a node differ in a position, we only mutate for one of them, since the value we chose for their parent was the union of the two children, we can be certain that one of the children will have the same value as the parent in any position.

### Runtime

The entire tree must be traversed twice, which will consist of $n$ leaves $n-1$ internal nodes, requiring $O(n)$ steps. But for each node, you must do the same steps (union) for each position, so that add a factor of $k$, leading to a total runtime of $O(nk)$.