"""EQUAL AI - Erisilebilirlik modu: buyuk yazi, yuksek kontrast, disleksi dostu yazi tipi,
cevaplari otomatik sesli okuma. Ayarlar kenar cubugundan acilir; profildeki ihtiyaclara gore
(gorme destegi, okuma guclugu) ilk giriste otomatik onerilir."""
import json

import streamlit as st

from core import db
from core.i18n import t

KEYS = ("a11y_big", "a11y_contrast", "a11y_dys", "a11y_eye", "a11y_voice")

BIG_CSS = """
html { font-size: 20px !important; }
.stApp p, .stApp li, .stApp label, .stApp input, .stApp textarea,
[data-testid="stMarkdownContainer"] { font-size: 1.12rem !important; }
.stApp h1 { font-size: 2.4rem !important; } .stApp h2 { font-size: 1.9rem !important; }
.stApp h3 { font-size: 1.5rem !important; }
.stApp button { min-height: 3rem; }
"""

CONTRAST_CSS = """
.eq-sb-group { -webkit-text-fill-color:#000 !important; color:#000 !important; background:none !important; }
.stApp, section[data-testid="stSidebar"], .stMain { background: #fff !important; }
.stApp p, .stApp li, .stApp label, .stApp h1, .stApp h2, .stApp h3, .stApp h4,
.stApp td, .stApp th, .eq-muted, .eq-stat .l, .eq-stat .v,
[data-testid="stCaptionContainer"], [data-testid="stCaptionContainer"] * {
  color: #000 !important; opacity: 1 !important; }
.eq-hero, .eq-tile, .stApp .st-key-eq_ph { background: #000 !important; box-shadow: none !important; }
.eq-hero *, .eq-tile *, .stApp .st-key-eq_ph h1, .stApp .st-key-eq_ph h1 *,
.stApp .st-key-eq_ph [data-testid="stCaptionContainer"], .stApp .st-key-eq_ph [data-testid="stCaptionContainer"] * { color: #fff !important; }
.eq-hero.eq-hero-light { background:#fff !important; border:2px solid #000 !important; }
.eq-hero.eq-hero-light * { color:#000 !important; }
.stApp .st-key-role_stu button[kind="primary"], .stApp .st-key-role_tea button[kind="primary"],
.stApp .st-key-role_par button[kind="primary"] { background:#000 !important; }
.stApp .st-key-role_stu button[kind="primary"] *, .stApp .st-key-role_tea button[kind="primary"] *,
.stApp .st-key-role_par button[kind="primary"] * { color:#fff !important; }
.eq-card, .eq-stat, .eq-feature, .eq-mission, .eq-note, .eq-alert {
  background: #fff !important; border: 2px solid #000 !important; }
.stApp input, .stApp textarea, .stApp [data-baseweb="select"] > div {
  border: 2px solid #000 !important; color: #000 !important; }
.stApp button { border: 2px solid #000 !important; }
.stApp button[kind="primary"] { background: #000 !important; }
.stApp button[kind="primary"] * { color: #fff !important; }
.stApp a { color: #0000CC !important; text-decoration: underline !important; }
section[data-testid="stSidebar"] { border-right: 3px solid #000; }
.stApp *:focus-visible { outline: 4px solid #FFBF00 !important; outline-offset: 2px; }
"""

# Goz rahatligi: gece isigi gibi sicak ton, daha az parlaklik ve mavi isik, animasiyasiz
EYE_CSS = """
/* Goz rahatligi: giris sayfasinin renkleri (lacivert + beyaz/acik gri), sari ton YOK.
   Parlakligi ve keskin beyazi azaltir, animasyonlari kapatir. */
:root { --eq-paper:#EEF1F7 !important; --eq-line:#DCE2EE !important; }
.stApp, .stMain { background-color:#EEF1F7 !important; }
.stApp p, .stApp li, .stApp label, [data-testid="stMarkdownContainer"] { color:#2B3245; }
.eq-auth-art p, .eq-auth-art li, .eq-hero p, .eq-hero h1, .eq-hero h1 *, .eq-hero .eq-pill { color:#fff !important; }
.eq-hero { background:#1F3A93 !important; }
.eq-tile .t { color:#1B2236 !important; }
.eq-tile .d { color:#556079 !important; }
.eq-tile, .eq-card, .eq-stat, .eq-feature, .eq-note, .eq-mission, .eq-alert, .st-key-sb_user, .st-key-sb_settings,
.st-key-eq_login, .st-key-eq_auth_switch, .stMain div[data-testid="stVerticalBlockBorderWrapper"],
.stMain div[data-testid="stForm"], div[data-testid="stExpander"] details {
  background:#F7F9FC !important; border-color:#DCE2EE !important; box-shadow:none !important; }
.stApp input, .stApp textarea, .stApp [data-baseweb="select"] > div { background:#F4F6FA !important; }
section[data-testid="stSidebar"] { background:#E8ECF4 !important; }
.stApp *, .stApp *::before, .stApp *::after { animation:none !important; transition:none !important; }
"""

