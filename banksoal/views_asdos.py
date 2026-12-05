from functools import wraps

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import SoalForm
from .models import Soal


def asdos_required(view_func):
    """Memastikan hanya user yang login dengan role ASDOS yang dapat mengakses view."""
    @wraps(view_func)
    @login_required
    def _wrapped_view(request, *args, **kwargs):
        profile = getattr(request.user, 'profile', None)
        if profile is None or profile.role != 'ASDOS':
            raise PermissionDenied("Halaman ini hanya dapat diakses oleh Asdos.")
        return view_func(request, *args, **kwargs)
    return _wrapped_view


@asdos_required
def dashboard_asdos(request):
    tab = request.GET.get('tab', 'semua')
    if tab not in ('semua', 'saya'):
        tab = 'semua'

    pembahasan = request.GET.get('pembahasan', 'semua')
    if pembahasan not in ('semua', 'ada', 'belum'):
        pembahasan = 'semua'

    daftar_soal = Soal.objects.select_related(
        'mata_kuliah', 'mata_kuliah__semester', 'uploaded_by'
    ).all()

    if tab == 'saya':
        daftar_soal = daftar_soal.filter(uploaded_by=request.user)

    if pembahasan == 'ada':
        daftar_soal = daftar_soal.filter(pembahasan_url__isnull=False).exclude(pembahasan_url='')
    elif pembahasan == 'belum':
        daftar_soal = daftar_soal.filter(Q(pembahasan_url__isnull=True) | Q(pembahasan_url=''))

    total_semua = Soal.objects.count()
    total_saya = Soal.objects.filter(uploaded_by=request.user).count()

    return render(request, 'banksoal/dashboard_asdos.html', {
        'daftar_soal': daftar_soal,
        'active_tab': tab,
        'active_pembahasan': pembahasan,
        'total_semua': total_semua,
        'total_saya': total_saya,
    })


@asdos_required
def tambah_soal(request):
    if request.method == 'POST':
        form = SoalForm(request.POST)
        if form.is_valid():
            soal = form.save(commit=False)
            soal.uploaded_by = request.user
            soal.save()
            messages.success(request, f'Soal "{soal.judul}" berhasil ditambahkan.')
            return redirect('banksoal:dashboard_asdos')
    else:
        form = SoalForm()

    return render(request, 'banksoal/form_soal.html', {
        'form': form,
        'is_edit': False,
    })


@asdos_required
def edit_soal(request, pk):
    soal = get_object_or_404(Soal, pk=pk)

    if request.method == 'POST':
        form = SoalForm(request.POST, instance=soal)
        if form.is_valid():
            form.save()
            messages.success(request, f'Soal "{soal.judul}" berhasil diperbarui.')
            return redirect('banksoal:dashboard_asdos')
    else:
        form = SoalForm(instance=soal)

    return render(request, 'banksoal/form_soal.html', {
        'form': form,
        'soal': soal,
        'is_edit': True,
    })


@asdos_required
@require_POST
def hapus_soal(request, pk):
    soal = get_object_or_404(Soal, pk=pk)
    judul = soal.judul
    soal.delete()
    messages.success(request, f'Soal "{judul}" berhasil dihapus.')
    return redirect('banksoal:dashboard_asdos')
