# Lorong Senja — Tugas Besar Praktikum Komputer Grafik 3D

Repositori resmi tim **Not’Okeh (Kelas 2B, Semester 3)** untuk mata kuliah **Praktikum Komputer Grafik (25IF2115)**, Politeknik Negeri Bandung.

## Tentang Permainan

Dalam **Lorong Senja**, seorang mahasiswa tertinggal seorang diri di gedung jurusan yang telah terkunci menjelang malam. Sebelum waktu senja habis dan makhluk penunggu jurusan muncul dalam kegelapan, pemain harus menyusuri lorong ruang kelas bernomor untuk mencari kunci ruangan serta kartu akses pembuka pintu keluar utama.

- **Mesin & Bahasa:** Godot 4.3 .NET (C#)
- **Platform:** PC (Windows) dengan papan ketik dan tetikus
- **Genre:** Eksplorasi teka-teki horor ringan orang pertama (*First-Person Escape Room*)
- **Repositori:** https://github.com/hmzahiqball/gdd-komgraf

---

## Anggota Tim & Pembagian Peran

| Nama Lengkap | NIM | GitHub | Peran & Tanggung Jawab Utama |
| :--- | :--- | :--- | :--- |
| **Hilmi Kautsar** | 251511041 | [`@HilLDesse`](https://github.com/HilLDesse) | **Peran 1:** Desain level *indoor* & pencahayaan senja (Modul 1), denah GDD, video Demo UAS, serta 5 aset Python perabot kelas (`H-01` s.d. `H-05`). |
| **Putra Suyapratama** | 251511056 | [`@hmzahiqball`](https://github.com/hmzahiqball) | **Peran 2:** Gerak & kamera *first-person* (Modul 2), interaksi `RayCast3D` & teka-teki kunci/panel (Modul 3), arsitektur & integrasi GitHub, serta 5 aset Python objek interaktif (`P-01` s.d. `P-05`). |
| **Muhammad Rafi Ardiyansyah** | 251511051 | [`@Rafreaakk`](https://github.com/Rafreaakk) | **Peran 3:** UI/HUD, timer senja & *game over* penunggu, audio 3 permukaan (Modul 4), uji main & revisi (Modul 5), dokumen akhir PDF, serta 5 aset Python penanda ruang (`R-01` s.d. `R-05`). |

---

## Struktur Direktori Repositori

```text
gdd-komgraf/
├── README.md                      # Ringkasan proyek & panduan tim
├── .gitignore                     # Aturan ignore Godot 4.3 .NET, Blender, & OS
├── .gitattributes                 # Normalisasi line-ending & aset biner
├── docs/
│   ├── GDD_Lorong_Senja.md        # Dokumen Desain Permainan (GDD) tim
│   ├── CONTRIBUTING.md            # Panduan alur Git & pencegahan konflik Godot
│   ├── CREDITS.md                 # Daftar kredit aset eksternal & inspirasi
│   ├── assets_list/               # Dokumen daftar aset & PDF final UAS
│   └── denah/                     # Gambar denah level, bukti visual, & sketsa HUD
├── python_assets/                 # Skrip Python Blender (.py) minimal 5/anggota
│   ├── hilmi/                     # H-01 s.d. H-05 (struktur & perabot kelas)
│   ├── putra/                     # P-01 s.d. P-05 (objek interaktif)
│   └── rafi/                      # R-01 s.d. R-05 (penanda ruang & properti lobi)
└── godot_project/                 # Proyek utama Godot 4.3 .NET (C#)
    ├── project.godot              # Konfigurasi proyek & Input Map
    ├── LorongSenja.csproj         # Konfigurasi build C# (.NET 8)
    ├── LorongSenja.sln            # File solusi C#
    ├── assets/
    │   ├── models/
    │   │   ├── hilmi/             # Ekspor .glb milik Hilmi
    │   │   ├── putra/             # Ekspor .glb milik Putra
    │   │   ├── rafi/              # Ekspor .glb milik Rafi
    │   │   └── external/          # Model 3D eksternal (jika ada, wajib dicatat di CREDITS.md)
    │   ├── audio/
    │   │   ├── footsteps/         # Audio langkah (kayu, batu/keramik, rumput)
    │   │   ├── ambience/          # Suara latar gedung senja
    │   │   └── sfx/               # Efek suara interaksi & penunggu
    │   └── textures/              # Tekstur pendukung
    ├── scenes/
    │   ├── levels/                # Scene level utama (level_utama.tscn) — Hilmi
    │   ├── player/                # Scene pemain & kamera (player.tscn) — Putra
    │   ├── interactables/         # Scene objek interaktif (kunci, panel, lampu, loker) — Putra
    │   └── ui/                    # Scene menu utama, HUD, jeda, menang, game over — Rafi
    └── scripts/
        ├── environment/           # Skrip lingkungan/pencahayaan — Hilmi
        ├── player/                # Skrip gerak & kamera C# — Putra
        ├── interactables/         # Skrip RayCast3D & teka-teki C# — Putra
        ├── ui/                    # Skrip HUD, timer senja, transisi layar C# — Rafi
        └── audio/                 # Skrip audio 3 permukaan & SFX C# — Rafi
```

---

## Cara Menjalankan Proyek

1. **Prasyarat:**
   - [Godot Engine 4.3 .NET](https://godotengine.org/) (versi .NET/C#)
   - [.NET 8 SDK](https://dotnet.microsoft.com/download/dotnet/8.0)
   - [Blender](https://www.blender.org/) (untuk menjalankan skrip pemodelan Python `.py` dan ekspor `.glb`)
2. **Clone Repositori:**
   ```bash
   git clone https://github.com/hmzahiqball/gdd-komgraf.git
   cd gdd-komgraf
   ```
3. **Buka di Godot 4.3 .NET:**
   - Buka Godot Project Manager → klik **Import** → pilih `godot_project/project.godot`.
   - Klik **Build** (ikon palu di pojok kanan atas) untuk memverifikasi kompilasi proyek C#.

---

## Jadwal & Tenggat Penting

- **16 Desember 2026:** Pengumpulan Game Design Document (GDD).
- **17–24 Desember 2026:** Produksi aset Python, level *indoor*, mekanik gerak/interaksi, UI/timer, dan audio.
- **25–30 Desember 2026:** Integrasi penuh, uji main (*playtesting*), dan revisi.
- **2 Januari 2027 pukul 20.00 WIB:** Pengumpulan final UAS (`NotOkeh.zip`, Video Demo YouTube, `NotOkeh_EAS_List Aset _SumberAset.pdf`, dan `NotOkeh_README.pdf`).

Baca [docs/CONTRIBUTING.md](docs/CONTRIBUTING.md) sebelum mulai melakukan commit!
