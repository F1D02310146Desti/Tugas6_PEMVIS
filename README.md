# Post Manager — Tugas Pemrograman Visual
## Multi-Threading & REST API dengan PySide6



## Nama : Muh. Rizky Destiawansyah
## NIM : F1D02310146
## Kelas : D
---

## Struktur File (Separation of Concerns)

```
post_manager/
├── api_service.py   ← Layer Data     : semua logika HTTP request
├── api_worker.py    ← Layer Thread   : jalankan service di QThread terpisah
├── dialogs.py       ← Layer UI       : dialog form tambah/edit post
├── main.py          ← Orkestrator    : window utama & entry point
└── README.md
```

---

## Cara Menjalankan

### 1. Install dependensi
```bash
pip install PySide6 requests
```

### 2. Jalankan aplikasi
```bash
python main.py
```

### (Opsional) Uji API tanpa UI
```bash
python api_service.py
```

---

## Fitur Aplikasi

| Fitur | Keterangan |
|-------|-----------|
| Tampilkan Posts | Ambil semua posts via GET, tampil di tabel (ID, Title, Author, Status) |
| Detail Post | Klik baris → panel kanan tampilkan detail lengkap + komentar |
| Tambah Post | Form input POST data baru, tampilkan ID dari server |
| Edit Post | Pilih baris → form terisi data lama → kirim PUT ke server |
| Hapus Post | Konfirmasi dialog → DELETE (cascade, komentar ikut terhapus) |
| Threading | Semua API call di QThread terpisah — UI tidak pernah freeze |
| State Handling | Status loading (biru), sukses (hijau), error (merah), kosong (oranye) |
| Validasi 422 | Slug duplikat & error server ditampilkan ke user secara detail |

---

## API Endpoint yang Digunakan

| Operasi | Method | Endpoint |
|---------|--------|----------|
| Ambil semua posts | GET | `/api/posts` |
| Ambil detail post | GET | `/api/posts/{id}` |
| Tambah post baru | POST | `/api/posts` |
| Update post | PUT | `/api/posts/{id}` |
| Hapus post | DELETE | `/api/posts/{id}` |

Base URL: `https://api.pahrul.my.id`

---

## Pola Arsitektur

```
User klik tombol
    ↓
main.py (_run_worker)
    ↓
api_worker.py (QThread + ApiWorker)
    ↓
api_service.py (requests.get/post/put/delete)
    ↓
Signal success/error → kembali ke main.py → update UI
```

**Aturan dependency:** main → dialogs + api_worker → api_service  
File di layer bawah tidak boleh mengimport file di layer atas.
