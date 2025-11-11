def misra_gries(stream, k):
    """Misra–Gries algorithm for finding heavy hitters in a stream."""
    counters = {}
    for item in stream:
        #If the item is in our list, add to the estimated count
        if item in counters:
            counters[item] += 1
        #If we have space to add it, add to the list
        elif len(counters) < k - 1:
            counters[item] = 1
        #Not found and no space, decrement all counts by 1
        else:
            for key in list(counters.keys()):
                counters[key] -= 1
                if counters[key] == 0:
                    del counters[key]
    return counters

