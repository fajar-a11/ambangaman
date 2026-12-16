# Sistem Deteksi Kemiringan Lereng TPST Bantargebang

Sistem deteksi kemiringan lereng timbunan sampah secara visual berbasis Computer Vision untuk menghasilkan keputusan biner bagi pengelola TPST Bantargebang (UPST DLH DKI Jakarta): **Layak Lanjut Beroperasi** atau **Tutup Permanen** guna mencegah risiko bencana longsor.

## Konteks Operasional Lapangan
- **Zona Aktif (24 Jam Tanpa Rotasi):** Zona I, Zona II (Sisi Barat & Timur), serta Zona V (Sisi Barat & Utara) — secara aktual terdiri dari 4 titik buang aktif serentak selama 24 jam penuh.
- **Zona Tutup Permanen (Terkunci Absolut):** Zona III dan Zona IV telah ditutup permanen karena kapasitas penuh dan berpotensi longsor. Sistem mengunci status kedua zona ini sebagai **Tutup Permanen** tanpa memandang hasil citra.

## Diagram Arsitektur Sistem

```mermaid
flowchart LR
    A[Citra Lapangan per Zona] --> B[Pra-pemrosesan Citra<br/>Blur Laplacian, Eksposur, ROI, Kontras]
    B -->|Citra Tidak Layak| X[Tolak Citra & Minta Foto Ulang]
    B -->|Citra Layak| C[Modul Inferensi AI<br/>Klasifikasi Biner, Sudut, Confidence]
    C --> D[Decision Rules Engine<br/>Cek Aturan Absolut Zona III & IV<br/>+ Ambang Keyakinan]
    D --> E[Dashboard Web Streamlit<br/>Hijau: Layak / Merah-Hitam: Tutup Permanen]
    E --> F[Verifikasi Petugas Lapangan<br/>Human-in-the-Loop]
    F --> G[Instruksi Ruang Kontrol & Manajemen<br/>+ Arsip Data to Growth]
```

## Struktur Modul (Dekopel Ketat)
- `app.py` — Antarmuka dashboard web Streamlit (UI/UX & *Intelligence Presentation*).
- `src/config.py` — Konfigurasi zonasi TPST Bantargebang dan parameter ambang batas (mudah dikalibrasi berkala terhadap musim hujan/kemarau dan audit mingguan).
- `src/preprocessing.py` — *Pipeline* pra-pemrosesan: deteksi buram (*varians Laplacian*), deteksi eksposur gelap, pemotongan *Region of Interest* (ROI) latar langit/awan, dan penyesuaian kontras adaptif.
- `src/inference.py` — Modul inferensi klasifikasi biner (*Landai/Layak* vs *Curam/Kritis*) dan pembuatan *overlay* garis kemiringan lereng.
- `src/decision_engine.py` — Mesin aturan penentu keputusan biner serta penguncian otomatis Zona III dan IV.
- `src/storage.py` — Penyimpanan terstruktur citra inspeksi dan hasil verifikasi operator untuk *feedback loop* (*Data to Growth*).
- `src/map_view.py` — Peta zonasi interaktif TPST Bantargebang.

## Panduan Konfigurasi Lingkungan & Instalasi

### Prasyarat
- Python 3.10 hingga 3.12
- Git

### Langkah Instalasi
1. Kloning repositori:
   ```bash
   git clone <URL_REPOSITORI_GITHUB_TIM>
   cd tpst-bantargebang-slope-detection
   ```
2. Buat dan aktifkan *virtual environment*:
   - **Windows (PowerShell):**
     ```powershell
     python -m venv .venv
     .venv\Scripts\Activate.ps1
     ```
   - **macOS / Linux:**
     ```bash
     python3 -m venv .venv
     source .venv/bin/activate
     ```
3. Pasang seluruh dependensi terkunci:
   ```bash
   pip install -r requirements.txt
   ```

## Menjalankan Aplikasi
```bash
streamlit run app.py
```
Aplikasi akan terbuka otomatis di browser pada alamat `http://localhost:8501`.

## Tim Pengembang
- **Naufal** — Peran 1: AI & Data Lead
- **Fajar** — Peran 2: App, Integration & GitHub Lead
- **Arsya** — Peran 3: Product, Business & PPT Lead
- **Davi** — Peran 4: Video Production, Editing & Publication Lead