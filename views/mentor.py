import hashlib

import streamlit as st

from core import ai, db, fallback, ui
from core.i18n import ai_lang, t

user = db.get_user(st.session_state["uid"])
ui.page_header(f"🤖 {t('AI Mentor')}", t("Her öğrenciye bir mentor: sorularını sor, konuyu kendi seviyende öğren."))

results = db.results_for(user["id"])
topics = results[0]["topics"] if results else None

if "chat" not in st.session_state:
    st.session_state["chat"] = []

for m in st.session_state["chat"]:
    with st.chat_message(m["role"]):
        st.markdown(m["content"])

# ---- Sesle soru: yazamayan veya gorme destegi gereken ogrenciler icin
vc1, vc2 = st.columns([3, 2])
with vc1:
    rec = st.audio_input("🎤 " + t("Sesle sor (mikrofona bas, konuş, tekrar bas)"),
                         key="mentor_mic")
with vc2:
    st.caption(t("Sorunu yazmak zorunda değilsin: sesli sor, cevabı da sesli dinleyebilirsin. "
                 "Sol menüdeki ♿ Erişilebilirlik bölümünden cevapların otomatik sesli "
                 "okunmasını açabilirsin."))

voice_msg = None
if rec is not None:
    data = rec.getvalue()
    h = hashlib.md5(data).hexdigest()
    if st.session_state.get("mentor_mic_hash") != h:  # ayni kayit iki kez islenmesin
        st.session_state["mentor_mic_hash"] = h
        with st.spinner(t("Sesin yazıya çevriliyor...")):
            voice_msg = ai.transcribe(data)
        db.log_usage(user["id"], "voice")
        if not voice_msg:
            st.warning(t("Ses anlaşılamadı, lütfen tekrar dene."))

typed = st.chat_input(t("Bir soru sor... (örn. Pisagor teoremini basitçe anlatır mısın?)"))
msg = typed or voice_msg
if msg:
    with st.chat_message("user"):
        st.markdown(msg)
    with st.chat_message("assistant"):
        with st.spinner(t("Düşünüyorum...")):
            reply = ai.mentor_reply({**user, "language": ai_lang()},
                                    st.session_state["chat"][-10:], msg, topics)
        st.markdown(reply)
        if st.session_state.get("a11y_voice") or voice_msg:
            with st.spinner(t("Ses hazırlanıyor...")):
                st.session_state["mentor_audio"] = (len(st.session_state["chat"]) + 1,
                                                    ai.text_to_speech(reply, "marin", ai_lang()))
            db.log_usage(user["id"], "tts")
    st.session_state["chat"] += [{"role": "user", "content": msg},
                                 {"role": "assistant", "content": reply}]
    db.add_points(user["id"], 1, "mentor", daily_cap=10)

# Son cevabi sesli dinle
chat = st.session_state["chat"]
if chat and chat[-1]["role"] == "assistant":
    last_i = len(chat) - 1
    audio = st.session_state.get("mentor_audio")
    if audio and audio[0] == last_i and audio[1]:
        st.audio(audio[1], format="audio/mp3", autoplay=bool(msg))
    elif audio and audio[0] == last_i:
        # OpenAI sesi yok: tarayicinin kendi sesiyle oku
        ui.html_widget(fallback.browser_tts_html(chat[-1]["content"], ai_lang()), 60)
    elif st.button("🔊 " + t("Son cevabı sesli dinle"), key=f"listen_{last_i}"):
        with st.spinner(t("Ses hazırlanıyor...")):
            st.session_state["mentor_audio"] = (last_i, ai.text_to_speech(
                chat[-1]["content"], "marin", ai_lang()))
        db.log_usage(user["id"], "tts")
        st.rerun()

with st.sidebar:
    st.divider()
    if st.button(t("🗑️ Sohbeti temizle"), width="stretch"):
        st.session_state["chat"] = []
        st.rerun()

with st.expander(t("👥 İnsan mentora bağlan (prototip)")):
    st.caption(t("Prototip: gerçek gönüllü mentor ağı bir sonraki aşamada kurulacak. "
                 "Aşağıdaki mentorlar örnektir."))
    mentors = [
        ("Zeynep A.", "Matematik öğretmeni (gönüllü)", "Hafta içi 18:00–20:00"),
        ("Can B.", "Bilgisayar Mühendisliği öğrencisi", "Hafta sonu"),
        ("Leyla M.", "Fen Bilimleri öğretmeni (gönüllü)", "Salı ve Perşembe"),
    ]
    for name, role, when in mentors:
        c1, c2 = st.columns([4, 1])
        c1.markdown(f"**{name}** · {t(role)}  \n🕒 {t(when)}")
        if c2.button(t("İstek gönder"), key=name):
            st.success(t("{name} adlı mentora istek gönderildi (prototip).", name=name))
