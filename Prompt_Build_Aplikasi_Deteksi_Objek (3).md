# Prompt Build — Aplikasi Deteksi Objek (Streamlit)

Gunakan prompt di bawah ini secara utuh (copy-paste) ke AI coding assistant (misal Claude Code, Cursor, dsb.) untuk membangun aplikasi sesuai PRD terbaru.

---

## PROMPT

Bangun sebuah aplikasi web **deteksi objek** menggunakan **Python + Streamlit**, mengikuti spesifikasi berikut secara lengkap.

### 1. Tujuan Aplikasi
Aplikasi memungkinkan pengguna mendeteksi objek pada **gambar**, **video**, dan **webcam** menggunakan model deep learning ringan, dengan visualisasi bounding box, label kelas, confidence score, serta statistik hasil deteksi yang bisa diunduh.

### 2. Tech Stack
- `streamlit` — framework utama
- `opencv-python-headless` — baca/tulis gambar & video, drawing bounding box, image preprocessing
- `onnxruntime` — inference engine untuk Deteksi Gambar & Deteksi Video (tetap ringan, tanpa PyTorch)
- Model: **YOLOv8s dalam format ONNX** (bukan YOLOv8n/MobileNet-SSD) — dipilih karena akurasi & sensitivitas deteksi lebih tinggi (recall lebih baik untuk objek kecil/agak tersamar), namun tetap jauh lebih ringan dibanding YOLOv8m/l. Dataset: **COCO 80 kelas**, mencakup kategori luas seperti:
  - **Manusia**: person
  - **Kendaraan**: car, motorcycle, bus, truck, bicycle, train, airplane, boat
  - **Hewan**: dog, cat, bird, horse, cow, sheep, elephant, bear, zebra, giraffe
  - **Tumbuhan**: potted plant *(catatan: dataset COCO hanya menyediakan kelas "potted plant"; deteksi tumbuhan/vegetasi umum di alam bebas di luar cakupan model standar — bisa jadi catatan keterbatasan di halaman "Tentang")*
  - **Benda sehari-hari lain**: bag, bottle, chair, laptop, cell phone, book, dan puluhan objek umum lainnya
- `numpy`, `pillow`
- `pandas` — untuk tabel statistik & ekspor CSV
- `streamlit-webrtc` — **khusus untuk halaman Deteksi Webcam**, agar mendukung deteksi **real-time** (streaming langsung dari kamera, bukan ambil 1 foto) dan mendukung **switch kamera depan/belakang** di perangkat mobile (`facingMode` constraint).
- `av` (dependency dari streamlit-webrtc, untuk decode frame video)
- Styling: **Bootstrap 5** (di-embed via CDN dalam custom HTML/CSS component) dikombinasikan dengan **custom CSS** untuk mempercantik tampilan Streamlit (override default theme)

> Catatan: dependency untuk halaman Gambar/Video tetap ringan (target < 180MB, sedikit naik karena beralih dari YOLOv8n ke YOLOv8s demi akurasi). Penambahan `streamlit-webrtc` + `av` khusus untuk halaman Webcam menambah ukuran dependency (± 50–80MB tambahan), namun tetap **jauh lebih ringan** dibanding menggunakan PyTorch/Ultralytics untuk seluruh aplikasi. Ini trade-off yang diperlukan agar deteksi webcam bisa real-time dan tetap tajam/peka.

### 3. Deteksi Otomatis & Lebih Peka/Tajam (Tanpa Pengaturan Manual dari Pengguna)
- **Tidak ada slider/kontrol confidence threshold, IoU threshold, atau pemilihan model yang ditampilkan ke pengguna.**
- Agar deteksi **lebih peka** menangkap objek (termasuk objek kecil, agak tersembunyi, atau di pencahayaan kurang ideal), gunakan nilai default berikut di `utils/detector.py`:
  - `CONFIDENCE_THRESHOLD = 0.35` (diturunkan dari 0.5 agar objek dengan keyakinan model sedang tetap terdeteksi, tidak terlalu ketat)
  - `IOU_THRESHOLD = 0.45` (NMS standar, cukup untuk memisahkan objek berdekatan tanpa menghapus deteksi valid)
  - `INPUT_SIZE = 640x640` (resolusi input model dinaikkan dari 320/416 ke 640 agar objek kecil/detail lebih terbaca oleh model, khusus untuk Gambar & Video; untuk Webcam real-time gunakan 480x480 sebagai kompromi kecepatan vs ketajaman)
