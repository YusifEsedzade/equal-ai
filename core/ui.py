"""EQUAL AI - Arayuz temalari ve bilesenler (4 farkli gorunum).

landing: giris yapilmamis | student: eglenceli, oyunlastirilmis | teacher: profesyonel |
parent: sicak ve sade | admin: notr
"""
import html as _html
from datetime import datetime, timedelta, timezone

import streamlit as st

# Tek tasarim dili (cocuk dostu, karton boya renkleri); her rolun kendi vurgu rengi var
# Butun roller giris sayfasiyla ayni renk karsitligini kullanir:
# koyu lacivert panel + beyaz yazi, beyaz kartlar, cok koyu metin.
_LOGIN = {"a": "#1F3A93", "b": "#3730A3", "soft": "#E8EDF8", "ink": "#0F1B47"}
THEMES = {name: dict(_LOGIN) for name in ("landing", "student", "teacher", "parent", "admin")}
CRAYONS = ["#7C3AED", "#EC4899", "#38BDF8", "#FFC53D", "#10B981", "#F97316"]

ROLE_THEME = {"Öğrenci": "student", "Öğretmen": "teacher", "Veli": "parent", "Admin": "admin"}

# Ogrenci seviyeleri (EQUAL puan esikleri)
LEVELS = [0, 50, 100, 200, 350, 500, 750, 1000, 1500]


def theme_for(user):
    return ROLE_THEME.get((user or {}).get("role"), "landing")


SQUIGGLE = ("url(\"data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='40' "
            "height='10' viewBox='0 0 40 10'%3E%3Cpath d='M0 5 Q5 0 10 5 T20 5 T30 5 T40 5' "
            "fill='none' stroke='%23FFC53D' stroke-width='3' stroke-linecap='round'/%3E%3C/svg%3E\")")


