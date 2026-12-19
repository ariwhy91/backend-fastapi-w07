# Backend FastAPI — Web Application Development

Session 10 (Autentikasi JWT & Otorisasi Level Objek).

## Cara mengambil source code di step tertentu

Repo ini **tidak dipecah jadi banyak folder/branch per step**. Sebagai gantinya, setiap step praktikum yang sudah selesai ditandai dengan **tag**, sehingga kamu bisa mengambil kondisi source code persis di step manapun tanpa mengganggu riwayat keseluruhan.

Daftar tag yang tersedia bisa dilihat di halaman **[Tags](../../tags)** repo ini.

### Cara 1 — Download ZIP langsung (tanpa perlu tahu Git)

1. Buka halaman **[Tags](../../tags)**
2. Cari tag step yang kamu butuhkan (misal `step-07`)
3. Klik **Download ZIP** (atau `tar.gz`) di sebelah tag tersebut
4. Extract — isinya persis source code di akhir step itu, tidak tercampur step lain

Cara lain yang sama mudahnya: buka `https://github.com/ariwhy91/backend-fastapi-w07/tree/step-07` (ganti `step-07` dengan tag yang dimau), lalu klik tombol hijau **Code → Download ZIP** di halaman tersebut.

### Cara 2 — Clone + checkout (kalau sudah terbiasa Git)

```bash
git clone https://github.com/ariwhy91/backend-fastapi-w07.git
cd backend-fastapi-w07
git checkout step-07   # pindah ke kondisi step 7
git checkout step-08   # pindah ke kondisi step 8
```

Dengan cara ini kamu bisa pindah-pindah antar step kapan saja tanpa download ulang, dan bisa membandingkan perubahan antar step dengan:

```bash
git diff step-07 step-08
```

## Daftar tag

| Tag       | Kondisi di tag ini                                                                                                                                                                                                                                                                                                              |
| --------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `step-07` | Setup project, JWT auth (register/login), otorisasi objek **belum** ditutup — celah BOLA (Broken Object Level Authorization) masih terbuka, cocok untuk demo serangan                                                                                                                                                           |
| `step-08` | Celah BOLA di atas **sudah ditutup** — pengecekan kepemilikan objek + role admin ditambahkan                                                                                                                                                                                                                                    |
| `step-10` | Backend "rumah rentan" v0 (`v0.py`, `seed_v0.py`) ditambahkan — sandbox sengaja penuh celah untuk demo CSRF di Step 11 dan sebagai bahan diskusi kelas untuk celah lain (MD5, JWT secret hardcoded, dsb), tidak memengaruhi endpoint utama yang sudah aman                                                                      |
| `step-11` | Proteksi CSRF ditambahkan — login via cookie (`/auth/login-cookie`), `csrf_token`, endpoint `/saldo/kirim` yang wajib menyertakan header `X-CSRF-Token` untuk request yang berasal dari cookie                                                                                                                                  |
| `step-12` | Tiga celah terakhir ditutup — skema `UserPublik` dipakai di `GET /users` dan `GET /users/{user_id}` supaya `saldo`/`role` tidak lagi bocor ke user lain, endpoint `/users-dengan-pesanan` dikunci admin-only, dan rate limiting (10/menit) ditambahkan pada `/auth/login` serta `/auth/login-cookie` untuk mencegah brute force |

_(Catatan: tidak ada tag `step-09` di repo backend ini — Step 9 modul murni perubahan di sisi frontend `dashboard-vues5`, backend tidak berubah di step itu)_

_(tag untuk step berikutnya akan ditambahkan seiring materi berjalan)_

## Menjalankan project

Setiap tag adalah project FastAPI yang berdiri sendiri. Langkah umum menjalankannya:

```bash
python -m venv venv

# Windows
venv\Scripts\Activate.ps1
# Linux/Mac
source venv/bin/activate

pip install -r requirements.txt
```

Buat file `.env` di folder project (file ini sengaja tidak ikut di-commit ke repo, karena berisi kunci rahasia). Isinya minimal:

```
SECRET_KEY=ganti-dengan-string-acak-minimal-32-karakter
```

Pastikan PostgreSQL sudah berjalan (misalnya lewat Docker) dan koneksinya sesuai dengan yang dipakai di `database.py`, lalu jalankan migrasi dan seed data:

```bash
alembic upgrade head
python seed.py
```

Terakhir, jalankan server:

```bash
uvicorn main:app --reload
```

Buka `http://127.0.0.1:8000/docs` untuk mencoba API lewat Swagger UI.

## Catatan Penting

Tag `step-07` dan `step-08` masih memakai versi `requirements.txt` yang belum lengkap (dari sebelum Session 10 selesai). Kalau kamu checkout ke salah satu tag tersebut, `pip install -r requirements.txt` akan tetap JALAN tanpa error, tapi beberapa paket penting belum tercantum di situ, sehingga `uvicorn main:app --reload` akan gagal dengan `ModuleNotFoundError`. Tambahkan instalasi manual berikut setelah `pip install -r requirements.txt`:

```bash
pip install sqlalchemy psycopg[binary] alembic bcrypt PyJWT slowapi python-multipart
```

Tag `step-09` dan seterusnya sudah memakai `requirements.txt` yang lengkap, jadi tidak perlu langkah tambahan ini.
