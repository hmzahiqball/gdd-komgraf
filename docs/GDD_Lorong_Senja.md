# Dokumen Desain Permainan 3D — Lorong Senja

> Dokumen ini merupakan draf GDD Tim **Not’Okeh** dengan **seluruh bagian Putra Suyapratama (Peran 2)** sudah terisi lengkap. Bagian milik **Hilmi (Peran 1)** dan **Rafi (Peran 3)** tetap dipertahankan dalam bentuk kerangka template agar masing-masing anggota dapat mengisinya dan melakukan commit dari akun GitHub sendiri sebelum pengumpulan GDD paling lambat **16 Desember 2026**. Bagian hasil uji aktual dan revisi akan diperbarui setelah prototipe dapat dimainkan.

---

## Identitas Proyek

| Butir | Isian tim |
| :--- | :--- |
| **Judul permainan** | Lorong Senja |
| **Tim dan kelas** | Not’Okeh, 2B, Semester 3 |
| **Versi dan tanggal** | Versi 1, 16 Desember 2026 |
| **Mesin dan platform** | Godot 4.7 .NET (C#), PC (Windows) dengan papan ketik dan tetikus |
| **Repositori GitHub tim** | https://github.com/hmzahiqball/gdd-komgraf |

---

## Konsep Permainan

Dalam **Lorong Senja**, seorang mahasiswa tertinggal seorang diri di gedung jurusan yang telah terkunci menjelang malam. Sebelum waktu senja habis dan makhluk penunggu jurusan muncul dalam kegelapan, pemain harus menyusuri lorong ruang kelas bernomor untuk mencari kunci ruangan serta kartu akses pembuka pintu keluar utama.

| Butir | Isian tim |
| :--- | :--- |
| **Premis** | Seorang mahasiswa yang terkunci di gedung jurusan harus menemukan kunci ruangan dan kartu akses pintu keluar sebelum waktu senja habis dan tertangkap oleh makhluk penunggu gedung. |
| **Genre dan pemain** | Eksplorasi teka-teki horor ringan orang pertama (*First-Person Escape Room*) untuk mahasiswa dan penikmat game horor semi-misteri, durasi 5–10 menit per sesi. |
| **Alur inti** | Telusuri lorong kelas bernomor sambil memantau sisa waktu senja → amati sorot cahaya & petunjuk → ambil kunci/kartu akses (`E`) → buka ruangan berikutnya menuju gerbang keluar. |
| **Kondisi selesai** | **Menang:** Kartu/Kunci akses utama digunakan pada panel pintu lobi dan pemain keluar sebelum waktu habis. **Gagal (*Game Over*):** Waktu senja habis (malam tiba) sehingga pemain tertangkap makhluk penunggu; pemain dapat menekan **Coba Lagi** untuk mengulang sesi permainan. |
| **Ruang lingkup** | **Fitur inti versi 1:** Taman masuk gedung (pembuka), stage utama *indoor* (lorong jurusan, ruang kelas bernomor, ruang staf/arsip, lobi keluar), timer waktu senja, sekuens *game over* penunggu, `RayCast3D`, dan audio langkah 3 permukaan. **Fitur ditunda:** Tata ruang kelas acak (*procedural*) dan Penunggu (Monster) AI pengejar bebas di sepanjang permainan. |

---

## Pembagian Kerja · 1–3 Mahasiswa

| Nama lengkap / NIM | Akun GitHub | Tanggung jawab | Hasil |
| :--- | :--- | :--- | :--- |
| Hilmi Kautsar / 251511041 | `HilLDesse` | Desain level *indoor* & pencahayaan senja (Modul 1), pemodelan 5 aset Python, serta dokumentasi denah dan video demo. | Scene taman & gedung jurusan (`level_utama.tscn`), tata cahaya, denah level, 5 berkas `.py`/`.glb` perabot kelas, dan video demo. |
| Muhammad Rafi Ardiyansyah / 251511051 | `Rafreaakk` | Pemrograman UI/HUD, timer senja & *game over* penunggu, audio 3 permukaan (Modul 4), uji main (Modul 5), serta pemodelan 5 aset Python. | Scene menu/HUD, skrip timer & sekuens *game over*, sistem audio langkah & latar, 5 berkas `.py`/`.glb` penanda ruang, serta laporan uji & README. |
| **Putra Suyapratama / 251511056** | `hmzahiqball` | Pemrograman gerak & kamera (Modul 2), interaksi `RayCast3D` & teka-teki kunci (Modul 3), pemodelan 5 aset Python, serta integrasi repositori. | Skrip pemain & kamera (`Player`), sistem interaksi komputer lab, loker/surat, kartu akses, kunci lobi & pintu, 5 berkas `.py`/`.glb` objek interaktif, dan paket kode. |

---

## Level dan Transisi Layar

### Perjalanan Pemain *(Diisi Hilmi)*

| Level dan lokasi | Tujuan pemain | Tantangan baru | Syarat lanjut / akhir |
| :--- | :--- | :--- | :--- |
| [1 · lokasi — Diisi Hilmi] | [Tujuan] | [Rintangan atau mekanik] | [Pemicu → tujuan berikut] |
| [2 · lokasi — Diisi Hilmi] | [Tujuan] | [Perubahan dari level 1] | [Pemicu → tujuan berikut] |

### Perpindahan Layar *(Diisi Rafi)*

| Layar awal | Aksi / kondisi | Layar tujuan dan umpan balik |
| :--- | :--- | :--- |
| Menu utama | Pilih Tombol Mulai | Masuk ke Level 1 (Taman Masuk Gedung) |
| [Saat bermain — Diisi Rafi] | [Jeda, lalu lanjutkan] | [Menu jeda → kembali ke level aktif] |
| [Level 1 — Diisi Rafi] | [Syarat level terpenuhi] | [Level 2 dan penanda tujuan] |
| [Level terakhir — Diisi Rafi] | [Tujuan akhir tercapai] | [Layar akhir; aksi Main Lagi] |

### Prinsip Desain, Sketsa, dan Jadwal *(Diisi Rafi)*

| Butir | Isian tim |
| :--- | :--- |
| **Prinsip desain** | [Diisi Rafi — Pengalaman yang dituju dan keputusan desain untuk mencapainya] |
| **Sketsa antarmuka** | [Diisi Rafi — Tempel rancangan HUD atau menu dan beri label pada informasi penting.] |
| **Jadwal tim** | [Diisi Rafi — Tanggal prototipe, integrasi, uji dan revisi. Kumpulkan permainan final dan berkas UAS pada 2 Januari 2027 pukul 20.00 WIB.] |

---

## Dunia, Rute, dan Gerak

### Modul 1 · Lingkungan 3D *(Diisi Hilmi)*

| Butir | Isian tim |
| :--- | :--- |
| **Tema dan suasana** | [Diisi Hilmi — Lokasi, waktu, palet warna dan sumber cahaya] |
| **Denah level** | [Diisi Hilmi — Gambar denah stage utama indoor. Tandai pintu masuk, hubungan antarruang, objek interaktif dan lokasi tujuan.] |
| **Komposisi rute** | [Diisi Hilmi — Sebutkan penanda arah, letak objek dan batas yang memiliki tumbukan.] |
| **Uji jarak pandang** | [Diisi Hilmi — Dari ambang pintu, apa yang terlihat oleh pemain? Ubah letak objek atau arah cahaya, lalu bandingkan.] |
| **Bukti visual** | [Diisi Hilmi — Tempel dua gambar atau tautannya, sebelum dan sesudah dari sudut yang sama.] |

### Modul 2 · Gerak dan Kamera *(Bagian Putra — Terisi)*

**Patokan uji gerak:** Pemain dapat menyusuri lorong sempit dan celah antarmeja kelas tanpa tersangkut, berhenti tepat di depan nomor pintu atau meja objek tanpa terlewat, serta membidik objek kecil (kunci/kartu akses) secara akurat.

| Butir | Isian tim |
| :--- | :--- |
| **Kontrol** | - **`W` / `A` / `S` / `D`** atau **Tombol Panah**: Berjalan maju, kiri, mundur, dan kanan menggunakan `CharacterBody3D`.<br>- **`Shift` (tahan)**: Berlari (*sprint*) untuk berpindah cepat antarruangan saat waktu senja menipis.<br>- **`Spasi`**: Melompat terbatas (*jump*) untuk melewati undakan rendah atau ambang pintu.<br>- **Tetikus (*Mouse*)**: Menggerakkan arah pandang kamera secara bebas (*first-person look*).<br>- **`E`**: Berinteraksi dengan objek yang dibidik titik tengah layar (terhubung ke Modul 3) serta menutup overlay Surat Petunjuk.<br>- **`Esc`**: Membuka/menutup Menu Jeda (mengganti mode kursor `Captured` ↔ `Visible`) atau menutup overlay Surat Petunjuk. |
| **Sudut pandang** | - **Posisi kamera**: Kamera orang pertama (`Camera3D`) dipasang pada node `Head` pada ketinggian mata `1,65 m` dari lantai dengan *Field of View* (FOV) `75°` agar ruang kelas terasa proporsional.<br>- **Sensitivitas**: Rancangan awal `0,0025 rad/piksel` sehingga pemain mudah menoleh di tikungan lorong sekaligus presisi saat membidik objek kecil.<br>- **Batas menengadah/menunduk (*pitch clamp*)**: Dibatasi `−85°` hingga `+85°` agar kamera tidak berputar terbalik (*camera flip*) saat memeriksa lantai atau langit-langit.<br>- **Batas area & jalur sempit**: Kapsul tumbukan pemain (`CollisionShape3D`) berukuran radius `0,3 m` dan tinggi `1,8 m` agar leluasa melewati kusen pintu (lebar ≥ `1,0 m`) dan lorong antarmeja tanpa tersangkut, sementara seluruh dinding gedung, pintu terkunci, dan pagar taman diberi `StaticBody3D`. |
| **Percobaan gerak** | **Rute uji aktual (`level_utama.tscn`, total 160,20 m · 20 segmen):** Mulai dari Pelataran Depan → masuk melalui Pintu Lobi Utama `[1]` → menyusuri Lorong Utama → Lorong Cabang Utara → masuk Ruang Kelas `R-102` melewati deretan 24 kursi kuliah menuju Loker `[3]` → kembali ke Lorong Utama → masuk Ruang Staf melewati celah 15 meja menuju `MejaStafUtama` (`[6]`) → berlari kembali ke Pintu Lobi Utama `[1]`.<br>**Hasil pengukuran aktual di Godot 4.7.2 (`CharacterBody3D.MoveAndSlide()`, kapsul `r=0,3 m`, `h=1,8 m`):**<br>- Jalan `3,5 m/detik`: `44,33 detik` (`tersangkut = tidak`)<br>- Jalan **`4,0 m/detik`**: **`38,80 detik`** (`tersangkut = tidak`)<br>- Jalan `4,5 m/detik`: `34,52 detik` (`tersangkut = tidak`)<br>- Lari `6,5 m/detik`: `23,97 detik` (`tersangkut = tidak`)<br>- Lari **`6,8 m/detik`**: **`22,88 detik`** (`tersangkut = tidak`)<br>- Lari `7,5 m/detik`: `20,77 detik` (`tersangkut = tidak`) |
| **Keputusan** | **Nilai pilihan final (terverifikasi in-engine):**<br>- Kecepatan jalan **`4,0 m/detik`** (`38,80 detik` sepanjang rute 160,20 m): Cukup terkendali agar pemain sempat membaca papan informasi/nomor kelas, mengamati sorot cahaya lampu meja, dan berhenti tepat di depan loker atau meja objek tanpa terlewat.<br>- Kecepatan lari **`6,8 m/detik`** (`22,88 detik` sepanjang rute 160,20 m): Memberi rasa mendesak yang pas untuk kembali ke Pintu Lobi Utama saat klimaks timer senja tanpa terasa licin di tikungan lorong cabang.<br>- Kecepatan lompat **`4,5 m/detik`** (gravitasi `9,8 m/detik²`), sensitivitas **`0,0025 rad/piksel`**, batas *pitch* **`±85°`**, `FloorMaxAngle = 45°`.<br>**Hasil verifikasi kolisi:** Seluruh 6 kecepatan lolos 20 segmen rute (kusen pintu `H-01`, celah 24 kursi kuliah, dan celah 15 meja Ruang Staf) dengan **`0` kasus tersangkut (*snagging*)**. |

---

## Interaksi dan Suara

### Modul 3 · Interaksi dan Umpan Balik *(Bagian Putra — Terisi)*

Deteksi interaksi menggunakan `RayCast3D` yang terpasang di pusat `Camera3D` menghadap lurus ke titik bidik (*crosshair*) dengan jarak efektif **`2,5 m`** (`TargetPosition = new Vector3(0, 0, -2.5f)`).

| Objek / syarat | Masukan dan teks petunjuk | Perubahan yang terlihat |
| :--- | :--- | :--- |
| **Pintu Lobi Utama** (`H-01`, `[1]`, jarak ≤ `2,5 m`) · Level 1 (terbuka), Level 2 (terkunci), Level 3 (syarat: Kunci Lobi Utama sebelum `00:00`) | Arahkan bidikan ke pintu lobi dan tekan **`E`**.<br>- Level 1 (Siang): `[E] Masuk Gedung`<br>- Level 2–3 (Senja): `[E] Buka Pintu Lobi Utama` | - **Level 1:** Pintu terbuka menuju Lab Komputer (R-101).<br>- **Level 2–3 (tanpa Kunci Lobi):** Pintu terkunci; HUD menampilkan `"Pintu Lobi terkunci. Periksa Ruang Staf atau cari kunci keluar."`<br>- **Level 3 (punya Kunci Lobi):** Pintu terbuka, timer berhenti, transisi Layar Putih → **Layar Menang/Tamat**. |
| **Komputer Tugas Lab** (`H-03`, `[2]`, jarak ≤ `2,5 m`) · Level 1, Lab Komputer (R-101) | Arahkan bidikan ke komputer tugas dan tekan **`E`**.<br>- Teks sebelum aksi: `[E] Kerjakan Tugas` | Memicu transisi **Layar Hitam (Skip Scene)** mahasiswa mengerjakan tugas hingga tertidur → pencahayaan berubah ke senja dan masuk **Level 2** (`"Keluar melalui pintu lobi"`). |
| **Panel Pembaca Kartu (`P-03`) & Pintu Ruang Staf (`H-01`, `[5]`, jarak ≤ `2,5 m`)** · Level 2, ujung utara lorong; syarat: Kartu Akses Ruang Staf | Arahkan bidikan ke panel/pintu Ruang Staf dan tekan **`E`**.<br>- Teks sebelum aksi: `[E] Tempelkan Kartu Akses` / `[E] Buka Pintu Ruang Staf` | - **Syarat belum terpenuhi:** Indikator panel berkedip merah, pintu tetap tertutup, HUD menampilkan `"Pintu Ruang Staf terkunci — cari Kartu Akses dulu"`, dan **Bar Timer Matahari Senja (7 menit) mulai aktif**.<br>- **Syarat terpenuhi:** Indikator panel berubah hijau, Kartu Akses digunakan, Pintu Ruang Staf terbuka (lanjut **Level 3**). |
| **Loker Penyimpanan** (`P-05`, `[3]`, jarak ≤ `2,5 m`) · Level 2, Ruang Kelas `R-102`–`R-104` | Arahkan bidikan ke pintu loker dan tekan **`E`**.<br>- Saat tertutup: `[E] Periksa Loker Kelas`<br>- Saat terbuka: `[E] Tutup loker` | Daun pintu loker berotasi terbuka `90°` pada engselnya. Loker kosong memunculkan `"Loker kosong."`; loker berisi surat menampilkan **Overlay Surat Petunjuk** lokasi meja dosen (`E`/`Esc` tutup) sekaligus memicu *spawn* **Kartu Akses (`P-02`)** di meja dosen tersebut. |
| **Kartu Akses Ruang Staf** (`P-02`, `[4]`, jarak ≤ `2,5 m`) · Level 2, meja dosen yang ditunjuk surat | Arahkan bidikan ke kartu akses dan tekan **`E`**.<br>- Teks sebelum aksi: `[E] Ambil Kartu Akses` | Model 3D kartu menghilang dari meja dosen, inventaris mencatat kartu dimiliki, dan HUD menampilkan **`Kartu Akses: 1/1`**. |
| **Kunci Lobi Utama** (`P-01`, `[6]`, jarak ≤ `2,5 m`) · Level 3, meja berlampu dalam Ruang Staf | Arahkan bidikan ke kunci lobi dan tekan **`E`**.<br>- Teks sebelum aksi: `[E] Ambil Kunci Lobi Utama` | Model 3D kunci menghilang dari meja, HUD menampilkan **`Kunci Lobi: 1/1`**, serta memicu klimaks Level 3: **lampu dinding lorong (`H-05`) berkedip-kedip** dan suara gangguan horor. |
| **Lampu Meja Interaktif** (`P-04`, jarak ≤ `2,5 m`) · Level 2 (ruang kelas) & Level 3 (Ruang Staf) | Arahkan bidikan ke lampu meja dan tekan **`E`**.<br>- Saat padam: `[E] Nyalakan lampu`<br>- Saat menyala: `[E] Padamkan lampu` | Lampu (`OmniLight3D`/`SpotLight3D`) dan material emisi mesh `Bohlam` menyala/padam secara langsung; teks petunjuk berganti sesuai status terbaru. *(Di meja Ruang Staf Level 3, kondisi awal menyala untuk menyorot Kunci Lobi Utama).* |

| Butir | Isian tim |
| :--- | :--- |
| **Uji lentera (Lampu Meja Interaktif)** | **Teks lama → teks baru:** `[E] Nyalakan lampu` → `[E] Padamkan lampu` → `[E] Nyalakan lampu`.<br>**Hasil uji aktual di Godot 4.7.2 (`ToggleLamp.cs` pada `LampuMeja_KelasR102` di `level_utama.tscn`):**<br>- Kondisi awal padam (`IsLit = false`), teks prompt terbaca `[E] Nyalakan lampu`.<br>- Tekanan **`E` pertama**: `SpotLight3D` dan emisi material mesh `Bohlam` menyala (`IsLit = true`), menyorot permukaan meja dosen, serta prompt langsung berganti menjadi `[E] Padamkan lampu`.<br>- Tekanan **`E` kedua**: `SpotLight3D` dan emisi `Bohlam` kembali padam (`IsLit = false`), serta prompt kembali menjadi `[E] Nyalakan lampu`.<br>- Verifikasi integrasi penuh Level 1–3 (`InfoBoard` → `Pintu_LobiUtama` → `LabComputer` → `LightingManager.Sunset` → `CardReaderPanel` merah & trigger timer → `LockerDoor` 90° & *reveal* `KartuAksesStaf` → `CardReaderPanel` hijau & `Pintu_RuangStaf` terbuka → `KunciLobiUtama` & `CorridorLightFlicker` klimaks → `Pintu_LobiUtama` Menang) seluruhnya **lulus 100% tanpa error**. *(Catatan revisi visual: arah `SpotLight3D` pada `lampu_meja_interaktif.tscn` disesuaikan ke bawah-depan agar sorot cahaya tepat menerangi Kunci Lobi dan Kartu Akses di atas meja).* |

### Modul 4 · Suara Lingkungan dan Langkah *(Diisi Rafi)*

| Permukaan | Karakter bunyi yang dirancang | Bunyi saat diuji |
| :--- | :--- | :--- |
| **Kayu** | [Diisi Rafi — Ciri bunyi] | [Hasil setelah uji] |
| **Batu** | [Diisi Rafi — Ciri bunyi] | [Hasil setelah uji] |
| **Rumput** | [Diisi Rafi — Ciri bunyi] | [Hasil setelah uji] |

| Butir | Isian tim |
| :--- | :--- |
| **Suara latar** | [Diisi Rafi — Sumber angin/suasana gedung, volume awal/akhir dalam dB, alasan pilihan] |
| **Efek interaksi** | [Diisi Rafi — Objek merujuk Modul 3 (sakelar lampu, loker, kunci, pintu terkunci/terbuka, kartu akses, beep panel kartu), bunyi yang diputar dan peristiwa pemicu] |

---

## Uji Main dan Revisi *(Diisi Rafi — Modul 5)*

### Skenario Pengujian

| Butir | Isian tim |
| :--- | :--- |
| **Sesi uji** | [Diisi Rafi — Tanggal, versi permainan, penguji, perangkat dan durasi] |
| **Alur versi tim** | [Diisi Rafi — Mulai → jeda/lanjut → tujuan inti → akhir → main lagi] |
| **Tanda berhasil** | [Diisi Rafi — Apa yang perlu dilakukan pemain tanpa bantuan?] |

### Catatan Pengamat

| Tahap | Yang dilakukan pemain | Hasil / bukti |
| :--- | :--- | :--- |
| [Tahap alur — Diisi Rafi] | [Tindakan dan waktu kejadian] | [Berhasil / tersendat, tautan bukti] |
| [Tahap alur — Diisi Rafi] | [Tindakan dan waktu kejadian] | [Hasil] |

### Perbaikan dan Uji Ulang

| Butir | Isian tim |
| :--- | :--- |
| **Temuan prioritas** | [Diisi setelah uji main — Kejadian, dampak bagi pemain dan dugaan penyebab] |
| **Revisi** | [Diisi setelah uji main — Perubahan spesifik, penanggung jawab dan versi] |
| **Hasil uji ulang** | [Diisi setelah uji main — Ulangi skenario yang sama. Bandingkan hasil sebelum/sesudah.] |
| **Tindak lanjut** | [Diisi setelah uji main — Masalah yang tersisa, siapa yang memperbaiki, dan kapan] |

---

## Lembar Aset per Anggota

### Lembar 1 · Hilmi Kautsar *(Diisi Hilmi)*

| Butir | Isian tim |
| :--- | :--- |
| **Anggota** | Hilmi Kautsar, 251511041, Desainer Level & Pencahayaan (Modul 1) |
| **Lingkup kerja** | [Diisi Hilmi — 5 aset Python kategori struktur & perabot kelas] |

| ID / nama aset | Proses Python | Skrip `.py` | Hasil ekspor | Level / fungsi |
| :--- | :--- | :--- | :--- | :--- |
| [H-01 · nama] | [Objek yang dibuat skrip] | [Lokasi `.py`] | [Nama berkas] | [Level, fungsi] |
| [H-02 · nama] | [Objek yang dibuat skrip] | [Lokasi `.py`] | [Nama berkas] | [Level, fungsi] |
| [H-03 · nama] | [Objek yang dibuat skrip] | [Lokasi `.py`] | [Nama berkas] | [Level, fungsi] |
| [H-04 · nama] | [Objek yang dibuat skrip] | [Lokasi `.py`] | [Nama berkas] | [Level, fungsi] |
| [H-05 · nama] | [Objek yang dibuat skrip] | [Lokasi `.py`] | [Nama berkas] | [Level, fungsi] |

---

### Lembar 2 · Putra Suyapratama *(Bagian Putra — Terisi)*

| Butir | Isian tim |
| :--- | :--- |
| **Anggota** | Putra Suyapratama, 251511056, Pemrogram Gerak & Kamera (Modul 2), Interaksi `RayCast3D` & Teka-Teki (Modul 3), Pemodelan 5 Aset Python, dan Integrator GitHub |
| **Lingkup kerja** | Pemodelan 3D prosedural berbasis skrip Python Blender (`bpy`) untuk 5 aset kategori objek interaktif beserta material dasar, ekspor `.glb`, serta integrasi *collider* dan skrip interaksi C# di Godot. |

#### Aset yang Dikerjakan

| ID / nama aset | Proses Python | Skrip `.py` | Hasil ekspor | Level / fungsi |
| :--- | :--- | :--- | :--- | :--- |
| **P-01 · Kunci Lobi Utama** | Membentuk kepala kunci (silinder pipih berlubang), batang silinder, bahu pembatas, 3 gerigi bertingkat, cincin gantungan, dan tag penanda menggunakan `bpy.ops.mesh` serta material logam kuningan terang. | `python_assets/putra/kunci_lobi.py` | `kunci_lobi.glb` | **Level 3 (Ruang Staf)** — Objek interaksi `[6]` di atas meja berlampu; diambil pemain (`E`) untuk memicu efek lorong berkedip lalu membuka Pintu Lobi Utama `[1]` agar menang. |
| **P-02 · Kartu Akses Ruang Staf** | Membentuk pelat kartu tipis ber-`bevel`, strip identitas, chip RFID emas, foto profil, strip magnetik belakang, klip logam, dan tali *lanyard* melengkung kontras tinggi. | `python_assets/putra/kartu_akses.py` | `kartu_akses.glb` | **Level 2 (Ruang Kelas R-102–R-104)** — Objek interaksi `[4]` yang muncul (*spawn*) di meja dosen setelah Surat Petunjuk dibaca; diambil pemain (`E`) untuk membuka Pintu Ruang Staf `[5]`. |
| **P-03 · Panel Pembaca Kartu** | Membentuk boks panel tempel dinding, bidang sensor miring, serta 2 mesh lampu indikator terpisah (status merah/hijau) yang material emisinya diubah dinamis oleh skrip C#. | `python_assets/putra/panel_kartu.py` | `panel_kartu.glb` | **Level 2 (Samping Pintu Ruang Staf `[5]`)** — Memvalidasi Kartu Akses saat pemain menekan `E`; berkedip merah & memicu Timer Senja 7 menit jika ditolak, atau berubah hijau untuk membuka Pintu Ruang Staf. |
| **P-04 · Lampu Meja Interaktif** | Membentuk alas silinder berundak, tombol sakelar, tiang penyangga miring berengsel, kap kerucut terpancung, dan mesh `Bohlam` terpisah bermaterial emisi untuk umpan balik nyala/padam. | `python_assets/putra/lampu_meja.py` | `lampu_meja.glb` | **Level 2 & 3 (Ruang Kelas & Ruang Staf)** — Objek uji interaksi nyala/padam (`E`) di ruang kelas sekaligus penyorot visual posisi Kunci Lobi Utama `[6]` di atas meja Ruang Staf. |
| **P-05 · Loker Penyimpanan** | Membentuk badan lemari berongga dengan rak dalam, kisi ventilasi, gagang, dan objek daun pintu terpisah dengan titik asal (*origin*) pada engsel kiri agar dapat diputar terbuka lewat skrip. | `python_assets/putra/loker_penyimpanan.py` | `loker_penyimpanan.glb` | **Level 2 (Ruang Kelas R-102–R-104)** — Objek interaksi `[3]` yang dibuka/ditutup (`E`) untuk memeriksa loker kosong atau menemukan Surat Petunjuk lokasi Kartu Akses. |

#### Bukti Pembuatan dan Penggunaan

| Butir | Isian tim |
| :--- | :--- |
| **Proses pembuatan** | Kelima aset (`P-01` s.d. `P-05`) dibuat menggunakan skrip Python di Blender 4.3 (`bpy`) dimulai dari pembersihan adegan kosong, penyusunan primitif mesh dan modifikator (`bevel`/boolean/join) dalam skala metrik nyata (1 unit = 1 meter), pengaturan *origin* (di alas untuk `P-01`–`P-04` dan di sumbu engsel pintu untuk `P-05`), pemberian `Principled BSDF` kontras senja, lalu ekspor otomatis ke `.glb` (`bpy.ops.export_scene.gltf`). |
| **Pratinjau** | **Lengkap 5/5 aset (Blender 4.3 Viewport + Godot 4.7.2 In-Engine di `level_utama.tscn`):**<br>- `P-01`: `P01_kunci_lobi_viewport.png` & `P01_kunci_lobi_godot.png`<br>- `P-02`: `P02_kartu_akses_viewport.png` & `P02_kartu_akses_godot.png`<br>- `P-03`: `P03_panel_kartu_viewport.png` & `P03_panel_kartu_godot.png`<br>- `P-04`: `P04_lampu_meja_viewport.png` & `P04_lampu_meja_godot.png`<br>- `P-05`: `P05_loker_penyimpanan_viewport.png` & `P05_loker_penyimpanan_godot.png`<br>*(Seluruh berkas tersimpan di `docs/assets_list/previews/`).* |
| **Integrasi** | Seluruh 5 berkas `.glb` terimpor bersih di `res://assets/models/putra/` dan terpasang sebagai *prefab* interaktif pada `godot_project/scenes/levels/level_utama.tscn` (dalam node `InteractablesPutra`) lengkap dengan `CollisionShape3D` (layer `Interactable`), skrip C# (`PickupItem.cs`, `CardReaderPanel.cs`, `ToggleLamp.cs`, `LockerDoor.cs`, `PuzzleCoordinator.cs`), serta dihubungkan ke aset Hilmi (`H-01` Pintu Gedung via `InteractableDoor.cs`, `H-03` Komputer Lab via `LabComputer.cs`) dan aset Rafi (`R-01` Papan Pengumuman via `InfoBoard.cs`). |
| **Aset dasar eksternal** | Tidak ada. Kelima model (`P-01` s.d. `P-05`) dibangun 100% dari bentuk dasar melalui skrip Python Blender tanpa memodifikasi model 3D eksternal. *(Efek audio saat interaksi mengacu pada daftar sumber eksternal yang dikelola Rafi).* |

---

### Lembar 3 · Muhammad Rafi Ardiyansyah *(Diisi Rafi)*

| Butir | Isian tim |
| :--- | :--- |
| **Anggota** | Muhammad Rafi Ardiyansyah, 251511051, Pemrogram UI/Timer, Audio (Modul 4) & Uji Main (Modul 5) |
| **Lingkup kerja** | [Diisi Rafi — 5 aset Python kategori penanda ruang & properti lobi/penunggu] |

| ID / nama aset | Proses Python | Skrip `.py` | Hasil ekspor | Level / fungsi |
| :--- | :--- | :--- | :--- | :--- |
| [R-01 · nama] | [Objek yang dibuat skrip] | [Lokasi `.py`] | [Nama berkas] | [Level, fungsi] |
| [R-02 · nama] | [Objek yang dibuat skrip] | [Lokasi `.py`] | [Nama berkas] | [Level, fungsi] |
| [R-03 · nama] | [Objek yang dibuat skrip] | [Lokasi `.py`] | [Nama berkas] | [Level, fungsi] |
| [R-04 · nama] | [Objek yang dibuat skrip] | [Lokasi `.py`] | [Nama berkas] | [Level, fungsi] |
| [R-05 · nama] | [Objek yang dibuat skrip] | [Lokasi `.py`] | [Nama berkas] | [Level, fungsi] |

---

## Aset Eksternal dan Inspirasi

### Sumber Aset Eksternal *(Diisi Rafi)*

| ID / aset | Pembuat dan sumber | Lisensi / kredit | Penggunaan dan perubahan tim |
| :--- | :--- | :--- | :--- |
| [E-01 · nama berkas] | [Kreator, paket, URL sumber] | [Nama lisensi, tautan dan ketentuan kredit] | [Lokasi, fungsi, perubahan oleh tim] |
| [E-02 · nama berkas] | [Kreator, paket, URL] | [Lisensi / kredit] | [Lokasi dan perubahan] |

### Rekap Jumlah Aset Tim

Aset Python per anggota: **1 (Hilmi) · [5 rencana]**, **2 (Putra) · 5 aset (`P-01` s.d. `P-05`)**, **3 (Rafi) · [5 rencana]**. Total Python `P = 15` *(rencana)*. Total eksternal `E = [diisi Rafi]`. Batas eksternal = `3 × P = 45`. Syarat `E ≤ 3 × P` dan minimal 5 aset Python per anggota terpenuhi pada rencana; akan dihitung ulang berdasarkan aset yang benar-benar terpasang saat pengumpulan final.

### Inspirasi dan Modifikasi Desain

| Butir | Isian tim |
| :--- | :--- |
| **Karya rujukan** | *DOORS* karya LSPLASH (https://www.roblox.com/games/6516141723/DOORS) |
| **Unsur yang diamati** | Progresi membuka rangkaian pintu ruangan bernomor secara bertahap, pencahayaan lorong yang remang, serta petunjuk suara spasial (*audio cue*) untuk menemukan kunci tersembunyi. |
| **Modifikasi tim** | Mengubah latar hotel acak (*procedural*) dengan monster pengejar bebas pada *DOORS* menjadi tata ruang tetap gedung jurusan kampus saat senja dengan mekanik timer hitung mundur menuju malam (pemain tertangkap penunggu saat waktu habis). **Alasan perubahan:** Agar pemain lebih fokus mengamati penanda cahaya dan petunjuk ruangan tanpa panik dikejar sepanjang waktu, namun tetap merasakan ketegangan manajemen waktu. |
| **Bukti penerapan** | Rancangan denah lorong kelas bernomor (`level_utama.tscn`), HUD timer waktu senja, objek kunci/kartu akses dengan petunjuk, serta aset pintu bernomor dan panel pembaca kartu buatan Python. |
