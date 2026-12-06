# Generated manually matching Django 6.1.4 schema for Pengumuman

import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("banksoal", "0001_initial"),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name="Pengumuman",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID",
                    ),
                ),
                (
                    "kode_asdos",
                    models.CharField(
                        help_text="Kode inisial asdos, contoh: SRD",
                        max_length=15,
                    ),
                ),
                (
                    "deskripsi",
                    models.TextField(help_text="Isi pengumuman untuk mahasiswa"),
                ),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("edited_at", models.DateTimeField(blank=True, null=True)),
                (
                    "created_by",
                    models.ForeignKey(
                        blank=True,
                        null=True,
                        on_delete=django.db.models.deletion.SET_NULL,
                        related_name="pengumuman_dibuat",
                        to=settings.AUTH_USER_MODEL,
                    ),
                ),
                (
                    "mata_kuliah",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="pengumuman",
                        to="banksoal.matakuliah",
                    ),
                ),
            ],
            options={
                "verbose_name_plural": "Pengumuman",
                "ordering": ["-created_at"],
            },
        ),
        migrations.AddField(
            model_name="soal",
            name="kode_asdos",
            field=models.CharField(
                blank=True,
                default="",
                help_text="Kode inisial asdos, contoh: SRD",
                max_length=15,
            ),
        ),
        migrations.AddField(
            model_name="userprofile",
            name="kode_asdos",
            field=models.CharField(
                blank=True,
                default="",
                help_text="Kode inisial asdos, contoh: SRD",
                max_length=15,
            ),
        ),
    ]
