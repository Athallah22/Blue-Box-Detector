# Visualizer: Frontend Klien untuk AI-Service

Aplikasi web interaktif ini berfungsi sebagai **frontend klien** untuk `AI-Service` utama. Tujuannya adalah untuk menyediakan antarmuka yang mudah digunakan bagi pengguna untuk mengunggah gambar, mengirimkannya ke `AI-Service` untuk diproses, dan kemudian menampilkan hasil analisis yang diterima.

**Penting:** `visualizer` ini **TIDAK MENGANDUNG LOGIKA COMPUTER VISION APAPUN**. Semua pemrosesan gambar dilakukan oleh `AI-Service`.

## 1. Ringkasan Teknologi
*   **Bahasa Pemrograman:** Python 
*   **Framework UI:** Streamlit (untuk membangun antarmuka pengguna web interaktif)
*   **Komunikasi API:** `requests` library (untuk membuat panggilan HTTP ke `AI-Service`)
*   **Dependensi Lain:** `Pillow` (untuk konversi gambar), `numpy` (untuk manipulasi data gambar jika diperlukan sebelum pengiriman).

## 2. Struktur Proyek

Folder `visualizer` sangat ringkas:
*   `app.py`: File utama yang berisi seluruh definisi aplikasi Streamlit, termasuk UI, penanganan input gambar, dan logika untuk memanggil `AI-Service` API.
*   **Catatan:** File `requirements.txt` untuk proyek ini telah dipindahkan ke direktori **root** proyek untuk konsolidasi dependensi.

## 3. Pendekatan Implementasi & Alur Kode (`app.py`)

Aplikasi ini berinteraksi dengan pengguna, mengambil input gambar, dan mendelegasikannya ke `AI-Service` untuk mendapatkan hasil.

### Alur Kode:
1.  **Konfigurasi Streamlit & UI:**
    *   Aplikasi menginisialisasi konfigurasi halaman Streamlit dan menampilkan judul serta deskripsi.
    *   Pengguna hanya diberi opsi untuk "Upload File".
    *   URL `AI-Service` dikonfigurasi (default: `http://localhost:8000/analyze`).
2.  **Penanganan Input Gambar:**
    *   Pengguna dapat mengunggah file gambar (PNG, JPG, JPEG).
    *   Gambar yang diterima ditampilkan di UI sebagai "Gambar Input".
3.  **Pengiriman Gambar ke AI-Service (Otomatis):**
    *   Setelah gambar diunggah, aplikasi secara otomatis (`tanpa tombol trigger`) akan:
        *   Membaca data biner dari gambar.
        *   Membuat *multipart/form-data request* yang sesuai.
        *   Mengirimkan gambar ke endpoint `/analyze` dari `AI-Service` menggunakan library `requests`.
4.  **Penanganan Respons & Tampilan Hasil:**
    *   Jika `AI-Service` mengembalikan respons sukses (status 200), hasil analisis JSON akan ditampilkan langsung di antarmuka Streamlit.
    *   Jika terjadi kesalahan (misalnya, koneksi gagal, status HTTP bukan 200), pesan error yang informatif akan ditampilkan kepada pengguna.

## 4. Cara Menjalankan Aplikasi

Untuk menjalankan `visualizer`, navigasi ke **direktori root proyek (`D:\Belajar Python\test-box`)** dan ikuti langkah-langkah di bawah.

**PENTING:** Pastikan `AI-Service` sudah berjalan di terminal terpisah sebelum menjalankan `visualizer`. Lihat `../../README.md` atau `../AI-Service/README.md` untuk instruksi menjalankan `AI-Service`.

1.  **Pastikan Python terinstal** di sistem Anda (Python 3.8+ direkomendasikan).

2.  **Instal semua dependensi:**
    Jika Anda belum melakukannya, instal semua dependensi yang tercantum di `requirements.txt` (di direktori root proyek):
    ```bash
    pip install -r requirements.txt
    ```

3.  **Jalankan aplikasi Streamlit:**
    Navigasi ke direktori root proyek (`D:\Belajar Python\test-box`) dan jalankan:
    ```bash
    streamlit run visualizer/app.py
    ```

4.  **Akses Aplikasi:**
    *   Buka URL yang ditampilkan di terminal (biasanya `http://localhost:8501`) di browser web Anda.
    *   Gunakan opsi "Upload File" untuk memulai proses deteksi. Hasil akan muncul secara otomatis.