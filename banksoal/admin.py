from django.contrib import admin

from .models import MataKuliah, Semester, Soal, UserProfile, WhitelistAsdos


@admin.register(WhitelistAsdos)
class WhitelistAsdosAdmin(admin.ModelAdmin):
    list_display = ("npm", "nama_catatan")
    search_fields = ("npm", "nama_catatan")


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ("nama_lengkap", "npm", "role", "user")
    list_filter = ("role",)
    search_fields = ("npm", "nama_lengkap", "user__username")


@admin.register(Semester)
class SemesterAdmin(admin.ModelAdmin):
    list_display = ("nama", "urutan")
    ordering = ("urutan",)


@admin.register(MataKuliah)
class MataKuliahAdmin(admin.ModelAdmin):
    list_display = ("kode_mk", "nama_mk", "semester")
    list_filter = ("semester",)
    search_fields = ("kode_mk", "nama_mk")


@admin.register(Soal)
class SoalAdmin(admin.ModelAdmin):
    list_display = ("judul", "mata_kuliah", "kategori", "tahun", "uploaded_by", "created_at")
    list_filter = ("kategori", "tahun", "mata_kuliah__semester", "mata_kuliah")
    search_fields = ("judul", "deskripsi", "mata_kuliah__nama_mk", "mata_kuliah__kode_mk")
    autocomplete_fields = ("mata_kuliah",)
    readonly_fields = ("created_at", "updated_at")
