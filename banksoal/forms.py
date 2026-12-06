from django import forms
from .models import MataKuliah, Pengumuman, Soal


_INPUT_CLS = (
    'w-full rounded-[12px] border border-hairline-strong bg-cd-card px-3.5 py-2.5 '
    'text-[14.5px] text-cd-ink placeholder:text-cd-muted '
    'focus:border-cd-primary focus:outline-none focus:ring-2 focus:ring-cd-primary/20 transition'
)


class SoalForm(forms.ModelForm):
    class Meta:
        model = Soal
        fields = [
            'kode_asdos',
            'mata_kuliah',
            'judul',
            'kategori',
            'tahun',
            'file_url',
            'pembahasan_url',
            'deskripsi',
        ]
        labels = {
            'kode_asdos': 'Kode Asdos',
            'pembahasan_url': 'URL Pembahasan (Opsional)',
            'deskripsi': 'Deskripsi (Opsional)',
        }
        widgets = {
            'kode_asdos': forms.TextInput(attrs={
                'class': _INPUT_CLS + ' uppercase font-mono opacity-85 cursor-not-allowed',
                'maxlength': 15,
                'readonly': 'readonly',
                'placeholder': 'Contoh: SRD',
            }),
            'mata_kuliah': forms.Select(attrs={'class': _INPUT_CLS}),
            'judul': forms.TextInput(attrs={
                'class': _INPUT_CLS,
                'placeholder': 'Contoh: Latihan Asistensi 4 - Rekursi',
            }),
            'kategori': forms.Select(attrs={'class': _INPUT_CLS}),
            'tahun': forms.NumberInput(attrs={
                'class': _INPUT_CLS,
                'min': 2000,
                'max': 2100,
            }),
            'file_url': forms.URLInput(attrs={
                'class': _INPUT_CLS,
                'placeholder': 'https://drive.google.com/...',
            }),
            'pembahasan_url': forms.URLInput(attrs={
                'class': _INPUT_CLS,
                'placeholder': 'https://drive.google.com/...',
            }),
            'deskripsi': forms.Textarea(attrs={
                'class': _INPUT_CLS,
                'rows': 3,
                'placeholder': 'Catatan tambahan dari asdos',
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['mata_kuliah'].queryset = (
            MataKuliah.objects.select_related('semester')
            .exclude(semester__urutan=8)
            .exclude(kode_mk='CSGE604097')
            .order_by('semester__urutan', 'nama_mk')
        )
        self.fields['mata_kuliah'].label_from_instance = (
            lambda obj: f"{obj.semester.nama} | {obj.kode_mk} - {obj.nama_mk}"
        )
        self.fields['kode_asdos'].required = False

    def clean_kode_asdos(self):
        return (self.cleaned_data.get('kode_asdos') or '').strip().upper()


class PengumumanForm(forms.ModelForm):
    class Meta:
        model = Pengumuman
        fields = [
            'kode_asdos',
            'mata_kuliah',
            'deskripsi',
        ]
        labels = {
            'kode_asdos': 'Kode Asdos',
            'mata_kuliah': 'Mata Kuliah',
            'deskripsi': 'Deskripsi',
        }
        widgets = {
            'kode_asdos': forms.TextInput(attrs={
                'class': _INPUT_CLS + ' uppercase font-mono opacity-85 cursor-not-allowed',
                'maxlength': 15,
                'readonly': 'readonly',
                'placeholder': 'Contoh: SRD',
            }),
            'mata_kuliah': forms.Select(attrs={'class': _INPUT_CLS}),
            'deskripsi': forms.Textarea(attrs={
                'class': _INPUT_CLS,
                'rows': 4,
                'placeholder': 'Tulis pengumuman untuk mahasiswa mata kuliah ini',
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['mata_kuliah'].queryset = (
            MataKuliah.objects.select_related('semester')
            .exclude(semester__urutan=8)
            .exclude(kode_mk='CSGE604097')
            .order_by('semester__urutan', 'nama_mk')
        )
        self.fields['mata_kuliah'].label_from_instance = (
            lambda obj: f"{obj.semester.nama} | {obj.kode_mk} - {obj.nama_mk}"
        )
        self.fields['kode_asdos'].required = False

    def clean_kode_asdos(self):
        return (self.cleaned_data.get('kode_asdos') or '').strip().upper()
