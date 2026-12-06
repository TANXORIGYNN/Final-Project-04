from django import forms
from .models import MataKuliah, Soal


class SoalForm(forms.ModelForm):
    class Meta:
        model = Soal
        fields = [
            'mata_kuliah',
            'judul',
            'kategori',
            'tahun',
            'file_url',
            'pembahasan_url',
            'deskripsi',
        ]
        widgets = {
            'mata_kuliah': forms.Select(attrs={
                'class': 'w-full rounded-lg border border-gray-300 bg-white px-3 py-2 text-sm text-gray-900 focus:border-blue-500 focus:outline-none focus:ring-1 focus:ring-blue-500',
            }),
            'judul': forms.TextInput(attrs={
                'class': 'w-full rounded-lg border border-gray-300 bg-white px-3 py-2 text-sm text-gray-900 placeholder-gray-400 focus:border-blue-500 focus:outline-none focus:ring-1 focus:ring-blue-500',
                'placeholder': 'Contoh: Latihan Asistensi 4 - Rekursi',
            }),
            'kategori': forms.Select(attrs={
                'class': 'w-full rounded-lg border border-gray-300 bg-white px-3 py-2 text-sm text-gray-900 focus:border-blue-500 focus:outline-none focus:ring-1 focus:ring-blue-500',
            }),
            'tahun': forms.NumberInput(attrs={
                'class': 'w-full rounded-lg border border-gray-300 bg-white px-3 py-2 text-sm text-gray-900 focus:border-blue-500 focus:outline-none focus:ring-1 focus:ring-blue-500',
                'min': 2000,
                'max': 2100,
            }),
            'file_url': forms.URLInput(attrs={
                'class': 'w-full rounded-lg border border-gray-300 bg-white px-3 py-2 text-sm text-gray-900 placeholder-gray-400 focus:border-blue-500 focus:outline-none focus:ring-1 focus:ring-blue-500',
                'placeholder': 'https://drive.google.com/...',
            }),
            'pembahasan_url': forms.URLInput(attrs={
                'class': 'w-full rounded-lg border border-gray-300 bg-white px-3 py-2 text-sm text-gray-900 placeholder-gray-400 focus:border-blue-500 focus:outline-none focus:ring-1 focus:ring-blue-500',
                'placeholder': 'https://drive.google.com/... (opsional)',
            }),
            'deskripsi': forms.Textarea(attrs={
                'class': 'w-full rounded-lg border border-gray-300 bg-white px-3 py-2 text-sm text-gray-900 placeholder-gray-400 focus:border-blue-500 focus:outline-none focus:ring-1 focus:ring-blue-500',
                'rows': 3,
                'placeholder': 'Catatan tambahan dari asdos (opsional)',
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['mata_kuliah'].queryset = (
            MataKuliah.objects.select_related('semester')
            .order_by('semester__urutan', 'nama_mk')
        )