- Tambahkan **image preprocessing ringan sebelum inference** (di `utils/detector.py`) untuk membantu ketajaman deteksi, misalnya: auto contrast/brightness adjustment (CLAHE via OpenCV) khususnya berguna untuk gambar/video dengan pencahayaan kurang baik.
- Multi-class labeling harus jelas dan konsisten: pastikan seluruh 80 kelas COCO (manusia, kendaraan, hewan, potted plant, benda sehari-hari) benar-benar ter-load dari file label (`coco.names` atau sejenis), bukan hanya subset kecil.
- Pengguna hanya perlu upload gambar/video atau mengaktifkan kamera — sistem langsung memproses dan menampilkan hasil deteksi tanpa langkah konfigurasi tambahan.
- Nilai default ini dapat disesuaikan oleh developer langsung di kode (konstanta), bukan melalui UI.

### 4. Struktur Navigasi — Navbar (BUKAN Sidebar)
Ubah navigasi dari sidebar bawaan Streamlit menjadi **navbar horizontal di bagian atas** yang estetik, menggunakan salah satu pendekatan berikut (pilih yang paling stabil untuk Streamlit):
- Komponen `streamlit-option-menu` (mendukung navbar horizontal dengan ikon) — **direkomendasikan**, ATAU
- Custom HTML/CSS Bootstrap navbar yang di-render via `st.markdown(unsafe_allow_html=True)` dengan style Bootstrap 5, dikombinasikan dengan `st.query_params` atau `st.session_state` untuk routing antar halaman.

Menu navbar terdiri dari:
- **Home**
- **Deteksi Gambar**
- **Deteksi Video**
- **Deteksi Webcam**
- **Tentang / Cara Pakai**

Navbar harus sticky di bagian atas, memiliki logo/nama aplikasi di kiri, dan menu di kanan/tengah, dengan highlight pada menu yang sedang aktif.

### 5. Halaman & Fitur Detail

#### 4.1 Halaman "Home" (Halaman Default saat Aplikasi Dibuka)
Halaman ini **wajib menjadi tampilan pertama** saat `streamlit run app.py` dijalankan. Berisi:
- **Hero section** dengan judul aplikasi, tagline singkat, dan ilustrasi/ikon deteksi objek (bisa pakai emoji besar, SVG, atau gambar ilustrasi dari CSS/gradient background — bukan gambar berlisensi).
- **Deskripsi aplikasi**: penjelasan singkat apa itu aplikasi ini dan manfaatnya.
- **Section "Fitur Utama"**: 3–4 card (menggunakan Bootstrap 5 card component) yang menjelaskan fitur (Deteksi Gambar, Deteksi Video, Deteksi Webcam, Ekspor Hasil), masing-masing dengan ikon.
- **Section "Cara Menggunakan"**: langkah-langkah bernomor (stepper/list bernomor bergaya Bootstrap) menjelaskan alur pemakaian dari memilih menu, upload file, atur threshold, sampai unduh hasil.
- **Call-to-action button** ("Mulai Deteksi Sekarang") yang mengarahkan pengguna ke halaman Deteksi Gambar.
- Footer sederhana (copyright, versi aplikasi).

#### 5.2 Halaman "Deteksi Gambar"
- Upload gambar (JPG/PNG, drag & drop area yang di-style menarik).
- **Tanpa kontrol/parameter apapun** — begitu gambar diupload, sistem otomatis langsung memproses deteksi memakai nilai default yang sudah di-hardcode.
- Preview gambar asli & hasil deteksi berdampingan (2 kolom).
- Tabel/List hasil deteksi (kelas, confidence, jumlah) — ditampilkan otomatis di bawah hasil.
- Tombol unduh gambar hasil anotasi & unduh CSV/JSON hasil deteksi.
- Tampilkan waktu pemrosesan (processing time) sebagai info kecil, bukan kontrol.

#### 5.3 Halaman "Deteksi Video"
- Upload video (MP4).
- **Tanpa kontrol/parameter apapun** — begitu video diupload, proses deteksi berjalan otomatis (sampling per-N frame di-hardcode di backend demi performa).
- Progress bar saat pemrosesan berlangsung.
- Preview video hasil anotasi setelah selesai diproses.
- Statistik ringkas jumlah objek terdeteksi sepanjang video (grafik bar sederhana dengan Matplotlib/Plotly).
- Tombol unduh video hasil & data CSV.

