# CLI Virtual File Explorer

Proyek studi kasus mata kuliah **Algoritma & Struktur Data** berupa simulasi *file explorer* berbasis CLI yang berjalan sepenuhnya di memori (*in-memory*), tanpa membaca maupun memodifikasi disk asli. Seluruh struktur data inti diimplementasikan dari nol menggunakan Python tanpa *built-in* `dict`, `set`, maupun *library* *map*/*tree*/*graph* (hanya menggunakan `list` dan tipe data dasar).

## Anggota Kelompok
- **Zaki Musthafa** (`1519625057`) — `[pembagian peran, mis. hash_table.py, bst.py, pengujian]`
- **Bintang Firaas Ramadhan** (`1519625055`) — `[pembagian peran, mis. btree.py, graph.py, node.py]`
- **Integrasi bersama:** `main.py`, eksperimen, dokumentasi, dan video demo.

## Struktur File
| File | Fungsi |
| --- | --- |
| `node.py` | Definisi kelas `Node` (ID unik, nama, tipe `folder`/`file`/`symlink`, ukuran, *parent*, *target*, referensi BST folder, status `is_deleted`). |
| `hash_table.py` | Implementasi `HashTable` dengan metode *chaining* dan *auto-resize* (`capacity * 2 + 1`) saat *load factor* `> 0.75`. |
| `bst.py` | Implementasi `BST` (satu instance per folder) untuk menyimpan isi folder terurut berdasarkan nama, lengkap dengan `delete` (0/1/2 *child*), `height()`, dan `visited_count`. |
| `btree.py` | Implementasi `BTree` dengan *order* dinamis (`order >= 3`), *key* `(size, node_id)`, *split*, *range search* inklusif, dan *lazy deletion* berbasis `list`. |
| `graph.py` | Implementasi `DirectedGraph` (*adjacency list*) untuk *edge* `containment` dan `symlink`, dilengkapi deteksi *cycle* dan *broken link* pada traversal `tree`. |
| `main.py` | Antarmuka CLI (`VirtualFileExplorer`), integrasi seluruh indeks, validasi *path*, serta perintah eksperimen. |

## Struktur Data Wajib
1. **Hash Table (`hash_table.py`)** — Memetakan *full path* (serta `str(node.id)` pada indeks bantu `id_map`) ke objek `Node`; kapasitas awal 17, *polynomial rolling hash* (prima 31), *resize* otomatis saat `size / capacity > 0.75`.
2. **Binary Search Tree (`bst.py`)** — Satu BST di tiap folder untuk pengurutan alfabetis (`ls`) dan pengecekan duplikat nama.
3. **B-Tree (`btree.py`)** — Indeks global ukuran file dengan *key* `(size, node.id)` dan *order* yang bisa dikonfigurasi lewat argumen `--order`.
4. **Directed Graph (`graph.py`)** — Menyimpan relasi `containment` (folder ke isi) dan `symlink` (link ke target) untuk mendukung traversal hierarki tanpa *infinite loop*.

## Prasyarat & Cara Menjalankan
- **Python 3.x** (hanya memakai modul standar `sys` dan `random`).

Jalankan dari direktori proyek:
```bash
python main.py

python main.py --order 16
python main.py --order 128
```

## Daftar Perintah CLI
| Perintah | Deskripsi |
| --- | --- |
| `mkdir <name>` | Membuat folder baru; nama duplikat dalam satu folder ditolak. |
| `touch <name> --size <n>` | Membuat file baru berukuran `n` byte (atau `touch <name>` untuk ukuran 0). |
| `cd <path>` | Berpindah direktori (mendukung path relatif `.`, `..`, absolut `/`, dan symlink). |
| `ls` | Menampilkan isi folder aktif terurut alfabetis (*in-order traversal* BST). |
| `stat <path>` | Menampilkan metadata *node* melalui lookup Hash Table. |
| `ln <target> <name>` | Membuat *symlink* menuju file atau folder target. |
| `tree [--follow-links]` | Menampilkan hierarki folder; menandai `[cycle]` jika ada siklus dan `[broken]` jika target terhapus. |
| `find --size <min>..<max>` | Pencarian rentang ukuran inklusif pada B-Tree dan menampilkan jumlah *node* yang dikunjungi. |
| `rm <name>` | Menghapus file, *symlink*, atau folder kosong, lalu memperbarui semua indeks. |
| `exp bst` | Menjalankan Eksperimen 1 (1.000 nama terurut vs acak pada BST). |
| `exp btree` | Menjalankan Eksperimen 2 (B-Tree order 3, 16, dan 128 pada 1.000 file). |
| `help` / `exit` | Menampilkan bantuan atau keluar dari program. |

## Catatan Pengujian & Eksperimen
- `main.py` mengatur `sys.setrecursionlimit(2500)` agar *insert*/*search* rekursif pada 1.000 nama terurut di BST (tinggi pohon = 1.000) tidak memicu `RecursionError`.
- Penghapusan B-Tree menggunakan *lazy deletion* (disimpan di `list` `self.deleted`), sehingga entri terhapus tidak muncul pada `find` maupun `search`.
- Untuk menjalankan skenario eksperimen, ketik `exp bst` dan `exp btree` langsung di prompt `vfs:/>`.