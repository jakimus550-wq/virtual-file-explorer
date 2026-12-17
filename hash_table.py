class HashTable:
    def __init__(self, capacity=17):
        self.capacity = capacity
        self.size = 0
        self.buckets = [[] for _ in range(self.capacity)]

    def _hash(self, key):
        hash_val = 0
        prime = 31
        for char in key:
            hash_val = (hash_val * prime + ord(char)) % self.capacity
        return hash_val

    def insert(self, path, node):
        index = self._hash(path)
        bucket = self.buckets[index]

        for i in range(len(bucket)):
            if bucket[i][0] == path:
                bucket[i][1] = node
                return

        bucket.append([path, node])
        self.size += 1

        if (self.size / self.capacity) > 0.75:
            self._resize()

    def get(self, path):
        index = self._hash(path)
        bucket = self.buckets[index]
        for pair in bucket:
            if pair[0] == path:
                return pair[1]
        return None

    def delete(self, path):
        index = self._hash(path)
        bucket = self.buckets[index]
        for i in range(len(bucket)):
            if bucket[i][0] == path:
                bucket.pop(i)
                self.size -= 1
                return True
        return False

    def _resize(self):
        old_buckets = self.buckets
        self.capacity = self.capacity * 2 + 1
        self.buckets = [[] for _ in range(self.capacity)]
        self.size = 0

        for bucket in old_buckets:
            for path, node in bucket:
                self.insert(path, node)