def apply_theme(name):
    st.session_state["eq_theme"] = name
    c = THEMES[name]
    st.markdown(f"""<style>
@import url('https://fonts.googleapis.com/css2?family=Rubik:wght@500;600;700&display=swap');
:root {{ --eq-a:{c['a']}; --eq-b:{c['b']}; --eq-soft:{c['soft']}; --eq-ink:{c['ink']};
  --eq-paper:#F8FAFC; --eq-line:#E6E9F2; }}
/* Yazilar butun sayfalarda biraz daha buyuk (16px -> 17px, ~%6) */
html {{ font-size: 17px; }}
.stMain {{ background-color: var(--eq-paper); }}
/* ---- Sayfa ust bandi (her sayfa): giris sayfasindaki lacivert panel gibi */
.st-key-eq_ph {{ background:#1F3A93; border-radius:16px; padding:22px 260px 20px 26px !important;
  position:relative; overflow:hidden; min-height:150px; margin-bottom:10px; justify-content:center;
  animation: eqIn .55s cubic-bezier(.2,.7,.2,1) both; }}
.st-key-eq_ph::before {{ content:""; position:absolute; inset:0; pointer-events:none;
  background-image: radial-gradient(rgba(255,255,255,.09) 1.2px, transparent 1.3px); background-size: 18px 18px;
  mask-image: linear-gradient(90deg, transparent 30%, #000 75%); -webkit-mask-image: linear-gradient(90deg, transparent 30%, #000 75%); }}
.st-key-eq_ph h1, .st-key-eq_ph h1 * {{ color:#fff !important; margin:0 !important; padding:0 !important; }}
.st-key-eq_ph [data-testid="stCaptionContainer"], .st-key-eq_ph [data-testid="stCaptionContainer"] * {{
  color: rgba(255,255,255,.88) !important; font-size: .98rem !important; max-width: 62ch; }}
.st-key-eq_ph [data-testid="stHeaderActionElements"] {{ display:none; }}
.eq-ph-art {{ position:absolute; right:14px; bottom:4px; z-index:0; line-height:0; }}
.st-key-eq_ph [data-testid="stElementContainer"]:has(.eq-ph-art) {{ position:absolute; inset:0; height:auto; pointer-events:none; }}
.eq-hero.has-art {{ padding-right: 260px; min-height: 150px; }}
.eq-hero-art {{ position:absolute; right:14px; bottom:4px; line-height:0; }}
.eq-hero::before {{ content:""; position:absolute; inset:0; pointer-events:none;
  background-image: radial-gradient(rgba(255,255,255,.09) 1.2px, transparent 1.3px); background-size: 18px 18px;
  mask-image: linear-gradient(90deg, transparent 35%, #000 80%); -webkit-mask-image: linear-gradient(90deg, transparent 35%, #000 80%); }}
.eq-hero > *:not(.eq-hero-art) {{ position: relative; }}
.eq-hero {{ animation: eqIn .55s cubic-bezier(.2,.7,.2,1) both; }}
.eq-hero.eq-hero-light {{ background:#fff !important; border:1px solid var(--eq-line); border-left:4px solid var(--eq-a); }}
.eq-hero-light::before {{ display:none; }}
.eq-hero.eq-hero-light h1, .eq-hero.eq-hero-light h1 * {{ color:#111827 !important; }}
.eq-hero.eq-hero-light p {{ color:#4B5563 !important; }}
.eq-hero.eq-hero-light .eq-pill {{ background:#E8EDF8 !important; color:#1F3A93 !important; }}
.eq-hero.eq-hero-light .eq-bar {{ background:#EEF0F5; }} .eq-hero.eq-hero-light .eq-bar div {{ background: var(--eq-a); }}
@media (max-width: 760px) {{ .st-key-eq_ph {{ padding-right:26px !important; }} .eq-ph-art, .eq-hero-art {{ display:none; }}
  .eq-hero.has-art {{ padding-right:24px; }} }}
@keyframes eqIn {{ from {{ opacity:0; transform: translateY(8px); }} to {{ opacity:1; transform:none; }} }}
/* Cizimlerdeki kucuk hareketler */
.eq-art .eq-float {{ animation: eqFloat 4.5s ease-in-out infinite; transform-box: fill-box; }}
.eq-art .eq-twinkle {{ animation: eqTwinkle 3s ease-in-out infinite; transform-box: fill-box; transform-origin:center; }}
.eq-art .eq-bub {{ animation: eqBub 2.6s ease-in infinite; transform-box: fill-box; }}
.eq-art .eq-blink {{ animation: eqBlink 5s infinite; transform-box: fill-box; transform-origin:center; }}
@keyframes eqFloat {{ 0%,100% {{ transform: translateY(0); }} 50% {{ transform: translateY(-5px); }} }}
@keyframes eqTwinkle {{ 0%,100% {{ opacity:.35; transform: scale(.8); }} 50% {{ opacity:1; transform: scale(1.1); }} }}
@keyframes eqBub {{ 0% {{ transform: translateY(0); opacity:0; }} 20% {{ opacity:1; }} 100% {{ transform: translateY(-44px); opacity:0; }} }}
@keyframes eqBlink {{ 0%,92%,100% {{ transform: scaleY(1); }} 95% {{ transform: scaleY(.15); }} }}
/* Irelileme cubuklari soldan dolar */
.eq-bar div {{ animation: eqFill 1.1s cubic-bezier(.2,.7,.2,1) both; transform-origin:left; }}
@keyframes eqFill {{ from {{ transform: scaleX(0); }} to {{ transform: scaleX(1); }} }}
/* Kartlar: uzerine gelince hafif yukselir, ikon kutusu dolar (kullanici hareketine cevap) */
.eq-tile, .eq-stat, .eq-mission {{ transition: transform .18s ease, box-shadow .18s ease, border-color .18s ease; }}
.eq-tile:hover, .eq-stat:hover {{ transform: translateY(-3px); box-shadow: 0 8px 22px rgba(31,58,147,.10);
  border-color: #C7D2F0; }}
.eq-tile .eq-ic-box {{ transition: background .18s ease, color .18s ease; }}
.eq-tile:hover .eq-ic-box {{ background: var(--eq-a); color:#fff; }}
.eq-stat .v {{ animation: eqIn .6s .15s cubic-bezier(.2,.7,.2,1) both; }}
.stMain button[kind="primary"], .stMain [data-testid="stFormSubmitButton"] button {{
  transition: transform .15s ease, box-shadow .15s ease; }}
.stMain button[kind="primary"]:hover {{ transform: translateY(-1px); box-shadow: 0 6px 16px rgba(31,58,147,.22); }}
.eq-badge {{ transition: transform .15s ease; }} .eq-badge:hover {{ transform: translateY(-2px); }}
@media (prefers-reduced-motion: reduce) {{ .eq-art *, .eq-hero, .st-key-eq_ph, .eq-bar div, .eq-stat .v
  {{ animation: none !important; }} .eq-tile, .eq-stat {{ transition:none; }} }}
/* ---- Onemli basliklar: hafif animasyon (alt cizgi soldan dolar) */
.stMain h4 {{ position: relative; padding-bottom: 6px; margin-bottom: .5rem; }}
.stMain h4::after {{ content:""; position:absolute; left:0; bottom:0; height:3px; width:44px;
  border-radius:3px; background: var(--eq-a); transform-origin:left;
  animation: eqLine .9s cubic-bezier(.2,.7,.2,1) both; }}
@keyframes eqLine {{ from {{ transform: scaleX(0); opacity:0; }} to {{ transform: scaleX(1); opacity:1; }} }}
.eq-mission b {{ position: relative; padding-left: 16px; }}
.eq-mission b::before {{ content:""; position:absolute; left:0; top:50%; width:8px; height:8px; margin-top:-4px;
  border-radius:50%; background: var(--eq-a); animation: eqPulse 2.4s ease-in-out infinite; }}
@keyframes eqPulse {{ 0%,100% {{ box-shadow: 0 0 0 0 rgba(31,58,147,.45); }}
  50% {{ box-shadow: 0 0 0 6px rgba(31,58,147,0); }} }}
@media (prefers-reduced-motion: reduce) {{ .stMain h4::after, .eq-mission b::before {{ animation:none; }} }}
.stMain .block-container {{ padding-top: 2.2rem; }}
.stMain h1, .stMain h2, .stMain h3, .eq-tile .t, .eq-stat .v, .eq-feature h4 {{
  font-family:'Rubik','Trebuchet MS',sans-serif !important; }}
.stMain h1 {{ color: #111827; font-weight: 700; }}
/* ---- Karsilama bandi: beyaz kart, ince vurgu */
.eq-hero {{ background:#1F3A93; color:#fff; border:none;
  border-radius: 14px; padding: 22px 24px; margin: 4px 0 18px; position: relative; overflow: hidden; }}
.eq-hero h1, .eq-hero h1 * {{ color: #fff !important; margin: 0; font-size: 1.7rem; line-height: 1.2; font-weight:700; }}
.eq-hero p {{ color: rgba(255,255,255,.92) !important; margin: 6px 0 0; font-size: 1rem; }}
.eq-tile .t {{ color: #111827 !important; }}
.eq-hero .eq-emoji {{ float: right; }}
.eq-hero .eq-ic-box {{ background: rgba(255,255,255,.14); color:#fff; }}
.eq-pill {{ display: inline-block; background: rgba(255,255,255,.14); color: #fff; border-radius: 6px;
  padding: 2px 9px; margin: 10px 6px 0 0; font-size: .88rem; }}
.eq-bar {{ height: 6px; background: #EEF0F5; border-radius: 999px; overflow: hidden; margin-top: 14px; }}
.eq-bar div {{ height: 100%; background: var(--eq-a); border-radius: 999px; }}
.eq-hero .eq-bar {{ background: rgba(255,255,255,.22); }}
.eq-hero .eq-bar div {{ background: #fff; }}
.eq-hero .eq-bar + p, .eq-hero p:last-child {{ font-size: .9rem; }}
.eq-ic {{ font-family: 'Material Symbols Rounded'; font-weight: normal; font-style: normal; line-height: 1;
  letter-spacing: normal; text-transform: none; white-space: nowrap; direction: ltr;
  -webkit-font-feature-settings: 'liga'; font-feature-settings: 'liga'; -webkit-font-smoothing: antialiased; }}
.eq-ic-box {{ width:40px; height:40px; border-radius:10px; display:inline-flex; align-items:center;
  justify-content:center; background: color-mix(in srgb, var(--eq-a) 10%, #fff); color: var(--eq-a);
  font-size: 22px; }}
/* ---- Kartlar */
.eq-card {{ background: #fff; border: 1px solid var(--eq-line); border-radius: 14px; padding: 16px 18px;
  height: 100%; min-height: 92px; }}
.eq-stat {{ background: #fff; border: 1px solid var(--eq-line); border-radius: 14px; padding: 14px 16px; }}
.eq-stat .v {{ font-size: 1.6rem; font-weight: 700; color: var(--eq-ink); }}
.eq-stat .l {{ color: #4B5563; font-size: .9rem; }}
.eq-stat .i {{ float: right; color: var(--eq-a); font-size: 22px; }}
.eq-mission {{ background: #fff; border: 1px solid var(--eq-line); border-left: 4px solid var(--eq-a);
  border-radius: 12px; padding: 14px 16px; }}
.eq-mission b {{ color: var(--eq-ink); }}
.eq-badge {{ display: inline-block; background: #fff; color: #374151; border: 1px solid var(--eq-line);
  border-radius: 999px; padding: 3px 10px; margin: 3px; font-size: .85rem; }}
.eq-tile {{ border-radius: 14px; padding: 16px; min-height: 130px; background:#fff;
  border:1px solid var(--eq-line); color:#111827; }}
.eq-tile .t {{ font-weight: 600; font-size: 1.02rem; margin-top: 10px; }}
.eq-tile .d {{ color:#4B5563; font-size: .93rem; }}
.eq-feature {{ border-radius: 14px; padding: 18px; background: #fff; height: 100%; border: 1px solid var(--eq-line); }}
.eq-feature h4 {{ margin: 6px 0; color: var(--eq-ink); }}
.eq-muted {{ color: #4B5563; font-size: .95rem; }}
.eq-alert {{ border-left: 4px solid #F59E0B; background: #FFFBEB; border-radius: 10px; padding: 8px 12px; margin: 6px 0; }}
.eq-note {{ border-left: 4px solid var(--eq-a); background: #fff; border-radius: 10px; padding: 8px 12px;
  margin: 6px 0; border-top: 1px solid var(--eq-line); border-right: 1px solid var(--eq-line);
  border-bottom: 1px solid var(--eq-line); }}
/* ---- Dugmeler ve diger ogeler */
.stMain button[kind] {{ border-radius: 10px !important; }}
.stMain button[kind="primary"], .stMain button[kind="primaryFormSubmit"] {{
  background: var(--eq-a) !important; border: 0 !important; color:#fff !important; }}
.stMain button[kind="primary"] *, .stMain button[kind="primaryFormSubmit"] * {{ color:#fff !important; }}
/* Pasif (henuz kullanilamayan) ana dugme: acik mavi zemin, okunur yazi */
.stMain button[kind="primary"]:disabled, .stMain button[kind="primaryFormSubmit"]:disabled {{
  background: #DCE4F7 !important; color:#5B6C9E !important; opacity:1 !important; cursor:not-allowed;
  transform:none !important; box-shadow:none !important; }}
.stMain button[kind="primary"]:disabled *, .stMain button[kind="primaryFormSubmit"]:disabled * {{ color:#5B6C9E !important; }}
.stMain button[kind="secondary"] {{ border-color:#D5DCEB !important; color:#1F2A44; }}
.stMain button[kind="secondary"]:hover {{ border-color: var(--eq-a) !important; color: var(--eq-a) !important; }}
[data-testid="stProgress"] div[role="progressbar"] > div > div {{ background-color: var(--eq-a) !important; }}
.stMain [data-baseweb="tab-highlight"] {{ background: var(--eq-a) !important; }}
section[data-testid="stSidebar"] {{ background: #FAFBFD; border-right: 1px solid var(--eq-line); }}
div[data-testid="stPageLink"] a {{ border-radius: 8px; }}
div[data-testid="stExpander"] details {{ border-radius: 12px; background: #fff; }}
.stMain div[data-testid="stVerticalBlockBorderWrapper"], .stMain div[data-testid="stForm"] {{
  background: #fff; border-radius: 12px; }}
div[data-testid="stMetricValue"] {{ color: var(--eq-ink); }}
</style>""", unsafe_allow_html=True)


