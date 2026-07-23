
# Proyek Deteksi Kotak Biru (Blue Box Detection)

Proyek ini terdiri dari dua komponen utama: sebuah *service* API yang menangani logika Computer Vision, dan sebuah aplikasi visualisasi web yang berfungsi sebagai klien untuk *service* tersebut.

## Ringkasan Arsitektur
Tujuan utama dari proyek ini adalah untuk mengidentifikasi sebuah "kotak utama" (frame) dalam gambar, kemudian menghitung berapa banyak "kotak biru" yang berada di dalam (`inside`) dan di luar (`outside`) frame tersebut.

**Logika deteksi inti sepenuhnya berada di dalam `AI-Service`.** `visualizer` hanya bertugas sebagai antarmuka pengguna untuk berinteraksi dengan `AI-Service`.

Logika deteksi inti meliputi:
-   **Deteksi Kontur**: Menggunakan OpenCV untuk menemukan semua bentuk geometris.
-   **Analisis Warna**: Mengisolasi objek berwarna biru menggunakan ruang warna HSV.
-   **Filter Cerdas**: Menghilangkan noise dan deteksi duplikat.
-   **Analisis Spasial**: Menggunakan `pointPolygonTest` untuk menentukan posisi relatif sebuah objek.

## Komponen Proyek

Proyek ini dibagi menjadi dua sub-direktori:

### 1. `AI-Service/` (Backend - Logic Core)

Komponen ini adalah sebuah **backend service** yang dibangun menggunakan **FastAPI**. Ini adalah *core* dari sistem yang menyimpan seluruh logika Computer Vision.

-   **Fungsi**: Menerima gambar melalui permintaan `POST` ke endpoint `/analyze` dan mengembalikan hasil analisis dalam format JSON. Juga menyediakan endpoint *health check* (`/`).
-   **Kasus Penggunaan**: Ideal untuk integrasi dengan sistem lain (mesin-ke-mesin), aplikasi mobile, atau frontend web yang terpisah. Ini adalah "otak" dari sistem deteksi.
-   **Dokumentasi Lengkap**: Untuk detail teknis, cara menjalankan, dan endpoint API, silakan lihat [README AI-Service](./AI-Service/README.md).

### 2. `visualizer/` (Frontend - Client UI)

Komponen ini adalah sebuah **aplikasi web interaktif** yang dibangun menggunakan **Streamlit**. Ini adalah *frontend* yang bertindak sebagai klien untuk `AI-Service`.

-   **Fungsi**: Memungkinkan pengguna mengunggah gambar, mengirimkan gambar tersebut ke `AI-Service` melalui API, dan menampilkan hasil analisis JSON yang diterima kembali. **Tidak ada logika Computer Vision yang berjalan di sini.**
-   **Kasus Penggunaan**: Ideal untuk demonstrasi, pengujian, atau penggunaan langsung oleh pengguna akhir untuk berinteraksi dengan `AI-Service`.
-   **Dokumentasi Lengkap**: Untuk detail dan cara menjalankan aplikasi, silakan lihat [README Visualizer](./visualizer/README.md).

## Cara Menjalankan Proyek

Untuk menjalankan proyek ini, Anda perlu menjalankan kedua komponen secara terpisah:

1.  **Instal Dependensi:**
    Pastikan semua dependensi terinstal. Dari direktori root proyek, jalankan:
    ```bash
    pip install -r requirements.txt
    ```

2.  **Jalankan AI-Service (Terminal 1):**
    Buka terminal pertama, dari direktori root proyek, jalankan *backend service*:
    ```bash
    python AI-Service/main.py
    ```
    Server akan berjalan di `http://127.0.0.1:8000` (atau `http://0.0.0.0:8000`).

3.  **Jalankan Visualizer (Terminal 2):**
    Buka terminal kedua, dari direktori root proyek, jalankan aplikasi *frontend*:
    ```bash
    streamlit run visualizer/app.py
    ```
    Aplikasi Streamlit akan terbuka di browser Anda (biasanya `http://localhost:8501`).

Sekarang, setiap gambar yang Anda unggah di aplikasi Streamlit akan secara otomatis dikirimkan ke `AI-Service` untuk diproses, dan hasilnya akan ditampilkan di Streamlit.
