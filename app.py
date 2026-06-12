import streamlit as st
import streamlit.components.v1 as components
import recommender 
import base64

import os
import json
import firebase_admin
from firebase_admin import credentials, firestore

# Firebase Setup
try:
    if not firebase_admin._apps:
        firebase_credentials = os.environ.get("FIREBASE_JSON") or st.secrets.get("FIREBASE_JSON")
        
        if not firebase_credentials:
            raise ValueError("Kunci rahasia Firebase kosong atau tidak ditemukan!")
            
        key_dict = json.loads(firebase_credentials)
        cred = credentials.Certificate(key_dict)
        firebase_admin.initialize_app(cred)
        
    db = firestore.client()
except Exception as e:
    db = None
    st.error(f"Koneksi Firebase Gagal: {e}")

def simpan_history(teks, match_score, songs):
    if db:
        try:
            doc_ref = db.collection('history_curhat').document()
            doc_ref.set({
                'teks_curhat': teks,
                'akurasi': match_score,
                'hasil_rekomendasi': songs,
                'feedback_user': None,
                'timestamp': firestore.SERVER_TIMESTAMP
            })
            return doc_ref.id
        except Exception as e:
            st.error(f"Gagal menulis ke database: {e}")
    else:
        st.warning("Database tidak terhubung! Data tidak disimpan.")
    return None

def update_feedback(doc_id, feedback_text):
    if db and doc_id:
        try:
            db.collection('history_curhat').document(doc_id).update({
                'feedback_user': feedback_text
            })
        except Exception as e:
            st.error(f"Gagal update feedback: {e}")

def get_base64_image(image_path):
    with open(image_path, "rb") as img_file:
        return base64.b64encode(img_file.read()).decode()
    
# Load Model (cached)
@st.cache_resource
def siapkan_model():
    return recommender.load_assets()

model, df, lyrics_embeddings = siapkan_model()

# Page Config
st.set_page_config(
    page_title="curhat.FM",
    page_icon="picture/logo.png",
    layout="centered",
    initial_sidebar_state="collapsed",
)

# Global CSS 
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;700;900&display=swap');

