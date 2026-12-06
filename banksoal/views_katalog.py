from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, render

from .models import MataKuliah, Pengumuman, Semester, Soal

PRODI_CHOICES = [
    ("IK", "Ilmu Komputer"),
    ("KKI", "Ilmu Komputer KKI"),
    ("SI", "Sistem Informasi"),
    ("AI", "Kecerdasan Artifisial"),
]

VALID_PRODI = {kode for kode, _ in PRODI_CHOICES}

# Mapping resmi berdasarkan https://course.csui.dev (Semester 1-8 + urutan 9 untuk Mata Kuliah Pilihan)
# Menggunakan daftar kode MK sehingga MK bersama (misal CSGE602040 SDA di Sem 3 IK/SI & Sem 2 AI)
# cukup disimpan satu kali di database tanpa duplikasi soal.
KURIKULUM_PRODI_SEMESTER = {
    "IK": {
        1: ["CSGE601020", "CSGE601012", "CSGE601010", "CSCM601150"],
        2: ["CSGE601021", "CSCM601213", "CSGE601011", "CSCM601252"],
        3: ["CSGE602012", "CSGE602022", "CSCM602055", "CSCM602013", "CSGE602040"],
        4: ["CSGE602070", "CSCM602223", "CSGE602023", "CSGE602024", "CSCM602241"],
        5: ["CSCM603117", "CSCM603142", "CSCM603154", "CSGE603130", "CSCM603125"],
        6: ["CSGE603091", "CSCM603228"],
        7: ["CSGE604097", "CSGE614093"],
        8: ["CSGE604099", "CSGE604098"],
        9: [
            "CSCE604021", "CSCE604123", "CSCE604226", "CSCE604222", "CSCE604229",
            "CSCE604227", "CSCE604126", "CSCE604225", "CSCE604028", "CSCE604128",
            "CSCE604029", "CSCE604230", "CSCE604133", "CSCE604038", "CSCE604131",
            "CSCE604235", "CSCE604032", "CSCE604037", "CSCE604031", "CSCE604036",
            "CSCE604232", "CSCE604135", "CSIE604274", "CSCE604271", "CSCE604174",
            "CSCE604078", "CSCE604172", "CSCE604179", "CSCE604258", "CSCE604156",
            "CSCE604254", "CSCE604151", "CSCE604212", "CSCE604111", "CSCE604045",
            "CSCE604243", "CSCE604183", "CSIE604290",
        ],
    },
    "SI": {
        1: ["CSGE601012", "CSGE601010", "CSGE601020", "CSIM601190", "CSIM601191"],
        2: ["CSGE601021", "CSGE601011", "CSIM601251", "CSIM601280"],
        3: ["CSGE602022", "CSGE602040", "CSGE602012", "CSIM602155", "CSIM102113"],
        4: ["CSGE602023", "CSGE602024", "CSGE602070", "CSIM602263", "CSIM602281"],
        5: ["CSIM603026", "CSIM603183", "CSIM603182", "CSIM603154"],
        6: ["CSGE603091", "CSGE603130", "CSIM603229"],
        7: ["CSGE614093", "CSGE604097"],
        8: ["CSGE604099"],
        9: [
            "CSIE604274", "CSIE604171", "CSCE604174", "CSIE604271", "CSIE604276",
            "CSIE604378", "CSIE604279", "CSIE604273", "CSCE604179", "CSIE604284",
            "CSIE604186", "CSIE604181", "CSIE604183", "CSIE604180", "CSCE604180",
            "CSIE604285", "CSIE604182", "CSIE604080", "CSIE604160", "CSIE604161",
            "CSIE604163", "CSIE604262", "CSIE604165", "CSCE604156", "CSCE604258",
            "CSCE604243", "CSIE604290", "CSCE6042780",
        ],
    },
    "AI": {
        1: ["CSGE601020", "CSAM601011", "CSAM601010", "CSAM601012"],
        2: ["CSGE601021", "CSAM601022", "CSAM601014", "CSGE602040"],
        3: ["CSGE602070", "CSAM602013", "CSAM602150", "CSAM602131", "CSAM602130"],
        4: ["CSAM602232", "CSAM602241", "CSAM602233", "CSAM602251", "CSAM602271"],
        5: ["CSAM603090", "CSAM603152", "CSAM603135", "CSGE603091", "CSAM603134"],
        6: ["CSAM603223"],
        7: ["CSGE604097", "CSGE614093"],
        8: ["CSGE604099", "CSGE604098"],
        9: [
            "CSAE604236", "CSAE604131", "CSAE604034", "CSEA604031", "CSAE604030",
            "CSAE604233", "CSAE604032", "CSAE604037", "CSAE604033", "CSAE604232",
            "CSAE604135", "CSAE604035", "CSAE604222", "CSAE604240", "CSAE604070",
        ],
    },
    "KKI": {
        1: ["CSGE601012", "CSGE601010", "CSGE601020", "CSCM601150", "CSGE602012"],
        2: ["CSCM601213", "CSGE602040", "CSGE601011", "CSGE601021", "CSCM601252"],
        3: ["CSCM602241", "CSGE602070", "CSCM602055", "CSGE602022", "CSCM602013"],
        4: ["CSCM602223", "CSCM603142", "CSCM603154", "CSGE603130", "CSCM603125"],
        5: ["CSGE614093", "CSGE602024", "CSCM603117", "CSGE603091", "CSCM603228"],
        6: [],
        7: [],
        8: [],
        9: [],
    },
}

