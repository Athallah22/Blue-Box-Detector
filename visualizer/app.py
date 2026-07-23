import streamlit as st
import requests


# ==========================================
# STREAMLIT UI (Hanya menangani Tampilan dan Panggilan API)
# ==========================================
def main():
    """
    UI untuk berinteraksi dengan AI-Service.
    Aplikasi ini tidak mengandung logika Computer Vision.
    Tugasnya adalah mengambil input gambar, mengirimkannya ke API, dan menampilkan hasilnya.
    """
    st.set_page_config(page_title="Visualizer | AI Service Client", layout="centered")
    st.title("AI Service Visualizer")
    st.write("UI ini berfungsi sebagai klien untuk `AI-Service`. Pastikan `AI-Service` sudah berjalan di terminal lain.")

    api_url = "http://localhost:8000/analyze"

    image_source = st.file_uploader("Unggah gambar (PNG, JPG, JPEG)", type=["png", "jpg", "jpeg"], help="Unggah gambar untuk dianalisis oleh AI Service.")

    if image_source:
        st.subheader("Gambar Input")
        st.image(image_source, caption="Gambar yang akan dikirim ke service.", use_container_width=True)

        try:
            with st.spinner('Mengirim gambar ke AI Service...'):
                image_bytes = image_source.getvalue()
                
                file_name = image_source.name
                content_type = image_source.type

                files = {'file': (file_name, image_bytes, content_type)}
                
                response = requests.post(api_url, files=files, timeout=30)
                
                if response.status_code == 200:
                    st.success("Analisis dari AI Service berhasil diterima!")
                    st.subheader("Hasil Analisis (JSON Response):")
                    st.json(response.json())
                else:
                    st.error(f"Gagal menganalisis. AI Service mengembalikan status: {response.status_code}")
                    try:
                        st.json(response.json())
                    except ValueError:
                        st.text(response.text)

        except requests.exceptions.ConnectionError:
            st.error(f"Koneksi ke AI Service di '{api_url}' gagal. Pastikan service sudah berjalan dan dapat diakses.")
        except Exception as e:
            st.error(f"Terjadi kesalahan yang tidak terduga: {e}")

if __name__ == "__main__":
    main()
