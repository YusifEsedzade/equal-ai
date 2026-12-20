"""EQUAL AI - Eğitimde Fırsat Eşitliği Platformu (giriş noktası)."""
import streamlit as st
import streamlit.components.v1 as components

from core import a11y, db, sidebar, ui, worker
from core.i18n import ai_lang, rtl_css, t

st.set_page_config(page_title="EQUAL AI", page_icon="🎓", layout="wide")
db.init()
worker.start()  # Arastirma Kutusu arka plan iscisi (sunucu basina bir tane)


@st.cache_resource
def _setup_admin(username, password):
    db.ensure_admin(username, password)
    return True


# Yonetici bilgileri koda degil .streamlit/secrets.toml'a yazilir (GitHub'a gitmez)
try:
    if st.secrets.get("ADMIN_USERNAME") and st.secrets.get("ADMIN_PASSWORD"):
        _setup_admin(str(st.secrets["ADMIN_USERNAME"]), str(st.secrets["ADMIN_PASSWORD"]))
except Exception:
    pass

# Internetsiz pakette yazilan soru link ile gelir: ?ask=...&cid=...
if "ask" in st.query_params:
    st.session_state["pending_ask"] = {"q": st.query_params["ask"][:2000],
                                       "cid": st.query_params.get("cid", "")[:64]}
    st.query_params.clear()

# Dil secimi (giristen sonra profil diline gecis icin "pending_lang" kullanilir)
if "pending_lang" in st.session_state:
    st.session_state["ui_lang"] = st.session_state.pop("pending_lang")
st.session_state.setdefault("ui_lang", "tr")

user = db.get_user(st.session_state["uid"]) if "uid" in st.session_state else None
if "uid" in st.session_state and (user is None or user.get("active", 1) == 0):
    # silinmis veya engellenmis kullanici: oturum kapatilir
    st.session_state.pop("uid")
    user = None
if user and "pending_ask" in st.session_state:
    pa = st.session_state.pop("pending_ask")
    if pa["q"].strip():
        db.add_request(user["id"], pa["q"].strip(), "", "", ai_lang(),
                       client_id=pa["cid"] or None)
        st.toast(t("Çevrimdışı yazdığın soru alındı ve araştırılıyor."), icon=":material/travel_explore:")

home = st.Page("views/home.py", title=t("Ana Sayfa"), icon=":material/home:", default=True)
test = st.Page("views/test.py", title=t("Seviye Testi"), icon=":material/quiz:")
plan = st.Page("views/plan.py", title=t("Öğrenme Planım"), icon=":material/route:")
mentor = st.Page("views/mentor.py", title=t("AI Mentor"), icon=":material/smart_toy:")
access = st.Page("views/access.py", title=t("Engelsiz Erişim"), icon=":material/accessibility_new:")
teacher = st.Page("views/teacher.py", title=t("Öğretmen Paneli"), icon=":material/co_present:")
parent = st.Page("views/parent.py", title=t("Veli Paneli"), icon=":material/family_restroom:")
fair = st.Page("views/fair.py", title=t("Adil Yapay Zekâ"), icon=":material/balance:")
ask = st.Page("views/ask.py", title=t("Araştırma Kutusu"), icon=":material/travel_explore:")
classroom = st.Page("views/classroom.py", title=t("Sınıfım"), icon=":material/groups:")
equity = st.Page("views/equity.py", title=t("Eşitlik Göstergeleri"), icon=":material/monitoring:")
factcheck = st.Page("views/factcheck.py", title=t("Bu bilgi doğru mu?"), icon=":material/fact_check:")
three = st.Page("views/three.py", title=t("Bir kullanıcı – üç çözüm"), icon=":material/hub:")
kids = st.Page("views/kids.py", title=t("Oyun Köşesi"), icon=":material/toys:")
lab = st.Page("views/lab.py", title=t("Sanal Laboratuvar"), icon=":material/science:")
rewards_pg = st.Page("views/rewards.py", title=t("Ödüllerim"), icon=":material/redeem:")
profile = st.Page("views/profile.py", title=t("Profilim"), icon=":material/account_circle:")
materials = st.Page("views/materials.py", title=t("Ders Materyalleri"), icon=":material/menu_book:")

if user is None:
    pages = [home, fair]