# Bobot SKS resmi per kode MK berdasarkan https://course.csui.dev
SKS_MAP = {
    # Semester 1
    "CSGE601020": 4, "CSGE601012": 3, "CSGE601010": 3, "CSCM601150": 4,
    "CSIM601190": 3, "CSIM601191": 3, "CSAM601011": 4, "CSAM601010": 4, "CSAM601012": 4,
    # Semester 2
    "CSGE601021": 4, "CSGE601011": 3, "CSCM601213": 3, "CSCM601252": 3,
    "CSIM601251": 3, "CSIM601280": 3, "CSAM601022": 3, "CSAM601014": 3,
    # Semester 3
    "CSGE602012": 3, "CSGE602022": 4, "CSGE602040": 4, "CSCM602055": 4, "CSCM602013": 3,
    "CSIM602155": 3, "CSIM102113": 4, "CSAM602013": 3, "CSAM602150": 4, "CSAM602131": 3, "CSAM602130": 4,
    # Semester 4
    "CSGE602070": 4, "CSGE602023": 3, "CSGE602024": 3, "CSCM602223": 4, "CSCM602241": 4,
    "CSIM602263": 4, "CSIM602281": 3, "CSAM602232": 4, "CSAM602241": 4, "CSAM602233": 4,
    "CSAM602251": 4, "CSAM602271": 4,
    # Semester 5
    "CSGE603130": 4, "CSCM603117": 3, "CSCM603142": 4, "CSCM603154": 3, "CSCM603125": 3,
    "CSIM603026": 4, "CSIM603183": 3, "CSIM603182": 3, "CSIM603154": 4,
    "CSAM603090": 3, "CSAM603152": 4, "CSAM603135": 4, "CSAM603134": 4,
    # Semester 6
    "CSGE603091": 3, "CSCM603228": 6, "CSIM603229": 6, "CSAM603223": 6,
    # Semester 7
    "CSGE604097": 6, "CSGE614093": 3,
    # Semester 8
    "CSGE604099": 6, "CSGE604098": 4,
    # Pilihan (1 SKS, 3 SKS, 4 SKS)
    "CSCE604021": 3, "CSCE604123": 4, "CSCE604226": 3, "CSCE604222": 4, "CSCE604229": 4,
    "CSCE604227": 3, "CSCE604126": 4, "CSCE604225": 1, "CSCE604028": 3, "CSCE604128": 4,
    "CSCE604029": 3, "CSCE604230": 3, "CSCE604133": 3, "CSCE604038": 4, "CSCE604131": 3,
    "CSCE604235": 4, "CSCE604032": 3, "CSCE604037": 3, "CSCE604031": 3, "CSCE604036": 3,
    "CSCE604232": 3, "CSCE604135": 4, "CSIE604274": 3, "CSCE604271": 3, "CSCE604174": 3,
    "CSCE604078": 3, "CSCE604172": 3, "CSCE604179": 3, "CSCE604258": 4, "CSCE604156": 4,
    "CSCE604254": 3, "CSCE604151": 3, "CSCE604212": 3, "CSCE604111": 3, "CSCE604045": 3,
    "CSCE604243": 4, "CSCE604183": 3, "CSIE604290": 3, "CSIE604171": 3, "CSIE604271": 3,
    "CSIE604276": 3, "CSIE604378": 3, "CSIE604279": 3, "CSIE604273": 3, "CSIE604284": 3,
    "CSIE604186": 3, "CSIE604181": 3, "CSIE604183": 3, "CSIE604180": 3, "CSCE604180": 3,
    "CSIE604285": 3, "CSIE604182": 3, "CSIE604080": 3, "CSIE604160": 3, "CSIE604161": 3,
    "CSIE604163": 3, "CSIE604262": 3, "CSIE604165": 3, "CSCE6042780": 3,
    "CSAE604236": 3, "CSAE604131": 3, "CSAE604034": 3, "CSEA604031": 3, "CSAE604030": 3,
    "CSAE604233": 3, "CSAE604032": 3, "CSAE604037": 3, "CSAE604033": 3, "CSAE604232": 3,
    "CSAE604135": 4, "CSAE604035": 3, "CSAE604222": 4, "CSAE604240": 3, "CSAE604070": 3,
}

