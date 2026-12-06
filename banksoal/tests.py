from django.test import TestCase
from django.urls import reverse

from .models import MataKuliah, Pengumuman, Semester, Soal, UserProfile, WhitelistAsdos


class BankSoalIntegrationTest(TestCase):
    def setUp(self):
        self.sem1 = Semester.objects.create(nama="Semester 1", urutan=1)
        self.mk_ddp = MataKuliah.objects.create(
            semester=self.sem1,
            kode_mk="CSGE601020",
            nama_mk="Dasar-Dasar Pemrograman 1",
        )
        WhitelistAsdos.objects.create(npm="2606767676", nama_catatan="Aziz Rahman")

    def _login(self, username, password, kode_asdos="", next_url=""):
        data = {"username": username, "password": password, "kode_asdos": kode_asdos, "remember": "on"}
        if next_url:
            data["next"] = next_url
        return self.client.post(reverse("banksoal:login"), data)

    def test_public_katalog_views(self):
        self.assertEqual(self.client.get(reverse("banksoal:home")).status_code, 200)
        self.assertEqual(
            self.client.get(reverse("banksoal:home") + "?prodi=KKI").status_code, 200
        )
        resp_mk = self.client.get(
            reverse("banksoal:daftar_matkul", args=[self.sem1.id]) + "?prodi=KKI"
        )
        self.assertEqual(resp_mk.status_code, 200)
        self.assertContains(resp_mk, "Foundations of Programming 1")
        self.assertContains(resp_mk, "4 SKS")

        resp_detail = self.client.get(
            reverse("banksoal:detail_matkul", args=[self.mk_ddp.id])
        )
        self.assertEqual(resp_detail.status_code, 200)

    def test_asdos_rbac_and_crud_flow(self):
        # Anonymous user redirected to banksoal:login (not /accounts/login/)
        anon = self.client.get(reverse("banksoal:dashboard_asdos"))
        self.assertEqual(anon.status_code, 302)
        self.assertIn(reverse("banksoal:login"), anon.url)

        # Mahasiswa blocked from /asdos/ with 403
        self._login("siti.aminah", "siti123")
        self.assertEqual(
            self.client.get(reverse("banksoal:dashboard_asdos")).status_code, 403
        )
        self.client.post(reverse("banksoal:logout"))

        # Whitelisted Asdos can access dashboard, create, edit, and delete soal (kode_asdos locked from login)
        self._login("aziz.rahman", "calonsummacumlaude", kode_asdos="srd", next_url="/asdos/")
        dash = self.client.get(reverse("banksoal:dashboard_asdos"))
        self.assertEqual(dash.status_code, 200)
        self.assertContains(dash, reverse("banksoal:tambah_soal"))

        create_resp = self.client.post(
            reverse("banksoal:tambah_soal"),
            {
                "kode_asdos": "FORGED",
                "mata_kuliah": self.mk_ddp.id,
                "judul": "Latihan Asistensi 1",
                "kategori": "ASISTENSI",
                "tahun": 2026,
                "file_url": "https://drive.google.com/file/d/example",
                "pembahasan_url": "",
                "deskripsi": "Kerjakan sebelum kelas asistensi.",
            },
        )
        self.assertRedirects(create_resp, reverse("banksoal:dashboard_asdos"))
        soal = Soal.objects.get(judul="Latihan Asistensi 1")
        self.assertEqual(soal.kode_asdos, "SRD")

        # Add, edit & delete Announcement (kode_asdos locked from login even if POST tries to forge)
        ann_resp = self.client.post(
            reverse("banksoal:tambah_pengumuman"),
            {
                "kode_asdos": "FORGED",
                "mata_kuliah": self.mk_ddp.id,
                "deskripsi": "Asistensi minggu depan pindah ke Lab 1101.",
            },
        )
        self.assertRedirects(
            ann_resp, reverse("banksoal:dashboard_asdos") + "?tab=announcement"
        )
        ann = Pengumuman.objects.get(mata_kuliah=self.mk_ddp)
        self.assertEqual(ann.kode_asdos, "SRD")
        self.assertIsNone(ann.edited_at)

        edit_ann_resp = self.client.post(
            reverse("banksoal:edit_pengumuman", args=[ann.pk]),
            {
                "kode_asdos": "FORGED",
                "mata_kuliah": self.mk_ddp.id,
                "deskripsi": "Asistensi minggu depan pindah ke Lab 1102.",
            },
        )
        self.assertRedirects(
            edit_ann_resp, reverse("banksoal:dashboard_asdos") + "?tab=announcement"
        )
        ann.refresh_from_db()
        self.assertEqual(ann.kode_asdos, "SRD")
        self.assertIsNotNone(ann.edited_at)

        # Appears on student catalog with edited marker
        detail = self.client.get(
            reverse("banksoal:detail_matkul", args=[self.mk_ddp.id])
        )
        self.assertContains(detail, "Latihan Asistensi 1")
        self.assertContains(detail, "Asistensi minggu depan pindah ke Lab 1102.")
        self.assertContains(detail, "Edited")

        del_ann = self.client.post(reverse("banksoal:hapus_pengumuman", args=[ann.pk]))
        self.assertRedirects(
            del_ann, reverse("banksoal:dashboard_asdos") + "?tab=announcement"
        )
        self.assertFalse(Pengumuman.objects.filter(pk=ann.pk).exists())

        # Edit soal
        edit_resp = self.client.post(
            reverse("banksoal:edit_soal", args=[soal.pk]),
            {
                "kode_asdos": "SRD",
                "mata_kuliah": self.mk_ddp.id,
                "judul": "Latihan Asistensi 1 Revisi",
                "kategori": "ASISTENSI",
                "tahun": 2026,
                "file_url": "https://drive.google.com/file/d/example",
                "pembahasan_url": "https://drive.google.com/file/d/solusi",
                "deskripsi": "Sudah dilengkapi pembahasan.",
            },
        )
        self.assertRedirects(edit_resp, reverse("banksoal:dashboard_asdos"))
        soal.refresh_from_db()
        self.assertEqual(soal.judul, "Latihan Asistensi 1 Revisi")

        # Another Asdos cannot edit or delete someone else's soal (403)
        WhitelistAsdos.objects.create(npm="2206345678", nama_catatan="Andi Wijaya")
        self.client.post(reverse("banksoal:logout"))
        self._login("andi.wijaya", "andi123", kode_asdos="ANW")
        self.assertEqual(
            self.client.get(reverse("banksoal:edit_soal", args=[soal.pk])).status_code,
            403,
        )
        self.assertEqual(
            self.client.post(reverse("banksoal:hapus_soal", args=[soal.pk])).status_code,
            403,
        )
        self.client.post(reverse("banksoal:logout"))
        self._login("aziz.rahman", "calonsummacumlaude", kode_asdos="srd")

        # Delete soal (owner succeeds)
        del_resp = self.client.post(reverse("banksoal:hapus_soal", args=[soal.pk]))
        self.assertRedirects(del_resp, reverse("banksoal:dashboard_asdos"))
        self.assertFalse(Soal.objects.filter(pk=soal.pk).exists())
