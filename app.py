import streamlit as st
from streamlit_option_menu import option_menu

# Set Streamlit Page Configuration as the very first command
st.set_page_config(
    page_title="Aplikasi Deteksi Objek",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Import style loading utility
from utils.style import load_custom_style
load_custom_style()

# Import page content renderers
from pages_content.home import show_home
from pages_content.detect_image import show_detect_image
from pages_content.detect_video import show_detect_video
from pages_content.detect_webcam import show_detect_webcam
from pages_content.about import show_about

# Cache the YOLOv8 detector load so it is only initialized once
@st.cache_resource
def load_detector():
    from utils.detector import YOLOv8Detector
    return YOLOv8Detector("models/yolov8s.onnx")

try:
    detector = load_detector()
except Exception as e:
    st.error(f"Gagal memuat model: {e}")
    st.info("Silakan jalankan berkas 'setup_model.py' terlebih dahulu di terminal untuk mengunduh model.")
    st.stop()

# Initialize session state routing keys
menu_options = ["Home", "Deteksi Gambar", "Deteksi Video", "Deteksi Webcam", "Tentang / Cara Pakai"]
if "selected_menu" not in st.session_state:
    st.session_state.selected_menu = "Home"

# Compute default index from current session state
default_idx = menu_options.index(st.session_state.selected_menu)

# Horizontal Navbar
selected = option_menu(
    menu_title=None,
    options=menu_options,
    icons=["house", "image", "play-btn", "camera-video", "info-circle"],
    menu_icon="cast",
    default_index=default_idx,
    orientation="horizontal",
    styles={
        "container": {
            "padding": "0px !important", 
            "background-color": "#4A5A78", 
            "border-radius": "8px", 
            "margin-bottom": "25px",
            "box-shadow": "0 4px 6px rgba(0,0,0,0.05)"
        },
        "icon": {"color": "#D8BFA0", "font-size": "16px"},
        "nav-link": {
            "font-size": "15px", 
            "text-align": "center", 
            "margin": "0px", 
            "color": "#F7F3EC", 
            "font-family": "'Poppins', sans-serif",
            "padding": "10px 0px"
        },
        "nav-link-selected": {
            "background-color": "#C8A878", 
            "color": "#2C3547", 
            "font-weight": "bold"
        },
    }
)

# Sync navbar interactions back into session state and rerun if changed
if selected != st.session_state.selected_menu:
    st.session_state.selected_menu = selected
    st.rerun()

# Page Routing
if st.session_state.selected_menu == "Home":
    show_home()
elif st.session_state.selected_menu == "Deteksi Gambar":
    show_detect_image(detector)
elif st.session_state.selected_menu == "Deteksi Video":
    show_detect_video(detector)
elif st.session_state.selected_menu == "Deteksi Webcam":
    show_detect_webcam(detector)
elif st.session_state.selected_menu == "Tentang / Cara Pakai":
    show_about()
