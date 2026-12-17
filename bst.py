class BSTNode:
    def __init__(self, data):
        self.data = data  
        self.left = None
        self.right = None


class BST:
    def __init__(self):
        self.root = None
        self.visited_count = 0

    def insert(self, file_node):
        self.visited_count = 0
        self.root = self._insert(self.root, file_node)

    def _insert(self, current, file_node):
        if current is None:
            return BSTNode(file_node)

        self.visited_count += 1
        if file_node.name < current.data.name:
            current.left = self._insert(current.left, file_node)
        elif file_node.name > current.data.name:
            current.right = self._insert(current.right, file_node)
        return current

    def search(self, name):
        self.visited_count = 0
        return self._search(self.root, name)

    def _search(self, current, name):
        if current is None:
            return None

        self.visited_count += 1
        if name == current.data.name:
            return current.data
        elif name < current.data.name:
            return self._search(current.left, name)
        else:
            return self._search(current.right, name)

    def delete(self, name):
        self.root = self._delete(self.root, name)

    def _delete(self, current, name):
        if current is None:
            return None

        if name < current.data.name:
            current.left = self._delete(current.left, name)
        elif name > current.data.name:
            current.right = self._delete(current.right, name)
        else:
            # Kasus 1: 0 child
            if current.left is None and current.right is None:
                return None
            # Kasus 2: 1 child
            if current.left is None:
                return current.right
            if current.right is None:
                return current.left
            # Kasus 3: 2 children (ambil in-order successor dari subtree kanan)
            successor = self._find_min(current.right)
            current.data = successor.data
            current.right = self._delete(current.right, successor.data.name)

        return current

    def _find_min(self, current):
        while current.left is not None:
            current = current.left
        return current

    def inorder(self):
        result = []
        self._inorder(self.root, result)
        return result

    def _inorder(self, current, result):
        if current is not None:
            self._inorder(current.left, result)
            result.append(current.data)
            self._inorder(current.right, result)

    def height(self):
        return self._height(self.root)

    def _height(self, current):
        if current is None:
            return 0
        left_h = self._height(current.left)
        right_h = self._height(current.right)
        return 1 + (left_h if left_h > right_h else right_h)
