class BTreeNode:
    def __init__(self, leaf=True):
        self.keys = []         
        self.children = []  
        self.leaf = leaf

class BTree:
    def __init__(self, order=3):
        self.order = order
        self.root = BTreeNode(leaf=True)
        self.visited_count = 0