def esc(x):
    return _html.escape(str(x if x is not None else ""))


import re as _re

ICONS = {"📝": "quiz", "🗺️": "route", "🤖": "smart_toy", "📖": "menu_book", "👥": "groups",
         "🏫": "school", "🧑‍🎓": "person", "📊": "bar_chart", "🗒️": "edit_note", "⭐": "star",
         "🔥": "local_fire_department", "🏆": "emoji_events", "🎁": "redeem", "⚖️": "balance",
         "📄": "description", "📏": "straighten", "🎯": "target", "📈": "trending_up",
         "🤝": "handshake", "🌍": "accessibility_new", "🧩": "extension", "📶": "signal_cellular_alt",
         "🚀": "hub", "🏡": "home", "🎓": "school", "👩‍🏫": "co_present", "📖️": "menu_book",
         "🧪": "science", "🔎": "fact_check", "📚": "library_books", "🎟️": "confirmation_number"}
_EMOJI = _re.compile("[\U0001F000-\U0001FAFF\u2600-\u27BF\u2B00-\u2BFF\uFE0F\u200D\u2190-\u21FF]+")


def plain(text):
    """Metindeki emojileri kaldirir (sade, ciddi gorunum icin)."""
    return _EMOJI.sub("", str(text or "")).strip()


