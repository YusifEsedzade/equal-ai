"""Kenar cubugu: defter kapagi gorunumu (sag kenarda spiral), logo, kullanici karti,
kendi menumuz (aktif sayfa renkli), ayarlar ve cikis."""
import streamlit as st

from core import a11y, avatar, db, ui
from core.i18n import LANGS, t

CSS = """<style>
section[data-testid="stSidebar"] { background: #FAFBFD !important; border-right: 1px solid #E6E9F2 !important; }
[data-testid="stSidebarUserContent"] { padding-top: .2rem; }
.eq-sb-brand { display:flex; align-items:center; gap:10px; margin: 0 0 16px; }
.eq-sb-brand .logo { width:38px; height:38px; border-radius:10px; display:inline-flex; align-items:center;
  justify-content:center; font-size:1.25rem; background: var(--eq-a); }
.eq-sb-brand b { font-family:'Rubik','Trebuchet MS',sans-serif; font-size:1.2rem; font-weight:700;
  color:#111827; display:block; line-height:1.15; }
.eq-sb-brand small { color:#4B5563; font-size:.84rem; }
.st-key-sb_user, .st-key-sb_settings { background:#fff; border:1px solid #E6E9F2; border-radius:12px;
  padding:12px 12px 8px; }
.eq-sb-me { display:flex; gap:10px; align-items:center; }
.eq-sb-me b { color:#111827; font-weight:600; }
.eq-sb-chip { display:inline-block; font-size:.8rem; padding:0 7px; border-radius:6px; margin-top:2px;
  color: var(--eq-a); background: color-mix(in srgb, var(--eq-a) 10%, #fff); }
.eq-sb-xp { margin-top:10px; font-size:.84rem; color:#374151; }
.eq-sb-xp .bar { height:5px; border-radius:999px; background:#EEF0F5; overflow:hidden; margin-top:5px; }
.eq-sb-xp .bar div { height:100%; border-radius:999px; background: var(--eq-a); }
.eq-sb-stickers { margin-top:6px; font-size:.84rem; color:#4B5563; }
/* Bolum basliklari (Ogrenme, Erisim ve Guven...): vurgulu ve hafif animasyonlu */
.eq-sb-group { position:relative; display:flex; align-items:center; gap:8px; font-weight:700; font-size:.86rem;
  margin: 18px 0 4px 10px; color: var(--eq-a);
  background: linear-gradient(90deg, var(--eq-a) 0%, var(--eq-a) 40%, #7B93E0 50%, var(--eq-a) 60%, var(--eq-a) 100%);
  background-size: 250% 100%; -webkit-background-clip: text; background-clip: text; -webkit-text-fill-color: transparent;
  animation: eqShine 5s linear infinite; }
.eq-sb-group::before { content:""; width:16px; height:3px; border-radius:3px; background: var(--eq-a);
  flex: none; transform-origin:left; animation: eqGrow .8s cubic-bezier(.2,.7,.2,1) both; }
.eq-sb-group::after { content:""; flex:1; height:1px; background:#DCE2EE; margin-right:12px; }
@keyframes eqShine { from { background-position: 100% 0; } to { background-position: -150% 0; } }
@keyframes eqGrow { from { transform: scaleX(0); } to { transform: scaleX(1); } }
@media (prefers-reduced-motion: reduce) { .eq-sb-group, .eq-sb-group::before { animation:none; } }
[class*="st-key-sbn_"] a { border-radius:8px !important; padding:5px 10px !important;
  border-left: 3px solid transparent; }
[class*="st-key-sbn_"] a:hover { background:#F1F3F8; }
[class*="st-key-sbn_"] a p { font-size:.95rem !important; }
[class*="st-key-sbn_"] { margin-bottom:-12px; }
.st-key-sb_logout button { border-radius:8px !important; min-height:34px; font-size:.88rem !important;
  box-shadow:none !important; }
</style>"""


def render(user, pages, nav):
    """pages: st.navigation'a verilen liste veya {grup: [sayfalar]}; nav: secili sayfa."""
    groups = pages if isinstance(pages, dict) else {"": pages}
    flat = [p for ps in groups.values() for p in ps]
    active = next((i for i, p in enumerate(flat)
                   if p.url_path == nav.url_path and p.title == nav.title), None)
    with st.sidebar:
        st.markdown(CSS, unsafe_allow_html=True)
        if active is not None:
            st.markdown(f"""<style>.st-key-sbn_{active} a {{
background: color-mix(in srgb, var(--eq-a) 9%, #fff) !important; border-left-color: var(--eq-a) !important; }}
.st-key-sbn_{active} a * {{ color: var(--eq-a) !important; font-weight:600; }}</style>""", unsafe_allow_html=True)
        st.markdown(f'<div class="eq-sb-brand"><span class="logo"><span class="eq-ic" style="color:#fff;'
                    f'font-size:22px">school</span></span><div><b>EQUAL AI</b>'
                    f'<small>{ui.esc(t("Herkes için eşit eğitim fırsatı"))}</small></div></div>',
                    unsafe_allow_html=True)

        # ---- Kullanici karti
        if user:
            box = st.container(key="sb_user")
            extra = ""
            if user["role"] == "Öğrenci":
                lvl, cur, need, _left = ui.level_info(user["points"])
                pct = int(100 * cur / max(need, 1))
                n_badges = len(db.badges(user["points"]))
                stickers = t("{n} nişan", n=n_badges) if n_badges else ""
                extra = (f'<div class="eq-sb-xp">{ui.esc(t("Seviye {n}", n=lvl))} · {user["points"]} '
                         f'{ui.esc(t("EQUAL Puan"))}'
                         f'<div class="bar"><div style="width:{pct}%"></div></div></div>'
                         + (f'<div class="eq-sb-stickers">{stickers}</div>' if stickers else ""))
            box.markdown(f'<div class="eq-sb-me">{avatar.html(user, 50)}<div><b>{ui.esc(user["name"])}</b>'
                         f'<br><span class="eq-sb-chip">{ui.esc(t(user["role"]))}</span> '
                         f'<span class="eq-muted">@{ui.esc(user.get("username") or "")}</span></div></div>'
                         f'{extra}', unsafe_allow_html=True)
            if box.button(t("Çıkış yap"), key="sb_logout", width="stretch", icon=":material/logout:"):
                keep = st.session_state.get("ui_lang", "tr")
                keep_a11y = {k: bool(st.session_state.get(k)) for k in a11y.KEYS}
                st.session_state.clear()
                st.session_state["pending_lang"] = keep
                st.session_state["a11y_keep"] = keep_a11y
                st.rerun()

        # ---- Menu
        i = 0
        for label, ps in groups.items():
            if label:
                st.markdown(f'<div class="eq-sb-group">{ui.esc(label)}</div>', unsafe_allow_html=True)
            for p in ps:
                st.container(key=f"sbn_{i}").page_link(p)
                i += 1

        # ---- Ayarlar
        st.write("")
        settings = st.container(key="sb_settings")
        with settings:
            st.selectbox("Dil · Language", list(LANGS), format_func=LANGS.get, key="ui_lang")
            a11y.controls(user)