# Nama mata kuliah resmi berbahasa Inggris untuk Ilmu Komputer KKI (course.csui.dev)
# Selalu tampil dalam bahasa Inggris saat prodi KKI dipilih, serta dipakai saat mode bahasa EN.
KKI_EN_NAMES = {
    "CSGE601012": "Calculus 1",
    "CSGE601010": "Discrete Mathematics 1",
    "CSGE601020": "Foundations of Programming 1",
    "CSCM601150": "Introduction to Digital Systems",
    "CSGE602012": "Linear Algebra",
    "CSCM601213": "Calculus 2",
    "CSGE602040": "Data Structures & Algorithms",
    "CSGE601011": "Discrete Mathematics 2",
    "CSGE601021": "Foundations of Programming 2",
    "CSCM601252": "Introduction to Computer Organization",
    "CSCM602241": "Automata & Theory of Languages",
    "CSGE602070": "Databases",
    "CSCM602055": "Operating Systems",
    "CSGE602022": "Platform-based Development",
    "CSCM602013": "Statistics & Probability",
    "CSCM602223": "Advanced Programming",
    "CSCM603142": "Algorithm Design & Analysis",
    "CSCM603154": "Computer Networks & Security",
    "CSGE603130": "Introduction to Artificial Intelligence and Data Science",
    "CSCM603125": "Software Engineering",
    "CSGE614093": "Computer & Society",
    "CSGE602024": "Human Computer Interaction",
    "CSCM603117": "Numerical Analysis",
    "CSGE603091": "Scientific Writing & Research Methodology",
    "CSCM603228": "Software Engineering Projects",
}

# Terjemahan nama mata kuliah tambahan untuk mode bahasa EN
EN_COURSE_NAMES = {
    **KKI_EN_NAMES,
    "CSGE602023": "Introduction to Software Security",
    "CSGE604097": "Internship",
    "CSGE604099": "Individual Final Project",
    "CSGE604098": "Group Final Project",
    "CSIM601190": "Business Management",
    "CSIM601191": "Business and Technical Communication",
    "CSIM601251": "Fundamentals of Computer Architecture",
    "CSIM601280": "Principles of Information Systems",
    "CSIM602155": "Introduction to Operating Systems",
    "CSIM102113": "Introduction to Statistics",
    "CSIM602263": "Enterprise Information Systems and Accounting",
    "CSIM602281": "IT Project Management",
    "CSIM603026": "Enterprise Application Architecture and Programming",
    "CSIM603183": "Information Systems Analysis and Design",
    "CSIM603182": "Information Systems Management",
    "CSIM603154": "Data and Communication Networks",
    "CSIM603229": "Information Systems Development Project",
    "CSAM601011": "Univariate Calculus",
    "CSAM601010": "Logic and Discrete Structures",
    "CSAM601012": "Linear Structures",
    "CSAM601022": "Artificial Intelligence Product Design",
    "CSAM601014": "Probability and Statistics",
    "CSAM602013": "Multivariate Calculus",
    "CSAM602150": "Introduction to Computer Architecture and Operating Systems",
    "CSAM602131": "Knowledge Representation and Reasoning",
    "CSAM602130": "Data Science and Machine Learning",
    "CSAM602232": "Deep Learning",
    "CSAM602241": "Search and Optimization",
    "CSAM602233": "Computer Vision",
    "CSAM602251": "AI Systems Engineering and Operations",
    "CSAM602271": "Data Engineering",
    "CSAM603090": "AI Ethics",
    "CSAM603152": "Computer Systems Networks",
    "CSAM603135": "Generative Artificial Intelligence",
    "CSAM603134": "Natural Language Processing",
    "CSAM603223": "AI Product Development Project",
}


