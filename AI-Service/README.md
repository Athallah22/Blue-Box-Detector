# AI-Service: Backend Deteksi Kotak Biru

Layanan API ini berfungsi sebagai *microservice Computer Vision* yang dirancang untuk mendeteksi, menghitung, dan mengklasifikasikan posisi kotak biru dalam sebuah gambar. Aplikasi ini menyediakan *endpoint* RESTful yang mengembalikan hasil analisis dalam format JSON. Ini adalah **otak** dari sistem deteksi.

## 1. Ringkasan Teknologi
*   **Bahasa Pemrograman:** Python 
*   **Framework:** FastAPI 
*   **Library AI / Computer Vision:**
    *   OpenCV (`opencv-python`): Pustaka utama untuk semua operasi pemrosesan gambar (deteksi kontur, konversi ruang warna, thresholding, analisis spasial).
    *   NumPy: Digunakan untuk manipulasi efisien data gambar sebagai array numerik.
    *   Pydantic: Digunakan oleh FastAPI untuk validasi data, serialisasi/deserialisasi, dan menghasilkan skema API interaktif (Swagger/OpenAPI).
*   **Model AI:** Proyek ini **tidak menggunakan model AI pre-trained** atau deep learning. Metode yang diterapkan adalah **Computer Vision klasik** berbasis aturan, yang mengandalkan ekstraksi fitur geometri (outline) dan warna.

## 2. Struktur Proyek

Folder `AI-Service` hanya berisi satu file utama:
*   `main.py`: Berisi seluruh definisi aplikasi FastAPI, logika Computer Vision yang dibungkus dalam kelas `BlueBoxDetector`, konfigurasi deteksi (`DetectionConfig`), dan penanganan endpoint API.
*   **Catatan:** File `requirements.txt` untuk proyek ini telah dipindahkan ke direktori **root** proyek untuk konsolidasi dependensi.

## 3. Pendekatan Implementasi & Alur Kode (`main.py`)

Layanan ini dirancang untuk menerima gambar melalui API dan mengembalikan hasil analisis dalam format JSON, dengan memperhatikan praktik terbaik untuk FastAPI seperti validasi data dan penanganan error.

### Komponen Utama:
*   **`DetectionConfig`**: Sebuah kelas yang menyimpan semua parameter konfigurasi *Computer Vision* (misalnya, nilai threshold, rentang warna biru, ambang batas area) dalam satu tempat. Ini memudahkan penyesuaian dan menghindari *magic numbers* dalam kode.
*   **`DetectionResponse`**: Kelas Pydantic yang mendefinisikan struktur output JSON yang akan dikembalikan oleh API, memastikan respons yang konsisten dan didokumentasikan secara otomatis.
*   **`BlueBoxDetector`**: Sebuah kelas yang membungkus seluruh logika *Computer Vision*. Ini memisahkan concerns antara logika bisnis/pemrosesan gambar dengan lapisan *web framework*.

### Alur Kode API (`main.py`):
1.  **Inisialisasi FastAPI:**
    *   Aplikasi FastAPI diinisialisasi dengan metadata seperti judul dan deskripsi.
    *   Instance dari `BlueBoxDetector` dibuat.
2.  **Endpoint `/analyze` (POST):**
    *   Menerima file gambar (`UploadFile`) sebagai input.
    *   **Validasi Input:** Dilakukan validasi sederhana untuk tipe file gambar (JPEG/PNG) dan pemeriksaan apakah gambar tidak corrupt.
    *   **Pembacaan Gambar:** Data gambar biner dibaca dan diubah menjadi array NumPy dalam format BGR (format default OpenCV).
    *   **Delegasi Pemrosesan:** Fungsi pemrosesan gambar (`detector_service.process_image`) yang merupakan operasi blocking diserahkan ke *threadpool* (`run_in_threadpool`) untuk menjaga agar *event loop* FastAPI tetap responsif (non-blocking).
3.  **Logika Pemrosesan Gambar (`BlueBoxDetector.process_image`):**
    *   **Deteksi Kontainer Utama:**
        *   Gambar dikonversi ke *grayscale* dan kemudian di-binarisasi terbalik (`cv2.THRESH_BINARY_INV`) untuk menyorot semua garis tepi hitam.
        *   `cv2.findContours` menemukan semua bentuk.
        *   Kontur terbesar diidentifikasi sebagai "kotak utama" (frame).
    *   **Deteksi Kotak Biru:**
        *   Gambar diubah ke ruang warna HSV.
        *   *Mask* warna biru dibuat menggunakan rentang HSV yang telah ditentukan dalam `DetectionConfig`.
    *   **Filter & Anti-Duplikasi Kontur:**
        *   Kontur-kontur lain (selain kotak utama) diiterasi.
        *   **`_check_overlap`**: Fungsi ini menggunakan *Intersection over Minimum Area* (IOM) untuk mengidentifikasi dan mencegah penghitungan ganda pada kotak yang tumpang tindih.
        *   Kontur yang terlalu kecil (noise) atau terlalu besar (hampir sama dengan kotak utama) difilter.
        *   Hanya kontur yang berisi jumlah piksel biru signifikan (memenuhi ambang `MIN_BLUE_PIXELS`) yang dianggap sebagai kotak biru valid.
    *   **Klasifikasi Posisi (Inside/Outside):**
        *   Untuk setiap kotak biru valid, `cv2.pointPolygonTest` digunakan untuk mengecek apakah seluruh bagian kotak biru berada di dalam kontainer utama.
        *   Kotak diklasifikasikan sebagai `inside` jika 100% titiknya di dalam, dan `outside` jika ada bagian yang di luar.
    *   **Pengembalian Hasil:** Mengembalikan dictionary berisi `inside_box`, `outside_box`, dan `total`.
4.  **Penanganan Error:**
    *   Menggunakan `HTTPException` untuk mengembalikan respons error yang terstruktur (misalnya, 400 Bad Request, 415 Unsupported Media Type, 500 Internal Server Error) dengan pesan yang jelas.
    *   Pencatatan (*logging*) digunakan untuk memantau aktivitas dan error di server.

## 4. Cara Menjalankan Aplikasi

Untuk menjalankan `AI-Service`, navigasi ke **direktori root proyek (`D:\Belajar Python\test-box`)** dan ikuti langkah-langkah di bawah.

1.  **Pastikan Python terinstal** di sistem Anda (Python 3.8+ direkomendasikan).

2.  **Instal semua dependensi:**
    Jika Anda belum melakukannya, instal semua dependensi yang tercantum di `requirements.txt` (di direktori root proyek):
    ```bash
    pip install -r requirements.txt
    ```

3.  **Jalankan server aplikasi** menggunakan `uvicorn`:
    ```bash
    python AI-Service/main.py
    ```
    *Atau jika Anda ingin fitur *auto-reload* untuk pengembangan:*
    ```bash
    uvicorn AI-Service.main:app --reload
    ```
    *   Perintah `python AI-Service/main.py` akan menjalankan uvicorn yang terintegrasi di dalam `main.py` melalui `if __name__ == "__main__":`.
    *   Perintah `uvicorn AI-Service.main:app --reload` akan menggunakan CLI uvicorn secara langsung dan menambahkan fitur *auto-reload*.

4.  **Akses Aplikasi:**
    *   Server akan berjalan di `http://127.0.0.1:8000` (atau `http://0.0.0.0:8000`).
    *   Dokumentasi API interaktif (Swagger UI) tersedia di `http://127.0.0.1:8000/docs`.
    *   Anda dapat menggunakan Swagger UI untuk mengunggah gambar dan menguji endpoint `/analyze` secara langsung dari *browser`.