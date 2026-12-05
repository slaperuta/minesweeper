### Is it possible to implement a semi-external memory MST algorithm based on Prim’s algorithm under the given constraints? If so, clearly state how many passes your algorithm makes over the input and output files. If not, explain why such an implementation is not feasible under the given memory limitations.

It would be possible. Instead of taking up our memory with a union-find data structure, we use a simple array of booleans, true if we've added these node, false if not, since Prim's works on expanding a single set. We start by adding any node. Then, we iterate through the edge final, checking each row to see if (a) precisely one end of the edge is already added, and the other is not already added (true in the array) and (b) is the edge less than the weight of the previous minimum found that also fits condition a? We found the minimum, write the edge to a file, and mark the node that we just expanded to to a true value in our array.

The IO counts would be the same as Kruskals.
|E| + 1 reads, 1 to calculate the total number of vertices to make our table, and |E| passes over to find the minimum edge.
|E| writes, one everytime we add an edge to our output.