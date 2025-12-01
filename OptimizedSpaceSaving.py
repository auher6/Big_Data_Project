import heapq

class SpaceSaving:
    def __init__(self, k):
        self.k = k
        self.counters = {}
        self.heap = []

    def update(self, item):
        if item in self.counters:
            count, error = self.counters[item]
            new_count = count + 1
            self.counters[item] = (new_count, error)
            heapq.heappush(self.heap, (new_count, item))
            return

        if len(self.counters) < self.k:
            self.counters[item] = (1, 0)
            heapq.heappush(self.heap, (1, item))
            return

        while True:
            min_count, min_item = heapq.heappop(self.heap)
            real_count, _ = self.counters[min_item]
            if real_count == min_count:
                break

        del self.counters[min_item]
        new_count = min_count + 1
        self.counters[item] = (new_count, min_count)
        heapq.heappush(self.heap, (new_count, item))

    def topk(self, k=None):
        if k is None:
            k = self.k
        return sorted(self.counters.items(), key=lambda x: x[1][0], reverse=True)[:k]
