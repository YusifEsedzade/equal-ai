"""Oyun Kosesi: okul oncesi (bagca) ve ilkokul cocuklari icin yasa uygun, sesli, internetsiz
calisan oyunlar. Yapay zeka gerekmez; sonuclar veli ve ogretmen paneline kaydedilir."""
import json
import random

import streamlit as st

from core import db, ui
from core.i18n import lang, t

user = db.get_user(st.session_state["uid"])
C = lang()
I = {"tr": 0, "az": 1, "en": 2, "ru": 3, "ar": 4}[C]
ROUND = 5

COLORS = [("#EF4444", ("Kırmızı", "Qırmızı", "Red", "Красный", "أحمر")),
          ("#3B82F6", ("Mavi", "Göy", "Blue", "Синий", "أزرق")),
          ("#FACC15", ("Sarı", "Sarı", "Yellow", "Жёлтый", "أصفر")),
          ("#22C55E", ("Yeşil", "Yaşıl", "Green", "Зелёный", "أخضر")),
          ("#F97316", ("Turuncu", "Narıncı", "Orange", "Оранжевый", "برتقالي")),
          ("#A855F7", ("Mor", "Bənövşəyi", "Purple", "Фиолетовый", "بنفسجي"))]
SHAPES = [('<circle cx="60" cy="60" r="48"/>', ("Daire", "Dairə", "Circle", "Круг", "دائرة")),
          ('<rect x="14" y="14" width="92" height="92" rx="6"/>',
           ("Kare", "Kvadrat", "Square", "Квадрат", "مربع")),
          ('<polygon points="60,10 112,106 8,106"/>',
           ("Üçgen", "Üçbucaq", "Triangle", "Треугольник", "مثلث")),
          ('<polygon points="60,6 74,44 114,44 82,68 94,108 60,84 26,108 38,68 6,44 46,44"/>',
           ("Yıldız", "Ulduz", "Star", "Звезда", "نجمة")),
          ('<path d="M60 108 C10 72 4 40 24 24 C40 12 56 20 60 34 C64 20 80 12 96 24 '
           'C116 40 110 72 60 108Z"/>', ("Kalp", "Ürək", "Heart", "Сердце", "قلب"))]
ANIMALS = [("🐱", ("Kedi", "Pişik", "Cat", "Кошка", "قطة")),
           ("🐶", ("Köpek", "İt", "Dog", "Собака", "كلب")),
           ("🐮", ("İnek", "İnək", "Cow", "Корова", "بقرة")),
           ("🐑", ("Koyun", "Qoyun", "Sheep", "Овца", "خروف")),
           ("🐔", ("Tavuk", "Toyuq", "Chicken", "Курица", "دجاجة")),
           ("🐴", ("At", "At", "Horse", "Лошадь", "حصان")),
           ("🐟", ("Balık", "Balıq", "Fish", "Рыба", "سمكة")),
           ("🐦", ("Kuş", "Quş", "Bird", "Птица", "طائر"))]
FRUITS = ["🍎", "🍌", "🍓", "⭐", "🎈", "🐥", "🌼", "🚗"]
Q = {"count": ("Burada kaç tane var?", "Burada neçə dənə var?", "How many are there?",
               "Сколько здесь предметов?", "كم عددها هنا؟"),
     "color": ("Bu hangi renk?", "Bu hansı rəngdir?", "What color is this?", "Какой это цвет?",
               "ما هذا اللون؟"),
     "shape": ("Bu hangi şekil?", "Bu hansı fiqurdur?", "What shape is this?",
               "Какая это фигура?", "ما هذا الشكل؟"),
     "animal": ("Bu hangi hayvan?", "Bu hansı heyvandır?", "Which animal is this?",
                "Какое это животное?", "ما هذا الحيوان؟"),
     "add": ("Hepsi birlikte kaç tane?", "Hamısı birlikdə neçə dənədir?",
             "How many altogether?", "Сколько всего вместе?", "كم عددها كلها معًا؟")}
PRAISE = ("Aferin! ⭐", "Afərin! ⭐", "Well done! ⭐", "Молодец! ⭐", "أحسنت! ⭐")
AGAIN = ("Tekrar dene 🙂", "Yenidən cəhd et 🙂", "Try again 🙂", "Попробуй ещё раз 🙂",
         "حاول مرة أخرى 🙂")
GAMES = {"count": ("🔢", "Sayalım"), "color": ("🎨", "Renkler"), "shape": ("🔺", "Şekiller"),
         "animal": ("🐾", "Hayvanlar"), "add": ("➕", "Toplama")}
# Tarayici sesi: Azerbaycanca ses cogu cihazda yok, Turkce ses okunusu en yakin
VOICE = {"tr": "tr-TR", "az": "tr-TR", "en": "en-US", "ru": "ru-RU", "ar": "ar-SA"}