DYS_CSS = """
@import url('https://fonts.googleapis.com/css2?family=Lexend:wght@400;600;700&display=swap');
/* Yalniz metin ogeleri: ikon yazi tipine (Material Symbols) dokunulmaz */
.stApp p, .stApp li, .stApp label, .stApp h1, .stApp h2, .stApp h3, .stApp h4, .stApp h5,
.stApp input, .stApp textarea, .stApp td, .stApp th, .stApp a, .stApp summary p,
.stApp [data-testid="stMarkdownContainer"], .stApp [data-testid="stMetricValue"],
.stApp [data-testid="stMetricLabel"], .stApp [data-baseweb="select"] div,
.stApp [data-baseweb="tab"] p, .eq-hero, .eq-card, .eq-stat, .eq-tile, .eq-note, .eq-alert,
.eq-mission, .eq-feature, .eq-pill {
  font-family: 'Lexend', 'OpenDyslexic', 'Comic Sans MS', Verdana, sans-serif !important; }
.stApp p, .stApp li, .stApp label, .stApp textarea, [data-testid="stMarkdownContainer"] {
  letter-spacing: .04em !important; word-spacing: .14em !important; line-height: 1.8 !important; }
.stApp p { max-width: 75ch; }
"""


def controls(user):
    """Kenar cubugundaki ayarlar."""
    needs = (user or {}).get("needs") or []
    uid = (user or {}).get("id") or 0
    saved = None
    if user and user.get("a11y"):
        try:
            saved = json.loads(user["a11y"])
        except (TypeError, ValueError):
            saved = None
    if st.session_state.get("a11y_for", -1) != uid:
        # Oturum degisti (giris/cikis): once giris oncesi acilan ayarlar (or. goz rahatligi)
        before = {k: bool(st.session_state.get(k)) for k in KEYS}
        keep = st.session_state.pop("a11y_keep", None) or {}
        st.session_state["a11y_for"] = uid
        if saved is not None:  # kullanicinin kayitli ayarlari: kapatana kadar gecerli
            for k in KEYS:
                st.session_state[k] = bool(saved.get(k, False))
        else:                  # ilk kez: profildeki ihtiyaclara gore oneriler
            st.session_state["a11y_big"] = "Görme desteği" in needs
            st.session_state["a11y_contrast"] = "Görme desteği" in needs
            st.session_state["a11y_dys"] = "Okuma güçlüğü" in needs
            st.session_state["a11y_eye"] = False
            st.session_state["a11y_voice"] = "Görme desteği" in needs
        inherited = st.session_state.pop("a11y_inherited", None)
        if uid and before != inherited:  # giristen once ziyaretcinin kendi actigi ayarlar
            for k in KEYS:
                if before.get(k):
                    st.session_state[k] = True
        if not uid and keep:  # cikis yapildi: ayni cihazda ayarlar acik kalir, ama sonraki
            for k in KEYS:    # baska bir hesaba kaydedilmez (kendisi degistirmedikce)
                st.session_state[k] = bool(keep.get(k))
            st.session_state["a11y_inherited"] = {k: bool(keep.get(k)) for k in KEYS}
        st.session_state["a11y_logged"] = False
    with st.expander("♿ " + t("Erişilebilirlik"), expanded=any(st.session_state.get(k) for k in KEYS)):
        st.toggle("🔠 " + t("Büyük yazı"), key="a11y_big")
        st.toggle("◐ " + t("Yüksek kontrast"), key="a11y_contrast")
        st.toggle("🔤 " + t("Disleksi dostu yazı tipi"), key="a11y_dys")
        st.toggle("👁️ " + t("Göz rahatlığı (sıcak ton, az parlaklık)"), key="a11y_eye",
                  help=t("Mavi ışığı ve parlaklığı azaltır, animasyonları durdurur. Akşam ve uzun "
                         "süre okurken gözü yormaz."))
        if user and user["role"] == "Öğrenci":
            st.toggle("🔊 " + t("Mentor cevaplarını sesli oku"), key="a11y_voice")
        if user:  # degisiklik hesaba kaydedilir: baska cihazda / sonraki giriste de gecerli
            current = {k: bool(st.session_state.get(k)) for k in KEYS}
            if current != {k: bool((saved or {}).get(k, False)) for k in KEYS}:
                db.set_a11y(user["id"], current)
        if any(st.session_state.get(k) for k in KEYS[:4]) and user and \
                not st.session_state.get("a11y_logged"):
            db.log_usage(user["id"], "a11y")
            st.session_state["a11y_logged"] = True


def apply():
    css = ""
    if st.session_state.get("a11y_dys"):
        css += DYS_CSS  # @import en basta olmali
    if st.session_state.get("a11y_big"):
        css += BIG_CSS
    if st.session_state.get("a11y_eye") and not st.session_state.get("a11y_contrast"):
        css += EYE_CSS  # yuksek kontrast aciksa o oncelikli
    if st.session_state.get("a11y_contrast"):
        css += CONTRAST_CSS
    if css:
        st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)
