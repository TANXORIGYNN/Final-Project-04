from django.core.management.base import BaseCommand

from banksoal.models import MataKuliah, Semester

SEMESTER_DATA = [
    (1, "Semester 1"),
    (2, "Semester 2"),
    (3, "Semester 3"),
    (4, "Semester 4"),
    (5, "Semester 5"),
    (6, "Semester 6"),
    (7, "Semester 7"),
    (8, "Semester 8"),
    (9, "Mata Kuliah Pilihan"),
]

# Daftar lengkap dan terdeduplikasi berdasarkan https://course.csui.dev
# Format: (urutan_semester_utama, kode_mk, nama_mk)
MATA_KULIAH_DATA = [
    # Semester 1 (Wajib Fakultas, Wajib IK, SI, AI)
    (1, "CSGE601020", "Dasar-Dasar Pemrograman 1"),
    (1, "CSGE601012", "Kalkulus 1"),
    (1, "CSGE601010", "Matematika Diskret 1"),
    (1, "CSCM601150", "Pengantar Sistem Digital"),
    (1, "CSIM601190", "Manajemen Bisnis"),
    (1, "CSIM601191", "Komunikasi Bisnis dan Teknis"),
    (1, "CSAM601011", "Kalkulus Univariat"),
    (1, "CSAM601010", "Logika dan Struktur Diskret"),
    (1, "CSAM601012", "Struktur Linear"),
    # Semester 2
    (2, "CSGE601021", "Dasar-Dasar Pemrograman 2"),
    (2, "CSGE601011", "Matematika Diskret 2"),
    (2, "CSCM601213", "Kalkulus 2"),
    (2, "CSCM601252", "Pengantar Organisasi Komputer"),
    (2, "CSIM601251", "Dasar-Dasar Arsitektur Komputer"),
    (2, "CSIM601280", "Prinsip-prinsip Sistem Informasi"),
    (2, "CSAM601022", "Desain Produk Kecerdasan Artifisial"),
    (2, "CSAM601014", "Probabilitas dan Statistika"),
    # Semester 3
    (3, "CSGE602012", "Aljabar Linier"),
    (3, "CSGE602022", "Pemrograman Berbasis Platform"),
    (3, "CSGE602040", "Struktur Data dan Algoritma"),
    (3, "CSCM602055", "Sistem Operasi"),
    (3, "CSCM602013", "Statistika dan Probabilitas"),
    (3, "CSIM602155", "Pengantar Sistem Operasi"),
    (3, "CSIM102113", "Pengantar Statistika"),
    (3, "CSAM602013", "Kalkulus Multivariat"),
    (3, "CSAM602150", "Pengantar Arsitektur Komputer dan Sistem Operasi"),
    (3, "CSAM602131", "Representasi Pengetahuan dan Penalaran"),
    (3, "CSAM602130", "Sains Data dan Pemelajaran Mesin"),
    # Semester 4
    (4, "CSGE602070", "Basis Data"),
    (4, "CSGE602023", "Pengantar Keamanan Perangkat Lunak"),
    (4, "CSGE602024", "Sistem Interaksi"),
    (4, "CSCM602223", "Pemrograman Lanjut"),
    (4, "CSCM602241", "Teori Bahasa dan Automata"),
    (4, "CSIM602263", "Sistem Informasi Perusahaan dan Akuntansi"),
    (4, "CSIM602281", "Manajemen Proyek Teknologi Informasi"),
    (4, "CSAM602232", "Pemelajaran Dalam"),
    (4, "CSAM602241", "Pencarian dan Optimisasi"),
    (4, "CSAM602233", "Penglihatan Komputer"),
    (4, "CSAM602251", "Rekayasa dan Operasi Sistem Kecerdasan Artifisial"),
    (4, "CSAM602271", "Rekayasa Data"),
    # Semester 5
    (5, "CSGE603130", "Kecerdasan Artifisial dan Sains Data Dasar"),
    (5, "CSCM603117", "Analisis Numerik"),
    (5, "CSCM603142", "Desain dan Analisis Algoritma"),
    (5, "CSCM603154", "Jaringan Komputer"),
    (5, "CSCM603125", "Rekayasa Perangkat Lunak"),
    (5, "CSIM603026", "Arsitektur dan Pemrograman Aplikasi Perusahaan"),
    (5, "CSIM603183", "Analisis dan Perancangan Sistem Informasi"),
    (5, "CSIM603182", "Manajemen Sistem Informasi"),
    (5, "CSIM603154", "Jaringan Komunikasi dan Data"),
    (5, "CSAM603090", "Etika Kecerdasan Artifisial"),
    (5, "CSAM603152", "Jaringan Sistem Komputer"),
    (5, "CSAM603135", "Kecerdasan Artifisial Generatif"),
    (5, "CSAM603134", "Pengolahan Bahasa Manusia"),
    # Semester 6
    (6, "CSGE603091", "Metodologi Penelitian dan Penulisan Ilmiah"),
    (6, "CSCM603228", "Proyek Perangkat Lunak"),
    (6, "CSIM603229", "Proyek Pengembangan Sistem Informasi"),
    (6, "CSAM603223", "Proyek Pengembangan Produk Kecerdasan Artifisial"),
    # Semester 7
    (7, "CSGE604097", "Kerja Praktik"),
    (7, "CSGE614093", "Komputer dan Masyarakat"),
    # Semester 8
    (8, "CSGE604099", "Tugas Akhir Individu"),
    (8, "CSGE604098", "Tugas Akhir Proyek Kelompok"),
    # Mata Kuliah Pilihan (urutan 9) - IK, SI, dan AI
    (9, "CSCE604021", "Game Development"),
    (9, "CSCE604123", "Pemrograman Fungsional"),
    (9, "CSCE604226", "Pemrograman Kompetitif"),
    (9, "CSCE604222", "Pemrograman Logika"),
    (9, "CSCE604229", "Pemrograman Paralel"),
    (9, "CSCE604227", "Pemrograman Sistem"),
    (9, "CSCE604126", "Penjaminan Mutu Perangkat Lunak"),
    (9, "CSCE604225", "Praktikum Pemrograman Kompetitif"),
    (9, "CSCE604028", "Software Product Line Engineering"),
    (9, "CSCE604128", "Teknik Kompilator"),
    (9, "CSCE604029", "Topik Khusus Ilmu Komputer"),
    (9, "CSCE604230", "Bioinformatika"),
    (9, "CSCE604133", "Computer Vision"),
    (9, "CSCE604038", "Deep Learning"),
    (9, "CSCE604131", "Graf Pengetahuan"),
    (9, "CSCE604235", "Pemelajaran Mesin"),
    (9, "CSCE604032", "Pemrosesan Bahasa Lisan"),
    (9, "CSCE604037", "Penambangan Data"),
    (9, "CSCE604031", "Pengolahan Bahasa Manusia (Pilihan)"),
    (9, "CSCE604036", "Representasi Pengetahuan dan Penalaran (Pilihan)"),
    (9, "CSCE604232", "Robotika"),
    (9, "CSCE604135", "Temu-balik Informasi"),
    (9, "CSIE604274", "Administrasi Sistem"),
    (9, "CSCE604271", "Arsitektur Aplikasi Web"),
    (9, "CSCE604174", "Basis Data Lanjut"),
    (9, "CSCE604078", "Internet of Things"),
    (9, "CSCE604172", "Komputasi Awan"),
    (9, "CSCE604179", "Teknologi Mobile"),
    (9, "CSCE604258", "Ethical Hacking"),
    (9, "CSCE604156", "Forensik Digital"),
    (9, "CSCE604254", "Sistem Terdistribusi"),
    (9, "CSCE604151", "Sistem Tertanam"),
    (9, "CSCE604212", "Persamaan Differensial"),
    (9, "CSCE604111", "Simulasi dan Pemodelan"),
    (9, "CSCE604045", "Geometri Komputasional"),
    (9, "CSCE604243", "Kriptografi dan Keamanan Informasi"),
    (9, "CSCE604183", "Pengajaran Berbantuan Komputer"),
    (9, "CSIE604290", "Technopreneurship"),
    (9, "CSIE604171", "Arsitektur Perusahaan"),
    (9, "CSIE604271", "Inteligensi Bisnis"),
    (9, "CSIE604276", "Manajemen Infrastruktur"),
    (9, "CSIE604378", "Manajemen Layanan TI"),
    (9, "CSIE604279", "Pembangunan TIK untuk Negara Berkembang"),
    (9, "CSIE604273", "Pengelolaan Data Besar"),
    (9, "CSIE604284", "Analitika Media Sosial"),
    (9, "CSIE604186", "Aspek Legal Keamanan Informasi dan SI/TI"),
    (9, "CSIE604181", "Dasar-dasar Audit SI"),
    (9, "CSIE604183", "Keamanan Siber Level Strategis Perusahaan"),
    (9, "CSIE604180", "Manajemen Pengetahuan"),
    (9, "CSCE604180", "Pemasaran Media Digital"),
    (9, "CSIE604285", "Sistem Informasi Sumber Daya Manusia"),
    (9, "CSIE604182", "Tata Kelola SI/TI"),
    (9, "CSIE604080", "Topik Khusus SI"),
    (9, "CSIE604160", "E-dagang"),
    (9, "CSIE604161", "Kesehatan Elektronik"),
    (9, "CSIE604163", "Manajemen Hubungan Pelanggan"),
    (9, "CSIE604262", "Manajemen Proses Bisnis"),
    (9, "CSIE604165", "Manajemen Rantai Suplai"),
    (9, "CSCE6042780", "Pengelolaan Produk Digital"),
    # Pilihan khusus AI
    (9, "CSAE604236", "Analitika Data Sosial"),
    (9, "CSAE604131", "Graf Pengetahuan (AI)"),
    (9, "CSAE604034", "Kecerdasan Artifisial Tepi"),
    (9, "CSEA604031", "Pemelajaran Mesin Graf"),
    (9, "CSAE604030", "Pemelajaran Mesin Klasik"),
    (9, "CSAE604233", "Pemelajaran Penguatan"),
    (9, "CSAE604032", "Pemrosesan Bahasa Lisan (AI)"),
    (9, "CSAE604037", "Penambangan Data (AI)"),
    (9, "CSAE604033", "Peramalan Kuantitatif"),
    (9, "CSAE604232", "Robotika (AI)"),
    (9, "CSAE604135", "Temu-Balik Informasi (AI)"),
    (9, "CSAE604035", "Visualisasi Data dan Informasi"),
    (9, "CSAE604222", "Pemrograman Logika (AI)"),
    (9, "CSAE604240", "Bioinformatika (AI)"),
    (9, "CSAE604070", "Basis Data Kecerdasan Artifisial"),
]


class Command(BaseCommand):
    help = "Mengisi data Semester 1-8 + Pilihan dan seluruh Mata Kuliah Fasilkom UI berdasarkan course.csui.dev"

    def handle(self, *args, **options):
        semester_objs = {}
        for urutan, nama in SEMESTER_DATA:
            sem, _ = Semester.objects.update_or_create(
                urutan=urutan,
                defaults={"nama": nama},
            )
            semester_objs[urutan] = sem

        created_count = 0
        updated_count = 0
        for urutan_sem, kode_mk, nama_mk in MATA_KULIAH_DATA:
            _, created = MataKuliah.objects.update_or_create(
                kode_mk=kode_mk,
                defaults={
                    "semester": semester_objs[urutan_sem],
                    "nama_mk": nama_mk,
                },
            )
            if created:
                created_count += 1
            else:
                updated_count += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"Berhasil sinkronisasi {len(SEMESTER_DATA)} semester dan "
                f"{len(MATA_KULIAH_DATA)} mata kuliah "
                f"(baru: {created_count}, diperbarui: {updated_count})."
            )
        )
