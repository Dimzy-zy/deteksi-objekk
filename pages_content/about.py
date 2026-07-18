import streamlit as st

def show_about():
    """
    Renders the About and FAQ page.
    """
    st.markdown("<h2><i class='bi bi-info-circle'></i> Tentang Aplikasi & Petunjuk</h2>", unsafe_allow_html=True)
    st.write("Temukan informasi teknis, keterbatasan model, tips praktis, serta jawaban atas pertanyaan umum di sini.")
    
    st.write("")
    
    col_left, col_right = st.columns(2)
    with col_left:
        st.markdown(
            """
            <div class="custom-card">
                <div class="custom-card-title">
                    <i class="bi bi-cpu custom-card-icon"></i>
                    <span>Model YOLOv8s ONNX</span>
                </div>
                <p>Aplikasi ini ditenagai oleh model <b>YOLOv8s (Small)</b> yang diekspor ke format ONNX. YOLOv8s dipilih karena menawarkan keseimbangan terbaik antara kecepatan inferensi CPU lokal dan akurasi (sensitivitas deteksi objek kecil atau tersamar jauh lebih baik dibanding versi YOLOv8n atau MobileNet-SSD).</p>
            </div>
            """,
            unsafe_allow_html=True
        )
        st.markdown(
            """
            <div class="custom-card">
                <div class="custom-card-title">
                    <i class="bi bi-lightbulb custom-card-icon"></i>
                    <span>Tips Hasil Optimal</span>
                </div>
                <ul>
                    <li><b>Pencahayaan Cukup:</b> Deteksi bekerja optimal pada kondisi pencahayaan terang.</li>
                    <li><b>Kontras yang Baik:</b> Hindari backlight berlebih agar siluet objek tetap terdefinisi.</li>
                    <li><b>Resolusi Stabil:</b> Gunakan media beresolusi minimal 480p untuk deteksi objek kecil.</li>
                </ul>
            </div>
            """,
            unsafe_allow_html=True
        )
        
    with col_right:
        st.markdown(
            """
            <div class="custom-card">
                <div class="custom-card-title">
                    <i class="bi bi-exclamation-triangle custom-card-icon"></i>
                    <span>Batasan Aplikasi</span>
                </div>
                <p>Model ini dilatih menggunakan dataset <b>COCO (80 kelas)</b>:</p>
                <ul>
                    <li><b>Tumbuhan:</b> Hanya mengenali <i>potted plant</i> (tanaman pot/hias). Tanaman liar atau hutan di alam bebas berada di luar cakupan model.</li>
                    <li><b>Objek Spesifik:</b> Tidak dapat mengenali objek bermerek atau jenis spesies spesifik (misal merk HP atau jenis anjing tertentu).</li>
                </ul>
            </div>
            """,
            unsafe_allow_html=True
        )
        
    st.write("---")
    
    # FAQ Accordion using Bootstrap 5 structure
    st.markdown("<h3 class='text-center my-4'><i class='bi bi-question-circle'></i> Pertanyaan yang Sering Diajukan (FAQ)</h3>", unsafe_allow_html=True)
    
    st.markdown(
        """
        <div class="faq-container">
            <!-- FAQ 1 -->
            <details class="faq-item">
                <summary class="faq-question">Mengapa beberapa objek tidak terdeteksi sama sekali?</summary>
                <div class="faq-answer">
                    Hal ini bisa disebabkan oleh beberapa faktor:
                    <br>1. Objek tidak terdaftar dalam <b>80 kelas COCO</b> (misal: sendal, sapu, gedung).
                    <br>2. Pencahayaan terlalu redup atau objek terlalu kabur (blur).
                    <br>3. Objek terhalang oleh benda lain secara signifikan (oklusi tinggi).
                </div>
            </details>
            <!-- FAQ 2 -->
            <details class="faq-item">
                <summary class="faq-question">Apakah data gambar/video saya disimpan di server?</summary>
                <div class="faq-answer">
                    <b>Tidak.</b> Privasi Anda adalah prioritas kami. Semua file gambar atau video yang diunggah diproses secara real-time di memori server dan langsung dihapus setelah sesi halaman ditutup. Kami tidak menyimpan atau menyalahgunakan data media Anda.
                </div>
            </details>
            <!-- FAQ 3 -->
            <details class="faq-item">
                <summary class="faq-question">Bagaimana cara meningkatkan performa FPS pada Deteksi Webcam?</summary>
                <div class="faq-answer">
                    Kecepatan FPS sangat bergantung pada kinerja CPU host yang menjalankan aplikasi. Untuk pengalaman lebih lancar:
                    <br>1. Tutup tab browser lain yang tidak terpakai atau aplikasi berat di komputer Anda.
                    <br>2. Gunakan resolusi webcam yang wajar (aplikasi otomatis menurunkannya ke 320x320 untuk inferensi demi performa).
                    <br>3. Jalankan aplikasi di komputer dengan prosesor multi-core yang mumpuni.
                </div>
            </details>
            <!-- FAQ 4 -->
            <details class="faq-item">
                <summary class="faq-question">Mengapa tombol "Ganti Kamera" tidak berfungsi di HP saya?</summary>
                <div class="faq-answer">
                    Pastikan Anda mengakses aplikasi melalui protokol <b>HTTPS</b> yang aman (WebRTC tidak mengizinkan pemanggilan kamera di HTTP biasa untuk perangkat mobile). Selain itu, pastikan Anda memberikan izin akses kamera ke browser Anda (Google Chrome atau Safari direkomendasikan).
                </div>
            </details>
        </div>
        """,
        unsafe_allow_html=True
    )