def make_question(game):
    """Programla soru uretir: (gosterim_html, dogru_cevap, secenekler, sesli_metin)."""
    if game in ("count", "add"):
        icon = random.choice(FRUITS)
        if game == "count":
            n = random.randint(1, 9)
            show = " ".join([icon] * n)
        else:
            a, b = random.randint(1, 4), random.randint(1, 4)
            n = a + b
            show = f"{' '.join([icon] * a)} &nbsp;➕&nbsp; {' '.join([icon] * b)}"
        opts = {n}
        while len(opts) < 4:
            opts.add(max(1, n + random.choice([-2, -1, 1, 2, 3])))
        opts = [str(o) for o in opts]
        html = f'<div style="font-size:3.2rem;line-height:1.5;letter-spacing:.1em">{show}</div>'
        return html, str(n), opts, Q[game][I]
    if game == "color":
        pool = random.sample(COLORS, 4)
        hexv, names = pool[0]
        html = (f'<div style="width:150px;height:150px;border-radius:50%;margin:auto;'
                f'background:{hexv};border:4px solid #fff;box-shadow:0 6px 20px rgba(0,0,0,.2)"></div>')
        return html, names[I], [p[1][I] for p in pool], Q[game][I]
    if game == "shape":
        pool = random.sample(SHAPES, 4)
        svg, names = pool[0]
        color = random.choice(COLORS)[0]
        html = (f'<svg viewBox="0 0 120 120" width="160" height="160" fill="{color}" '
                f'style="display:block;margin:auto">{svg}</svg>')
        return html, names[I], [p[1][I] for p in pool], Q[game][I]
    pool = random.sample(ANIMALS, 4)
    emoji, names = pool[0]
    return (f'<div style="font-size:6rem">{emoji}</div>', names[I], [p[1][I] for p in pool],
            Q["animal"][I])


def speak_button(text):
    js_text = json.dumps(text).replace("</", "<\\/")
    ui.html_widget(f"""<button onclick='speechSynthesis.cancel();
var u=new SpeechSynthesisUtterance({js_text});u.lang="{VOICE[C]}";u.rate=0.85;
speechSynthesis.speak(u);' style="font-size:22px;padding:10px 22px;border-radius:999px;
border:0;background:#7C3AED;color:#fff;cursor:pointer;font-family:sans-serif">🔊 {t("Dinle")}</button>""",
                   64)


# ---- Sayfa gorunumu: buyuk dugmeler, cocuk dostu
st.markdown("""<style>
.stMain div[data-testid="stButton"] button { min-height: 72px; font-size: 1.6rem !important;
  border-radius: 20px; }
.stMain div[data-testid="stButton"] button p { font-size: 1.4rem !important; white-space: normal;
  overflow: visible; text-overflow: clip; line-height: 1.25; }
.stMain div[data-testid="stButton"] button div { overflow: visible !important; }
.kid-stage { background: #FAF5FF; border-radius: 26px; padding: 22px; text-align: center;
  min-height: 210px; display: flex; flex-direction: column; justify-content: center; }
.kid-q { font-size: 1.7rem; font-weight: 700; color: #3B0764; margin-bottom: 12px; }
</style>""", unsafe_allow_html=True)

st.session_state.setdefault("kid_stars", 0)
first = user["name"].split()[0]
ui.hero(t("Merhaba, {name}! 🧸", name=first), t("Oyun oynayarak öğrenelim"), "🎈",
        pills=[f"⭐ {st.session_state['kid_stars']}", t("Sesli oyunlar"), t("İnternetsiz de çalışır")], art_key="kids")

# ---- Oyun secimi
cols = st.columns(len(GAMES))
for col, (g, (icon, name)) in zip(cols, GAMES.items()):
    if col.button(f"{icon}\n\n{t(name)}", key=f"kg_{g}", width="stretch"):
        st.session_state.update(kid_game=g, kid_q=make_question(g), kid_i=0, kid_ok=0,
                                kid_msg=None, kid_tries=0)
        st.rerun()

game = st.session_state.get("kid_game")
if not game:
    st.info("👆 " + t("Bir oyun seç!"))
    st.stop()

html, right, opts, prompt = st.session_state["kid_q"]
i, ok = st.session_state["kid_i"], st.session_state["kid_ok"]

if i >= ROUND:  # tur bitti
    st.balloons()
    st.markdown(f'<div class="kid-stage"><div style="font-size:4rem">{"⭐" * ok}{"☆" * (ROUND - ok)}</div>'
                f'<div class="kid-q">{ui.esc(PRAISE[I])} {ok}/{ROUND}</div></div>',
                unsafe_allow_html=True)
    if st.button("🔁 " + t("Yeniden oyna"), type="primary", width="stretch"):
        st.session_state.update(kid_q=make_question(game), kid_i=0, kid_ok=0, kid_msg=None,
                                kid_tries=0)
        st.rerun()
    st.stop()

st.progress(i / ROUND, text=f"{i + 1} / {ROUND}")
st.markdown(f'<div class="kid-stage"><div class="kid-q">{ui.esc(prompt)}</div>{html}</div>',
            unsafe_allow_html=True)
speak_button(prompt)
msg = st.session_state.get("kid_msg")
if msg:
    (st.success if msg == PRAISE[I] else st.warning)(msg)

grid = st.columns(2)
for k, opt in enumerate(opts):
    if grid[k % 2].button(opt, key=f"ko_{i}_{k}", width="stretch"):
        if opt == right:
            first_try = st.session_state["kid_tries"] == 0
            st.session_state["kid_ok"] = ok + (1 if first_try else 0)
            st.session_state["kid_stars"] += 1
            db.add_points(user["id"], 1, "kids", daily_cap=30)
            st.session_state.update(kid_i=i + 1, kid_msg=PRAISE[I], kid_tries=0,
                                    kid_q=make_question(game))
            if i + 1 >= ROUND:  # sonucu kaydet: veli ve ogretmen gelisimi gorur
                score = round(100 * st.session_state["kid_ok"] / ROUND)
                db.save_result(user["id"], "Oyun Köşesi", score, {GAMES[game][1]: score},
                               level="Oyun")
        else:
            st.session_state["kid_tries"] += 1
            st.session_state["kid_msg"] = AGAIN[I]
        st.rerun()
st.caption(t("Yanlış cevapta puan kesilmez; çocuk tekrar dener. Sonuçlar veli ve öğretmen "
             "panelinde görünür."))
