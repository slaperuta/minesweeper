# 6.2

#### You are going on a long trip. You start on the road at mile post $0$. Along the way there are $n$ hotels, at mile posts $a_1 < a_2 < · · · < a_n$, where each $a_i$ is measured from the starting point. The only places you are allowed to stop are at these hotels, but you can choose which of the hotels you stop at. You must stop at the final hotel (at distance $a_n$), which is your destination.

#### You’d ideally like to travel 200 miles a day, but this may not be possible (depending on the spacing of the hotels). If you travel $x$ miles during a day, the penalty for that day is $(200 − x)^2$. You want to plan your trip so as to minimize the total penalty—that is, the sum, over all travel days, of the daily penalties.

#### Give an efficient algorithm that determines the optimal sequence of hotels at which to stop.

Iterate through each hotel.

For each hotel calculate the penalty to go from that hotel to the current one, added to the existing min penalty to get to that hotel in the first place.

Then take the minimum possible total penalty from all previous hotels to the current one, and assign that as this hotel's min penalty. Log the hotel that was used in a prev array.

Once you reach the end, follow the prev array back to the start to find the optimal sequence.

```python
def optimal_hotel_sequence(a: list):
    a = [0] + a
    penalty = [0] * len(a)
    prev = [None] * len(a)

    for i in range(1,len(a)):
        minimum_val = penalty[0] + (200 - (a[i] - a[0]))**2
        minimum_index = 0
        for x in range(1,i):
            possible_min = penalty[x] + (200 - (a[i] - a[x]))**2
            if possible_min < minimum_val:
                minimum_val = possible_min
                minimum_index = x
        penalty[i] = minimum_val
        prev[i] = minimum_index

    
    i = len(a) - 1
    sequence = [i]
    while prev[i] != None:
        i = prev[i]
        sequence.append(i)
    sequence.reverse()
        
    return sequence
```

Since you are iterating through n hotels, and for each hotel you are checking n-1 previous ones, the total runtime would be $O(n^2)$