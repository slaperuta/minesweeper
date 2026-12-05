# Ex 8.1.3

## Show that there is no comparison sort whose running time is linear for at least half of the n! inputs of length n.

For the depth of our decision tree $d$, $d \geq log_2(|P|)$ where $P$ is the set of possible permutations

The depth of our tree corresponds to how long the run time of the comparison sort algorithm would be,

so our $T(n) = d = log_2(|P|)$

For a linear run time to be true, $T(n) \leq c * n$ for some constant $c$

So for $|P| = \frac{n!}{2}$:

$c * n \geq log_2(\frac{n!}{2})$

$c * n \geq log_2(n!) - log_2(2)$

We've shown that $log(n!) = \Theta(nlogn)$ (DPV Ex. 1.4 )

$c * n \geq nlogn - 1$

$c \geq logn$

There is no c that can satisfy this condition since $logn$ grows infinitely

$\therefore$ there is no linear time algorithm

## What about a fraction of 1/n of the inputs of length n? 

$|P| = n! * \frac{1}{n}$

$c * n \geq log_2(n! * \frac{1}{n})$

$c * n \geq log_2(n!) - log_2(n)$

$c * n \geq nlog_2(n) - log_2(n)$
&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;
$log_2(n!) = \Theta(nlog_2(n))$

$c * n \geq nlog_2(n)$
&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;
$nlogn$ dominates $logn$

$c \geq log_2(n)$

Once again, it would impossible to satisfy this condition.

$\therefore$ there is no linear time algorithm


## What about a fraction 1/2^n?

$|P| = n! * \frac{1}{2^n}$

$c * n \geq log_2(n! * \frac{1}{2^n})$

$c * n \geq log_2(n!) - log_2(2^n)$

$c * n \geq log_2(n!) - n$

$c * n \geq nlog_2(n) - n$
&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;
$log_2(n!) = \Theta(nlog_2(n))$

$c * n \geq nlog_2(n)$
&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;
$nlogn$ dominates $n$

$c \geq log_2(n)$

No such c exists.

$\therefore$ there is no linear time algorithm
