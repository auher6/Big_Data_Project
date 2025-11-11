def space_saving(stream, k):
    """
    Space-Saving algorithm for approximate heavy hitters.
    Maintains k counters with (count, error) tuples.
    """
    counters = {}
    for item in stream:
        if item in counters:
            count, error = counters[item]
            counters[item] = (count + 1, error)
        elif len(counters) < k:
            counters[item] = (1, 0)
        else:
            # Replace the item with minimum count
            min_key, (min_count, min_error) = min(counters.items(), key=lambda x: x[1][0])
            del counters[min_key]
            counters[item] = (min_count + 1, min_count)
    return counters
