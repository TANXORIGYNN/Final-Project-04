from django.contrib import messages
from django.core.exceptions import PermissionDenied
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_POST

from .forms import PengumumanForm, SoalForm
from .models import Pengumuman, Soal
from .views_auth import asdos_required


@asdos_required
def dashboard_asdos(request):
    tab = request.GET.get('tab', 'semua')
    if tab not in ('semua', 'saya', 'announcement'):
        tab = 'semua'

    pembahasan = request.GET.get('pembahasan', 'semua')
    if pembahasan not in ('semua', 'ada', 'belum'):
        pembahasan = 'semua'

    daftar_soal = Soal.objects.select_related(
        'mata_kuliah', 'mata_kuliah__semester', 'uploaded_by', 'uploaded_by__profile'
    ).all()

    if tab == 'saya':
        daftar_soal = daftar_soal.filter(uploaded_by=request.user)

    if pembahasan == 'ada':
        daftar_soal = daftar_soal.filter(pembahasan_url__isnull=False).exclude(pembahasan_url='')
    elif pembahasan == 'belum':
        daftar_soal = daftar_soal.filter(Q(pembahasan_url__isnull=True) | Q(pembahasan_url=''))

    total_semua = Soal.objects.count()
    total_saya = Soal.objects.filter(uploaded_by=request.user).count()
    pengumuman_saya = Pengumuman.objects.filter(created_by=request.user).select_related(
        'mata_kuliah', 'mata_kuliah__semester', 'created_by'
    )
    total_pengumuman_saya = pengumuman_saya.count()

    return render(request, 'banksoal/dashboard_asdos.html', {
        'daftar_soal': daftar_soal,
        'pengumuman_saya': pengumuman_saya,
        'active_tab': tab,
        'active_pembahasan': pembahasan,
        'total_semua': total_semua,
        'total_saya': total_saya,
        'total_pengumuman_saya': total_pengumuman_saya,
    })


def _kode_asdos_user(user):
    """Ambil kode_asdos terkunci dari UserProfile akun yang sedang login."""
    profile = getattr(user, 'profile', None)
    if profile and profile.kode_asdos:
        return profile.kode_asdos.strip().upper()
    nama = (profile.nama_lengkap if profile else '') or user.get_full_name() or user.username
    parts = [p for p in nama.split() if p]
    if len(parts) >= 2:
        return (parts[0][:2] + parts[1][:1]).upper()
    return (parts[0][:3] if parts else 'ASD').upper()


@asdos_required
def tambah_soal(request):
    kode_asdos = _kode_asdos_user(request.user)
    if request.method == 'POST':
        form = SoalForm(request.POST)
        if form.is_valid():
            soal = form.save(commit=False)
            soal.uploaded_by = request.user
            soal.kode_asdos = kode_asdos
            soal.save()
            messages.success(request, f'Soal "{soal.judul}" berhasil ditambahkan.')
            return redirect('banksoal:dashboard_asdos')
    else:
        initial = {'kode_asdos': kode_asdos}
        matkul_id = request.GET.get('matkul', '').strip()
        if matkul_id.isdigit():
            initial['mata_kuliah'] = int(matkul_id)
        form = SoalForm(initial=initial)

    return render(request, 'banksoal/form_soal.html', {
        'form': form,
        'is_edit': False,
    })


@asdos_required
def edit_soal(request, pk):
    soal = get_object_or_404(Soal, pk=pk)
    if soal.uploaded_by_id != request.user.id:
        raise PermissionDenied("Kamu hanya dapat mengedit soal yang kamu unggah sendiri.")
    locked_kode = soal.kode_asdos or _kode_asdos_user(request.user)

    if request.method == 'POST':
        form = SoalForm(request.POST, instance=soal)
        if form.is_valid():
            updated = form.save(commit=False)
            updated.kode_asdos = locked_kode
            updated.save()
            messages.success(request, f'Soal "{updated.judul}" berhasil diperbarui.')
            return redirect('banksoal:dashboard_asdos')
    else:
        form = SoalForm(instance=soal, initial={'kode_asdos': locked_kode})

    return render(request, 'banksoal/form_soal.html', {
        'form': form,
        'soal': soal,
        'is_edit': True,
    })


@asdos_required
@require_POST
def hapus_soal(request, pk):
    soal = get_object_or_404(Soal, pk=pk)
    if soal.uploaded_by_id != request.user.id:
        raise PermissionDenied("Kamu hanya dapat menghapus soal yang kamu unggah sendiri.")
    judul = soal.judul
    soal.delete()
    messages.success(request, f'Soal "{judul}" berhasil dihapus.')
    return redirect('banksoal:dashboard_asdos')


@asdos_required
def tambah_pengumuman(request):
    kode_asdos = _kode_asdos_user(request.user)
    if request.method == 'POST':
        form = PengumumanForm(request.POST)
        if form.is_valid():
            pengumuman = form.save(commit=False)
            pengumuman.kode_asdos = kode_asdos
            pengumuman.created_by = request.user
            pengumuman.save()
            messages.success(
                request,
                f'Pengumuman untuk "{pengumuman.mata_kuliah.nama_mk}" berhasil ditambahkan.',
            )
            return redirect(reverse('banksoal:dashboard_asdos') + '?tab=announcement')
    else:
        initial = {'kode_asdos': kode_asdos}
        matkul_id = request.GET.get('matkul', '').strip()
        if matkul_id.isdigit():
            initial['mata_kuliah'] = int(matkul_id)
        form = PengumumanForm(initial=initial)

    return render(request, 'banksoal/form_pengumuman.html', {
        'form': form,
        'is_edit': False,
    })


@asdos_required
def edit_pengumuman(request, pk):
    pengumuman = get_object_or_404(Pengumuman, pk=pk, created_by=request.user)
    locked_kode = pengumuman.kode_asdos or _kode_asdos_user(request.user)

    if request.method == 'POST':
        form = PengumumanForm(request.POST, instance=pengumuman)
        if form.is_valid():
            updated = form.save(commit=False)
            updated.kode_asdos = locked_kode
            updated.edited_at = timezone.now()
            updated.save()
            messages.success(
                request,
                f'Pengumuman untuk "{updated.mata_kuliah.nama_mk}" berhasil diperbarui.',
            )
            return redirect(reverse('banksoal:dashboard_asdos') + '?tab=announcement')
    else:
        form = PengumumanForm(instance=pengumuman, initial={'kode_asdos': locked_kode})

    return render(request, 'banksoal/form_pengumuman.html', {
        'form': form,
        'pengumuman': pengumuman,
        'is_edit': True,
    })


@asdos_required
@require_POST
def hapus_pengumuman(request, pk):
    pengumuman = get_object_or_404(Pengumuman, pk=pk, created_by=request.user)
    pengumuman.delete()
    messages.success(request, 'Pengumuman berhasil dihapus.')
    return redirect(reverse('banksoal:dashboard_asdos') + '?tab=announcement')
