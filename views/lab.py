"""Sanal laboratuvar: okulda laboratuvar olmasa da ogrenci degiskenleri degistirir, sonucu
gozlemler, yapay zeka aciklar. Simulasyonlar tarayicida/sunucuda hesaplanir (AI gerekmez)."""
import math

import pandas as pd
import streamlit as st

from core import ai, db, ui
from core.i18n import ai_lang, t

user = db.get_user(st.session_state["uid"])
ui.page_header("🧪 " + t("Sanal Laboratuvar"), t("Okulunda laboratuvar yoksa da deney yapabilirsin: değişkenleri değiştir, sonucu "
             "gözlemle, yapay zekâ ne olduğunu açıklasın."))

PH_COLORS = ["#C0161E", "#E3262D", "#EE4B2B", "#F47B20", "#F9A11B", "#F8CE0B", "#D9E021",
             "#7AC143", "#2EAF5A", "#12A08B", "#1F8FC4", "#2C66B0", "#3B4BA3", "#4E3A96", "#5B2A86"]
SUBSTANCES = [("Limon suyu", 2.0), ("Sirke", 3.0), ("Portakal suyu", 3.5), ("Süt", 6.5),
              ("Saf su", 7.0), ("Karbonat (kabartma tozu)", 9.0), ("Sabunlu su", 10.0),
              ("Amonyak", 11.0), ("Çamaşır suyu", 13.0)]
PLANETS = [("Dünya", 9.81), ("Ay", 1.62), ("Mars", 3.71), ("Jüpiter", 24.79)]


def explain(kind, params):
    key = f"lab_ai_{kind}"
    if st.button("🤖 " + t("Yapay zekâ açıklasın"), key=f"btn_{key}"):
        with st.spinner(t("Deney açıklanıyor...")):
            st.session_state[key] = ai.lab_explain(kind, params, ai_lang())
        db.add_points(user["id"], 2, "lab", daily_cap=10)
    if st.session_state.get(key):
        st.markdown(st.session_state[key])


t_ohm, t_ph, t_pen = st.tabs(["⚡ " + t("Ohm yasası"), "🧪 " + t("Asit mi baz mı? (pH)"),
                              "🪐 " + t("Sarkaç ve gezegenler")])

# ---------------------------------------------------------------- Ohm yasasi
with t_ohm:
    c1, c2 = st.columns([2, 3])
    with c1:
        V = st.slider(t("Gerilim (V, volt)"), 1, 24, 12, key="ohm_v")
        R = st.slider(t("Direnç (R, ohm)"), 1, 60, 6, key="ohm_r")
        I = round(V / R, 2)
        P = round(V * I, 1)
        st.metric(t("Akım (I, amper)"), f"{I} A")
        st.metric(t("Güç (P, watt)"), f"{P} W")
    with c2:
        glow = min(1.0, P / 30)
        burnt = P > 60
        bulb = "#9CA3AF" if burnt else f"rgba(250,204,21,{0.25 + 0.75 * glow:.2f})"
        halo = 0 if burnt else int(10 + 60 * glow)
        st.markdown(f"""<div style="text-align:center">
<svg viewBox="0 0 320 200" width="100%" style="max-width:420px">
  <rect x="30" y="40" width="260" height="120" rx="14" fill="none" stroke="#334155" stroke-width="4"/>
  <rect x="20" y="85" width="22" height="30" fill="#0F766E"/><text x="12" y="80" font-size="13">{V}V</text>
  <rect x="130" y="150" width="60" height="20" fill="#F59E0B"/><text x="140" y="190" font-size="13">{R}Ω</text>
  <circle cx="160" cy="40" r="{halo / 2 + 18}" fill="rgba(250,204,21,{0.15 * glow:.2f})"/>
  <circle cx="160" cy="40" r="22" fill="{bulb}" stroke="#334155" stroke-width="3"/>
  <text x="215" y="110" font-size="15" fill="#1D4ED8">I = {I} A</text>
</svg></div>""", unsafe_allow_html=True)
        if burnt:
            st.error("💥 " + t("Ampul yandı! Güç çok yüksek; gerilimi azalt veya direnci artır."))
        df = pd.DataFrame({"V": list(range(0, 25)), "I (A)": [round(v / R, 2) for v in range(0, 25)]})
        st.line_chart(df, x="V", y="I (A)", color="#257de0", height=180,
                      x_label=t("Gerilim (V, volt)"), y_label=t("Akım (I, amper)"))
    explain("ohm", {"V": V, "R": R, "I": I})

