<div align="right">

[English](README.md) · **Bahasa Indonesia**

</div>

# Harga Pangan: peramalan harga pangan dengan perbandingan model yang adil, peringatan lonjakan, dan paket dokumen skripsi

[![Python](https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white)](#tech-stack)
[![DuckDB](https://img.shields.io/badge/DuckDB-FFF000?style=flat-square&logo=duckdb&logoColor=black)](#tech-stack)
[![PyTorch](https://img.shields.io/badge/PyTorch-EE4C2C?style=flat-square&logo=pytorch&logoColor=white)](#tech-stack)
[![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=flat-square&logo=streamlit&logoColor=white)](#tech-stack)

Harga Pangan mengimpor deret harga komoditas (misalnya cabai, bawang merah, beras), memeriksa dan membersihkannya dengan aturan tertulis, lalu meramalkan harga beberapa hari sampai beberapa pekan ke depan dengan empat keluarga model yang dilatih dan diuji dengan satu protokol. Model terbaik per komoditas dan horizon menjalankan ramalan harian di dasbor, lengkap dengan peringatan lonjakan dan cadangan sederhana bila model atau data hari itu gagal. Setiap angka di skripsi bisa dilacak ke eksperimen, versi data, dan seed yang tercatat.

**Bentuk produk:** pipeline data dan pembelajaran mesin (Python) dengan dasbor peramalan (Streamlit) dan paket dokumen skripsi lengkap. Bukan toko web atau aplikasi ponsel: pemakainya satu peneliti di laptop dan beberapa pembaca di peramban.

## Daftar isi

- [Latar belakang](#latar-belakang)
- [Peran dan hak akses](#peran-dan-hak-akses)
- [Fitur](#fitur)
- [Manfaat](#manfaat)
- [Referensi desain](#referensi-desain)
- [Arsitektur](#arsitektur)
- [Tech stack](#tech-stack)
- [Model data](#model-data)
- [Alur utama](#alur-utama)
- [Keamanan dan keandalan](#keamanan-dan-keandalan)
- [Pengujian](#pengujian)
- [Fase pengembangan](#fase-pengembangan)
- [Penyesuaian](#penyesuaian)
- [Status](#status)
- [Memulai](#memulai)
- [Penulis](#penulis)

## Latar belakang

Mahasiswa yang memilih peramalan sering melatih satu model, mengujinya dengan pembagian acak yang membocorkan masa depan, lalu melaporkan satu angka akurasi. Pedagang kecil dan dinas pangan melihat harga melonjak tanpa peringatan, dan data harga publik yang bisa mereka dapat penuh celah, perubahan satuan, dan salah ketik.

Harga pangan punya musiman mingguan dan tahunan, pengaruh hari raya, dan lonjakan mendadak setelah gagal panen atau gangguan pasokan. Itu bahan diskusi yang nyata: kapan model naif sudah cukup, kapan model statistik menolong, dan kapan jaringan saraf benar-benar sepadan dengan biayanya. Skripsi dengan pembanding yang layak, validasi yang hanya maju ke depan, dan uji signifikansi jauh lebih mudah dipertahankan daripada skripsi dengan satu skor.

Produk ini tidak mengklaim akurasi apa pun di muka. Hasilnya adalah apa pun yang keluar dari eksperimen pada data pemesan, dan dilaporkan apa adanya.

## Peran dan hak akses

Satu pemesan per instalasi, bukan multi-tenant. Peran adalah kontrol akses di dalam satu proyek, dijalankan di sisi server dasbor dan baris perintah. Menyembunyikan menu bukan kontrol akses.

| Peran | Siapa | Boleh | Tidak boleh |
| --- | --- | --- | --- |
| **Admin** | Pemilik proyek (mahasiswa atau kepala data lembaga) | Semuanya: impor batch, mencabut batch, mengoreksi atau mempertahankan pencilan yang ditandai, mengatur ambang peringatan dan kanal, mengelola pengguna, menjalankan cadangan dan pemulihan, mengubah kalender hari libur | Menghapus log audit, mengubah metrik tersimpan atau ramalan yang sudah lewat |
| **Peneliti** | Orang yang menjalankan eksperimen (sering mahasiswa yang sama) | Menjalankan dan membandingkan eksperimen, mengubah pengaturan model, memicu hitung ulang, mengekspor hasil dan gambar skripsi | Mengubah ambang peringatan, mengelola pengguna, menghapus batch impor |
| **Pembaca** | Pedagang, petugas, atau dosen yang hanya membaca | Melihat dasbor, ramalan, peringatan, dan perbandingan model, mengekspor ramalan ke CSV | Mengimpor data, menjalankan eksperimen, melihat log audit, mengubah pengaturan apa pun |

Setiap impor, koreksi, pencabutan, perubahan ambang, dan pemilihan model ditulis ke log audit tambah-saja dengan siapa, apa, mengapa, dan kapan.

## Fitur

**Impor dan validasi data**
- Impor dari CSV atau Excel dengan pemeriksaan skema per berkas: tanggal, komoditas, wilayah, harga, dan satuan. Baris gagal bila tanggal tidak terbaca, harga bukan bilangan positif, atau satuan tidak dikenal.
- Tanggal harus unik per komoditas dan wilayah. Duplikat dengan harga sama digabung; duplikat dengan harga berbeda menolak batch dan mendaftar konfliknya agar manusia yang memutuskan.
- Satuan dinormalkan ke satu satuan (per kg, atau per liter untuk minyak). Tabel konversi adalah konfigurasi, dan satuan tak dikenal tidak pernah ditebak faktornya.
- Setiap impor adalah batch dengan status (diunggah, tervalidasi, diterima, ditolak, dicabut). Batch yang diterima bisa dicabut kemudian, dan semua hasil turunannya ditandai kedaluwarsa lalu dihitung ulang.
- Mengimpor ulang berkas yang sama tidak menggandakan baris: hash isi per batch mendeteksinya.
- Berkas dibatasi ukuran dan jenisnya, dan tiap baris yang ditolak dikembalikan dalam laporan baris gagal beserta alasannya, jadi tidak ada yang dibuang diam-diam.

**Pembersihan dan kualitas data**
- Celah sampai 3 hari (bisa diatur) diisi dengan interpolasi linear dan tiap nilai terisi ditandai. Celah lebih panjang tidak pernah diisi; segmen itu dikeluarkan dari pelatihan dan alasannya dicatat.
- Pencilan ditandai bila nilainya lebih dari 4 simpangan median absolut dari median bergulir. Pencilan ditandai, tidak dihapus otomatis: admin memutuskan mengoreksi atau mempertahankan, dan keputusan itu disimpan sebagai koreksi beserta alasan.
- Harga turun ke nol atau lonjakan sepuluh kali lipat mendadak dianggap kemungkinan salah satuan atau salah ketik, dikarantina, dan tidak dipakai.
- Tiap batch menghasilkan laporan kualitas: persentase hilang, jumlah hari terisi dan dikeluarkan, jumlah pencilan, rentang tanggal, dan celah terpanjang.
- Deret yang terlalu pendek untuk suatu horizon (riwayat tidak cukup untuk lipatan walk-forward pertama) dilaporkan tidak bisa diramal, bukan dihasilkan angkanya.

**Model peramalan**
- Pembanding wajib: naif (harga kemarin) dan naif musiman (hari yang sama pekan lalu). Model harus mengalahkan keduanya agar disebut berguna.
- ARIMA atau SARIMA dengan pemilihan orde berdasarkan AIC dalam pencarian terbatas, dan uji stasioneritas (ADF dan KPSS) dicatat bersama hasilnya.
- Prophet dengan musiman mingguan dan tahunan serta kalender hari libur keagamaan dan nasional Indonesia sebagai regresor.
- LSTM di PyTorch dengan jendela masukan tetap, arsitektur kecil yang terlatih di CPU, penghentian dini pada irisan validasi dari ujung data latih, dan normalisasi yang dihitung dari data latih saja.
- Horizon 1, 7, dan 28 hari. Satu model terpilih per komoditas dan horizon, dengan pilihan tersimpan bersama metrik yang mendasarinya.
- Model yang tidak konvergen, atau menghasilkan nilai tak hingga, dikeluarkan dari lipatan itu dan kegagalannya dicatat; seluruh eksperimen tidak dibatalkan.

**Validasi dan metrik**
- Validasi walk-forward dengan jendela yang membesar; tidak pernah diacak. Ukuran lipatan pertama, langkah, dan jumlah lipatan adalah konfigurasi.
- Metrik: MAPE, RMSE, dan MAE per horizon dan per lipatan, lalu dirangkum. MAPE tidak dihitung pada harga nol dan jumlah titik yang dilewati dilaporkan.
- Uji Diebold-Mariano (dengan koreksi sampel kecil) menyatakan apakah selisih dua model signifikan pada taraf yang diatur; "tidak signifikan" adalah hasil yang sah dan dilaporkan.
- Analisis galat: lipatan dengan galat terbesar dikaitkan dengan peristiwa kalender (hari raya, gangguan pasokan yang dimasukkan admin), sehingga bab pembahasan bisa menjelaskannya.
- Tiap eksperimen menyimpan versi data, konfigurasi, versi pustaka, dan seed; dua kali jalan dengan masukan sama memberi metrik sama.

**Dasbor dan peringatan**
- Grafik harga aktual, ramalan, dan pita ketidakpastian; pemilih komoditas, wilayah, dan rentang waktu (7 hari, 30 hari, 90 hari, semua); tabel model yang dipakai per komoditas.
- Ramalan yang dibuat dengan model cadangan ditandai jelas sebagai cadangan, beserta alasannya.
- Peringatan lonjakan: ramalan naik melebihi ambang persentase dalam N hari, atau harga aktual keluar dari pita ramalan. Jarak minimum antarperingatan mencegah pesan berulang untuk kejadian yang sama, dan peringatan ditutup saat harga kembali ke dalam pita.
- Notifikasi lewat email atau Telegram melalui adaptor, masing-masing bisa dimatikan lewat konfigurasi; dasbor tetap berjalan dengan keduanya mati.
- Ekspor ramalan ke CSV dengan model, horizon, dan waktu pembuatan di tiap baris.

**Operasional**
- Tugas harian mengambil atau membaca data hari itu, memvalidasinya, menghitung ulang ramalan, dan mengevaluasi peringatan. Bila data hari ini belum datang, dasbor menampilkan ramalan terakhir dan menandainya basi, lengkap dengan umurnya.
- Cadangan harian berkas DuckDB dengan masa simpan, dan pemulihan yang terdokumentasi.

**Paket dokumen skripsi:** protokol validasi walk-forward, tabel perbandingan empat model per horizon, hasil uji signifikansi, analisis galat per peristiwa, kamus data, dan skrip yang menghasilkan setiap grafik.

## Manfaat

**Untuk mahasiswa (penulis skripsi):** skripsi peramalan dengan perbandingan yang adil, kebocoran data dicegah sejak rancangan dan diuji, hasil yang bisa diulang saat sidang, dan pelaporan jujur ketika model sederhana yang menang.

**Untuk pemesan atau pembaca akhir:** peringatan dini lonjakan harga yang bisa dibaca tanpa membuka angka mentah, dan catatan jelas ketika ramalan basi atau memakai cadangan.

## Referensi desain

Mengikuti `../../refrensi-design/web/dashboard/dashboard-atex-market-overview-dark.png`, dipilih karena gambar itu juga menampilkan deret harga dengan perubahan persen. Isi gambar dan yang dipinjam: tema gelap dengan sidebar kiri berkelompok, breadcrumb dan kolom cari di bilah atas, pemilih rentang 24H/7D/30D/All sebagai kontrol bersegmen, empat kartu angka besar dengan delta hijau dan merah, grafik utama dengan pengalih Line/Candle/Depth, daftar "Top assets" di kanan, panel "Market signals" dengan tag kategori (untuk peringatan lonjakan), dan tabel "Recent activity" (untuk riwayat ramalan). Aksen hijau dan merah hanya dipakai untuk arah harga.

## Arsitektur

```mermaid
flowchart LR
    A["CSV / Excel"] --> B["Validasi + laporan kualitas"] --> C[("DuckDB")] --> D["Pembersihan"]
    D --> E["Fitur + pembagian walk-forward"]
    E --> F["Naive | ARIMA | Prophet | LSTM"]
    F --> G["Metrik"] --> H["MLflow"] --> I["Model terpilih"]
    I --> J["Ramalan harian + peringatan"]
    J --> K["Dasbor (Streamlit)"]
    J --> L["Email / Telegram"]
    I -. "cadangan" .-> M["Ramalan naif"] --> K
```

## Tech stack

Pemakainya peneliti dengan laptop biasa dan pembaca yang melihat dasbor di peramban. Datanya deret harian ribuan baris, jadi tidak perlu klaster; yang penting putaran eksperimen cepat, keterulangan, dan visualisasi. Kerangka menjaga inti tetap ringan dan menaruh pustaka berat di ekstra opsional.

| Lapisan | Teknologi | Alasan |
| --- | --- | --- |
| Pengguna dan perangkat | Peneliti dan pembaca: laptop tanpa GPU khusus | LSTM kecil harus terlatih di CPU dalam hitungan menit. |
| Bahasa dan data | Python 3.12 dengan pandas | Ekosistem deret waktu paling lengkap. |
| Penyimpanan | DuckDB (satu berkas per pemesan) | Kueri analitik cepat tanpa server database. Bukan multi-tenant. |
| Model klasik | statsmodels (ARIMA) dan Prophet | Pembanding statistik yang lazim dikutip di literatur. |
| Model dalam | PyTorch (LSTM), varian CPU | Kendali penuh atas jendela dan normalisasi bebas bocor. |
| Evaluasi | scikit-learn dan skrip walk-forward sendiri | Metrik dan pembagian eksplisit, mudah dijelaskan. |
| Dasbor | Streamlit dengan Plotly | UI interaktif tanpa membangun front end terpisah. |
| Pelacakan | MLflow lokal | Setiap angka di skripsi bisa dilacak ke eksperimennya. |
| Notifikasi | Email SMTP dan bot Telegram lewat adaptor | Bisa dimatikan lewat konfigurasi. |
| Perkakas | uv, pytest, ruff, GitHub Actions | Lingkungan yang bisa diulang, tes dan lint di setiap push. |

## Model data

Commodity, Region, Price, ImportBatch, QualityReport, Correction, HolidayCalendar, Experiment, Model, Fold, Metric, SignificanceTest, Forecast, AlertRule, Alert, User, AuditLog.

## Alur utama

- **Impor:** diunggah, dicek skema, divalidasi, laporan kualitas, lalu diterima atau ditolak dengan alasan; batch yang diterima bisa dicabut dan semua turunannya dihitung ulang.
- **Eksperimen:** data bersih, lipatan walk-forward, empat model dilatih per lipatan, metrik per lipatan, uji Diebold-Mariano, pemilihan model per komoditas dan horizon, hasil disimpan bersama seed dan versi data.
- **Ramalan harian:** baca data hari ini, validasi, ramal dengan model terpilih, beralih ke naif bila gagal, evaluasi aturan peringatan, terbitkan ke dasbor, kirim notifikasi.
- **Peringatan:** `terbuka` saat aturan terpicu, `ditahan` di dalam jarak minimum, `ditutup` saat harga kembali ke dalam pita.

## Keamanan dan keandalan

- Normalisasi, pemilihan fitur, dan penalaan hanya memakai data latih tiap lipatan; tes otomatis mendeteksi kebocoran dengan memeriksa bahwa tidak ada stempel waktu uji yang terlihat saat pelatihan.
- Seed acak tetap dan versi data tercatat membuat eksperimen bisa diulang.
- Bila model gagal atau data hari ini belum datang, dasbor beralih ke model naif atau ramalan terakhir dan menandainya.
- Otorisasi diperiksa di server untuk setiap aksi dasbor dan perintah; peran berasal dari konfigurasi di server.
- Berkas impor dibatasi ukuran dan jenisnya; tidak ada data pribadi yang diproses.
- Rahasia (SMTP, token Telegram) ada di variabel lingkungan, tidak pernah di repositori, dan kanalnya bisa dimatikan.
- Cadangan harian berkas DuckDB dengan masa simpan, dan pemulihan yang benar-benar diuji.

## Pengujian

Tes unit untuk pembersihan (celah 3 hari diisi, celah 4 hari tidak); tes tanpa kebocoran pada pembagian walk-forward; tes reproduksi (dua kali jalan, metrik sama); metrik dicek dengan contoh hitungan tangan; uji Diebold-Mariano terhadap kasus yang diketahui; validasi skema dengan baris rusak; pencabutan dan hitung ulang batch; perilaku dasbor dengan data kosong dan satu titik; peringatan tidak berulang dalam jarak minimum; tes hak akses tiap peran; tes cadangan saat model gagal atau data terlambat. Metrik model yang akan dilaporkan adalah MAPE, RMSE, dan MAE per horizon; belum ada angka dan tidak ada yang diklaim.

## Fase pengembangan

1. Impor, validasi, dan pembersihan data beserta laporan kualitas.
2. Model naif dan ARIMA, kerangka walk-forward, dan metrik.
3. Prophet dan LSTM, uji signifikansi, dan analisis galat.
4. Dasbor, peringatan lonjakan, cadangan model, pencadangan, dan laporan.

## Penyesuaian

Nama, logo, dan warna; daftar komoditas dan wilayah; sumber data dan konversi satuan; horizon ramalan; pengaturan walk-forward; ambang peringatan dan jarak minimum; kalender hari libur; dan kanal notifikasi, semuanya lewat konfigurasi, bukan dengan mengubah kode inti.

## Status

Kerangka proyek terpasang dengan tes awal, lint, dan CI yang lulus: pemuatan konfigurasi, titik masuk baris perintah, dan pemeriksaan bahwa tumpukan data inti (pandas dan DuckDB) berfungsi. Fitur belum diimplementasikan, dan belum ada model yang dilatih atau diukur.

## Memulai

### Prasyarat

- Python 3.12+ dan [uv](https://docs.astral.sh/uv/)

### Pasang dan jalankan tes

```bash
git clone https://github.com/Rizky28eka/harga-pangan.git
cd harga-pangan
uv sync
cp .env.example .env
uv run pytest
uv run ruff check .
uv run harga-pangan
```

### Ekstra opsional

Pemasangan inti ringan. Pustaka berat bersifat opsional dan tidak diperlukan untuk tes kerangka:

```bash
uv sync --extra models      # statsmodels, scikit-learn
uv sync --extra prophet     # Prophet (mungkin butuh toolchain C++)
uv sync --extra dashboard   # Streamlit, Plotly
uv sync --extra tracking    # MLflow
```

Untuk LSTM, pasang sendiri PyTorch versi CPU, misalnya `uv pip install torch --index-url https://download.pytorch.org/whl/cpu`. Ekstra dan PyTorch belum dipasang atau diuji pada kerangka.

### Penerapan

Kontainerisasi dibuat manual oleh pemilik di VPS dan bukan bagian repositori ini.

## Penulis

**Rizky Eka Haryadi**  
[GitHub](https://github.com/Rizky28eka) · [LinkedIn](https://www.linkedin.com/in/rizky28eka/) · [Portfolio](https://heyeka.io)