def _matkul_for_semester_and_prodi(semester, prodi_aktif):
    """Ambil queryset MataKuliah sesuai semester dan filter prodi."""
    if not prodi_aktif:
        return semester.mata_kuliah.annotate(jumlah_soal=Count("daftar_soal")).order_by("nama_mk")

    prodi_sem_map = KURIKULUM_PRODI_SEMESTER.get(prodi_aktif, {})
    if semester.urutan in prodi_sem_map:
        kode_resmi = prodi_sem_map[semester.urutan]
        if not kode_resmi:
            return MataKuliah.objects.none()
        return (
            MataKuliah.objects.filter(kode_mk__in=kode_resmi)
            .annotate(jumlah_soal=Count("daftar_soal"))
            .order_by("nama_mk")
        )

    # Fallback jika semester punya urutan di luar 1-9
    prefix_map = {
        "IK": ("CSGE", "CSCM", "CSCE"),
        "KKI": ("CSGE", "CSCM"),
        "SI": ("CSGE", "CSIM", "CSIE"),
        "AI": ("CSAM", "CSAE", "CSEA", "CSAI"),
    }
    q = Q()
    for p in prefix_map.get(prodi_aktif, ()):
        q |= Q(kode_mk__istartswith=p)
    return (
        semester.mata_kuliah.filter(q)
        .annotate(jumlah_soal=Count("daftar_soal"))
        .order_by("nama_mk")
    )


def home(request):
    """Halaman beranda: menampilkan daftar seluruh semester dengan filter prodi opsional."""
    prodi_aktif = request.GET.get("prodi", "").upper().strip()
    if prodi_aktif not in VALID_PRODI:
        prodi_aktif = ""

    daftar_semester = list(
        Semester.objects.annotate(jumlah_matkul=Count("mata_kuliah")).order_by("urutan")
    )

    if prodi_aktif:
        semua_kode_tersedia = set(MataKuliah.objects.values_list("kode_mk", flat=True))
        filtered_semesters = []
        for sem in daftar_semester:
            kode_resmi = KURIKULUM_PRODI_SEMESTER.get(prodi_aktif, {}).get(sem.urutan)
            if kode_resmi is not None:
                if prodi_aktif == "KKI" and not kode_resmi:
                    continue
                sem.jumlah_matkul = sum(1 for k in kode_resmi if k in semua_kode_tersedia)
            else:
                sem.jumlah_matkul = _matkul_for_semester_and_prodi(sem, prodi_aktif).count()
            filtered_semesters.append(sem)
        daftar_semester = filtered_semesters

    PRODI_LABELS_ID = {
        "IK": "Ilmu Komputer",
        "KKI": "Ilmu Komputer KKI",
        "SI": "Sistem Informasi",
        "AI": "Kecerdasan Artifisial",
    }
    PRODI_LABELS_EN = {
        "IK": "Computer Science",
        "KKI": "Computer Science IUP",
        "SI": "Information Systems",
        "AI": "Artificial Intelligence",
    }

    pengumuman_qs = Pengumuman.objects.select_related(
        "mata_kuliah", "mata_kuliah__semester"
    ).order_by("-created_at")
    if prodi_aktif:
        kode_prodi = {
            kode
            for daftar_kode in KURIKULUM_PRODI_SEMESTER.get(prodi_aktif, {}).values()
            for kode in daftar_kode
        }
        pengumuman_qs = pengumuman_qs.filter(mata_kuliah__kode_mk__in=kode_prodi)
    pengumuman_global = pengumuman_qs[:6]

    context = {
        "daftar_semester": daftar_semester,
        "prodi_choices": PRODI_CHOICES,
        "prodi_aktif": prodi_aktif,
        "prodi_label": PRODI_LABELS_ID.get(prodi_aktif, ""),
        "prodi_label_en": PRODI_LABELS_EN.get(prodi_aktif, ""),
        "pengumuman_global": pengumuman_global,
    }
    return render(request, "banksoal/home.html", context)


