import streamlit as st

def show_home():
    """
    Renders the Home landing page of the application.
    """
    # Hero Section
    st.markdown(
        """
        <div class="hero-banner">
            <h1>Aplikasi Deteksi Objek Pintar</h1>
            <p>Deteksi berbagai objek secara otomatis, peka, dan akurat pada Gambar, Video, maupun Kamera secara Real-Time menggunakan teknologi YOLOv8s ONNX.</p>
        </div>
        """,
        unsafe_allow_html=True
    )
    
    # Call to Action redirecting to Image Detection
    col_btn_left, col_btn_center, col_btn_right = st.columns([1, 2, 1])
    with col_btn_center:
        st.markdown("<div style='text-align: center;'>", unsafe_allow_html=True)
        if st.button("🚀 Mulai Deteksi Gambar", use_container_width=True, key="cta_button"):
            st.session_state.selected_menu = "Deteksi Gambar"
            st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)
        
    st.write("---")
    
    # Fitur Utama Section
    st.markdown("<h3 class='text-center my-4'><i class='bi bi-stars'></i> Fitur Utama Aplikasi</h3>", unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    with col1:
        st.markdown(
            """
            <div class="custom-card">
                <div class="custom-card-title">
                    <i class="bi bi-image custom-card-icon"></i>
                    <span>Deteksi Gambar</span>
                </div>
                <p>Unggah file gambar JPG atau PNG. Sistem akan memproses dan menampilkan preview hasil deteksi berdampingan dengan gambar asli, lengkap dengan tabel rincian objek.</p>
            </div>
            """,
            unsafe_allow_html=True
        )
        st.markdown(
            """
            <div class="custom-card">
                <div class="custom-card-title">
                    <i class="bi bi-camera-video custom-card-icon"></i>
                    <span>Deteksi Webcam (Real-Time)</span>
                </div>
                <p>Gunakan kamera perangkat Anda untuk deteksi real-time dengan WebRTC. Mendukung pengalihan kamera depan/belakang di perangkat seluler secara responsif.</p>
            </div>
            """,
            unsafe_allow_html=True
        )
        
    with col2:
        st.markdown(
            """
            <div class="custom-card">
                <div class="custom-card-title">
                    <i class="bi bi-play-btn custom-card-icon"></i>
                    <span>Deteksi Video</span>
                </div>
                <p>Unggah video pendek berformat MP4. Sistem akan mendeteksi objek secara otomatis dengan performa optimal melalui teknik sampling frame cerdas.</p>
            </div>
            """,
            unsafe_allow_html=True
        )
        st.markdown(
            """
            <div class="custom-card">
                <div class="custom-card-title">
                    <i class="bi bi-download custom-card-icon"></i>
                    <span>Ekspor Laporan</span>
                </div>
                <p>Unduh hasil deteksi berupa gambar/video teranotasi, serta data statistik detail objek dalam format file CSV atau dokumen JSON.</p>
            </div>
            """,
            unsafe_allow_html=True
        )
        
    st.write("---")
    
    # Cara Menggunakan Section
    st.markdown("<h3 class='text-center my-4'><i class='bi bi-info-circle'></i> Alur Penggunaan</h3>", unsafe_allow_html=True)
    
    col_workflow_1, col_workflow_2 = st.columns([1, 4])
    with col_workflow_2:
        st.markdown(
            """
            <div class="workflow-step" data-step="1">
                <h5>Pilih Menu Navigasi</h5>
                <p>Gunakan navbar di bagian atas untuk berpindah antara fitur Deteksi Gambar, Video, atau Webcam.</p>
            </div>
            <div class="workflow-step" data-step="2">
                <h5>Unggah Media atau Aktifkan Kamera</h5>
                <p>Unggah berkas media yang ingin dianalisis, atau izinkan akses kamera untuk deteksi langsung.</p>
            </div>
            <div class="workflow-step" data-step="3">
                <h5>Deteksi Otomatis & Cepat</h5>
                <p>Sistem langsung memproses media secara background dengan model YOLOv8s ONNX tanpa perlu konfigurasi manual yang rumit.</p>
            </div>
            <div class="workflow-step" data-step="4">
                <h5>Unduh Hasil</h5>
                <p>Lihat visualisasi bounding box, periksa statistik objek, dan unduh laporan CSV atau JSON Anda.</p>
            </div>
            """,
            unsafe_allow_html=True
        )
        
    # Footer
    st.markdown(
        """
        <div class="custom-footer">
            <p>© 2026 Aplikasi Deteksi Objek Pintar. Made with Streamlit & YOLOv8s.</p>
        </div>
        """,
        unsafe_allow_html=True
    )
