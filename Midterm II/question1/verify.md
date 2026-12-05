I'm assuming we have previously generated the longest path.

We can traverse this new given path, ensuring each edge given is a real edge and the weights are non-increasing along the path. Then if the path is the same amount of hops as the previously found longest path, we accept this path as valid.