#### 5.4 Halaman "Deteksi Webcam" (Real-Time)
- Gunakan `streamlit-webrtc` (`webrtc_streamer`) dengan `video_frame_callback` untuk memproses **setiap frame secara langsung/real-time** — bounding box, label, dan confidence digambar langsung di atas video stream, bukan hasil foto statis.
- **Tanpa kontrol threshold apapun** — model langsung berjalan otomatis begitu stream aktif, memakai nilai default yang sama dengan halaman lain.
- **Dukungan kamera depan & belakang (khusus perangkat mobile/HP):**
  - Tambahkan tombol/toggle sederhana berlabel "🔄 Ganti Kamera" (Depan/Belakang) yang mengubah `media_stream_constraints` pada `webrtc_streamer`, dengan mapping:
    - Kamera Depan → `{"video": {"facingMode": "user"}}`
    - Kamera Belakang → `{"video": {"facingMode": "environment"}}`
  - Saat toggle ditekan, `webrtc_streamer` di-restart dengan constraint baru (gunakan `key` unik yang berubah untuk memicu re-render komponen).
- Optimalkan performa real-time: resize frame ke resolusi lebih kecil sebelum inference (misal 416x416 atau 320x320) agar tetap lancar meski model ONNX dijalankan di CPU.
- Tampilkan indikator status koneksi kamera (aktif/tidak aktif) serta FPS estimasi secara opsional di pojok layar (overlay teks sederhana).
- Sertakan fallback: jika browser/perangkat tidak mendukung akses kamera via WebRTC (misal izin ditolak), tampilkan pesan error yang jelas dan sarankan pengguna memberi izin akses kamera.

#### 5.5 Halaman "Tentang / Cara Pakai"
- Penjelasan lebih detail tentang model yang digunakan, batasan aplikasi, dan tips penggunaan (misalnya pencahayaan yang baik untuk hasil optimal).
- FAQ singkat (accordion Bootstrap 5).

### 6. Gaya Visual (UI/UX) — WAJIB Menarik & Tidak Monoton
- Gunakan **Bootstrap 5 CDN** untuk grid system, card, button, navbar, accordion, badge.
- **Skema Warna (WAJIB): Coklat Muda & Navy Muda**, kombinasikan keduanya sebagai warna utama agar tampilan hangat namun tetap elegan/profesional. Contoh palet yang bisa dipakai:
  | Peran | Warna | Contoh Hex |
  |---|---|---|
  | Primary (Navy Muda) | Biru dongker lembut | `#4A5A78` / `#5C6E91` |
  | Secondary (Coklat Muda) | Tan/coklat hangat | `#C8A878` / `#D8BFA0` |
  | Background utama | Krem/off-white lembut | `#F7F3EC` |
  | Aksen teks/heading | Navy lebih gelap | `#2C3547` |
  | Aksen tombol CTA/hover | Gradasi navy muda → coklat muda | `linear-gradient(135deg, #5C6E91, #D8BFA0)` |
- Buat **custom CSS** (inject via `st.markdown("<style>...</style>", unsafe_allow_html=True)`) untuk:
  - Navbar dengan warna dasar navy muda, teks/menu berwarna krem/putih, dan highlight menu aktif memakai warna coklat muda.
  - Card (fitur, hasil deteksi, dsb) berlatar krem/off-white dengan border tipis coklat muda dan shadow lembut.
  - Tombol utama (CTA) memakai gradasi navy muda ke coklat muda, dengan teks putih, rounded corners, dan hover effect (sedikit lebih gelap/transform scale saat hover).
  - Rounded corners pada card, shadow lembut (soft shadow) untuk elemen agar terlihat modern (neumorphic/flat modern style), tetap dalam nuansa warna coklat muda & navy muda.
  - Custom font (misalnya Google Fonts: 'Poppins' atau 'Inter') di-load via CDN.
  - Hover effect pada button dan card (transform scale/shadow saat hover).
  - Badge berwarna untuk tiap kelas objek pada hasil deteksi, tetap dalam keluarga warna yang senada (variasi tone navy & coklat, misal navy untuk kendaraan, coklat untuk hewan, coklat gelap untuk barang, dsb — hindari warna mencolok yang keluar dari tema).
  - Responsive layout (grid Bootstrap col-md/col-sm) agar tetap rapi di berbagai ukuran layar.
