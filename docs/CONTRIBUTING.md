# Panduan Kolaborasi Git — Tim Not’Okeh (Lorong Senja)

Dokumen ini menjadi acuan kerja tim pada repositori **https://github.com/hmzahiqball/gdd-komgraf** agar riwayat commit tiap anggota tercatat rapi untuk penilaian praktikum dan bebas dari *merge conflict* pada berkas Godot.

## 1. Pengaturan Akun Git (Wajib per Mahasiswa)

Setiap anggota **wajib** melakukan commit memakai akun GitHub masing-masing:

```bash
git config --global user.name "<username-github-sendiri>"
git config --global user.email "<email-github-terdaftar>"
```

## 2. Pembagian Branch Kerja

Jangan langsung melakukan *push* perubahan besar ke `main` tanpa pengecekan. Gunakan branch sesuai peran:

| Anggota | Branch Utama | Area Folder Kerja |
| :--- | :--- | :--- |
| **Hilmi** (`HilLDesse`) | `feat/hilmi-level` | `python_assets/hilmi/`, `godot_project/assets/models/hilmi/`, `godot_project/scenes/levels/`, `godot_project/scripts/environment/`, `docs/denah/` |
| **Putra** (`hmzahiqball`) | `feat/putra-gameplay` | `python_assets/putra/`, `godot_project/assets/models/putra/`, `godot_project/scenes/player/`, `godot_project/scenes/interactables/`, `godot_project/scripts/player/`, `godot_project/scripts/interactables/` |
| **Rafi** (`Rafreaakk`) | `feat/rafi-ui-audio` | `python_assets/rafi/`, `godot_project/assets/models/rafi/`, `godot_project/assets/audio/`, `godot_project/scenes/ui/`, `godot_project/scripts/ui/`, `godot_project/scripts/audio/`, `docs/CREDITS.md` |

## 3. Alur Kerja Harian

1. Selalu tarik versi terbaru dari `main` sebelum mulai bekerja:
   ```bash
   git checkout main
   git pull origin main
   ```
2. Pindah ke branch kerja masing-masing (buat baru jika belum ada):
   ```bash
   git checkout -b feat/hilmi-level   # pertama kali saja
   # atau jika sudah ada:
   git checkout feat/hilmi-level
   git merge main
   ```
3. Simpan perubahan dengan pesan commit yang jelas:
   ```bash
   git add <berkas-yang-diubah>
   git commit -m "feat(modul-1): tambah denah dan blok ruang kelas"
   git push -u origin feat/hilmi-level
   ```
4. Buat **Pull Request (PR)** ke branch `main` di GitHub, lalu kabari **Putra (`@hmzahiqball`)** selaku integrator untuk pengecekan dan *merge*.

## 4. Konvensi Pesan Commit

Gunakan awalan deskriptif agar kontribusi mudah diperiksa dosen:
- `docs:` perubahan GDD, README, CREDITS, atau catatan uji main
- `feat:` penambahan fitur, scene, atau skrip baru
- `asset:` penambahan skrip Python `.py` atau ekspor model `.glb` / audio
- `fix:` perbaikan bug, kolisi, atau hasil revisi uji main
- `chore:` konfigurasi repo, struktur folder, atau `.gitignore`

Contoh:
- `docs(gdd): isi modul 2, modul 3, dan lembar aset putra`
- `asset(putra): tambah skrip kunci_ruangan.py dan ekspor glb`
- `feat(modul-4): implementasi audio langkah 3 permukaan`

## 5. Aturan Penting Mencegah Konflik di Godot

1. **Pisahkan Scene (`.tscn`):**
   - Hilmi mengelola `scenes/levels/level_utama.tscn`.
   - Putra membangun `scenes/player/player.tscn` dan objek interaktif di `scenes/interactables/*.tscn` secara terpisah, lalu di-*instance* ke dalam `level_utama.tscn`.
   - Rafi membangun UI di `scenes/ui/*.tscn` secara terpisah.
2. **Jangan edit `project.godot` bersamaan:** Jika perlu menambah *Input Map* atau *Autoload*, koordinasikan dulu lewat grup tim.
3. **Commit berkas `.import`:** Biarkan berkas `.import` yang dihasilkan Godot ikut ter-commit, sedangkan folder `.godot/` otomatis diabaikan oleh `.gitignore`.
4. **Cek repositori privat:** Jika repositori diatur ke *Private*, pastikan akun GitHub dosen sudah diundang sebagai *Collaborator*.
