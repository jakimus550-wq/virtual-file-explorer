class BTreeNode:
    def __init__(self, leaf=True):
        self.keys = []
        self.children = []
        self.leaf = leaf

# Tulis 3 baris catatan aturan order = 3 milikmu di sini
# 1. Setiap node (kecuali root) harus memiliki minimal (order//2) keys
# 2. Setiap node harus memiliki maksimal (order-1) keys
# 3. Setiap node (kecuali leaf) harus memiliki jumlah children yang sama dengan jumlah keys + 1
class BTree:
    def __init__(self, order=3):
        self.order = order
        self.root = BTreeNode(leaf=True)
        self.visited_count = 0

    def search(self, key):
        self.visited_count = 0
        return self._search(self.root, key)

    def _search(self, node, key):
        self.visited_count += 1
        i = 0
        while i < len(node.keys) and key > node.keys[i]:
            i += 1

        if i < len(node.keys) and node.keys[i] == key:
            return (node, i)

        if node.leaf:
            return None

        return self._search(node.children[i], key)
