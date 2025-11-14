class MisraGries:
    def __init__(self, k):
        self.k = k
        self.counters = {}

    def update(self, item):
        if item in self.counters:
            self.counters[item] += 1
        elif len(self.counters) < self.k - 1:
            self.counters[item] = 1
        else:
            to_delete = []
            for key in self.counters:
                self.counters[key] -= 1
                if self.counters[key] == 0:
                    to_delete.append(key)
            for key in to_delete:
                del self.counters[key]

    def topk(self):
        return sorted(self.counters.items(), key=lambda x: x[1], reverse=True)

