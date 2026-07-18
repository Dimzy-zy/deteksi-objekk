import streamlit as st
import time
from streamlit_webrtc import webrtc_streamer, RTCConfiguration, WebRtcMode
from utils.webrtc_processor import YOLOVideoProcessor

# Public Google, Mozilla, and Twilio STUN servers for NAT traversal (important for Streamlit Cloud deployment)
RTC_CONFIG = RTCConfiguration(
    {
        "iceServers": [
            {"urls": ["stun:stun.l.google.com:19302"]},
            {"urls": ["stun:stun1.l.google.com:19302"]},
            {"urls": ["stun:stun2.l.google.com:19302"]},
            {"urls": ["stun:stun.services.mozilla.com"]},
            {"urls": ["stun:global.stun.twilio.com:3478"]}
        ]
    }
)

def show_detect_webcam(detector):
    """
    Renders the real-time webcam detection page.
    """
    st.markdown("<h2><i class='bi bi-camera-video'></i> Deteksi Real-Time via Webcam</h2>", unsafe_allow_html=True)
    st.write("Aktifkan kamera perangkat Anda untuk memulai deteksi objek real-time secara langsung dari browser.")
    
    # Initialize session states for camera facing and unique key
    if "camera_facing" not in st.session_state:
        st.session_state.camera_facing = "user"  # "user" (front) or "environment" (back)
        st.session_state.webrtc_key = "webcam-stream-user"
        
    # Display current camera mode status
    camera_mode_label = "Kamera Depan (Selfie)" if st.session_state.camera_facing == "user" else "Kamera Belakang (Environment)"
    
    col_status, col_toggle = st.columns([2, 1])
    with col_status:
        st.markdown(
            f"""
            <div style="background-color: #E8F0FE; border: 1px solid #D2E3FC; color: #1967D2; padding: 10px; border-radius: 8px; font-weight: 500;">
                <i class="bi bi-camera"></i> Kamera aktif: <b>{camera_mode_label}</b>
            </div>
            """,
            unsafe_allow_html=True
        )
        
    with col_toggle:
        # Camera switch button
        if st.button("🔄 Ganti Kamera", use_container_width=True, key="camera_toggle_btn"):
            if st.session_state.camera_facing == "user":
                st.session_state.camera_facing = "environment"
            else:
                st.session_state.camera_facing = "user"
            
            # Generate a new unique key to force a re-render of the webrtc components
            st.session_state.webrtc_key = f"webcam-stream-{st.session_state.camera_facing}-{int(time.time())}"
            st.rerun()
            
    # Set constraints based on facing mode (Simplified to prevent browser negotiation timeouts)
    constraints = {
        "video": {
            "facingMode": st.session_state.camera_facing
        },
        "audio": False
    }
    
    # Fallback and troubleshooting instructions
    with st.expander("ℹ️ Mengalami masalah dengan Kamera?"):
        st.markdown(
            """
            - **Izinkan akses kamera**: Pastikan browser Anda memiliki izin untuk mengakses kamera di situs web ini.
            - **Perlu HTTPS**: Di perangkat mobile/seluler, WebRTC membutuhkan koneksi aman (**HTTPS**) atau `localhost` agar kamera dapat diaktifkan.
            - **Tutup aplikasi kamera lain**: Pastikan kamera tidak sedang digunakan oleh aplikasi lain (seperti Zoom, Teams, atau WhatsApp).
            - **Browser yang didukung**: Gunakan browser modern yang stabil seperti Google Chrome, Safari, atau Firefox.
            """
        )
        
    st.write("")
    
    # Render Streamlit WebRTC streamer
    try:
        ctx = webrtc_streamer(
            key=st.session_state.webrtc_key,
            mode=WebRtcMode.SENDRECV,
            rtc_configuration=RTC_CONFIG,
            media_stream_constraints=constraints,
            # Custom video processor instantiation
            video_frame_callback=lambda frame: YOLOVideoProcessor(detector).recv(frame),
            async_processing=True
        )
        
        # Display Connection Status Banner below camera stream
        if ctx.state.playing:
            st.success("Kamera terhubung secara aktif. Deteksi real-time sedang berjalan.")
        else:
            st.warning("Kamera belum aktif. Klik tombol 'Start' di atas untuk mengaktifkan streaming kamera.")
            
    except Exception as e:
        st.error(
            f"Gagal menginisialisasi streaming kamera: {e}. "
            "Pastikan perangkat Anda mendukung akses kamera dan berikan izin yang sesuai."
        )
