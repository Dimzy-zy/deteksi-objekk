import streamlit as st
import os
import time
import pandas as pd
import tempfile
import plotly.express as px
from utils.video_processor import process_video_file
from utils.export import export_to_csv

def show_detect_video(detector):
    """
    Renders the video detection page.
    """
    st.markdown("<h2><i class='bi bi-play-btn'></i> Deteksi Objek pada Video</h2>", unsafe_allow_html=True)
    st.write("Unggah file video MP4 untuk mendeteksi objek secara otomatis dengan teknik frame sampling.")
    
    # File Uploader
    uploaded_file = st.file_uploader(
        "Pilih file video (MP4)...", 
        type=["mp4"],
        label_visibility="collapsed"
    )
    
    if uploaded_file is not None:
        # Create temp files for input/output
        tfile_in = tempfile.NamedTemporaryFile(delete=False, suffix=".mp4")
        tfile_in.write(uploaded_file.read())
        tfile_in.close()
        
        # Temp file for output video
        tfile_out_path = os.path.join(tempfile.gettempdir(), f"output_{int(time.time())}.mp4")
        
        # UI controls for processing feedback
        st.info("Video berhasil diunggah. Memulai pemrosesan...")
        
        progress_bar = st.progress(0.0)
        status_text = st.empty()
        
        def progress_callback(percent, current, total):
            progress_bar.progress(percent)
            status_text.text(f"Memproses frame: {current} / {total} ({percent:.1%})")
            
        try:
            # Process video
            # frame_skip=3: processes every 3rd frame (about 8-10fps effective speed on CPU)
            duration, video_summary = process_video_file(
                tfile_in.name, 
                tfile_out_path, 
                detector, 
                progress_callback=progress_callback,
                frame_skip=3
            )
            
            # Finalize progress indicators
            progress_bar.empty()
            status_text.empty()
            
            st.markdown(
                f"""
                <div class="alert alert-success py-2" role="alert" style="background-color: #E6F4EA; border-color: #CEEAD6; color: #137333; border-radius: 8px;">
                    <i class="bi bi-check-circle"></i> Selesai memproses! Total waktu: <b>{duration:.2f} detik</b>
                </div>
                """,
                unsafe_allow_html=True
            )
            
            # Preview annotated video
            st.markdown("<h3><i class='bi bi-film'></i> Video Hasil Deteksi</h3>", unsafe_allow_html=True)
            
            # Read output video bytes
            with open(tfile_out_path, "rb") as f:
                output_video_bytes = f.read()
                
            st.video(output_video_bytes)
            
            st.write("---")
            
            # Statistics Section
            if video_summary:
                st.markdown("<h3><i class='bi bi-graph-up-arrow'></i> Statistik Deteksi Objek</h3>", unsafe_allow_html=True)
                
                # Convert summary to DataFrame for plotting
                summary_data = [{"Objek": k, "Frekuensi Kemunculan": v} for k, v in video_summary.items()]
                df_summary = pd.DataFrame(summary_data).sort_values(by="Frekuensi Kemunculan", ascending=True)
                
                # Plotly beautiful bar chart themed with Coklat/Navy
                fig = px.bar(
                    df_summary,
                    x="Frekuensi Kemunculan",
                    y="Objek",
                    orientation="h",
                    title="Aktivitas Objek Terdeteksi (Frekuensi Frame)",
                    labels={"Frekuensi Kemunculan": "Frekuensi Terdeteksi (Frame)", "Objek": "Kelas Objek"},
                    color_discrete_sequence=["black"] # Changed to black
                )
                
                fig.update_layout(
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(0,0,0,0)",
                    font_color="black",
                    xaxis=dict(
                        showgrid=True, 
                        gridcolor="#D8BFA0",
                        tickfont=dict(color="black"),
                        title=dict(font=dict(color="black"))
                    ),
                    yaxis=dict(
                        showgrid=False,
                        tickfont=dict(color="black"),
                        title=dict(font=dict(color="black"))
                    )
                )
                
                st.plotly_chart(fig, use_container_width=True)
                
                # Table summary
                st.dataframe(
                    df_summary.sort_values(by="Frekuensi Kemunculan", ascending=False),
                    use_container_width=True,
                    hide_index=True
                )
                
                # Downloads
                st.markdown("<h4><i class='bi bi-download'></i> Unduh Hasil</h4>", unsafe_allow_html=True)
                
                col_dl_vid, col_dl_csv = st.columns(2)
                
                with col_dl_vid:
                    st.download_button(
                        label="🎥 Unduh Video Hasil (H.264)",
                        data=output_video_bytes,
                        file_name="video_hasil_deteksi.mp4",
                        mime="video/mp4",
                        use_container_width=True
                    )
                    
                # Convert aggregated stats to flat CSV
                with col_dl_csv:
                    csv_df = pd.DataFrame([{"Objek": k, "Total_Deteksi_Frame": v} for k, v in video_summary.items()])
                    st.download_button(
                        label="📊 Unduh Rangkuman Statistik (CSV)",
                        data=csv_df.to_csv(index=False),
                        file_name="rangkuman_video_deteksi.csv",
                        mime="text/csv",
                        use_container_width=True
                    )
            else:
                st.warning("Tidak ada objek yang terdeteksi sepanjang durasi video.")
                
        except Exception as e:
            st.error(f"Gagal memproses video: {e}")
            
        finally:
            # Clean up input temporary file
            try:
                if os.path.exists(tfile_in.name):
                    os.unlink(tfile_in.name)
            except Exception:
                pass
            
            # Clean up output temporary file
            try:
                if os.path.exists(tfile_out_path):
                    os.unlink(tfile_out_path)
            except Exception:
                pass