# ---------------------------------------------------------------- pH
with t_ph:
    c1, c2 = st.columns([2, 3])
    with c1:
        names = [t(n) for n, _ in SUBSTANCES]
        pick = st.selectbox(t("Maddeyi seç"), names, key="ph_sub")
        ph_default = SUBSTANCES[names.index(pick)][1]
        ph = st.slider("pH", 0.0, 14.0, ph_default, 0.5, key=f"ph_val_{pick}")
        kind = t("asit") if ph < 6.5 else (t("nötr") if ph <= 7.5 else t("baz"))
        st.metric(t("Sonuç"), f"pH {ph} · {kind}")
    with c2:
        color = PH_COLORS[min(14, max(0, round(ph)))]
        scale = "".join(f'<div style="flex:1;background:{c};color:#fff;font-size:11px;'
                        f'text-align:center;padding:3px 0">{i}</div>' for i, c in enumerate(PH_COLORS))
        st.markdown(f"""<div style="text-align:center">
<svg viewBox="0 0 120 200" width="120" height="200">
  <path d="M40 10 v140 a20 20 0 0 0 40 0 v-140" fill="#F8FAFC" stroke="#334155" stroke-width="4"/>
  <path d="M44 70 v80 a16 16 0 0 0 32 0 v-80 z" fill="{color}"/>
</svg>
<div style="display:flex;border-radius:8px;overflow:hidden;margin-top:8px">{scale}</div>
<div class="eq-muted">{ui.esc(t("Evrensel indikatör: kırmızı = güçlü asit, yeşil = nötr, mor = güçlü baz"))}</div>
</div>""", unsafe_allow_html=True)
    explain("ph", {"p": ph, "k": kind})

# ---------------------------------------------------------------- Sarkac
with t_pen:
    c1, c2 = st.columns([2, 3])
    with c1:
        L = st.slider(t("İp uzunluğu (L, metre)"), 0.2, 3.0, 1.0, 0.1, key="pen_l")
        p_names = [t(n) for n, _ in PLANETS]
        planet = st.radio(t("Gezegen"), p_names, horizontal=True, key="pen_p")
        g = PLANETS[p_names.index(planet)][1]
        T = round(2 * math.pi * math.sqrt(L / g), 2)
        st.metric(t("Periyot (T, saniye)"), f"{T} s")
    with c2:
        length_px = int(60 + 50 * L)
        ui.html_widget(f"""<style>
.wrap{{display:flex;justify-content:center;height:{length_px + 50}px;font-family:sans-serif}}
.arm{{width:4px;height:{length_px}px;background:#334155;transform-origin:top center;
animation:sw {T}s ease-in-out infinite;position:relative}}
.bob{{position:absolute;bottom:-18px;left:-16px;width:36px;height:36px;border-radius:50%;
background:#7C3AED}}
@keyframes sw{{0%{{transform:rotate(25deg)}}50%{{transform:rotate(-25deg)}}100%{{transform:rotate(25deg)}}}}
</style><div class="wrap"><div class="arm"><div class="bob"></div></div></div>""", length_px + 60)
    explain("pendulum", {"L": L, "g": g, "T": T})

st.caption(t("Daha fazla deney için ücretsiz PhET simülasyonlarını kullanabilirsin: "
             "phet.colorado.edu"))
