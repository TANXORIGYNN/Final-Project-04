# Bank Soal Fasilkom UI

Website kumpulan soal latihan, kuis, UTS, UAS, pembahasan, dan pengumuman resmi Asisten Dosen untuk mahasiswa Fakultas Ilmu Komputer Universitas Indonesia (**Final Project DDP 1B Kelompok 04**).

## Video Presentasi & Demo

Tonton video presentasi, demo aplikasi, dan pemaparan arsitektur kode di YouTube:
https://youtu.be/59oJRzO2s_Q

## Anggota Kelompok 4

1. **Azis Rahman** (`2606805525`)
2. **Sarahdewi Andini Djermani** (`2606860170`)
3. **Tristan Fiqri Arya Darmawan** (`2606888534`)

## Fitur Utama

- **Login SSO UI (Simulasi) & Kontrol Akses Role:** Autentikasi memakai akun SSO simulasi dan pencocokan NPM terhadap tabel `WhitelistAsdos`. Akses halaman `/asdos/` dibatasi khusus untuk role `ASDOS`, dilengkapi input **Kode Asdos** saat login yang terkunci otomatis untuk mencegah penyalahgunaan identitas.
- **Katalog Kurikulum Resmi Fasilkom UI:** Menelusuri 135 mata kuliah resmi lintas 4 program studi (**Ilmu Komputer**, **Ilmu Komputer KKI**, **Sistem Informasi**, dan **Kecerdasan Artifisial**) dari Semester 1 hingga Mata Kuliah Pilihan (Semester 8 dan Kerja Praktik ditandai tidak tersedia karena tanpa Asdos).
- **Filter Kategori, Tahun, & Pencarian:** Menyaring soal berdasarkan kategori (*Pre-Class Quiz*, *Post-Class Quiz*, *Latihan Asistensi / Lab*, *UTS*, *UAS*, *Lainnya*), tahun terbaru, dan kata kunci judul.
- **Soal & Pembahasan Berbasis Tautan:** Setiap soal menyimpan tautan file soal serta tautan pembahasan opsional agar arsip aman dan ringan.
- **Announcement Asdos Terintegrasi:** Pengumuman tampil secara global di Beranda, tersaring otomatis per program studi, dan spesifik di halaman tiap mata kuliah lengkap dengan tim asdos, kode asdos, serta stempel waktu edit.
- **Dashboard Asdos & Proteksi Kepemilikan:** Asdos dapat menambah, mengedit, dan menghapus soal maupun pengumuman miliknya sendiri, sementara soal milik asdos lain hanya dapat dilihat (*read-only*).
- **Tema & Bahasa:** Mendukung Dark Mode / Light Mode serta Bahasa Indonesia / Inggris (`ID / EN`).

## Teknologi & Dependensi

- **Python 3.12+** (diperlukan oleh Django 6)
- **Django 6.1.4** (tercantum di `requirements.txt`)
- **SQLite** (bawaan Python)
- **Tailwind CSS via CDN** (tidak memerlukan Node.js / npm)

## Instalasi

Clone repository ini, lalu masuk ke folder proyek:

```bash
git clone https://github.com/TANXORIGYNN/Final-Project-04.git
cd Final-Project-04
```

Buat virtual environment dan aktifkan:

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate
```

Install dependensi dari `requirements.txt`:

```bash
pip install -r requirements.txt
```

Buat database lokal dan isi data kurikulum resmi Fasilkom UI (semester & 135 mata kuliah):

```bash
python manage.py migrate
python manage.py seed_kurikulum
```

Untuk mengelola data lewat Django Admin, buat akun superuser:

```bash
python manage.py createsuperuser
```

## Cara Menjalankan

Dengan virtual environment yang masih aktif, jalankan server lokal:

```bash
python manage.py runserver
```

Buka `http://127.0.0.1:8000/` di browser.

### Mencoba Login Asdos (Simulasi SSO UI)

Login SSO pada tahap pengembangan menggunakan akun simulasi yang terdaftar di variabel `AKUN_SSO_SIMULASI` pada file `banksoal/views_auth.py`.

Secara default semua akun masuk sebagai **Mahasiswa**. Untuk mencoba **Dashboard Asdos**, buka `/admin`, login dengan akun superuser, lalu tambahkan NPM akun tersebut ke menu **Whitelist Asdos**. Setelah logout dan login kembali (beserta pengisian Kode Asdos), akun tersebut otomatis memperoleh akses penuh sebagai Asdos.

### Menjalankan Unit & Integration Test

```bash
python manage.py test
```