- Hindari tampilan default Streamlit yang polos; sembunyikan elemen bawaan yang tidak perlu (`#MainMenu`, `footer`, header bawaan Streamlit) via CSS agar tampilan terlihat seperti web app custom, bukan template Streamlit standar.
- Gunakan ikon (Bootstrap Icons via CDN, atau emoji) dengan warna senada tema (navy/coklat) untuk mempercantik navbar, card fitur, dan tombol.

### 7. Struktur Folder Proyek
```
object-detection-app/
├── app.py                      # Entry point, routing antar halaman via navbar
├── requirements.txt
├── models/
│   └── yolov8n.onnx            # atau mobilenet_ssd model files
├── pages_content/
│   ├── home.py
│   ├── detect_image.py
│   ├── detect_video.py
│   ├── detect_webcam.py        # implementasi streamlit-webrtc + toggle kamera
│   └── about.py
├── utils/
│   ├── detector.py             # Logic inference ONNX + konstanta default (CONFIDENCE_THRESHOLD, IOU_THRESHOLD)
│   ├── video_processor.py      # Sampling frame & proses video
│   ├── webrtc_processor.py     # VideoProcessor/callback untuk streamlit-webrtc (deteksi real-time per frame)
│   ├── export.py               # Fungsi ekspor CSV/JSON
│   └── style.py                # Fungsi load custom CSS & Bootstrap
├── static/
│   └── style.css                # Custom CSS terpisah (opsional, bisa inline juga)
└── assets/
    └── (ikon/ilustrasi non-berlisensi jika ada)
```

### 8. Requirement Non-Fungsional
- Waktu deteksi gambar tunggal < 1–2 detik di CPU biasa.
- Deteksi webcam real-time menargetkan minimal ± 10–15 FPS di CPU standar (dengan resize frame ke resolusi kecil sebelum inference).
- Model & dependency untuk Gambar/Video tetap ringan (target < 150MB terinstal, model < 20MB); halaman Webcam boleh menambah dependency `streamlit-webrtc`+`av` karena diperlukan untuk real-time streaming.
- Aplikasi harus tetap berjalan mulus tanpa GPU.
- Kompatibel dijalankan lokal (`streamlit run app.py`) maupun dideploy ke Streamlit Community Cloud (perhatikan: untuk deploy ke cloud, `streamlit-webrtc` memerlukan STUN/TURN server — gunakan konfigurasi `RTCConfiguration` dengan STUN server publik seperti Google STUN agar koneksi kamera tetap berjalan di hosting).
- Navbar & seluruh UI harus responsive, termasuk saat diakses dari browser HP (khususnya halaman Webcam yang menjadi fitur utama di mobile).

### 9. Output yang Diharapkan dari AI Coding Assistant
1. Struktur folder lengkap sesuai poin 7.
2. Kode `app.py` dengan routing navbar antar 5 halaman.
3. Kode tiap halaman sesuai fitur di poin 5, termasuk implementasi `webrtc_streamer` dengan toggle kamera depan/belakang di halaman Webcam.
4. Logic deteksi otomatis (tanpa UI parameter) di `utils/detector.py` dengan konstanta default yang jelas dan mudah diubah developer.
5. Custom CSS + integrasi Bootstrap 5 CDN sesuai poin 6.
6. `requirements.txt` sesuai tech stack di poin 2 (termasuk `streamlit-webrtc` dan `av`).
7. Komentar kode yang jelas agar mudah dikembangkan lebih lanjut.

---

*Catatan: Prompt ini disusun berdasarkan PRD "Aplikasi Sistem Deteksi Objek Berbasis Python & Streamlit" versi terbaru (arsitektur ringan/Opsi A untuk gambar & video), dengan tambahan requirement: deteksi otomatis tanpa konfigurasi manual, navbar pengganti sidebar, halaman Home sebagai landing page, deteksi webcam real-time dengan dukungan switch kamera depan/belakang untuk perangkat mobile, serta skema warna coklat muda & navy muda di seluruh tampilan.*