/* ── Base ── */
html, body, [class*="css"] {
    font-family: 'Inter', sans-serif !important;
    margin: 0; padding: 0;
}
.stApp { background-color: #F5F3DC; }
#MainMenu, footer, header { visibility: hidden; }
.block-container { padding: 0 !important; max-width: 100% !important; }

/* ── Navbar ── */
.navbar {
    position: fixed; top: 14px; left: 50%; transform: translateX(-50%);
    width: min(900px, 90vw); background: #B3CE1F; border-radius: 9999px;
    padding: 10px 28px; display: flex; align-items: center;
    justify-content: space-between; z-index: 9999;
    box-shadow: 0 4px 20px rgba(0,0,0,.12);
}
.navbar-left { 
    display: flex; 
    align-items: center; 
    gap: 10px; 
}
.cf-nav-logo {
    display: flex;
    align-items: center;
    gap: 10px;
    text-decoration: none !important;
}
.cf-nav-logo span { 
    font-weight: 900 !important; 
    font-size: 20px !important; 
    color: #202C60 !important; 
    text-decoration: none !important;
}
.nav-btn { 
    background: transparent; border: none; font-weight: 700; font-size: 15px; color: #202C60; padding: 6px 14px; border-radius: 9999px; text-decoration: none; 
}
.nav-btn-primary { 
    background: #F5F3DC; border: none; font-weight: 700; font-size: 15px; color: #202C60; padding: 8px 20px; border-radius: 9999px; text-decoration: none; 
}
.navbar-title { font-weight: 900; font-size: 20px; color: #202C60; }
.cf-logo-img {
    height: 40px;                    
    width: auto;                    
    object-fit: contain;
    vertical-align: middle;
}
.cf-hero-img {
    position: absolute;          
    top: 28px;                  
    right: 45px;                 
    width: 95px;                 
    height: auto;
    object-fit: contain;
    z-index: 0;                  
}
.cf-card-img {
    position: absolute;          
    bottom: 15px;                
    right: 20px;                 
    width: 50px;                 
    height: auto;
    object-fit: contain;
    opacity: 0.8;                
}    
                    
/* ── Hero ── */
.hero-section {
    min-height: 90vh;             
    padding: 110px 24px 60px;     
    display: flex; 
    align-items: center; 
    justify-content: center;
    background: #F5F3DC;
}
.new-hero-container {
    display: flex;
    flex-direction: column;
    gap: 20px;
    max-width: 1240px;            
    width: 100%;
}

/* Row Atas: Grid 3 Kolom */
.hero-top-row {
    display: grid;
    grid-template-columns: 2fr 1fr 1fr;
    gap: 18px;                    
    width: 100%;
}

/* Gaya Kartu Kiri (Light Blue) */
.hero-card-wide-light {
    background: #D6E1F5;
    border-radius: 40px;
    padding: 55px 48px;           
    display: flex;
    flex-direction: column;
    justify-content: center;
    text-align: left;
    min-height: 220px;            
}
.hero-card-wide-light h1 {
    font-size: clamp(50px, 6.5vw, 82px); 
    font-weight: 900;
    color: #000000;
    margin: 0;
    line-height: 1.1;
}
.hero-card-wide-light p {
    font-size: clamp(20px, 1.9vw, 22px);
    font-weight: 700;
    color: #000000;
    margin-top: 16px;
    line-height: 1;
}
.highlight-green {
    color: #B3CE1F;
}

/* Gaya Kartu Tengah (Hijau) */
.hero-card-md-green {
    background: #B3CE1F;
    border-radius: 40px;
    padding: 55px 36px;           
    display: flex;
    flex-direction: column;
    justify-content: center;
    text-align: left;
    min-height: 220px;
}
.hero-card-md-green h3 {
    font-size: clamp(20px, 2.2vw, 26px);
    font-weight: 900;
    color: #202C60;
    margin: 0 0 10px 0;
}
.hero-card-md-green p {
    font-size: clamp(20px, 1.7vw, 19px);
    font-weight: 500;
    color: #FFFFFF;
    margin: 0;
    line-height: 1;
}

/* Gaya Kartu Kanan (Navy) */
.hero-card-md-dark {
    background: #202C60;
    border-radius: 40px;
    padding: 55px 36px;           
    display: flex;
    flex-direction: column;
    justify-content: center;
    text-align: left;
    min-height: 220px;
}
.hero-card-md-dark h3 {
    font-size: clamp(20px, 2.2vw, 26px);
    font-weight: 900;
    color: #B3CE1F;
    margin: 0 0 10px 0;
}
.hero-card-md-dark p {
    font-size: clamp(20px, 1.7vw, 19px);
    font-weight: 500;
    color: #FFFFFF;
    margin: 0;
    line-height: 1;
}

/* Row Bawah: Bar Panjang (Navy) */
.hero-bottom-bar {
    background: #202C60;
    border-radius: 40px;
    padding: 36px 48px;           
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 24px;
    width: 100%;
    box-sizing: border-box;
}
.hero-bottom-bar h2 {
    font-size: clamp(25px, 3vw, 36px);
    font-weight: 700;
    color: #FFFFFF;
    margin: 0;
}
.hero-bar-cta {
    background: #B3CE1F;
    color: #202C60 !important;
    font-weight: 900;
    font-size: clamp(16px, 2vw, 24px);
    padding: 18px 52px;
    border-radius: 9999px;
    text-decoration: none !important;
    white-space: nowrap;
    transition: opacity .2s;
}
.hero-bar-cta:hover {
    opacity: 0.9;
}

/* Responsif */
@media (max-width: 768px) {
    .hero-top-row { grid-template-columns: 1fr; }
    .hero-card-wide-light, .hero-card-md-green, .hero-card-md-dark { min-height: auto; padding: 32px 24px; }
    .hero-bottom-bar { flex-direction: column; text-align: center; padding: 40px 24px; }
    .hero-bar-cta { width: 100%; text-align: center; }
}

/* ── Feature Heading ── */
.feature-heading-wrap {
    background: #B3CE1F;
    padding: 30px 24px !important;    
    display: flex !important;
    flex-direction: column !important;
    justify-content: center !important;
    align-items: center !important;
    text-align: center;
    margin-top: 90px; 
}
.feature-heading-wrap h1 { 
    font-size: clamp(24px, 4vw, 40px); 
    font-weight: 900; 
    color: #202C60; 
    margin: 0; 
    line-height: 1.2;
}
.feature-heading-wrap p { 
    font-size: clamp(13px, 1.6vw, 17px); 
    color: #202C60; 
    margin: 8px 0 0; 
    font-weight: 700; 
    line-height: 1.4;
}

/* ── Reset Container & Solusi Anti-Kepotong ── */
.stApp, 
section[data-testid="stMain"],
[data-testid="stAppViewBlockContainer"] {
    background-color: #F5F3DC !important;
}

section[data-testid="stMain"] > div {
    box-shadow: none !important;
    border: none !important;
    overflow: visible !important;
}
                        
section[data-testid="stMain"] *::-webkit-scrollbar {
    display: none !important;
    width: 0 !important;
    height: 0 !important;
}

section[data-testid="stMain"] * {
    scrollbar-width: none !important; 
    -ms-overflow-style: none !important; 
}
            
/* ── Mengatur Jarak Container Utama Textarea dari Area Hijau ── */
.stTextArea {
    width: 90% !important;          
    margin: 30px auto 0 auto !important; 
    height: 240px !important;            
    overflow: hidden !important;         
}

/* Mematikan warna/border pembungkus internal Streamlit agar tidak lancip */
.stTextArea > div, 
.stTextArea > div > div {
    background-color: transparent !important;
    border: none !important;
    box-shadow: none !important;
    height: 100% !important;             
    overflow: hidden !important;         
}

/* ── Styling Kotak Input Textarea Biru Muda ── */
.stTextArea > div > div > textarea {
    background: #D6E1F5 !important;           
    border-radius: 40px !important;           
    border: none !important;
    padding: 32px !important;                 
    font-size: 16px !important;
    color: #202C60 !important;
    resize: none !important;
    
    height: 100% !important;             
    min-height: 240px !important;
    max-height: 240px !important;
    
    box-shadow: none !important;
    font-family: 'Inter', sans-serif !important;
    width: 100% !important;                    
    display: block !important;
    margin: 0 !important;
    
    overflow: hidden !important; 
    overflow-y: hidden !important; 
    overflow-x: hidden !important;
}
.stTextArea > div > div > textarea::placeholder {
    color: #202C60 !important;                
    opacity: 0.4;
}
.stTextArea label { display: none !important; }

/* ── Container & Posisi Tombol "lets tune in!" ── */
div:has(.submit-marker) + div {
    display: flex !important;
    justify-content: center !important;
    width: 100% !important;
    
    position: relative !important;
    top: -20px !important;     
    
    margin-bottom: -30px !important;  
    overflow: visible !important;
}
div:has(.submit-marker) + div button {
    background-color: #202C60 !important;
    color: #F5F3DC !important;
    font-weight: 1000 !important;
    font-size: 20px !important;
    padding: 14px 64px !important;            
    border-radius: 9999px !important;         
    border: none !important;
    display: block !important;
    margin: 0 auto !important;
    width: auto !important;
    transition: background-color .2s !important;
}
div:has(.submit-marker) + div button:hover { 
    background-color: #4c5684 !important; 
}

div[data-testid="stNotification"] {
    border-radius: 20px !important;
    border: none !important;
    margin: 10px auto 0 auto !important; 
    width: 90% !important; 
    max-width: 100% !important;
}
            
/* ── Results ── */
.res-wrap {
    background: #EDE8D5;
    padding: 72px clamp(24px,5vw,64px) 80px;
}
.res-progress-wrap { width: 100%; max-width: 700px; margin: 0 auto 48px; }
.res-progress-bg   { width:100%; height:16px; background:#ddd; border-radius:9999px; overflow:hidden; }
.res-progress-lbl  { text-align:center; margin-top:8px; font-weight:900; color:#1D275F; font-size:16px; }

@keyframes fillBar {
    from { width: 0%; }
    to   { width: var(--target-width); }
}
@keyframes countUp {
    from { opacity: 0; transform: translateY(8px); }
    to   { opacity: 1; transform: translateY(0); }
}
.res-fade-in {
    animation: countUp 0.6s ease forwards;
    animation-delay: 0.2s;
    opacity: 0;
}

.res-title {
    font-size: clamp(36px, 5.5vw, 58px) !important; 
    font-weight: 900 !important; 
    color: #202C60;
    text-align: center; 
    letter-spacing: -1px; 
    margin-bottom: 48px;
    margin-top: 40px !important; /* Jarak atas dari area loading */
}

/* Card #1 */
.c1 {
    background: #B3CE1F; border-radius: 40px; padding: 36px 28px 32px;
    text-align: center; width: 220px; margin: 0 auto 32px;
    box-shadow: 0 16px 40px rgba(179,206,31,.30); transition: transform .2s;
}
.c1:hover { transform: translateY(-4px); }

/* Card #2–5 */
.cx {
    background: #B3CE1F; border-radius: 40px; padding: 24px 18px 22px;
    text-align: center; display: flex; flex-direction: column;
    align-items: center; min-height: 200px; justify-content: space-between;
    box-shadow: 0 8px 24px rgba(179,206,31,.22); transition: transform .2s;
    height: 100%;
}
.cx:hover { transform: translateY(-4px); }

/* Rank badge */
.c-rk {
    width:38px; height:38px; background:#fff; color:#202C60;
    border-radius:50%; display:flex; align-items:center; justify-content:center;
    font-weight:900; font-size:16px; margin:0 auto 12px;
    box-shadow:0 4px 10px rgba(0,0,0,.12); flex-shrink:0;
}
.c1 .c-rk { width:46px; height:46px; font-size:20px; }

.c-artist { font-weight:800; color:#202C60; font-size:14px; line-height:1.3; margin-bottom:4px; word-break:break-word; }
.c-title  { color:#202C60; font-size:12px; opacity:.80; line-height:1.4; margin-bottom:14px; word-break:break-word; font-style: italic; }

/* YouTube button di dalam card */
.c-yt {
    display:inline-flex; align-items:center; justify-content:center;
    gap:5px; width:100%; background:#202C60; color:#fff !important;
    text-decoration:none; font-size:12px; font-weight:800;
    padding:10px 16px; border-radius:999px; margin-top:auto;
    transition:transform .2s, background .2s;
}
.c-yt:hover { background:#162248; transform:translateY(-2px); }

/* List rows #6–10 */
.lr {
    background: #D6E1F5; 
    border-radius: 999px; 
    padding: 20px 36px; 
    display: grid; 
    grid-template-columns: 60px 1fr 2fr 1fr;
    align-items: center; 
    gap: 12px; 
    margin-bottom: 14px;
    transition: transform .18s, background .18s;
    box-shadow: 0 2px 8px rgba(32,44,96,.06);
    width: 104% !important;
    margin-left: -2% !important;
}
.lr:hover { background:#C8D8F0; transform:translateY(-2px); }
.lr-rk { font-weight:900; color:#202C60; font-size:16px; text-align:center; }
.lr-a  { font-weight:800; color:#202C60; font-size:15px; }
.lr-t  { color:#202C60; font-size:14px; opacity:.80; font-style:italic; }
.lr-yt { color:#202C60; text-decoration:none; font-size:13px; font-weight:800; text-align:right; display:flex; align-items:center; justify-content:flex-end; gap:5px; transition:opacity .18s; }
.lr-yt:hover { opacity:.65; }

/* ── Footer ── */
.block-container, 
[data-testid="stAppViewBlockContainer"],
.main .block-container {
    padding-bottom: 0px !important; 
    margin-bottom: 0px !important;
}

footer {
    display: none !important;
    visibility: hidden !important;
}
            
.footer-container {
    background: #B3CE1F !important;
    width: 100vw !important;
    max-width: 100vw !important;
    margin-left: calc(-50vw + 50%) !important; 
    margin-top: 50px !important; 
    padding: 45px 0 35px 0 !important; 
    border-radius: 40px 40px 0 0 !important;
    box-sizing: border-box !important;
    display: block !important;
}
.footer-inner {
    width: min(900px, 90vw) !important;
    margin: 0 auto !important;
    display: flex !important;
    flex-direction: column !important;
    gap: 12px !important;
    box-sizing: border-box !important;
}
.footer-top-row {
    display: flex !important;
    justify-content: space-between !important;
    align-items: center !important;
    width: 100% !important;
    flex-wrap: wrap !important;
    gap: 16px !important;
}            
.footer-brand { display: flex !important; align-items: center !important; gap: 12px !important; text-decoration: none !important; }
.footer-logo-text { font-size: 22px !important; font-weight: 900 !important; color: #202C60 !important; font-family: 'Inter', sans-serif !important; }
.footer-links { display: flex !important; gap: 32px !important; }
.footer-links a { color: #202C60 !important; font-weight: 700 !important; font-size: 15px !important; text-decoration: none !important; transition: opacity 0.2s !important; }
.footer-links a:hover { opacity: 0.7 !important; }
.footer-mid-row { width: 100% !important; text-align: left !important; margin-top: -4px !important; }
.footer-tagline { margin: 0 !important; font-size: 15px !important; color: #202C60 !important; font-weight: 700 !important; opacity: 0.85 !important; }
.footer-divider { margin-top: 20px !important; border-top: 2px solid rgba(32, 44, 96, 0.1) !important; width: 100% !important; }
.footer-bottom-row { text-align: center !important; padding-top: 8px !important; }
.footer-copyright { margin: 0 !important; color: #202C60 !important; font-size: 14px !important; font-weight: 600 !important; }

/* ── Responsive ── */
@media (max-width: 768px) {
    .hero-grid { grid-template-columns: 1fr; }
    .hero-bottom-grid { grid-template-columns: 1fr 1fr; }
    .navbar { width: 92vw; }
    .lr { 
        width: 100% !important; 
        margin-left: 0 !important; 
        padding: 16px 20px; 
    }
    .lr { grid-template-columns: 40px 1fr 1fr; }
    .lr-t { display: none; }
}
</style>
""", unsafe_allow_html=True)

# Session State 
defaults = {"songs": [], "match_score": 0, "feedback": None, "fb_sent": False, "doc_id": None}
for k, v in defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v

# Navbar 
logo_path = "picture/logo.png"
try:
    logo_base64 = get_base64_image(logo_path)
    img_html = f'<img src="data:image/png;base64,{logo_base64}" class="cf-logo-img" alt="curhat.FM Logo">'
except FileNotFoundError:
    img_html = "<span>🎵</span>"

st.markdown(f"""
<div class="navbar">
    <div class="navbar-left">
        <a class="cf-nav-logo" href="#">
            {img_html}
            <span>curhat.FM</span>
        </a>
    </div>
    <div style="display:flex;gap:10px;align-items:center;">
        <a href="#hero-top" class="nav-btn">Home</a>
        <a href="#feature" class="nav-btn-primary">Mulai Curhat</a>
    </div>
</div>
""", unsafe_allow_html=True)

# Hero Section 
st.markdown('<div id="hero-top"></div>', unsafe_allow_html=True)

st.markdown("""
<div class="hero-section">
  <div class="new-hero-container">
    <div class="hero-top-row">
      <div class="hero-card-wide-light">
        <h1>Haii!</h1>
        <p>Dapatkan <span class="highlight-green">rekomendasi lagu</span> yang "kamu banget" berdasarkan cerita yang kamu share!</p>
      </div>
      <div class="hero-card-md-green">
        <h3>500+ opsi lagu</h3>
        <p>dalam berbagai genre, dalam English &amp; Bahasa!</p>
      </div>
      <div class="hero-card-md-dark">
        <h3>Curhat sesukamu,</h3>
        <p>dalam Bahasa Indonesia maupun English!</p>
      </div>
    </div>
    <div class="hero-bottom-bar">
      <h2>Ready to listen what your heart feels?</h2>
      <a href="#feature" class="hero-bar-cta">Mulai Curhat!</a>
    </div>
    
  </div>
</div>
""", unsafe_allow_html=True)

components.html("""
<script>
(function() {
    if (!window.parent.location.hash) {
        window.parent.location.hash = 'hero-top';
    }
    
    setTimeout(function() {
        var el = window.parent.document.getElementById('hero-top');
        if (el) {
            el.scrollIntoView({ behavior: 'instant', block: 'start' });
        }
    }, 150); 
})();
</script>
""", height=0)

# Feature Section 
st.markdown('<div id="feature"></div>', unsafe_allow_html=True)

st.markdown("""
<div class="feature-heading-wrap">
  <h1>Type Your Curhat Here!</h1>
  <p>temukan lagu yang "kamu banget" berdasarkan paragraf yang kamu share</p>
</div>
""", unsafe_allow_html=True)

_, col_c, _ = st.columns([1, 3, 1])
with col_c:
    if st.session_state.pop("clear_input", False):
        st.session_state.pop("curhat_input", None)
    
    text_input = st.text_area(
        label="curhat",
        placeholder="Type here, anything you want~", # 🌟 PERBAIKAN: Placeholder baru
        height=240,
        key="curhat_input",
        label_visibility="collapsed",
    )
    
    st.markdown('<div class="submit-marker"></div>', unsafe_allow_html=True)
    
    submitted = st.button("Let's tune in!", use_container_width=True)

    # Handle Submit
    if submitted:
        if not text_input.strip():
            st.warning("Tuliskan sesuatu terlebih dahulu!")
        else:
                try:
                    data_df = recommender.recommend(
                        curhat_text=text_input,
                        model=model,
                        df=df,
                        lyrics_embeddings=lyrics_embeddings,
                    )
                    songs = data_df.to_dict("records")

                    if songs:
                        avg = sum(float(s.get("similarity_score", 0)) for s in songs) / len(songs)
                        match_score = round(avg * 100, 1)
                    else:
                        match_score = 0

                    st.session_state.songs       = songs
                    st.session_state.match_score = match_score
                    st.session_state.feedback    = None
                    st.session_state.fb_sent     = False

                    doc_id = simpan_history(text_input, match_score, songs)
                    st.session_state.doc_id = doc_id

                except Exception as e:
                    st.error(f"Terjadi kesalahan pada sistem rekomendasi: {e}")

# ── Results Section ──
songs       = st.session_state.songs
match_score = st.session_state.match_score

if songs:
    import streamlit.components.v1 as components

    st.markdown("""
<style>
/* Mengaktifkan kembali fungsi scroll vertikal agar hasil bawah bisa diintip */
html, body, section[data-testid="stMain"], [data-testid="stAppViewBlockContainer"] {
    overflow-y: auto !important;
    overflow-x: hidden !important;
}

/* Layout Loading Full-Width Breakout */
.score-full-width {
    background: #202C60 !important;
    width: 100vw !important;
    max-width: 100vw !important;
    margin-left: calc(-50vw + 50%) !important;
    min-height: calc(100vh - 100px) !important;
    margin-top: 70px !important; 
    margin-bottom: 70px !important; 
    display: flex !important;
    flex-direction: column !important;
    align-items: center !important;
    justify-content: center !important; 
    padding: 0 !important;
    box-sizing: border-box !important;
    animation: scoreReveal 0.5s ease-out forwards;
}
@keyframes scoreReveal {
    from { opacity: 0; transform: translateY(20px); }
    to   { opacity: 1; transform: translateY(0); }
}

#score-bar {
    height: 100%;
    background: linear-gradient(90deg, #8aab00, #B3CE1F, #d4f020);
    border-radius: 9999px;
    animation: loadProgress 1.8s linear forwards;
}
@keyframes loadProgress {
    0% { width: 0%; }
    100% { width: 100%; }
}

/* Layout Hasil Picks Full-Width Breakout */
.picks-full-width {
    background: #EDE8D5 !important;
    width: 100vw !important;
    max-width: 100vw !important;
    margin-left: calc(-50vw + 50%) !important;
    padding: 85px 0 120px 0 !important;
    box-sizing: border-box !important;
    display: block !important;
    animation: smoothFadeIn 0.6s ease-out forwards;
    animation-delay: 1.8s;
    opacity: 0;
}
@keyframes smoothFadeIn {
    from { opacity: 0; transform: translateY(30px); }
    to   { opacity: 1; transform: translateY(0); }
}

/* Font Judul "Your Curhat Picks!" */
.res-title {
    font-size: clamp(34px, 5.5vw, 52px) !important; 
    font-weight: 900 !important; 
    color: #202C60 !important; 
    text-align: center !important; 
    margin-top: 0px !important;
    margin-bottom: 20px !important;
    
    letter-spacing: -1px !important;
}

/* Grid Responsif Cards 2-5 */
.cx-grid-container {
    display: grid !important;
    grid-template-columns: repeat(4, 1fr) !important;
    gap: 16px !important;
    width: 100% !important;
    margin-top: -20px !important;
    margin-bottom: 20px !important;
}
@media (max-width: 768px) {
    .cx-grid-container { grid-template-columns: repeat(2, 1fr) !important; }
}
@media (max-width: 480px) {
    .cx-grid-container { grid-template-columns: 1fr !important; }
}

/* List rows #6–10 */
.lr {
    background: #D6E1F5 !important; 
    border-radius: 999px !important; 
    padding: 20px 32px !important; 
    display: grid !important; 
    grid-template-columns: 60px 1fr 2fr 1fr !important;
    align-items: center !important; 
    gap: 12px !important; 
    margin-bottom: 14px !important;
    transition: transform .18s, background .18s !important;
    box-shadow: 0 2px 8px rgba(32,44,96,.06) !important;
}
.lr:hover { background:#C8D8F0 !important; transform:translateY(-2px) !important; }
</style>
    """, unsafe_allow_html=True)

    # ── SCORE AREA / LOADING CONTAINER ──
    st.markdown(f"""
<div id="cf-score-section" class="score-full-width">
<div style="width: min(900px, 90vw); margin: 0 auto; text-align: center; display: flex; flex-direction: column; align-items: center;">
<p style="color:#B3CE1F; font-size:13px; font-weight:700; letter-spacing:3px; text-transform:uppercase; margin-bottom:40px;">Mencari lagu untukmu...</p>
<div style="width:100%; max-width:560px;">
<div style="width:100%; height:14px; background:rgba(255,255,255,.15); border-radius:9999px; overflow:hidden;">
<div id="score-bar"></div>
</div>
</div>
<p style="color: rgba(255,255,255,.4); font-size:13px; font-weight:600; margin-top:16px; letter-spacing:1px;">Menganalisis kalimat curhatan...</p>
</div>
</div>
""", unsafe_allow_html=True)

    # ── GENERATE DYNAMIC STRINGS ──
    cards_2_5_html = ""
    for i, s in enumerate(songs[1:5]):
        yt = s.get("youtube_url", s.get("url", "#"))
        cards_2_5_html += f'<div class="cx"><div class="c-rk">{s.get("rank", i+2)}</div><div class="c-artist">{s.get("artist","")}</div><div class="c-title">{s.get("title","")}</div><a class="c-yt" href="{yt}" target="_blank">▶&nbsp;See on YouTube&nbsp</a></div>'

    rows_6_10_html = ""
    for s in songs[5:]:
        yt = s.get("youtube_url", s.get("url", "#"))
        rows_6_10_html += f'<div class="lr"><div class="lr-rk">{s.get("rank","")}</div><div class="lr-a">{s.get("artist","")}</div><div class="lr-t">{s.get("title","")}</div><a class="lr-yt" href="{yt}" target="_blank">▶&nbsp;See on YouTube&nbsp</a></div>'

    # ── CURHAT PICKS RESULT AREA ──
    top = songs[0]
    yt1 = top.get("youtube_url", top.get("url", "#"))
    
    st.markdown(f"""
<div id="cf-picks-section" class="picks-full-width">
  <div style="width: min(900px, 90vw); margin: 0 auto;">
    <h3 class="res-title">Your Curhat Picks!</h3>
    <div style="display:flex; justify-content:center; margin-bottom:14px;">
      <div class="c1">
        <div class="c-rk">1</div>
        <div class="c-artist">{top.get('artist','')}</div>
        <div class="c-title">{top.get('title','')}</div>
        <a class="c-yt" href="{yt1}" target="_blank">▶&nbsp;See on YouTube&nbsp;</a>
      </div>
    </div>
    <div class="cx-grid-container">
      {cards_2_5_html}
    </div>
  </div>
  <div style="width: min(1040px, 94vw); margin: 0 auto; margin-top: 35px;">
    {rows_6_10_html}
  </div>
</div>
""", unsafe_allow_html=True)

# ── AUTOMATIC SMOOTH SCROLL ASSIST ──
    components.html("""
<script>
(function() {
    var doc = window.parent.document;
    setTimeout(function() {
        var scoreEl = doc.getElementById('cf-score-section');
        // 'center' akan memposisikan loading tepat di tengah layar
        if (scoreEl) scoreEl.scrollIntoView({ behavior: 'smooth', block: 'center' });
    }, 80);
    setTimeout(function() {
        var picksEl = doc.getElementById('cf-picks-section');
        if (picksEl) picksEl.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }, 2200); // Sedikit diperlama agar loading terlihat jelas di tengah
})();
</script>
""", height=0)

# ── Feedback ──
    st.markdown("""
    <style>
    /* 1. Kotak Navy & Font Judul Diperbesar */
    .fb-section {
        background: #202C60 !important;
        border-radius: 20px !important;
        padding: 40px 60px !important;
        margin: 40px auto 16px auto !important;
        max-width: 750px !important;
        text-align: center !important;
    }
    .fb-title {
        font-size: 38px !important;
        font-weight: 900 !important;
        color: #B3CE1F !important;
        margin: 0 !important;
    }
    .fb-thankyou {
        background: #202C60 !important;
        border-radius: 20px !important;
        padding: 30px 40px !important;
        margin: 40px auto 0 !important;
        max-width: 600px !important;
        text-align: center !important;
    }

    /* 2. Kapsul Opsi: Warna Biru Muda */
    .element-container:has(.fb-opt-marker) + .element-container button,
    [data-testid="stElementContainer"]:has(.fb-opt-marker) + [data-testid="stElementContainer"] button {
        background-color: #D6E1F5 !important;
        color: #202C60 !important;
        border-radius: 9999px !important;
        border: none !important;
        padding: 10px 0 !important;
        font-weight: 700 !important;
        font-size: 13px !important;
        width: 100% !important;
        box-shadow: none !important;
        transition: all 0.2s ease !important;
    }
    .element-container:has(.fb-opt-marker) + .element-container button:hover,
    [data-testid="stElementContainer"]:has(.fb-opt-marker) + [data-testid="stElementContainer"] button:hover {
        background-color: #202C60 !important;
        color: #F5F3DC !important;
    }

    /* 3. Kapsul Opsi AKTIF (Terpilih): Warna Navy Kuat */
    .element-container:has(.fb-opt-marker-selected) + .element-container button,
    [data-testid="stElementContainer"]:has(.fb-opt-marker-selected) + [data-testid="stElementContainer"] button {
        background-color: #202C60 !important;
        color: #F5F3DC !important;
        border-radius: 9999px !important;
        border: none !important;
        padding: 10px 0 !important;
        font-weight: 900 !important;
        font-size: 13px !important;
        width: 100% !important;
        box-shadow: 0 4px 12px rgba(32,44,96,0.2) !important;
        transition: all 0.2s ease !important;
    }

    /* 4. Button Kirim Feedback: Warna Navy */
    .element-container:has(.fb-kirim-marker) + .element-container button,
    [data-testid="stElementContainer"]:has(.fb-kirim-marker) + [data-testid="stElementContainer"] button {
        background-color: #202C60 !important;
        color: #B3CE1F !important;
        font-weight: 1000 !important;
        font-size: 16px !important;
        border-radius: 9999px !important;
        padding: 12px 36px !important;
        border: none !important;
        width: 100% !important;
        box-shadow: none !important;
        transition: all 0.2s ease !important;
    }
    .element-container:has(.fb-kirim-marker) + .element-container button:hover,
    [data-testid="stElementContainer"]:has(.fb-kirim-marker) + [data-testid="stElementContainer"] button:hover {
        background-color: #162248 !important;
    }

    /* 5. Button Coba Curhat Lagi: Warna Hijau & Font Besar */
    .element-container:has(.fb-coba-marker) + .element-container button,
    [data-testid="stElementContainer"]:has(.fb-coba-marker) + [data-testid="stElementContainer"] button {
        background-color: #B3CE1F !important;
        color: #202C60 !important;
        font-weight: 1000 !important;
        font-size: 18px !important;
        border-radius: 9999px !important;
        padding: 14px 36px !important;
        border: none !important;
        width: 100% !important;
        box-shadow: none !important;
        transition: all 0.2s ease !important;
    }
    .element-container:has(.fb-coba-marker) + .element-container button:hover,
    [data-testid="stElementContainer"]:has(.fb-coba-marker) + [data-testid="stElementContainer"] button:hover {
        background-color: #9BB819 !important;
    }
    </style>
    """, unsafe_allow_html=True)

    if st.session_state.fb_sent:
        st.markdown("""
        <div class="fb-thankyou">
          <h3 style="color:#B3CE1F;margin-top:12px;font-weight:900;">Makasih banyak!</h3>
          <p style="color:#D6E1F5;font-weight:600;">Terimakasih atas masukanmu untuk curhat.FM</p>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown("""
        <div class="fb-section">
          <div class="fb-title">Lagunya 'kamu banget' nggak?</div>
        </div>
        """, unsafe_allow_html=True)

        opts = ["Gak Nyambung", "Kurang Pas", "Biasa Aja", "Cocok Nih", "Relate Banget!"]
        
        _, col_opts, _ = st.columns([0.5, 5, 0.5])
        with col_opts:
            chip_cols = st.columns(len(opts))
            for i, opt in enumerate(opts):
                with chip_cols[i]:
                    if st.session_state.feedback == opt:
                        st.markdown('<div class="fb-opt-marker-selected"></div>', unsafe_allow_html=True)
                    else:
                        st.markdown('<div class="fb-opt-marker"></div>', unsafe_allow_html=True)
                        
                    if st.button(opt, key=f"fb_{i}", use_container_width=True):
                        st.session_state.feedback = opt
                        st.rerun()

        if st.session_state.feedback:
            st.markdown(
                f"<p style='text-align:center;color:#202C60;font-weight:800;margin:20px 0 10px;font-size:17px;'>"
                f"Kamu pilih: <span style='color:#B3CE1F;'>{st.session_state.feedback}</span> ✓</p>",
                unsafe_allow_html=True,
            )
            
            _, c_send, _ = st.columns([2, 1, 2])
            with c_send:
                st.markdown('<div class="fb-kirim-marker"></div>', unsafe_allow_html=True)
                if st.button("Kirim Feedback", key="btn_send", use_container_width=True):
                    update_feedback(st.session_state.doc_id, st.session_state.feedback)
                    st.session_state.fb_sent = True
                    st.rerun()

    # Tombol Coba Lagi
    st.markdown("<br>", unsafe_allow_html=True)
    _, c_reset, _ = st.columns([2, 1, 2])
    with c_reset:
        st.markdown('<div class="fb-coba-marker"></div>', unsafe_allow_html=True)
        if st.button("Coba Curhat Lagi...", key="btn_reset", use_container_width=True):
            for k in ["songs", "match_score", "feedback", "fb_sent"]:
                st.session_state[k] = [] if k == "songs" else (0 if k == "match_score" else (False if k == "fb_sent" else None))
            st.session_state["clear_input"] = True
            st.rerun()

    import streamlit.components.v1 as components
    if not st.session_state.songs:
        components.html("""
        <script>
        setTimeout(function() {
            var el = window.parent.document.getElementById('feature');
            if (el) el.scrollIntoView({ behavior: 'smooth', block: 'start' });
        }, 150);
        </script>
        """, height=0)

# ── Footer ──
st.markdown("""
<div class="footer-container">
    <div class="footer-inner">
        <div class="footer-top-row">
            <a class="footer-brand" href="#hero-top">
                {LOGO_FOOTER}
                <span class="footer-logo-text">curhat.FM</span>
            </a>
            <div class="footer-links">
                <a href="#hero-top">Home</a>
                <a href="#feature">Mulai Curhat</a>
            </div>
        </div>
        <div class="footer-mid-row">
            <p class="footer-tagline">Mengubah cerita menjadi melodi</p>
        </div>
        <div class="footer-divider"></div>
        <div class="footer-bottom-row">
            <p class="footer-copyright">© 2026 curhat.FM. All Rights Reserved.</p>
        </div>
    </div>
</div>
""".replace("{LOGO_FOOTER}", img_html), unsafe_allow_html=True)