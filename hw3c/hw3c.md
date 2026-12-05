# Ex. 3.4
### Run the strongly connected components algorithm on the following directed graphs G specified in [DVP] Page 102. When doing DFS on GR: whenever there is a choice of vertices to explore, always pick the one that is alphabetically first. (Pictures and questions are in [DVP] book)

### Part (i)

![Graph i](graph_i.png)

### $DFS(G)$

Node|Pre|Post
-|-|-
A|1|16
B|17|18
C|2|9
D|3|8
E|19|20
F|4|7
G|11|14
H|10|15
I|12|13
J|5|6

Desc post order: $E,B,A,H,G,I,C,D,F,J$

### $DFS(G^R)$

Node|Pre|Post
-|-|-
A|5|6
B|3|4
C|13|20
D|16|17
E|1|2
F|15|18
G|9|10
H|7|12
I|8|11
J|14|19

### Trees from $DFS(G^R)$

$\{E\}$ [1,2]

$\{B\}$ [3,4]

$\{A\}$ [5,6]

$\{H,I,G\}$ [7,12]

$\{C,J,F,D\}$ [13,20]

#### (a) In what order are the strongly connected components (SCCs) found?

$\{E\}, \{B\}, \{A\}, \{H,I,G\}, \{C,J,F,D\}$

#### (b) Which are source SCCs and which are sink SCCs?

Sources: $\{E\}, \{B\}$

Sinks: $\{C,J,F,D\}$

#### (c) Draw the “metagraph” (each meta-node is an SCC of G).

![Graph i](meta_graph_i.png)

#### (d) What is the minimum number of edges you must add to this graph to make it strongly connected?

2 edges

$\{C,J,F,D\} \rightarrow \{B\}$

$\{C,J,F,D\} \rightarrow \{E\}$


### Part (ii)

![Metagraph ii](graph_ii.png)

### $DFS(G)$

Node|Pre|Post
-|-|-
A|1|18
B|2|17
C|3|14
D|8|9
E|15|16
F|4|13
G|7|10
H|6|11
I|5|12

Desc post order: $A,B,E,C,F,I,H,G,D$

### $DFS(G^R)$

Node|Pre|Post
-|-|-
A|1|6
B|3|4
C|7|8
D|11|14
E|2|5
F|9|18
G|12|13
H|10|17
I|15|16

### Trees from $DFS(G^R)$

$\{A,E,B\}$ [1,6]

$\{C\}$ [7,8]

$\{F,H,D,G,I\}$ [9,18]


#### (a) In what order are the strongly connected components (SCCs) found?

$\{A,E,B\}, \{C\}, \{F,H,D,G,I\}$

#### (b) Which are source SCCs and which are sink SCCs?

Sources: $\{A,E,B\}$

Sinks: $\{F,H,D,G,I\}$

#### (c) Draw the “metagraph” (each meta-node is an SCC of G).

![Metagraph ii](meta_graph_ii.png)

#### (d) What is the minimum number of edges you must add to this graph to make it strongly connected?

1 edge

$\{F,H,D,G,I\} \rightarrow \{A,E,B\}$