elif user["role"] == "Admin":
    admin = st.Page("views/admin.py", title=t("Yönetim Paneli"), icon=":material/admin_panel_settings:", default=True)
    pages = {t("Yönetim"): [admin, equity, profile], t("Güven"): [fair]}
elif user["role"] == "Öğrenci" and user.get("stage") == "Okul öncesi":
    # Bagca: oyun kosesi ana sayfadir; okuma-yazma gerektiren testler yok
    kids = st.Page("views/kids.py", title=t("Oyun Köşesi"), icon=":material/toys:", default=True)
    pages = {t("Öğrenme"): [kids, rewards_pg, classroom, profile], t("Güven"): [fair]}
elif user["role"] == "Öğrenci":
    early = [kids] if user.get("stage") == "İlkokul" else []
    pages = {t("Öğrenme"): [home] + early + [classroom, materials, test, three, plan, mentor, lab, ask,
                                              rewards_pg, profile],
             t("Erişim ve Güven"): [access, factcheck, fair]}
elif user["role"] == "Öğretmen":
    pages = {t("Öğretmen"): [home, teacher, equity, materials, lab, ask, profile],
             t("Erişim ve Güven"): [access, factcheck, fair]}
else:
    pages = {t("Veli"): [home, parent, profile], t("Güven"): [factcheck, fair]}

try:  # Streamlit'in kendi menusu gizli: kenar cubugunda kendi menumuzu ciziyoruz
    nav = st.navigation(pages, position="hidden")
    custom_nav = True
except Exception:  # eski Streamlit surumleri: standart menu
    nav = st.navigation(pages)
    custom_nav = False

sidebar.render(user, pages if custom_nav else {}, nav)  # logo, kullanici karti, menu, ayarlar

# "Press Enter to apply / submit form" ipuclarini gizle
st.markdown("<style>div[data-testid='InputInstructions']{display:none !important;}</style>",
            unsafe_allow_html=True)
# Enter tusu bir sonraki alana gecer (formun son alaninda formu gonderir)
ENTER_NAV_JS = """<script>
const doc = window.parent.document;
if (!doc.__equalEnterNav) {
  doc.__equalEnterNav = true;
  doc.addEventListener("keydown", function (e) {
    const el = e.target;
    if (e.key !== "Enter" || e.shiftKey || !el || el.tagName !== "INPUT") return;
    if (el.getAttribute("role") === "combobox" && el.getAttribute("aria-expanded") === "true") return;
    const main = doc.querySelector("section.stMain") || doc.body;
    const fields = Array.from(main.querySelectorAll("input, textarea")).filter(f =>
      !f.disabled && f.type !== "hidden" && f.type !== "checkbox" && f.type !== "radio" &&
      f.type !== "file" && f.offsetParent !== null);
    const i = fields.indexOf(el);
    const form = el.closest("[data-testid='stForm']");
    const next = fields[i + 1];
    if (form && (!next || !form.contains(next))) return;  // formun son alani: gonder
    if (i >= 0 && next) { e.preventDefault(); e.stopPropagation(); next.focus(); }
    else if (i >= 0) { e.preventDefault(); el.blur(); }
  }, true);
}
</script>"""
if hasattr(st, "iframe"):
    st.iframe(ENTER_NAV_JS, height=1)
else:  # eski Streamlit surumleri
    components.html(ENTER_NAV_JS, height=0)

ui.apply_theme(ui.theme_for(user))  # role gore farkli renk temasi

# Sade, ciddi gorunum: sayfa/bolum basliklarinda ve sekme adlarinda emoji gosterilmez
if not getattr(st, "_eq_plain", False):
    _title, _header, _subheader, _tabs = st.title, st.header, st.subheader, st.tabs
    st.title = lambda body, *a, **k: _title(ui.plain(body), *a, **k)
    st.header = lambda body, *a, **k: _header(ui.plain(body), *a, **k)
    st.subheader = lambda body, *a, **k: _subheader(ui.plain(body), *a, **k)
    st.tabs = lambda labels, *a, **k: _tabs([ui.plain(x) or x for x in labels], *a, **k)
    st._eq_plain = True
rtl_css()
a11y.apply()  # buyuk yazi / yuksek kontrast / disleksi dostu yazi
nav.run()
