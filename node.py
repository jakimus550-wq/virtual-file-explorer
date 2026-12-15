class Node:
    next_id = 1  

    def __init__(self, name, node_type, size=0, parent=None, target=None):
        self.id = Node.next_id
        Node.next_id += 1

        self.name = name
        self.type = node_type
        self.size = size
        self.parent = parent
        self.target = target
        self.bst = None
        self.is_deleted = False