class DirectedGraph:
    def __init__(self):
        self.nodes = []   # Menyimpan daftar objek Node
        self.edges = []   # Adjacency list sejajar dengan self.nodes: [[dst_node, edge_type], ...]

    def _find_index(self, node_id):
        for i in range(len(self.nodes)):
            if self.nodes[i].id == node_id:
                return i
        return -1

    def add_node(self, node):
        if self._find_index(node.id) == -1:
            self.nodes.append(node)
            self.edges.append([])

    def add_edge(self, src_node, dst_node, edge_type):
        self.add_node(src_node)
        self.add_node(dst_node)
        idx = self._find_index(src_node.id)

        for edge in self.edges[idx]:
            if edge[0].id == dst_node.id and edge[1] == edge_type:
                return
        self.edges[idx].append([dst_node, edge_type])

    def remove_edge(self, src_node, dst_node, edge_type=None):
        idx = self._find_index(src_node.id)
        if idx == -1:
            return

        new_edges = []
        for edge in self.edges[idx]:
            match_dst = edge[0].id == dst_node.id
            match_type = edge_type is None or edge[1] == edge_type
            if not (match_dst and match_type):
                new_edges.append(edge)
        self.edges[idx] = new_edges

    def remove_node(self, node):
        idx = self._find_index(node.id)
        if idx != -1:
            self.nodes.pop(idx)
            self.edges.pop(idx)

        for i in range(len(self.edges)):
            filtered = []
            for edge in self.edges[i]:
                if edge[0].id != node.id:
                    filtered.append(edge)
            self.edges[i] = filtered

    def get_children(self, node):
        idx = self._find_index(node.id)
        if idx == -1:
            return []

        children = []
        for dst_node, edge_type in self.edges[idx]:
            if edge_type == "containment" and not dst_node.is_deleted:
                children.append(dst_node)
        return children

    def render_tree(self, root_node, follow_links=False):
        lines = [root_node.name]
        visited = [root_node.id]
        children = self.get_children(root_node)
        for i in range(len(children)):
            is_last = (i == len(children) - 1)
            self._dfs_tree(children[i], "", is_last, follow_links, visited, lines)
        return "\n".join(lines)

    def _dfs_tree(self, node, prefix, is_last, follow_links, visited, lines):
        connector = "└── " if is_last else "├── "
        next_prefix = prefix + ("    " if is_last else "│   ")

        if node.type == "symlink":
            target = node.target
            if target is None or target.is_deleted:
                lines.append(f"{prefix}{connector}{node.name} -> [broken]")
                return

            if follow_links:
                if target.id in visited:
                    lines.append(f"{prefix}{connector}{node.name} -> {target.name} [cycle]")
                    return

                lines.append(f"{prefix}{connector}{node.name} -> {target.name}")
                new_visited = visited + [target.id]

                if target.type == "folder":
                    target_children = self.get_children(target)
                    for i in range(len(target_children)):
                        child_last = (i == len(target_children) - 1)
                        self._dfs_tree(target_children[i], next_prefix, child_last, follow_links, new_visited, lines)
                elif target.type == "symlink":
                    self._dfs_tree(target, next_prefix, True, follow_links, new_visited, lines)
            else:
                lines.append(f"{prefix}{connector}{node.name} -> {target.name}")
            return

        lines.append(f"{prefix}{connector}{node.name}")
        if node.type == "folder":
            children = self.get_children(node)
            new_visited = visited + [node.id]
            for i in range(len(children)):
                child_last = (i == len(children) - 1)
                self._dfs_tree(children[i], next_prefix, child_last, follow_links, new_visited, lines)
