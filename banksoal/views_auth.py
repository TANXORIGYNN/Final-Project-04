"""
[Anggota 1] Autentikasi: login simulasi SSO UI, logout, dan helper role.

TODO: Ganti login simulasi dengan SSO UI (CAS sso.ui.ac.id) saat tahap produksi.
Logika penentuan role (cek WhitelistAsdos) di `_sinkronkan_user` bisa dipakai ulang.
"""
from functools import wraps

from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.core.exceptions import PermissionDenied
from django.shortcuts import redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from .models import UserProfile, WhitelistAsdos


def _sinkronkan_user(npm, nama_lengkap):
    """Buat/ambil User + UserProfile untuk NPM ini, role ditentukan dari WhitelistAsdos."""
    user, _ = User.objects.get_or_create(username=npm)
    role = "ASDOS" if WhitelistAsdos.objects.filter(npm=npm).exists() else "MAHASISWA"
    UserProfile.objects.update_or_create(
        user=user,
        defaults={"npm": npm, "nama_lengkap": nama_lengkap, "role": role},
    )
    return user


def _redirect_aman(request, next_url):
    if next_url and url_has_allowed_host_and_scheme(
        next_url, allowed_hosts={request.get_host()}, require_https=request.is_secure()
    ):
        return redirect(next_url)
    return redirect("/")


def login_view(request):
    next_url = request.POST.get("next") or request.GET.get("next", "")

    if request.user.is_authenticated:
        return _redirect_aman(request, next_url)

    context = {"next": next_url, "npm": "", "nama_lengkap": ""}

    if request.method == "POST":
        npm = request.POST.get("npm", "").strip()
        nama_lengkap = request.POST.get("nama_lengkap", "").strip()
        context.update({"npm": npm, "nama_lengkap": nama_lengkap})

        if not npm.isdigit() or len(npm) > 15:
            messages.error(request, "NPM harus berupa angka (maksimal 15 digit).")
        elif not nama_lengkap:
            messages.error(request, "Nama lengkap wajib diisi.")
        elif UserProfile.objects.filter(npm=npm).exclude(user__username=npm).exists():
            messages.error(request, "NPM ini sudah terhubung dengan akun lain. Hubungi admin.")
        else:
            user = _sinkronkan_user(npm, nama_lengkap)
            login(request, user)
            messages.success(request, f"Selamat datang, {nama_lengkap}!")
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
