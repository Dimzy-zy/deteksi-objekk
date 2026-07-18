import streamlit as st
import cv2
import numpy as np
import time
from PIL import Image
import io
from utils.export import get_detection_summary_df, export_to_csv, export_to_json

def get_image_download_bytes(img_bgr):
    """
    Converts BGR image back to bytes for download.
    """
    is_success, buffer = cv2.imencode(".png", img_bgr)
    if is_success:
        return io.BytesIO(buffer).getvalue()
    return None

def show_detect_image(detector):
    """
    Renders the image detection page.
    """
    st.markdown("<h2><i class='bi bi-image'></i> Deteksi Objek pada Gambar</h2>", unsafe_allow_html=True)
    st.write("Unggah gambar di bawah ini untuk memulai proses deteksi secara otomatis.")
    
    # File Uploader
    uploaded_file = st.file_uploader(
        "Pilih gambar (PNG, JPG, JPEG)...", 
        type=["png", "jpg", "jpeg"],
        label_visibility="collapsed"
    )
    
    if uploaded_file is not None:
        # Read uploaded image
        file_bytes = np.asarray(bytearray(uploaded_file.read()), dtype=np.uint8)
        img_bgr = cv2.imdecode(file_bytes, cv2.IMREAD_COLOR)
        
        if img_bgr is not None:
            # Perform inference
            t_start = time.time()
            with st.spinner("Sedang memproses gambar..."):
                detections = detector.detect(img_bgr, input_size=640)
            t_end = time.time()
            elapsed_time = t_end - t_start
            
            # Draw detections
            annotated_bgr = detector.draw(img_bgr, detections)
            
            # Convert to RGB for Streamlit preview
            img_original_rgb = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB)
            img_annotated_rgb = cv2.cvtColor(annotated_bgr, cv2.COLOR_BGR2RGB)
            
            # Displays
            st.markdown(
                f"""
                <div class="alert alert-info py-2" role="alert" style="background-color: #E8F0FE; border-color: #D2E3FC; color: #1967D2; border-radius: 8px;">
                    <i class="bi bi-clock-history"></i> Waktu Pemrosesan: <b>{elapsed_time:.3f} detik</b>
                </div>
                """,
                unsafe_allow_html=True
            )
            
            # Columns preview
            col_orig, col_annot = st.columns(2)
            with col_orig:
                st.markdown("<p class='text-center fw-bold'>Gambar Asli</p>", unsafe_allow_html=True)
                st.image(img_original_rgb, use_container_width=True)
            with col_annot:
                st.markdown("<p class='text-center fw-bold'>Hasil Deteksi</p>", unsafe_allow_html=True)
                st.image(img_annotated_rgb, use_container_width=True)
                
            st.write("---")
            
            # Results and stats
            if detections:
                st.markdown("<h3><i class='bi bi-bar-chart-steps'></i> Hasil Analisis</h3>", unsafe_allow_html=True)
                
                # Table of summary stats
                summary_df = get_detection_summary_df(detections)
                st.dataframe(summary_df, use_container_width=True, hide_index=True)
                
                # Visual Badges of detected classes
                st.markdown("<div class='mb-4'>", unsafe_allow_html=True)
                st.write("Objek terdeteksi:")
                badge_html = ""
                for det in detections:
                    class_id = det["class_id"]
                    class_name = det["class_name"]
                    
                    # Colors
                    if class_id == 0:
                        badge_class = "badge-person"
                    elif class_id in {1, 2, 3, 4, 5, 6, 7, 8}:
                        badge_class = "badge-vehicle"
                    elif class_id in {14, 15, 16, 17, 18, 19, 20, 21, 22, 23}:
                        badge_class = "badge-animal"
                    else:
                        badge_class = "badge-other"
                        
                    badge_html += f"<span class='badge {badge_class} me-2 mb-2' style='padding: 8px 12px; font-size: 0.85rem; border-radius: 6px;'>{class_name} ({det['score']:.1%})</span>"
                st.markdown(badge_html + "</div>", unsafe_allow_html=True)
                
                # Downloads
                st.markdown("<h4><i class='bi bi-download'></i> Unduh Hasil</h4>", unsafe_allow_html=True)
                
                col_dl_img, col_dl_csv, col_dl_json = st.columns(3)
                
                # Download Image
                img_bytes = get_image_download_bytes(annotated_bgr)
                if img_bytes:
                    with col_dl_img:
                        st.download_button(
                            label="🖼️ Unduh Gambar Hasil",
                            data=img_bytes,
                            file_name="hasil_deteksi.png",
                            mime="image/png",
                            use_container_width=True
                        )
                        
                # Download CSV
                csv_data = export_to_csv(detections)
                with col_dl_csv:
                    st.download_button(
                        label="📊 Unduh Laporan (CSV)",
                        data=csv_data,
                        file_name="laporan_deteksi.csv",
                        mime="text/csv",
                        use_container_width=True
                    )
                    
                # Download JSON
                json_data = export_to_json(detections)
                with col_dl_json:
                    st.download_button(
                        label="📄 Unduh Data (JSON)",
                        data=json_data,
                        file_name="laporan_deteksi.json",
                        mime="application/json",
                        use_container_width=True
                    )
            else:
                st.markdown(
                    """
                    <div class="alert alert-warning" role="alert" style="background-color: #FEF7E0; border-color: #FFE082; color: #B06000; border-radius: 8px;">
                        <i class="bi bi-exclamation-triangle"></i> Tidak ada objek yang terdeteksi dalam gambar ini. Silakan coba gambar lain.
                    </div>
                    """,
                    unsafe_allow_html=True
                )
