# Final-Project-04
Website untuk Final Project DDP1B Kelompok 04

## Bank Soal Fasilkom UI

Bank Soal Fasilkom UI adalah website kumpulan soal latihan dan ujian untuk mahasiswa Fasilkom UI. Asisten dosen (asdos) mengunggah soal, dan mahasiswa dapat mencari serta mengakses soal-soal tersebut dengan mudah.

### Fitur
- **Login dengan SSO UI (Simulasi)** — masuk menggunakan akun UI.
- **Telusuri soal per semester dan mata kuliah** — mulai dari semester, pilih mata kuliah, lalu lihat daftar soalnya.
- **Filter kategori** — Pre-Class Quiz, Post-Class Quiz, Latihan Asistensi / Lab, UTS, UAS, dan lainnya.
- **Urut berdasarkan tahun** — soal terbaru tampil paling atas.
- **Soal dan pembahasan** — setiap soal memiliki link file soal, dan bisa dilengkapi link pembahasan.
- **Dashboard asdos** — asdos dapat menambah, mengubah, dan menghapus soal.

### Teknologi
Django, SQLite, dan Tailwind CSS.

## Dependensi

Yang perlu disiapkan cuma Python 3.12 ke atas, karena Django 6 sudah tidak bisa dipakai di versi Python yang lebih lama. Library yang dipakai hanya Django 6.1.4 (ada di `requirements.txt`). Database pakai SQLite yang sudah ikut terpasang bersama Python, dan Tailwind diambil dari CDN, jadi tidak perlu install Node.js atau npm.

## Instalasi

Clone dulu repo ini, lalu masuk ke foldernya.

```bash
git clone git@github.com:TANXORIGYNN/Final-Project-04.git
cd Final-Project-04
```

Buat virtual environment dan aktifkan.

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate
```

Install Django dari `requirements.txt`.

```bash
pip install -r requirements.txt
```

File `db.sqlite3` tidak ikut di-push ke repo, jadi database perlu dibuat sendiri. Setelah itu isi data semester dan mata kuliah pakai command `seed_kurikulum` yang sudah kami siapkan.

```bash
python manage.py migrate
python manage.py seed_kurikulum
```

Kalau mau mengelola data lewat halaman admin Django, buat juga akun superuser.

```bash
python manage.py createsuperuser
```

## Cara Menjalankan

Dengan virtual environment yang masih aktif, jalankan server:

```bash
python manage.py runserver
```

Lalu buka `http://127.0.0.1:8000/` di browser.

Login SSO di project ini masih simulasi. Akun yang bisa dipakai ada di variabel `AKUN_SSO_SIMULASI` di file `banksoal/views_auth.py`.

Secara default semua akun masuk sebagai mahasiswa. Untuk mencoba dashboard asdos, buka `/admin`, login dengan akun superuser, lalu tambahkan NPM akun tersebut ke **Whitelist Asdos**. Setelah logout dan login lagi, akun itu sudah jadi asdos.