def daftar_matkul(request, semester_id):
    """Menampilkan daftar mata kuliah pada semester tertentu dengan filter prodi dan pencarian."""
    semester = get_object_or_404(Semester, id=semester_id)
    query = request.GET.get("q", "").strip()
    prodi_aktif = request.GET.get("prodi", "").upper().strip()
    if prodi_aktif not in VALID_PRODI:
        prodi_aktif = ""

    matkul_list = _matkul_for_semester_and_prodi(semester, prodi_aktif)

    if query:
        matkul_list = matkul_list.filter(
            Q(nama_mk__icontains=query) | Q(kode_mk__icontains=query)
        )

    matkul_list = list(matkul_list)
    for mk in matkul_list:
        mk.sks = SKS_MAP.get(mk.kode_mk)
        if prodi_aktif == "KKI":
            mk.nama_tampil = KKI_EN_NAMES.get(mk.kode_mk, mk.nama_mk)
            mk.nama_en = mk.nama_tampil
        else:
            mk.nama_tampil = mk.nama_mk
            mk.nama_en = EN_COURSE_NAMES.get(mk.kode_mk, mk.nama_mk)
    if prodi_aktif == "KKI":
        matkul_list.sort(key=lambda m: m.nama_tampil.lower())

    context = {
        "semester": semester,
        "matkul_list": matkul_list,
        "query": query,
        "prodi_choices": PRODI_CHOICES,
        "prodi_aktif": prodi_aktif,
    }
    return render(request, "banksoal/daftar_matkul.html", context)


def detail_matkul(request, matkul_id):
    """Menampilkan pengumuman asdos dan daftar soal untuk suatu mata kuliah."""
    matkul = get_object_or_404(
        MataKuliah.objects.select_related("semester"),
        id=matkul_id,
    )
    prodi_aktif = request.GET.get("prodi", "").upper().strip()
    if prodi_aktif not in VALID_PRODI:
        prodi_aktif = ""
    matkul.sks = SKS_MAP.get(matkul.kode_mk)
    if prodi_aktif == "KKI":
        matkul.nama_tampil = KKI_EN_NAMES.get(matkul.kode_mk, matkul.nama_mk)
        matkul.nama_en = matkul.nama_tampil
    else:
        matkul.nama_tampil = matkul.nama_mk
        matkul.nama_en = EN_COURSE_NAMES.get(matkul.kode_mk, matkul.nama_mk)

    kategori_aktif = request.GET.get("kategori", "").strip()
    tahun_aktif = request.GET.get("tahun", "").strip()
    query = request.GET.get("q", "").strip()

    valid_kategori = {kode for kode, _ in Soal.KATEGORI_CHOICES}
    if kategori_aktif not in valid_kategori:
        kategori_aktif = ""

    soal_list = (
        matkul.daftar_soal.select_related("uploaded_by", "uploaded_by__profile")
        .order_by("-tahun", "-created_at")
    )

    if kategori_aktif:
        soal_list = soal_list.filter(kategori=kategori_aktif)

    if tahun_aktif.isdigit():
        soal_list = soal_list.filter(tahun=int(tahun_aktif))
    else:
        tahun_aktif = ""

    if query:
        soal_list = soal_list.filter(
            Q(judul__icontains=query) | Q(deskripsi__icontains=query)
        )

    daftar_tahun = (
        matkul.daftar_soal.values_list("tahun", flat=True)
        .distinct()
        .order_by("-tahun")
    )

    pengumuman_asdos = (
        Pengumuman.objects.filter(mata_kuliah=matkul)
        .select_related("created_by")
        .order_by("-created_at")[:5]
    )

    context = {
        "matkul": matkul,
        "prodi_aktif": prodi_aktif,
        "soal_list": soal_list,
        "pengumuman_asdos": pengumuman_asdos,
        "kategori_choices": Soal.KATEGORI_CHOICES,
        "kategori_aktif": kategori_aktif,
        "daftar_tahun": daftar_tahun,
        "tahun_aktif": tahun_aktif,
        "query": query,
        "total_semua_soal": matkul.daftar_soal.count(),
    }
    return render(request, "banksoal/detail_matkul.html", context)
