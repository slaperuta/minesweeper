# 5.11

#### Give the state of the disjoint-sets data structure after the following sequence of operations, starting from singleton sets $\{1\}, . . . , \{8\}$. Use path compression. In case of ties, always make the lower numbered root point to the higher numbered one.

`union(1, 2), union(3, 4), union(5, 6), union(7, 8), union(1, 4), union(6, 7), union(4, 5), find(1)`

-|1|2|3|4|5|6|7|8
-|-|-|-|-|-|-|-|-
Initial state|1|2|3|4|5|6|7|8
`Union(1, 2)`|2|2|3|4|5|6|7|8
`union(3, 4)`|2|2|4|4|5|6|7|8
`union(5, 6)`|2|2|4|4|6|6|7|8
`union(7, 8)`|2|2|4|4|6|6|8|8
`union(1, 4)`|2|4|4|4|6|6|8|8
`union(6, 7)`|2|4|4|4|6|8|8|8
`union(4, 5)`|4|4|4|8|8|8|8|8
`find(1)`|8|8|4|8|8|8|8|8