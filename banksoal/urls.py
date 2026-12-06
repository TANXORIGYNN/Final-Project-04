"""
[Anggota 1] Routing URL seluruh halaman.

KONTRAK NAMA FUNGSI (Anggota 2 & 3 wajib pakai nama + parameter ini):

  views_katalog.py (Anggota 2)
    home(request)                          -> ""                              name="home"
    daftar_matkul(request, semester_id)    -> "semester/<semester_id>/"       name="daftar_matkul"
    detail_matkul(request, matkul_id)      -> "matkul/<matkul_id>/"           name="detail_matkul"
        (filter kategori & sort tahun lewat query string, mis. ?kategori=UTS&sort=terbaru)

  views_asdos.py (Anggota 3)  -- wajib dilindungi decorator `asdos_required`
    dashboard_asdos(request)               -> "asdos/"                        name="dashboard_asdos"
    tambah_soal(request)                   -> "asdos/soal/tambah/"            name="tambah_soal"
    edit_soal(request, pk)                 -> "asdos/soal/<pk>/edit/"         name="edit_soal"
    hapus_soal(request, pk)                -> "asdos/soal/<pk>/hapus/"        name="hapus_soal"
    (redirect/reverse wajib pakai namespace, mis. redirect("banksoal:dashboard_asdos"))

Route katalog & asdos otomatis aktif begitu fungsinya dibuat, jadi tidak perlu edit file ini lagi.
Di template, pakai namespace: {% url 'banksoal:home' %}, {% url 'banksoal:edit_soal' soal.id %}, dst.
"""
from django.urls import path

from . import views_asdos, views_auth, views_katalog

app_name = "banksoal"


def _route(route, module, func_name, name):
    """Daftarkan route hanya jika fungsi view-nya sudah ada (sementara anggota lain belum selesai)."""
    view = getattr(module, func_name, None)
    return [path(route, view, name=name)] if view else []


# Route auth didefinisikan langsung; route katalog & asdos lewat _route di bawah.
urlpatterns = [
    # Auth (Anggota 1)
    path("login/", views_auth.login_view, name="login"),
    path("logout/", views_auth.logout_view, name="logout"),
]

urlpatterns += [
    # Katalog (Anggota 2)
    *_route("", views_katalog, "home", "home"),
    *_route("semester/<int:semester_id>/", views_katalog, "daftar_matkul", "daftar_matkul"),
    *_route("matkul/<int:matkul_id>/", views_katalog, "detail_matkul", "detail_matkul"),
    # Asdos (Anggota 3)
    *_route("asdos/", views_asdos, "dashboard_asdos", "dashboard_asdos"),
    *_route("asdos/soal/tambah/", views_asdos, "tambah_soal", "tambah_soal"),
    *_route("asdos/soal/<int:pk>/edit/", views_asdos, "edit_soal", "edit_soal"),
    *_route("asdos/soal/<int:pk>/hapus/", views_asdos, "hapus_soal", "hapus_soal"),
    *_route("asdos/announcement/tambah/", views_asdos, "tambah_pengumuman", "tambah_pengumuman"),
    *_route("asdos/announcement/<int:pk>/edit/", views_asdos, "edit_pengumuman", "edit_pengumuman"),
    *_route("asdos/announcement/<int:pk>/hapus/", views_asdos, "hapus_pengumuman", "hapus_pengumuman"),
]