def icon(emoji_or_name, box=False):
    name = ICONS.get(emoji_or_name, emoji_or_name if _re.fullmatch(r"[a-z_]+", emoji_or_name or "") else "")
    if not name:
        return esc(emoji_or_name)
    span = f'<span class="eq-ic">{name}</span>'
    return f'<span class="eq-ic-box">{span}</span>' if box else span


def hero(title, subtitle="", emoji="", pills=(), extra="", art_key="", light=False):
    """Karsilama bandi. art_key verilirse sagda platform renklerinde bir cizim gosterilir.
    light=True: ayni sayfada ikinci bir lacivert blok olmasin diye beyaz kart."""
    from core import art as _art
    title, subtitle = plain(title), plain(subtitle)
    pills = [plain(p) for p in pills if p and plain(p)]
    is_avatar = bool(emoji) and "<" in emoji
    pic = ""
    if is_avatar:
        pic = f'<span class="eq-emoji">{emoji}</span>'
    elif art_key and not light:
        pic = f'<div class="eq-hero-art">{_art.svg(art_key, 230, 133)}</div>'
    elif emoji:
        pic = f'<span class="eq-emoji">{icon(emoji, box=True)}</span>'
    pills_html = "".join(f'<span class="eq-pill">{esc(p)}</span>' for p in pills if p)
    cls = "eq-hero eq-hero-light" if light else "eq-hero"
    if pic.startswith('<div class="eq-hero-art"'):
        cls += " has-art"
    st.markdown(f'<div class="{cls}">{pic}'
                f'<h1>{esc(title)}</h1><p>{esc(subtitle)}</p>{pills_html}{extra}</div>',
                unsafe_allow_html=True)


