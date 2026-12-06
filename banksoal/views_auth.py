"""
[Anggota 1] Autentikasi: login simulasi SSO UI, logout, dan helper role.

Login simulasi memakai username + password akun SSO dummy (`AKUN_SSO_SIMULASI`).
Dari akun itu kita tahu NPM dan nama, sama seperti atribut yang nanti dikirim CAS.

TODO: Ganti `_cek_sso_simulasi` dengan validasi tiket SSO UI (CAS sso.ui.ac.id)
saat tahap produksi. `_sinkronkan_user` (cek WhitelistAsdos) tetap dipakai.
"""
import hmac
from functools import wraps
from urllib.parse import urlsplit

from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.core.exceptions import PermissionDenied
from django.shortcuts import redirect, render
from django.urls import Resolver404, resolve
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from .models import UserProfile, WhitelistAsdos


# Akun SSO dummy (development saja). Untuk mencoba role Asdos,
# tambahkan NPM-nya ke Whitelist Asdos lewat Django Admin.
AKUN_SSO_SIMULASI = {
    "aziz.rahman": {"password": "calonsummacumlaude", "npm": "2606767676", "nama": "Aziz Rahman"},
    "siti.aminah": {"password": "siti123", "npm": "2306234567", "nama": "Siti Aminah"},
    "andi.wijaya": {"password": "andi123", "npm": "2206345678", "nama": "Andi Wijaya"},
    "gojo.satoru": {"password": "gojo123", "npm": "2406123456", "nama": "Gojo Satoru"},
}


def _cek_sso_simulasi(username, password):
    """Kembalikan atribut akun (npm, nama) jika username + password cocok, selain itu None."""
    akun = AKUN_SSO_SIMULASI.get(username)
    if akun is None or not hmac.compare_digest(akun["password"], password):
        return None
    return {"npm": akun["npm"], "nama": akun["nama"]}


def _default_kode_asdos(nama_lengkap, username):
    """Fallback inisial 3 huruf jika kode_asdos belum diisi."""
    parts = [p for p in (nama_lengkap or "").split() if p]
    if len(parts) >= 2:
        raw = (parts[0][:2] + parts[1][:1]).upper()
    elif parts:
        raw = parts[0][:3].upper()
    else:
        raw = (username or "ASD")[:3].upper()
    return raw


def _sinkronkan_user(username, npm, nama_lengkap, kode_asdos=""):
    """Buat/ambil User + UserProfile untuk akun SSO ini, role ditentukan dari WhitelistAsdos."""
    profile = UserProfile.objects.select_related("user").filter(npm=npm).first()
    if profile is not None:
        # NPM sudah punya akun (mis. dari simulasi lama dengan username = NPM).
        user = profile.user
        if user.username != username:
            user.username = username
            user.save(update_fields=["username"])
    else:
        user, dibuat = User.objects.get_or_create(username=username)
        if dibuat:
            user.set_unusable_password()
            user.save(update_fields=["password"])

    role = "ASDOS" if WhitelistAsdos.objects.filter(npm=npm).exists() else "MAHASISWA"
    kode_bersih = (kode_asdos or "").strip().upper()[:15]
    if not kode_bersih:
        existing_kode = profile.kode_asdos if profile else ""
        kode_bersih = existing_kode or (_default_kode_asdos(nama_lengkap, username) if role == "ASDOS" else "")

    UserProfile.objects.update_or_create(
        user=user,
        defaults={
            "npm": npm,
            "nama_lengkap": nama_lengkap,
            "kode_asdos": kode_bersih,
            "role": role,
        },
    )
    return user


# Nama route (lihat urls.py) yang hanya boleh dibuka Asdos.
HALAMAN_KHUSUS_ASDOS = {
    "dashboard_asdos",
    "tambah_soal",
    "edit_soal",
    "hapus_soal",
    "tambah_pengumuman",
    "edit_pengumuman",
    "hapus_pengumuman",
}


def _boleh_dibuka(user, next_url):
    """False jika `next_url` adalah halaman khusus Asdos dan user bukan Asdos."""
    try:
        match = resolve(urlsplit(next_url).path)
    except Resolver404:
        return True
    if match.namespace == "banksoal" and match.url_name in HALAMAN_KHUSUS_ASDOS:
        profile = getattr(user, "profile", None)
        return profile is not None and profile.is_asdos
    return True


def _redirect_aman(request, next_url):
    """Ikuti `next` jika aman dan boleh dibuka user ini; selain itu kembali ke katalog."""
    if (
        next_url
        and url_has_allowed_host_and_scheme(
            next_url, allowed_hosts={request.get_host()}, require_https=request.is_secure()
        )
        and _boleh_dibuka(request.user, next_url)
    ):
        return redirect(next_url)
    return redirect("banksoal:home")


def login_view(request):
    next_url = request.POST.get("next") or request.GET.get("next", "")

    if request.user.is_authenticated:
        return _redirect_aman(request, next_url)

    context = {"next": next_url, "username": "", "kode_asdos": ""}

    if request.method == "POST":
        username = request.POST.get("username", "").strip().lower()
        password = request.POST.get("password", "")
        kode_asdos = request.POST.get("kode_asdos", "").strip().upper()[:15]
        context["username"] = username
        context["kode_asdos"] = kode_asdos

        atribut = _cek_sso_simulasi(username, password)
        if atribut is None:
            messages.error(request, "Username atau password SSO salah.")
        else:
            user = _sinkronkan_user(username, atribut["npm"], atribut["nama"], kode_asdos=kode_asdos)
            login(request, user)
            if request.POST.get("remember") != "on":
                request.session.set_expiry(0)
            messages.success(request, f"Selamat datang, {atribut['nama']}!")
            return _redirect_aman(request, next_url)

    return render(request, "banksoal/login.html", context)


@require_POST
def logout_view(request):
    logout(request)
    messages.info(request, "Kamu sudah logout.")
    return redirect("banksoal:login")


def asdos_required(view_func):
    """
    Decorator untuk view khusus Asdos (tambah/edit/hapus Soal).
    Pemakaian (Anggota 3):  from .views_auth import asdos_required
    """
    @login_required(login_url="banksoal:login")
    @wraps(view_func)
    def _wrapped(request, *args, **kwargs):
        profile = getattr(request.user, "profile", None)
        if profile is None or not profile.is_asdos:
            raise PermissionDenied("Halaman ini hanya untuk Asdos.")
        return view_func(request, *args, **kwargs)

    return _wrapped
