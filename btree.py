class BTreeNode:
    def __init__(self, leaf=True):
        self.keys = []
        self.children = []
        self.leaf = leaf


# Aturan B-Tree dengan order m:
# 1. Setiap node kecuali root memiliki minimal (m - 1) // 2 keys
# 2. Setiap node memiliki maksimal m - 1 keys
# 3. Setiap node non-leaf memiliki jumlah children = jumlah keys + 1
class BTree:
    def __init__(self, order=3):
        if order < 3:
            raise ValueError("Order B-Tree minimal 3")
        self.order = order
        self.root = BTreeNode(leaf=True)
        self.visited_count = 0
        self.deleted = []  # Lazy deletion menggunakan list (tanpa built-in set/dict)

    def search(self, key):
        self.visited_count = 0
        found = self._search(self.root, key)
        if found is None or key in self.deleted:
            return None
        return found

    def delete(self, key):
        if self.search(key) is not None:
            self.deleted.append(key)
            return True
        return False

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

    def insert(self, key):
        if key in self.deleted:
            self.deleted.remove(key)
            return

        self._insert(self.root, key)
        if len(self.root.keys) >= self.order:
            new_root = BTreeNode(leaf=False)
            new_root.children.append(self.root)
            self._split_child(new_root, 0)
            self.root = new_root

    def _insert(self, node, key):
        i = 0
        while i < len(node.keys) and key > node.keys[i]:
            i += 1

        if node.leaf:
            node.keys.insert(i, key)
        else:
            self._insert(node.children[i], key)
            if len(node.children[i].keys) >= self.order:
                self._split_child(node, i)

    def _split_child(self, parent, index):
        full_child = parent.children[index]
        mid = len(full_child.keys) // 2
        mid_key = full_child.keys[mid]

        right_child = BTreeNode(leaf=full_child.leaf)
        right_child.keys = full_child.keys[mid + 1:]
        full_child.keys = full_child.keys[:mid]

        if not full_child.leaf:
            right_child.children = full_child.children[mid + 1:]
            full_child.children = full_child.children[:mid + 1]

        parent.keys.insert(index, mid_key)
        parent.children.insert(index + 1, right_child)

    def range_search(self, min_size, max_size):
        self.visited_count = 0
        if min_size > max_size or len(self.root.keys) == 0:
            return []
        results = []
        self._range_search(self.root, min_size, max_size, results)
        return results

    def _range_search(self, node, min_size, max_size, results):
        self.visited_count += 1
        for i in range(len(node.keys)):
            key = node.keys[i]
            if not node.leaf and min_size <= key[0]:
                self._range_search(node.children[i], min_size, max_size, results)

            if min_size <= key[0] <= max_size and key not in self.deleted:
                results.append(key)

            if key[0] > max_size:
                return

        if not node.leaf and node.keys[-1][0] <= max_size:
            self._range_search(node.children[len(node.keys)], min_size, max_size, results)