def page_header(title, subtitle=""):
    """Her sayfanin ust bandi: lacivert zemin, beyaz baslik, sagda sayfaya ozel cizim.
    st.title yine kullanilir (erisilebilirlik ve testler icin)."""
    from core import art as _art
    key = _art.key_for(title)
    box = st.container(key="eq_ph")
    with box:
        if key:
            st.markdown(f'<div class="eq-ph-art">{_art.svg(key, 230, 133)}</div>', unsafe_allow_html=True)
        st.title(plain(title))
        if subtitle:
            st.caption(plain(subtitle))
    return box


def _icon(e):
    return icon(e)


def stats(items, small=False):
    """items: [(ikon, etiket, deger)]; small=True uzun metin degerleri icin."""
    style = ' style="font-size:1.05rem;line-height:1.35"' if small else ""
    for col, (icon, label, value) in zip(st.columns(len(items)), items):
        col.markdown(f'<div class="eq-stat"><span class="i">{_icon(icon)}</span>'
                     f'<div class="v"{style}>{esc(value)}</div><div class="l">{esc(label)}</div></div>',
                     unsafe_allow_html=True)


TILE_SETS = {
    "student": [("#7C3AED", "#A855F7"), ("#EC4899", "#F472B6"), ("#06B6D4", "#3B82F6"),
                ("#F59E0B", "#F97316")],
    "parent": [("#EA580C", "#F97316"), ("#D97706", "#F59E0B"), ("#E11D48", "#FB7185")],
    "teacher": [("#0E9F6E", "#34D399"), ("#0EA5E9", "#38BDF8"), ("#7C3AED", "#A78BFA")],
}


def tiles(items, per_row=4):
    """items: [(emoji, baslik, aciklama, sayfa_yolu, link_metni)]"""
    cols = st.columns(per_row)
    colors = TILE_SETS.get(st.session_state.get("eq_theme"), TILE_SETS["student"])
    for i, (emoji, title, desc, page, link) in enumerate(items):
        c1, c2 = colors[i % len(colors)]
        with cols[i % per_row]:
            st.markdown(f'<div class="eq-tile">{icon(emoji, box=True)}<div class="t">{esc(plain(title))}</div>'
                        f'<div class="d">{esc(desc)}</div></div>', unsafe_allow_html=True)
            st.page_link(page, label=plain(link), icon=":material/arrow_forward:")


def level_info(points):
    points = points or 0
    lvl = max(i for i, th in enumerate(LEVELS) if points >= th) + 1
    lo = LEVELS[lvl - 1]
    hi = LEVELS[lvl] if lvl < len(LEVELS) else lo + 500
    return lvl, points - lo, hi - lo, hi - points


def streak(dates):
    """Ardisik aktif gun sayisi (bugun veya dun biten)."""
    days = {d[:10] for d in dates if d}
    if not days:
        return 0
    today = datetime.now(timezone.utc).replace(tzinfo=None).date()
    start = today if today.isoformat() in days else today - timedelta(days=1)
    n = 0
    while (start - timedelta(days=n)).isoformat() in days:
        n += 1
    return n


def html_widget(html, height):
    """Kucuk HTML/JS parcasi (tarayici sesi vb.); eski Streamlit surumleriyle de calisir."""
    if hasattr(st, "iframe"):
        st.iframe(html, height=height)
    else:
        import streamlit.components.v1 as components
        components.html(html, height=height)
