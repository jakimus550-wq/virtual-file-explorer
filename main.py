import random
import sys

from node import Node
from hash_table import HashTable
from bst import BST
from btree import BTree
from graph import DirectedGraph

sys.setrecursionlimit(2500)


class VirtualFileExplorer:
    def __init__(self, btree_order=3):
        self.hash_table = HashTable()
        self.id_map = HashTable()
        self.btree = BTree(order=btree_order)
        self.graph = DirectedGraph()

        self.root = Node("/", "folder")
        self.root.bst = BST()
        self.cwd = self.root
        self.cwd_path = "/"

        self.hash_table.insert("/", self.root)
        self.id_map.insert(str(self.root.id), self.root)
        self.graph.add_node(self.root)

    def _is_valid_name(self, name):
        if name == "" or name in (".", "..") or "/" in name:
            return False
        return True

    def resolve_path(self, raw_path):
        if raw_path == "":
            return self.cwd_path

        if raw_path.startswith("/"):
            combined = raw_path
        else:
            if self.cwd_path == "/":
                combined = "/" + raw_path
            else:
                combined = self.cwd_path + "/" + raw_path

        parts = combined.split("/")
        stack = []
        for part in parts:
            if part == "" or part == ".":
                continue
            elif part == "..":
                if len(stack) > 0:
                    stack.pop()
            else:
                stack.append(part)

        if len(stack) == 0:
            return "/"
        return "/" + "/".join(stack)

    def get_full_path(self, node):
        if node.parent is None:
            return "/"
        parts = []
        current = node
        while current.parent is not None:
            parts.append(current.name)
            current = current.parent
        parts.reverse()
        return "/" + "/".join(parts)

    def _follow_symlink(self, node):
        visited = []
        current = node
        while current is not None and current.type == "symlink":
            if current.id in visited:
                print("Error: Symlink membentuk cycle.")
                return None
            visited.append(current.id)
            if current.target is None or current.target.is_deleted:
                print("Error: Symlink rusak [broken].")
                return None
            current = current.target
        return current

    def cmd_mkdir(self, name):
        if not self._is_valid_name(name):
            print(f"Error: Nama folder '{name}' tidak valid.")
            return
        if self.cwd.bst.search(name) is not None:
            print(f"Error: Nama '{name}' sudah ada di folder ini.")
            return

        folder = Node(name, "folder", size=0, parent=self.cwd)
        folder.bst = BST()
        full_path = self.get_full_path(folder)

        self.cwd.bst.insert(folder)
        self.hash_table.insert(full_path, folder)
        self.id_map.insert(str(folder.id), folder)
        self.graph.add_node(folder)
        self.graph.add_edge(self.cwd, folder, "containment")
        print(f"Folder dibuat: {full_path}")

    def cmd_touch(self, name, size):
        if not self._is_valid_name(name):
            print(f"Error: Nama file '{name}' tidak valid.")
            return
        if size < 0:
            print("Error: Ukuran file tidak boleh negatif.")
            return
        if self.cwd.bst.search(name) is not None:
            print(f"Error: Nama '{name}' sudah ada di folder ini.")
            return

        file_node = Node(name, "file", size=size, parent=self.cwd)
        full_path = self.get_full_path(file_node)

        self.cwd.bst.insert(file_node)
        self.hash_table.insert(full_path, file_node)
        self.id_map.insert(str(file_node.id), file_node)
        self.graph.add_node(file_node)
        self.graph.add_edge(self.cwd, file_node, "containment")
        self.btree.insert((size, file_node.id))
        print(f"File dibuat: {full_path} ({size} B)")

    def cmd_cd(self, raw_path):
        target_path = self.resolve_path(raw_path)
        node = self.hash_table.get(target_path)
        if node is None or node.is_deleted:
            print(f"Error: Path '{raw_path}' tidak ditemukan.")
            return

        if node.type == "symlink":
            node = self._follow_symlink(node)
            if node is None:
                return

        if node.type != "folder":
            print(f"Error: '{raw_path}' bukan folder.")
            return

        self.cwd = node
        self.cwd_path = self.get_full_path(node)

    def cmd_ls(self):
        items = self.cwd.bst.inorder()
        if len(items) == 0:
            print("(kosong)")
            return
        for item in items:
            if item.type == "folder":
                print(f"{item.name}/")
            elif item.type == "symlink":
                if item.target is None or item.target.is_deleted:
                    print(f"{item.name} -> [broken]")
                else:
                    print(f"{item.name} -> {item.target.name}")
            else:
                print(f"{item.name} ({item.size} B)")

    def cmd_stat(self, raw_path):
        target_path = self.resolve_path(raw_path)
        node = self.hash_table.get(target_path)
        if node is None:
            print(f"Error: Path '{raw_path}' tidak ditemukan.")
            return

        print(f"ID   : {node.id}")
        print(f"Nama : {node.name}")
        print(f"Path : {target_path}")
        print(f"Tipe : {node.type}")
        print(f"Size : {node.size} B")
        if node.type == "symlink":
            if node.target is None or node.target.is_deleted:
                print("Link : [broken]")
            else:
                print(f"Link : {self.get_full_path(node.target)}")

    def cmd_ln(self, target_arg, link_name):
        if not self._is_valid_name(link_name):
            print(f"Error: Nama symlink '{link_name}' tidak valid.")
            return
        if self.cwd.bst.search(link_name) is not None:
            print(f"Error: Nama '{link_name}' sudah ada di folder ini.")
            return

        target_path = self.resolve_path(target_arg)
        target_node = self.hash_table.get(target_path)
        if target_node is None or target_node.is_deleted:
            print(f"Error: Target '{target_arg}' tidak ditemukan.")
            return

        link_node = Node(link_name, "symlink", size=0, parent=self.cwd, target=target_node)
        full_path = self.get_full_path(link_node)

        self.cwd.bst.insert(link_node)
        self.hash_table.insert(full_path, link_node)
        self.id_map.insert(str(link_node.id), link_node)
        self.graph.add_node(link_node)
        self.graph.add_edge(self.cwd, link_node, "containment")
        self.graph.add_edge(link_node, target_node, "symlink")
        print(f"Symlink dibuat: {full_path} -> {target_path}")

    def cmd_find(self, min_size, max_size):
        if min_size < 0 or max_size < 0:
            print("Error: Rentang ukuran tidak boleh negatif.")
            return
        if min_size > max_size:
            print("Error: Nilai min tidak boleh lebih besar dari max.")
            return

        keys = self.btree.range_search(min_size, max_size)
        if len(keys) == 0:
            print(f"Tidak ada file pada rentang {min_size}..{max_size} B.")
        else:
            for size, node_id in keys:
                node = self.id_map.get(str(node_id))
                if node is not None:
                    print(f"{self.get_full_path(node)} ({size} B) [id={node_id}]")
                else:
                    print(f"[id={node_id}] ({size} B)")
        print(f"(B-Tree order={self.btree.order}, node dikunjungi={self.btree.visited_count})")

    def cmd_tree(self, follow_links=False):
        print(self.graph.render_tree(self.cwd, follow_links=follow_links))

    def cmd_rm(self, name):
        target = self.cwd.bst.search(name)
        if target is None:
            print(f"Error: '{name}' tidak ditemukan di folder ini.")
            return

        if target.type == "folder" and len(target.bst.inorder()) > 0:
            print(f"Error: Folder '{name}' tidak kosong. Hapus isinya terlebih dahulu.")
            return

        full_path = self.get_full_path(target)
        target.is_deleted = True

        self.cwd.bst.delete(name)
        self.hash_table.delete(full_path)
        self.id_map.delete(str(target.id))
        self.graph.remove_edge(self.cwd, target, "containment")
        self.graph.remove_node(target)

        if target.type == "file":
            self.btree.delete((target.size, target.id))

        print(f"Dihapus: {full_path}")

    def run_bst_experiment(self):
        names = [f"file_{i:04d}.txt" for i in range(1000)]

        bst_sorted = BST()
        total_insert_sorted = 0
        for name in names:
            bst_sorted.insert(Node(name, "file"))
            total_insert_sorted += bst_sorted.visited_count

        total_search_sorted = 0
        for name in names:
            bst_sorted.search(name)
            total_search_sorted += bst_sorted.visited_count

        bst_sorted.search("file_0999.txt")
        worst_sorted = bst_sorted.visited_count

        random_names = names.copy()
        random.seed(42)
        random.shuffle(random_names)

        bst_random = BST()
        total_insert_random = 0
        for name in random_names:
            bst_random.insert(Node(name, "file"))
            total_insert_random += bst_random.visited_count

        total_search_random = 0
        for name in names:
            bst_random.search(name)
            total_search_random += bst_random.visited_count

        bst_random.search("file_0999.txt")
        worst_random = bst_random.visited_count

        print("=== Eksperimen 1: BST (1.000 nama) ===")
        print(
            f"Terurut -> tinggi: {bst_sorted.height()}, "
            f"rata2 insert visited: {total_insert_sorted / 1000:.2f}, "
            f"rata2 search visited: {total_search_sorted / 1000:.2f}, "
            f"search 'file_0999.txt': {worst_sorted}"
        )
        print(
            f"Acak    -> tinggi: {bst_random.height()}, "
            f"rata2 insert visited: {total_insert_random / 1000:.2f}, "
            f"rata2 search visited: {total_search_random / 1000:.2f}, "
            f"search 'file_0999.txt': {worst_random}"
        )

    def run_btree_experiment(self):
        random.seed(42)
        sample_keys = [(random.randint(1, 10000), i + 1) for i in range(1000)]
        ranges = [(500, 500), (1000, 1200), (2000, 5000)]

        print("=== Eksperimen 2: B-Tree (1.000 file, size 1..10000) ===")
        for order in [3, 16, 128]:
            bt = BTree(order=order)
            for key in sample_keys:
                bt.insert(key)
            print(f"\nOrder {order}:")
            for min_s, max_s in ranges:
                found = bt.range_search(min_s, max_s)
                print(
                    f"  find {min_s}..{max_s} -> hasil: {len(found)}, "
                    f"node dikunjungi: {bt.visited_count}"
                )

    def print_help(self):
        print("Perintah tersedia:")
        print("  mkdir <name>               - Buat folder")
        print("  touch <name> --size <n>    - Buat file dengan ukuran n")
        print("  cd <path>                  - Pindah folder")
        print("  ls                         - Tampilkan isi folder (urut nama)")
        print("  stat <path>                - Lihat metadata via hash table")
        print("  ln <target> <name>         - Buat symlink")
        print("  tree [--follow-links]      - Tampilkan hierarki folder")
        print("  find --size <min>..<max>   - Range search ukuran file (B-Tree)")
        print("  rm <name>                  - Hapus file, symlink, atau folder kosong")
        print("  exp <bst|btree>            - Jalankan eksperimen performa")
        print("  help                       - Tampilkan bantuan")
        print("  exit                       - Keluar")

    def run_command(self, raw_line):
        tokens = raw_line.strip().split()
        if len(tokens) == 0:
            return True

        cmd = tokens[0]

        if cmd in ("exit", "quit"):
            return False
        elif cmd == "help":
            self.print_help()
        elif cmd == "mkdir":
            if len(tokens) != 2:
                print("Format: mkdir <name>")
            else:
                self.cmd_mkdir(tokens[1])
        elif cmd == "touch":
            if len(tokens) == 2:
                self.cmd_touch(tokens[1], 0)
            elif len(tokens) == 4 and tokens[2] == "--size":
                try:
                    size = int(tokens[3])
                    self.cmd_touch(tokens[1], size)
                except ValueError:
                    print("Error: Ukuran harus berupa bilangan bulat.")
            else:
                print("Format: touch <name> --size <n>")
        elif cmd == "cd":
            if len(tokens) != 2:
                print("Format: cd <path>")
            else:
                self.cmd_cd(tokens[1])
        elif cmd == "ls":
            if len(tokens) != 1:
                print("Format: ls")
            else:
                self.cmd_ls()
        elif cmd == "stat":
            if len(tokens) != 2:
                print("Format: stat <path>")
            else:
                self.cmd_stat(tokens[1])
        elif cmd == "ln":
            if len(tokens) != 3:
                print("Format: ln <target> <name>")
            else:
                self.cmd_ln(tokens[1], tokens[2])
        elif cmd == "find":
            if len(tokens) == 3 and tokens[1] == "--size" and ".." in tokens[2]:
                bounds = tokens[2].split("..")
                if len(bounds) != 2:
                    print("Format: find --size <min>..<max>")
                    return True
                try:
                    min_size = int(bounds[0])
                    max_size = int(bounds[1])
                    self.cmd_find(min_size, max_size)
                except ValueError:
                    print("Error: Nilai min dan max harus bilangan bulat.")
            else:
                print("Format: find --size <min>..<max>")
        elif cmd == "tree":
            if len(tokens) == 1:
                self.cmd_tree(follow_links=False)
            elif len(tokens) == 2 and tokens[1] == "--follow-links":
                self.cmd_tree(follow_links=True)
            else:
                print("Format: tree [--follow-links]")
        elif cmd == "rm":
            if len(tokens) != 2:
                print("Format: rm <name>")
            else:
                self.cmd_rm(tokens[1])
        elif cmd == "exp":
            if len(tokens) == 2 and tokens[1] == "bst":
                self.run_bst_experiment()
            elif len(tokens) == 2 and tokens[1] == "btree":
                self.run_btree_experiment()
            else:
                print("Format: exp <bst|btree>")
        else:
            print(f"Perintah tidak dikenal: '{cmd}'. Ketik 'help' untuk daftar perintah.")

        return True

    def run_cli(self):
        print(f"CLI Virtual File Explorer (B-Tree order={self.btree.order})")
        print("Ketik 'help' untuk bantuan atau 'exit' untuk keluar.")
        while True:
            try:
                raw_line = input(f"vfs:{self.cwd_path}> ")
            except (EOFError, KeyboardInterrupt):
                print()
                break
            if not self.run_command(raw_line):
                break


def parse_cli_order():
    if len(sys.argv) == 3 and sys.argv[1] == "--order":
        try:
            order = int(sys.argv[2])
            if order < 3:
                raise ValueError
            return order
        except ValueError:
            print("Order tidak valid (minimal 3). Menggunakan default order=3.")
    return 3


if __name__ == "__main__":
    explorer = VirtualFileExplorer(btree_order=parse_cli_order())
    explorer.run_cli()
