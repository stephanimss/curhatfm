# ================================================================
#  app.py — Curhat.fm | Streamlit Dashboard
#  Frontend : Stephani Maria Sianturi
#  Capstone Project Kelompok 28
# ================================================================
import streamlit as st
import streamlit.components.v1 as components
import time
import sys, os
import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(__file__))

# ── Konfigurasi path file ────────────────────────────────────────
DATASET_PATH   = "dataset_full.csv"
EMBEDDING_PATH = "hasil_lyricsEmbedding.npy"

# ════════════════════════════════════════════════════════════════
#  1. PAGE CONFIG
# ════════════════════════════════════════════════════════════════
st.set_page_config(
    page_title="Curhat.fm – Musik Sesuai Perasaanmu",
    page_icon="🎵",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ════════════════════════════════════════════════════════════════
#  2. LOAD MODEL
# ════════════════════════════════════════════════════════════════
@st.cache_resource(show_spinner=False)
def load_model_and_data():
    from recommender import load_assets
    model, df, embs = load_assets(
        dataset_path   = DATASET_PATH,
        embedding_path = EMBEDDING_PATH,
    )
    return model, df, embs


def get_recommendations(curhat_text: str) -> list[dict]:
    from recommender import recommend as _recommend
    model, df, embs = load_model_and_data()
    result_df = _recommend(curhat_text, model, df, embs, top_n=10)
    mood_map = {
        "positive": "🌟 Positif",
        "negative": "💔 Melankolis",
        "neutral" : "💭 Tenang",
    }
    songs = []
    for _, row in result_df.iterrows():
        raw_score = float(row["similarity_score"])
        pct_score = round(raw_score * 100, 1)
        yt_url = ""
        for col in ["url", "youtube_url", "link"]:
            if col in row and pd.notna(row.get(col, "")):
                yt_url = str(row[col]).strip()
                break
        if not yt_url:
            q = f"{row['artist']} {row['title']}".replace(" ", "+")
            yt_url = f"https://www.youtube.com/results?search_query={q}"
        mood_tag = mood_map.get(str(row.get("sentiment_label", "")).lower(), "")
        songs.append({
            "rank"       : int(row["rank"]),
            "artist"     : str(row["artist"]),
            "title"      : str(row["title"]),
            "score"      : pct_score,
            "mood_tag"   : mood_tag,
            "youtube_url": yt_url,
        })
    return songs


# ════════════════════════════════════════════════════════════════
#  3. SESSION STATE
# ════════════════════════════════════════════════════════════════
_defaults: dict = {
    "page"        : "home",
    "curhat_text" : "",
    "results"     : [],
    "feedback"    : None,
    "fb_sent"     : False,
}
for _k, _v in _defaults.items():
    if _k not in st.session_state:
        st.session_state[_k] = _v


# ════════════════════════════════════════════════════════════════
#  4. HELPER — JavaScript scroll
# ════════════════════════════════════════════════════════════════
def _scroll_to(element_id: str) -> None:
    components.html(
        f"""<script>
            const el = window.parent.document.getElementById('{element_id}');
            if (el) el.scrollIntoView({{behavior:'smooth', block:'start'}});
        </script>""",
        height=0,
    )


# ════════════════════════════════════════════════════════════════
#  5. CSS — PIXEL-PERFECT SESUAI DESAIN FIGMA
# ════════════════════════════════════════════════════════════════
def _css() -> None:
    st.markdown("""
<style>
/* ══════════════════════════════════════════════════════════
   FONT & RESET
══════════════════════════════════════════════════════════ */
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800;900&display=swap');

*, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }

html, body, [class*="css"], .stApp {
    font-family: 'Plus Jakarta Sans', sans-serif !important;
    background-color: #EDE8D5 !important;
}

/* ── Sembunyikan chrome Streamlit ── */
#MainMenu, footer, header,
[data-testid="stHeader"],
[data-testid="stToolbar"],
[data-testid="stDecoration"],
.stDeployButton { display: none !important; }

.block-container {
    padding: 0 !important;
    max-width: 100% !important;
}
section.main > div {
    max-width: 100% !important;
    padding: 0 !important;
}
[data-testid="column"] { padding: 0 !important; }
[data-testid="stHorizontalBlock"] { gap: 0 !important; }

/* ══════════════════════════════════════════════════════════
   DESIGN TOKENS
══════════════════════════════════════════════════════════ */
:root {
    --navy        : #202C60;
    --navy-dark   : #162248;
    --green       : #B3CE1F;
    --green-light : #C8E233;
    --cream       : #EDE8D5;
    --cream-card  : #F5F3DC;
    --blue-light  : #D6E1F5;
    --blue-card   : #C8D8F0;
    --white       : #FFFFFF;
    --text-soft   : #5C5F66;
    --shadow-sm   : 0 4px 14px rgba(32,44,96,.10);
    --shadow-md   : 0 10px 30px rgba(32,44,96,.12);
    --shadow-lg   : 0 16px 40px rgba(32,44,96,.15);
    --radius-sm   : 16px;
    --radius-md   : 20px;
    --radius-lg   : 28px;
    --radius-xl   : 36px;
}

/* ══════════════════════════════════════════════════════════
   NAVBAR — Background hijau lime, logo navy, CTA putih
══════════════════════════════════════════════════════════ */
.cf-nav {
    background      : var(--green);
    min-height      : 72px;
    padding         : 0 clamp(24px, 5vw, 60px);
    display         : flex;
    align-items     : center;
    justify-content : space-between;
    position        : sticky;
    top             : 0;
    z-index         : 999;
    box-shadow      : 0 4px 20px rgba(179,206,31,.30);
}

.cf-nav-logo {
    font-size      : 22px;
    font-weight    : 900;
    color          : var(--navy);
    letter-spacing : -.5px;
    display        : flex;
    align-items    : center;
    gap            : 10px;
    text-decoration: none;
}

.cf-nav-logo svg {
    width : 44px;
    height: 32px;
}

.cf-nav-links {
    display    : flex;
    align-items: center;
    gap        : 8px;
}

.cf-nav-links a {
    color          : var(--navy);
    font-weight    : 700;
    font-size      : 15px;
    text-decoration: none;
    padding        : 10px 18px;
    border-radius  : 999px;
    transition     : background .2s ease, opacity .2s ease;
}

.cf-nav-links a:hover {
    background: rgba(32,44,96,.08);
}

.cf-nav-cta {
    background     : var(--white) !important;
    color          : var(--navy) !important;
    padding        : 12px 26px !important;
    border-radius  : 999px !important;
    font-weight    : 900 !important;
    font-size      : 15px !important;
    text-decoration: none !important;
    box-shadow     : 0 4px 14px rgba(32,44,96,.15);
    transition     : transform .2s ease, box-shadow .2s ease !important;
    margin-left    : 8px;
}

.cf-nav-cta:hover {
    transform : translateY(-2px);
    box-shadow: 0 8px 20px rgba(32,44,96,.20);
}

/* ══════════════════════════════════════════════════════════
   HERO SECTION
══════════════════════════════════════════════════════════ */
.cf-hero {
    background  : var(--cream);
    padding     : 32px clamp(24px, 5vw, 64px) 48px;
    display     : grid;
    grid-template-columns: 1fr 1.1fr;
    gap         : 24px;
    align-items : stretch;
}

/* LEFT PANEL — card putih/biru muda */
.cf-hl {
    background   : #E8EFF8;
    border-radius: var(--radius-xl);
    padding      : 40px clamp(28px, 4vw, 52px);
    display      : flex;
    flex-direction: column;
    justify-content: flex-start;
    min-height   : 380px;
    position     : relative;
    overflow     : hidden;
}

.cf-hl-brand {
    font-size     : clamp(40px, 5.5vw, 56px);
    font-weight   : 900;
    color         : var(--navy);
    line-height   : 1.0;
    letter-spacing: -2px;
    margin-bottom : 8px;
}

.cf-hl-sub {
    font-size    : 14px;
    color        : var(--text-soft);
    font-weight  : 500;
    margin-bottom: 28px;
}

.cf-features {
    display              : grid;
    grid-template-columns: 1fr 1fr;
    gap                  : 14px;
    flex                 : 1;
}

.cf-feat {
    border-radius: var(--radius-md);
    padding      : 22px 20px;
    font-size    : 14px;
    font-weight  : 700;
    line-height  : 1.6;
    color        : var(--navy);
    position     : relative;
    overflow     : hidden;
    transition   : transform .2s ease;
}

.cf-feat:hover { transform: translateY(-3px); }

.cf-feat:nth-child(1) {
    background: var(--green);
}

.cf-feat:nth-child(2) {
    background: var(--navy);
    color     : var(--white);
}

.cf-feat-ic {
    font-size    : 28px;
    display      : block;
    margin-bottom: 10px;
}

/* RIGHT PANEL — card navy gelap */
.cf-hr {
    background   : var(--navy);
    border-radius: var(--radius-xl);
    padding      : 48px clamp(32px, 4vw, 56px);
    display      : flex;
    flex-direction: column;
    justify-content: center;
    min-height   : 380px;
    position     : relative;
    overflow     : hidden;
}

.cf-hr-deco {
    position      : absolute;
    right         : 28px;
    top           : 20px;
    font-size     : 100px;
    opacity       : .10;
    pointer-events: none;
    user-select   : none;
    line-height   : 1;
}

.cf-hr-hi {
    font-size     : clamp(52px, 7vw, 72px);
    font-weight   : 900;
    color         : var(--white);
    line-height   : 1.0;
    letter-spacing: -2.5px;
    margin-bottom : 12px;
}

.cf-hr-sub {
    font-size    : clamp(18px, 2.2vw, 22px);
    color        : rgba(255,255,255,.80);
    font-weight  : 600;
    line-height  : 1.6;
    margin-bottom: 36px;
    max-width    : 440px;
}

.cf-hr-btn {
    display        : inline-flex;
    align-items    : center;
    justify-content: center;
    width          : 100%;
    background     : var(--green);
    color          : var(--navy);
    font-size      : 18px;
    font-weight    : 900;
    text-decoration: none;
    padding        : 18px 32px;
    border-radius  : 999px;
    box-shadow     : 0 8px 24px rgba(179,206,31,.28);
    transition     : transform .2s ease, background .2s ease;
}

.cf-hr-btn:hover {
    background: var(--green-light);
    transform : translateY(-3px);
}

/* ══════════════════════════════════════════════════════════
   INPUT SECTION — SIMPLIFIED STACKED
══════════════════════════════════════════════════════════ */
.cf-inp-section {
    background: var(--green);
    padding: 72px clamp(24px, 8vw, 120px) 80px;
}

/* Card Navy */
.cf-inp-instr {
    background: var(--navy);
    border-radius: 24px; /* Bulat penuh */
    padding: 32px 40px;
    max-width: 800px;
    margin: 0 auto 16px auto; /* Margin bottom 16px membuat space antara Navy & Textarea */
    color: #fff;
    font-weight: 700;
    font-size: 16px;
    box-shadow: 0 4px 12px rgba(0,0,0,0.1);
}

/* Textarea agar seukuran kotak Navy */
div[data-testid="stTextArea"] {
    max-width: 800px !important;
    margin: 0 auto !important;
    background: transparent !important;
}

div[data-testid="stTextArea"] textarea {
    background: var(--blue-light) !important; /* Biru Muda */
    border-radius: 24px !important; /* Bulat penuh */
    border: 2px solid transparent !important;
    font-family: 'Plus Jakarta Sans', sans-serif !important;
    font-size: 15px !important;
    padding: 20px !important;
    min-height: 180px !important;
    resize: none !important;
    box-shadow: 0 10px 30px rgba(0,0,0,0.1) !important;
}

/* Karakter Counter Container */
.cf-char-container {
    max-width: 800px;
    margin: 0 auto;
    padding: 0 20px;
}
.cf-char {
    text-align : right;
    font-size  : 12px;
    color      : var(--navy);
    opacity    : 0.6;
    margin-top : 10px;
    font-weight: 600;
}

.cf-inp-title {
    font-size     : clamp(38px, 5.5vw, 56px);
    font-weight   : 900 !important;      /* Ini membuat Teks sangat TEBAL */
    color         : var(--navy);
    text-align    : center !important;   /* Ini membuat Teks RATA TENGAH */
    line-height   : 1.1;                 /* Sedikit diperlebar agar tidak menumpuk */
    letter-spacing: -2px;
    margin-bottom : 40px;
    display       : block;
}                          
                
/* ══════════════════════════════════════════════════════════
   BUTTONS BASE
══════════════════════════════════════════════════════════ */
div[data-testid="stButton"] > button {
    font-family  : 'Plus Jakarta Sans', sans-serif !important;
    font-weight  : 800 !important;
    border-radius: 999px !important;
    border       : none !important;
    transition   : all .22s ease !important;
    cursor       : pointer !important;
}

/* Submit Button */
.btn-submit div[data-testid="stButton"] > button {
    background : var(--navy) !important;
    color      : var(--white) !important;
    padding    : 18px 0 !important;
    font-size  : 18px !important;
    width      : 100% !important;
    box-shadow : 0 8px 24px rgba(0,0,0,.20) !important;
    letter-spacing: -.2px;
}

.btn-submit div[data-testid="stButton"] > button:hover {
    background: var(--navy-dark) !important;
    transform : translateY(-2px) !important;
    box-shadow: 0 14px 32px rgba(0,0,0,.25) !important;
}

/* ══════════════════════════════════════════════════════════
   LOADING SECTION
══════════════════════════════════════════════════════════ */
.cf-loading {
    background: var(--cream);
    min-height: 70vh;
    display: flex;
    flex-direction: column;
    justify-content: center; /* Vertikal center */
    align-items: center;     /* Horizontal center */
    padding: 48px 24px;
    width: 100%;
}

.cf-loading-content {
    display: flex;
    flex-direction: column;
    align-items: center; /* PENTING: Memaksa semua anak elemen ke tengah horizontal */
    text-align: center;
    width: 100%;
    max-width: 500px;
}
                                
.cf-loading-emoji {
    font-size: 72px;
    display: block;
    margin: 0 auto 24px auto; /* Margin auto akan memaksa emoji tetap di tengah */
    animation: ld-bop 1s ease-in-out infinite;
    text-align: center;
}

@keyframes ld-bop {
    0%,100%{ transform: translateY(0) scale(1); }
    50%    { transform: translateY(-14px) scale(1.08); }
}

.cf-loading-msg {
    font-size     : 22px;
    font-weight   : 800;
    color         : var(--navy);
    text-align    : center;
    letter-spacing: -.3px;
    margin-bottom : 32px;
    min-height    : 34px;
}

.stProgress { width: 100%; max-width: 500px; margin: 0 auto !important; }
.stProgress > div > div {
    background   : rgba(32,44,96,.10) !important;
    border-radius: 999px !important;
    height       : 14px !important;
    overflow     : hidden;
}
.stProgress > div > div > div > div {
    background   : linear-gradient(90deg, var(--green) 0%, #C9E238 100%) !important;
    border-radius: 999px !important;
    transition   : width .45s ease !important;
    box-shadow   : 0 0 10px rgba(179,206,31,.35);
}

/* ══════════════════════════════════════════════════════════
   RESULTS SECTION — background krem
══════════════════════════════════════════════════════════ */
.cf-res {
    background: var(--cream);
    padding   : 72px clamp(24px, 5vw, 64px) 80px;
    position  : relative;
    overflow  : hidden;
}

.cf-res-title {
    font-size     : clamp(36px, 5vw, 52px);
    font-weight   : 900;
    color         : var(--navy);
    text-align    : center;
    letter-spacing: -2px;
    line-height   : 1;
    margin-bottom : 48px;
}

/* ── Card #1 — Hijau besar di tengah ── */
.c1 {
    background   : var(--green);
    border-radius: var(--radius-xl);
    padding      : 36px 28px 32px;
    text-align   : center;
    width        : 220px;
    margin       : 0 auto 32px;
    position     : relative;
    overflow     : hidden;
    box-shadow   : 0 16px 40px rgba(179,206,31,.30);
    transition   : transform .2s ease;
}

.c1:hover { transform: translateY(-4px); }

/* ── Card #2-5 — Hijau medium ── */
.cx {
    background   : var(--green);
    border-radius: var(--radius-lg);
    padding      : 24px 18px 22px;
    text-align   : center;
    display      : flex;
    flex-direction: column;
    align-items  : center;
    min-height   : 200px;
    justify-content: space-between;
    margin       : 0 6px;
    box-shadow   : 0 8px 24px rgba(179,206,31,.22);
    transition   : transform .2s ease;
}

.cx:hover { transform: translateY(-4px); }

/* Ranking Circle — putih */
.c-rk {
    width         : 38px;
    height        : 38px;
    background    : var(--white);
    color         : var(--navy);
    border-radius : 50%;
    display       : flex;
    align-items   : center;
    justify-content: center;
    font-weight   : 900;
    font-size     : 16px;
    margin        : 0 auto 12px;
    flex-shrink   : 0;
    box-shadow    : 0 4px 10px rgba(0,0,0,.12);
}

.c1 .c-rk {
    width   : 46px;
    height  : 46px;
    font-size: 20px;
}

/* Artist & Title */
.c-artist {
    font-weight  : 800;
    color        : var(--navy);
    font-size    : 15px;
    line-height  : 1.3;
    margin-bottom: 4px;
}

.c-title {
    color        : var(--navy);
    font-size    : 13px;
    font-weight  : 500;
    opacity      : .80;
    line-height  : 1.4;
    margin-bottom: 14px;
}

.c-tag {
    font-size    : 10px;
    color        : var(--navy-dark);
    font-weight  : 700;
    opacity      : .65;
    margin-bottom: 12px;
}

/* YouTube Button */
.c-yt {
    display        : inline-flex;
    align-items    : center;
    justify-content: center;
    gap            : 5px;
    width          : 100%;
    background     : var(--navy);
    color          : var(--white) !important;
    text-decoration: none;
    font-size      : 12px;
    font-weight    : 800;
    padding        : 10px 16px;
    border-radius  : 999px;
    margin-top     : auto;
    transition     : transform .2s ease, background .2s ease;
}

.c-yt:hover {
    background: var(--navy-dark);
    transform : translateY(-2px);
}

/* ── List rows #6-10 — biru muda ── */
.lr {
    background   : var(--blue-light);
    border-radius: 999px;
    padding      : 18px 28px;
    display      : grid;
    grid-template-columns: 60px 1fr 2fr 1fr;
    align-items  : center;
    gap          : 12px;
    margin-bottom: 12px;
    transition   : transform .18s ease, background .18s ease;
    box-shadow   : 0 2px 8px rgba(32,44,96,.06);
}

.lr:hover {
    background: #C8D8F0;
    transform : translateY(-2px);
}

.lr-rk {
    font-weight: 900;
    color      : var(--navy);
    font-size  : 16px;
    text-align : center;
}

.lr-a {
    font-weight: 800;
    color      : var(--navy);
    font-size  : 15px;
}

.lr-t {
    color      : var(--navy);
    font-size  : 14px;
    font-weight: 500;
    opacity    : .80;
}

.lr-yt {
    color          : var(--navy);
    text-decoration: none;
    font-size      : 13px;
    font-weight    : 800;
    text-align     : right;
    display        : flex;
    align-items    : center;
    justify-content: flex-end;
    gap            : 5px;
    transition     : opacity .18s ease;
}

.lr-yt:hover { opacity: .65; }

/* ══════════════════════════════════════════════════════════
   FEEDBACK SECTION — CLEAN & ALIGNED
══════════════════════════════════════════════════════════ */
.cf-fb {
    background: var(--navy);
    padding: 72px clamp(24px, 5vw, 64px) 80px;
    position: relative;
    overflow: hidden;
}

.cf-fb-title {
    font-size: clamp(28px, 4vw, 40px);
    font-weight: 900;
    color: var(--green);
    text-align: center;
    margin-bottom: 40px;
}

.cf-fb-card {
    background: var(--blue-light);
    border-radius: 30px;
    padding: 40px;
    max-width: 800px;
    margin: 0 auto;
}

/* Wrapper tunggal untuk tombol */
.cf-fb-chips-container {
    display: flex;
    flex-wrap: wrap;
    justify-content: center;
    gap: 12px;
    margin-bottom: 30px;
}

/* Memastikan tombol Streamlit mengikuti tata letak Flex */
.cf-fb-chips-container div[data-testid="stButton"] {
    display: inline-block !important;
    flex: 0 0 auto;
}

/* Styling tombol feedback */
.cf-fb-chips-container div[data-testid="stButton"] > button {
    background: var(--navy) !important;
    color: var(--white) !important;
    border-radius: 16px !important;
    border: none !important;
    padding: 12px 20px !important;
    font-weight: 700 !important;
    height: auto !important;
    transition: all 0.2s ease !important;
}

/* Style saat tombol dipilih (sel) */
.cf-fb-chips-container div[data-testid="stButton"] > button:active,
.cf-fb-chips-container div[data-testid="stButton"] > button:focus {
    background: var(--green) !important;
    color: var(--navy) !important;
}

/* ══════════════════════════════════════════════════════════
   CTA SECTION — tombol "Coba Curhat Lagi"
══════════════════════════════════════════════════════════ */
.cf-cta {
    background: var(--cream);
    padding   : 56px 24px 64px;
    text-align: center;
}

.btn-reset div[data-testid="stButton"] > button {
    background : var(--green) !important;
    color      : var(--navy) !important;
    padding    : 18px 40px !important;
    font-size  : 17px !important;
    font-weight: 900 !important;
    width      : 100% !important;
    box-shadow : 0 8px 22px rgba(179,206,31,.28) !important;
}

.btn-reset div[data-testid="stButton"] > button:hover {
    background: var(--green-light) !important;
    transform : translateY(-2px) !important;
    box-shadow: 0 14px 30px rgba(179,206,31,.34) !important;
}

/* ══════════════════════════════════════════════════════════
   FOOTER — background hijau lime, rounded top corners
══════════════════════════════════════════════════════════ */
.cf-footer {
    background   : var(--green);
    padding      : 48px clamp(24px, 5vw, 64px) 28px;
    border-radius: 60px 60px 0 0;
    margin-top   : 0;
}

.cf-ft-container {
    display              : grid;
    grid-template-columns: 1fr auto 1fr;
    align-items          : center;
    max-width            : 1100px;
    margin               : 0 auto 32px;
    gap                  : 24px;
}

.cf-ft-left {
    display       : flex;
    flex-direction: column;
    gap           : 6px;
}

.cf-ft-logo {
    font-size     : 22px;
    font-weight   : 900;
    color         : var(--navy);
    letter-spacing: -.5px;
    display       : flex;
    align-items   : center;
    gap           : 10px;
}

.cf-ft-logo svg {
    width : 40px;
    height: 28px;
}

.cf-ft-tagline {
    font-size  : 13px;
    font-weight: 500;
    color      : var(--navy);
    opacity    : .70;
    margin-top : 4px;
}

.cf-ft-mid {
    display       : flex;
    flex-direction: row;
    align-items   : center;
    gap           : 28px;
}

.cf-ft-mid a {
    color          : var(--navy);
    font-size      : 15px;
    font-weight    : 700;
    text-decoration: none;
    transition     : opacity .2s ease;
}

.cf-ft-mid a:hover { opacity: .65; }

.cf-ft-right {
    display        : flex;
    justify-content: flex-end;
    align-items    : center;
}

.cf-ft-copy {
    text-align : left;
    color      : var(--navy);
    opacity    : .65;
    font-size  : 12px;
    font-weight: 600;
    border-top : 1px solid rgba(32,44,96,.15);
    padding-top: 20px;
    max-width  : 1100px;
    margin     : 0 auto;
}

/* ══════════════════════════════════════════════════════════
   RESPONSIVE
══════════════════════════════════════════════════════════ */
@media (max-width: 900px) {
    .cf-nav {
        padding       : 14px 20px;
        flex-direction: row;
    }

    .cf-hero {
        grid-template-columns: 1fr;
        padding              : 20px 20px 36px;
        gap                  : 16px;
    }

    .cf-hl, .cf-hr {
        min-height   : auto;
        padding      : 32px 24px;
        border-radius: var(--radius-lg);
    }

    .cf-hl-brand { font-size: 40px; }

    .cf-features { grid-template-columns: 1fr 1fr; }

    .cf-hr-hi  { font-size: 48px; }
    .cf-hr-sub { font-size: 16px; margin-bottom: 28px; }

    .cf-inp-section { padding: 56px 20px 64px; }
    .cf-inp-title   { font-size: 36px; }
    .cf-inp-card    { padding: 28px 20px 24px; border-radius: var(--radius-lg); }

    .cf-res { padding: 56px 20px 64px; }

    .c1  { width: 180px; }
    .cx  { margin: 0 4px; }

    .lr {
        grid-template-columns: 48px 1fr 1fr;
        border-radius        : 20px;
        padding              : 14px 18px;
    }
    .lr-t { display: none; }

    .cf-fb      { padding: 56px 20px 64px; }
    .cf-fb-card { padding: 28px 20px; border-radius: var(--radius-lg); }

    .fb-chip div[data-testid="stButton"] > button {
        min-height: 68px !important;
        font-size : 12px !important;
        padding   : 10px 6px !important;
    }

    .cf-ft-container {
        grid-template-columns: 1fr;
        text-align           : center;
    }
    .cf-ft-left  { align-items: center; }
    .cf-ft-logo  { justify-content: center; }
    .cf-ft-right { justify-content: center; }
    .cf-ft-mid   { justify-content: center; }
    .cf-ft-copy  { text-align: center; }
    .cf-footer   { border-radius: 40px 40px 0 0; }
}

@media (max-width: 520px) {
    .cf-nav-logo  { font-size: 18px; }
    .cf-nav-links a { font-size: 13px; padding: 8px 12px; }
    .cf-nav-cta   { padding: 10px 18px !important; font-size: 13px !important; }

    .cf-hl-brand  { font-size: 34px; }
    .cf-hr-hi     { font-size: 40px; }

    .cf-inp-title, .cf-res-title { font-size: 30px; }
    .cf-fb-title  { font-size: 26px; }

    .cf-features  { grid-template-columns: 1fr; }

    .c1 { width: 160px; }
    .cx { border-radius: var(--radius-md); }

    .lr {
        grid-template-columns: 40px 1fr 1fr;
        border-radius        : 16px;
        padding              : 12px 14px;
    }
}

/* ══════════════════════════════════════════════════════════
   SCROLLBAR
══════════════════════════════════════════════════════════ */
::-webkit-scrollbar       { width: 7px; }
::-webkit-scrollbar-track { background: var(--cream); }
::-webkit-scrollbar-thumb { background: var(--green); border-radius: 999px; }
::-webkit-scrollbar-thumb:hover { background: #9FBB18; }
</style>
""", unsafe_allow_html=True)


# ════════════════════════════════════════════════════════════════
#  6. RENDER FUNCTIONS
# ════════════════════════════════════════════════════════════════

# SVG wave logo — sesuai desain Figma
WAVE_SVG = """<svg viewBox="0 0 48 32" fill="none" xmlns="http://www.w3.org/2000/svg">
  <path d="M2 16 Q5 6 8 16 Q11 26 14 16 Q17 6 20 16 Q23 26 26 16 Q29 6 32 16 Q35 26 38 16 Q41 6 44 16 Q46 22 48 16"
        stroke="#202C60" stroke-width="3.5" stroke-linecap="round" fill="none"/>
  <circle cx="22" cy="26" r="2.5" fill="#202C60"/>
  <path d="M18 22 Q20 18 22 22" stroke="#202C60" stroke-width="1.5" fill="none" stroke-linecap="round"/>
</svg>"""

WAVE_SVG_WHITE = """<svg viewBox="0 0 48 32" fill="none" xmlns="http://www.w3.org/2000/svg">
  <path d="M2 16 Q5 6 8 16 Q11 26 14 16 Q17 6 20 16 Q23 26 26 16 Q29 6 32 16 Q35 26 38 16 Q41 6 44 16 Q46 22 48 16"
        stroke="#B3CE1F" stroke-width="3.5" stroke-linecap="round" fill="none"/>
  <circle cx="22" cy="26" r="2.5" fill="#B3CE1F"/>
  <path d="M18 22 Q20 18 22 22" stroke="#B3CE1F" stroke-width="1.5" fill="none" stroke-linecap="round"/>
</svg>"""


def render_navbar() -> None:
    st.markdown(f"""
    <div class="cf-nav">
        <a class="cf-nav-logo" href="#">
            {WAVE_SVG}
            <span>Curhat.fm</span>
        </a>
        <nav class="cf-nav-links">
            <a href="#">Home</a>
            <a href="#">About Us</a>
            <a href="#cf-input-anchor" class="cf-nav-cta">Mulai Curhat!</a>
        </nav>
    </div>
    """, unsafe_allow_html=True)


def render_hero() -> None:
    st.markdown(f"""
    <div class="cf-hero">
        <!-- LEFT: Curhat.fm info card -->
        <div class="cf-hl">
            <div class="cf-hl-brand">Curhat.fm</div>
            <div class="cf-hl-sub">500+ lagu &nbsp;|&nbsp; Indonesia &amp; English</div>
            <div class="cf-features">
                <div class="cf-feat">
                    <span class="cf-feat-ic">🎵</span>
                    Pengen dengerin lagu sesuai curhat? Pilih Lagu-mu Hari Ini!
                </div>
                <div class="cf-feat">
                    <span class="cf-feat-ic">🎼</span>
                    Cari Tahu Lagu yang 'Kamu Banget'
                </div>
            </div>
        </div>
        <!-- RIGHT: Haii! navy card -->
        <div class="cf-hr">
            <span class="cf-hr-deco">🎵</span>
            <div class="cf-hr-hi">Haii!</div>
            <div class="cf-hr-sub">Wanna share your feelings now?</div>
            <a href="#cf-input-anchor" class="cf-hr-btn">Mulai Curhat!</a>
        </div>
    </div>
    <div id="cf-input-anchor" style="height:0;overflow:hidden;"></div>
    """, unsafe_allow_html=True)


def render_input() -> tuple[str, bool]:
    # 1. Gunakan triple quotes tanpa indentasi agar HTML tidak berantakan
    st.markdown("""
<div class="cf-inp-section" id="cf-input-anchor">
    <div class="cf-inp-title">Haloo<br>Gimana harinya?</div>
    <div class="cf-inp-instr">Tuliskan curhatanmu disini</div>
    <div class="cf-inp-area">
""", unsafe_allow_html=True)

    # 2. Text Area berada di antara pembuka dan penutup div cf-inp-area
    curhat = st.text_area(
        label            = " ",
        placeholder      = "Tuliskan ceritamu, perasaanmu, atau apa pun yang ada di pikiranmu...",
        value            = st.session_state.curhat_text,
        height           = 180,
        key              = "ta_curhat",
        label_visibility = "collapsed",
        max_chars        = 500,
    )

    # 3. Karakter counter
    n       = len(curhat)
    c_class = "ok" if n >= 20 else ("warn" if n >= 5 else "")
    hint    = " ✓ Cukup nih!" if n >= 20 else (" ← terus cerita ya..." if n >= 5 else "")
    st.markdown(
        f'<div class="cf-char-container"><div class="cf-char {c_class}">{n} / 500 karakter{hint}</div></div>',
        unsafe_allow_html=True,
    )
    
    # 4. Tutup div cf-inp-area
    st.markdown("</div>", unsafe_allow_html=True)

    # 5. Tombol Submit (di bawah card)
    st.markdown("<br><br>", unsafe_allow_html=True)
    _, col_btn, _ = st.columns([2, 1.2, 2])
    with col_btn:
        st.markdown('<div class="btn-submit">', unsafe_allow_html=True)
        clicked = st.button("Let's Tune In 🎵", key="btn_submit", use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)

    # 6. Tutup div cf-inp-section
    st.markdown("</div>", unsafe_allow_html=True)

    return curhat, clicked


def render_loading() -> None:
    steps = [
        ("🤔", "Bentar ya, kita dengerin dulu curhatanmu...", 18),
        ("🎧", "Nyari lagu yang paling relate...", 42),
        ("✨", "Ngitung similarity score...", 65),
        ("🎵", "Sortir 10 lagu terbaik...", 85),
        ("🚀", "Ini dia rekomendasinya!", 100),
    ]

    # Wrapper utuh agar semua di tengah
    st.markdown('<div class="cf-loading"><div class="cf-loading-content">', unsafe_allow_html=True)
    
    # Elemen kosong yang akan di-update oleh loop
    ph_emoji = st.empty()
    ph_msg   = st.empty()
    ph_bar   = st.progress(0)
    
    st.markdown('</div></div>', unsafe_allow_html=True)

    for emoji, msg, pct in steps:
        # Menggunakan st.markdown dengan div khusus agar tetap terpusat
        ph_emoji.markdown(f'<div class="cf-loading-emoji">{emoji}</div>', unsafe_allow_html=True)
        ph_msg.markdown(f'<div class="cf-loading-msg">{msg}</div>', unsafe_allow_html=True)
        ph_bar.progress(pct)
        time.sleep(0.8)

    # ── Panggil model ────────────────────────────────────────
    try:
        hasil = get_recommendations(st.session_state.curhat_text)
        if not hasil:
            raise ValueError("Rekomendasi kosong — cek dataset & embeddings.")
        st.session_state.results = hasil
        st.session_state.page    = "results"

    except Exception as err:
        st.error(f"😔 Waduh, sistem lagi error nih. `{err}`")
        if st.button("← Kembali ke Home"):
            st.session_state.page = "home"
        st.stop()

    st.rerun()


def render_results() -> None:
    songs = st.session_state.results

    st.markdown('<div id="cf-results-anchor"></div>', unsafe_allow_html=True)

    st.markdown("""
    <div class="cf-res">
        <div class="cf-res-title">Your Curhat Picks! 🎵</div>
    """, unsafe_allow_html=True)

    # ── Rank #1 ─────────────────────────────────────────────────
    top = songs[0]
    st.markdown(f"""
    <div style="display:flex;justify-content:center;margin-bottom:24px;">
        <div class="c1">
            <div class="c-rk">1</div>
            <div class="c-artist">{top['artist']}</div>
            <div class="c-title">{top['title']}</div>
            <a class="c-yt" href="{top['youtube_url']}" target="_blank">▶&nbsp;See on YouTube&nbsp;↗</a>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # ── Rank #2–5 ────────────────────────────────────────────────
    cols = st.columns([1,1,1,1], gap="small")
    for i, col in enumerate(cols):
        s = songs[i + 1] # Peringkat 2, 3, 4, 5
        with col:
            st.markdown(f"""
            <div class="cx">
                <div class="c-rk">{s['rank']}</div>
                <div class="c-artist">{s['artist']}</div>
                <div class="c-title">{s['title']}</div>
                <a class="c-yt" href="{s['youtube_url']}" target="_blank">▶&nbsp;See on YouTube&nbsp;↗</a>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Rank #6–10 list rows ─────────────────────────────────────
    for s in songs[5:]: # Peringkat 6 sampai 10
        st.markdown(f"""
        <div class="lr">
            <div class="lr-rk">{s['rank']}</div>
            <div class="lr-a">{s['artist']}</div>
            <div class="lr-t">{s['title']}</div>
            <a class="lr-yt" href="{s['youtube_url']}" target="_blank">▶&nbsp;See on YouTube&nbsp;↗</a>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("</div>", unsafe_allow_html=True)  # tutup .cf-res

def render_feedback() -> None:
    st.markdown('<div id="cf-feedback-anchor"></div>', unsafe_allow_html=True)
    
    st.markdown("""
    <div class="cf-fb">
        <div class="cf-fb-title">Lagunya 'kamu banget' nggak?</div>
        <div class="cf-fb-card">
            <div class="cf-fb-chips-container">
    """, unsafe_allow_html=True)

    opts = ["Gak Nyambung", "Kurang Pas", "Biasa Aja", "Cocok Nih", "Relate Banget!"]
    
    for i, lbl in enumerate(opts):
        # Tombol akan langsung berjajar karena berada di .cf-fb-chips-container
        if st.button(lbl, key=f"fb_{i}"):
            st.session_state.feedback = lbl
            st.rerun()

    st.markdown('</div>', unsafe_allow_html=True) # Tutup .cf-fb-chips-container

    if st.session_state.feedback:
        st.markdown(f'<div class="cf-fb-sel">Kamu pilih: <b>{st.session_state.feedback}</b> ✓</div>', unsafe_allow_html=True)
        _, col_send, _ = st.columns([2, 1.2, 2])
        with col_send:
            st.markdown('<div class="btn-kirim">', unsafe_allow_html=True)
            if st.button("Kirim", key="btn_fb_send", use_container_width=True):
                st.session_state.fb_sent = True
                st.rerun()
            st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("</div></div>", unsafe_allow_html=True)
    
def render_cta() -> None:
    st.markdown('<div class="cf-cta">', unsafe_allow_html=True)
    _, col_cta, _ = st.columns([1.5, 1.2, 1.5])
    with col_cta:
        st.markdown('<div class="btn-reset">', unsafe_allow_html=True)
        if st.button("Coba Curhat Lagi... 🔄", key="btn_reset", use_container_width=True):
            for k, v in _defaults.items():
                st.session_state[k] = v
            st.session_state["_scroll_input"] = True
            st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)


def render_footer() -> None:
    st.markdown(f"""
    <div class="cf-footer">
        <div class="cf-ft-container">
            <div class="cf-ft-left">
                <div class="cf-ft-logo">
                    {WAVE_SVG}
                    <span>Curhat.fm</span>
                </div>
                <div class="cf-ft-tagline">Mengubah cerita menjadi melodi</div>
            </div>
            <div class="cf-ft-mid">
                <a href="#">Home</a>
                <a href="#">About Us</a>
            </div>
            <div class="cf-ft-right">
            </div>
        </div>
        <div class="cf-ft-copy">
            © 2026 Curhatfm. All Rights Reserved.
        </div>
    </div>
    """, unsafe_allow_html=True)


# ════════════════════════════════════════════════════════════════
#  7. MAIN — State Machine
# ════════════════════════════════════════════════════════════════
def main() -> None:
    _css()

    page = st.session_state.page

    # ── HOME ─────────────────────────────────────────────────────
    if page == "home":
        render_navbar()
        render_hero()
        curhat, submitted = render_input()
        render_footer()

        if st.session_state.get("_scroll_input"):
            _scroll_to("cf-input-anchor")
            st.session_state["_scroll_input"] = False

        if submitted:
            text = curhat.strip()
            if len(text) < 10:
                st.session_state["_warn_short"] = True
                st.rerun()
            else:
                st.session_state.curhat_text = text
                st.session_state.page        = "loading"
                st.rerun()

    # ── LOADING ──────────────────────────────────────────────────
    elif page == "loading":
        render_navbar()
        render_hero()
        render_loading()
        render_footer()

    # ── RESULTS ──────────────────────────────────────────────────
    elif page == "results":
        render_navbar()
        render_results()
        render_feedback()
        render_cta()
        render_footer()

        if not st.session_state.get("_results_scrolled"):
            _scroll_to("cf-results-anchor")
            st.session_state["_results_scrolled"] = True


if __name__ == "__main__":
    main()