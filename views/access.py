import streamlit as st

from core import ai, db, fallback, offline, packs, ui
from core.i18n import AI_LANG, ai_lang, lang, t

user = db.get_user(st.session_state["uid"])
LEARN_LANGS = list(AI_LANG.values())
my_lang = ai_lang()  # menyuda secilen dil

ui.page_header(f"🌍 {t('Engelsiz Erişim')}", t("İnternet, dil ve engel durumu kimsenin eğitimine engel olmamalı."))

t1, t2, t3, t6, t4, t5 = st.tabs([t("🌐 Çeviri ve Sadeleştirme"), t("🔊 Sesli Dinle"),
                                  t("🖼️ Görsel Açıklama"), "🎬 " + t("Altyazı"),
                                  t("📥 Çevrimdışı Ders Paketi"), t("📚 Ücretsiz Kaynaklar")])

with t6:
    st.write(t("İşitme desteğine ihtiyaç duyanlar için: ders videosu veya ses kaydı yükle, yapay "
               "zekâ zaman damgalı altyazı (.srt) ve konuşmanın tam metnini hazırlasın."))
    media = st.file_uploader(t("Video veya ses dosyası (en fazla 25 MB)"),
                             type=["mp4", "webm", "mp3", "wav", "m4a", "mpeg", "mpga"],
                             key="sub_file")
    if media and media.size > 25 * 1024 * 1024:
        st.error(t("Dosya 25 MB'tan büyük. Lütfen daha kısa bir parça yükleyin."))
    elif media and st.button("🎬 " + t("Altyazı oluştur"), type="primary"):
        with st.spinner(t("Konuşma yazıya çevriliyor...")):
            srt, plain = ai.make_subtitles(media.getvalue(), media.name)
        st.session_state["subs"] = {"srt": srt, "text": plain, "name": media.name}
        db.log_usage(user["id"], "subtitle")
    sub = st.session_state.get("subs")
    if media and sub and sub["name"] == media.name:
        if not sub["srt"]:
            st.warning(t("Altyazı için yapay zekâya bağlantı gerekiyor. Bağlantı gelince tekrar "
                         "deneyin."))
        else:
            if media.type and media.type.startswith("video"):
                st.video(media, subtitles={t("Altyazı"): sub["srt"]})
            else:
                st.audio(media)
            base = media.name.rsplit(".", 1)[0]
            c1, c2 = st.columns(2)
            c1.download_button(t("📥 Altyazıyı indir (.srt)"), sub["srt"], f"{base}.srt",
                               "text/plain", type="primary")
            c2.download_button(t("📥 Metni indir (.txt)"), sub["text"], f"{base}.txt",
                               "text/plain")
            with st.expander(t("Konuşmanın tam metni")):
                st.write(sub["text"])
            st.caption(t("Metni başka bir dile çevirmek için ilk sekmedeki Çeviri aracını "
                         "kullanabilirsin."))

with t1:
    st.write(t("Başka dildeki bir ders materyalini kendi dilinde, terimleri koruyarak oku."))
    text = st.text_area(t("Ders metnini yapıştır"), height=180, key="src_text")
    c1, c2 = st.columns(2)
    target = c1.selectbox(t("Hedef dil"), LEARN_LANGS, index=LEARN_LANGS.index(my_lang))
    simple = c2.checkbox(t("Okuma güçlüğü için sadeleştir"), value="Okuma güçlüğü" in user["needs"])
    if st.button(t("Dönüştür"), type="primary", disabled=not text.strip()):
        with st.spinner(t("Materyal hazırlanıyor...")):
            st.session_state["material"] = ai.transform_text(text, target, simple)
            st.session_state["material_lang"] = target
    if st.session_state.get("material"):
        st.markdown(st.session_state["material"])

with t2:
    st.write(t("Görme desteğine ihtiyaç duyanlar için metni sesli dinle."))
    tts_text = st.text_area(t("Okunacak metin"), value=st.session_state.get("material", ""),
                            height=150)
    voices = {"marin": "👩 Marin", "cedar": "👨 Cedar", "coral": "👩 Coral", "ash": "👨 Ash"}
    vlabels = list(voices.values())
    voice = list(voices)[vlabels.index(st.radio(t("Ses"), vlabels, horizontal=True))]
    tts_lang = st.selectbox(t("Metnin dili"), LEARN_LANGS,
                            index=LEARN_LANGS.index(st.session_state.get("material_lang", my_lang)))
    if st.button(t("🔊 Sese dönüştür"), disabled=not tts_text.strip()):
        with st.spinner(t("Ses hazırlanıyor...")):
            audio = ai.text_to_speech(tts_text, voice, tts_lang)
        st.session_state["audio"] = audio if audio else False
        db.log_usage(user["id"], "tts")
    if st.session_state.get("audio") is False:
        # OpenAI sesi yok: tarayicinin kendi sesiyle oku (internetsiz de calisir)
        ui.html_widget(fallback.browser_tts_html(tts_text, tts_lang), 60)
    elif st.session_state.get("audio"):
        st.audio(st.session_state["audio"], format="audio/mp3")
        st.download_button(t("Ses dosyasını indir (çevrimdışı dinle)"), st.session_state["audio"],
                           "ders.mp3", "audio/mp3")
    st.caption(t("Ses, OpenAI'nin insan sesine en yakın modeliyle (ChatGPT'deki sesler gibi) seçilen "
                 "dilin doğal aksanıyla oluşturulur."))

with t3:
    st.write(t("Ders kitabındaki bir görseli yükle; yapay zekâ görme engelli öğrenciler için "
               "açıklasın."))
    img = st.file_uploader(t("Görsel yükle"), type=["png", "jpg", "jpeg"])
    if img and st.button(t("Görseli açıkla")):
        st.image(img, width=300)
        with st.spinner(t("Görsel inceleniyor...")):
            st.markdown(ai.alt_text(img.getvalue(), img.type, my_lang))

with t4:
    st.write(t("İnternet olduğunda dersi indir, internet olmadığında oku ve alıştırmaları çöz."))

    # ---------- 1) Paketi hazirla ve telefona indir
    st.markdown("#### " + t("1) Paketi hazırla ve telefonuna indir"))
    c1, c2 = st.columns(2)
    subj = c1.text_input(t("Ders"), t("Matematik"))
    topic = c2.text_input(t("Konu"), t("Üçgenler"))
    with_audio = st.checkbox(t("Sesli anlatım ekle (biraz daha uzun sürer)"))
    if st.button(t("Ders paketini hazırla"), type="primary",
                 disabled=not (subj.strip() and topic.strip())):
        u = {**user, "language": my_lang}
        with st.spinner(t("Paket hazırlanıyor...")):
            lesson, qs = ai.offline_pack_full(u, subj, topic)
            audio = ai.text_to_speech(offline.md_to_plain(lesson), "marin", my_lang) \
                if with_audio else None
        st.session_state["pack"] = packs.build(user, subj, topic, lesson, qs, audio)
    pk = st.session_state.get("pack")
    if isinstance(pk, dict):
        st.download_button(t("📥 Çevrimdışı paketi indir (.html)"), pk["html"],
                           f"{pk['name']}.html", "text/html", type="primary")
        st.download_button(t("📥 Paketi indir (.md)"), pk["md"], f"{pk['name']}.md",
                           "text/markdown")
        st.info(t("📱 **Telefona nasıl kaydedilir?** İndir butonuna bas; dosya telefonun "
                  "**İndirilenler (Downloads)** klasörüne kaydedilir. İnternet yokken "
                  "**Dosyalar** uygulamasından dosyaya dokun ve tarayıcıda (Chrome/Safari) aç. "
                  "Ders, test ve ses internetsiz çalışır."))
        with st.expander(t("Önizleme")):
            st.markdown(pk["md"])

    # ---------- 2) Internet gelince senkronize et
    st.divider()
    st.markdown("#### " + t("2) İnternet gelince sonucu senkronize et"))
    up = st.file_uploader(t("Sonuç dosyası (.json)"), type=["json"])
    code = st.text_area(t("veya sonuç kodunu yapıştır"), height=80)
    if st.button(t("🔄 Senkronize et"), disabled=not (up or code.strip())):
        data = offline.decode_result(up.getvalue().decode("utf-8", "ignore") if up else code)
        pack = db.get_pack(data["pack"]) if data else None
        if not pack:
            st.error(t("Geçersiz dosya veya kod."))
        elif pack["user_id"] != user["id"]:
            st.error(t("Bu paket başka bir kullanıcıya ait."))
        elif pack["synced"]:
            st.info(t("Bu sonuç zaten senkronize edilmiş."))
        else:
            qs, answers = pack["questions"], data["answers"][:len(pack["questions"])]
            # Puan sunucuda, saklanan dogru cevaplarla yeniden hesaplanir
            topics, correct = {}, 0
            for q, a in zip(qs, answers):
                ok = a == q["dogru"]
                correct += ok
                s_ = topics.setdefault(q.get("konu", "?"), [0, 0])
                s_[0] += ok
                s_[1] += 1
            pct = {k: round(100 * v[0] / v[1]) for k, v in topics.items()}
            score = 100 * correct / len(qs)
            points = 2 * correct + 5
            db.save_result(user["id"], pack["subject"], score, pct, "Çevrimdışı")
            db.add_points(user["id"], points, "offline", daily_cap=100)
            db.mark_pack_synced(pack["id"], score)
            st.success(t("Sonuç kaydedildi: {c}/{n} doğru · +{p} EQUAL Puan",
                         c=correct, n=len(qs), p=points))

    packs = db.packs_for(user["id"])
    if packs:
        st.markdown("**" + t("Paketlerim") + "**")
        st.dataframe([{t("Ders"): p["subject"], t("Konu"): p["topic"],
                       t("Durum"): (f"✅ {t('Senkronize edildi')} (%{p['score']:.0f})"
                                    if p["synced"] else f"⏳ {t('Bekliyor')}"),
                       t("Tarih"): p["created"][:16]} for p in packs],
                     hide_index=True, width="stretch")
    st.caption(t("Not: Çevrimdışı modda önceden indirilen dersler ve alıştırmalar çalışır. "
                 "Canlı yapay zekâ cevapları internet gerektirir."))

with t5:
    st.write(t("Herkesin ücretsiz kullanabileceği açık eğitim kaynakları:"))
    resources = [
        ("Khan Academy", "https://tr.khanacademy.org", "Matematik ve fen dersleri, alıştırmalar"),
        ("EBA", "https://www.eba.gov.tr", "Millî Eğitim Bakanlığı'nın dijital eğitim platformu"),
        (t("PhET Simülasyonları"), "https://phet.colorado.edu", "Fizik, kimya, biyoloji için ücretsiz sanal laboratuvar"),
        ("MIT OpenCourseWare", "https://ocw.mit.edu", "Üniversite düzeyinde ücretsiz ders materyalleri"),
        ("Duolingo", "https://www.duolingo.com", "Ücretsiz yabancı dil öğrenimi"),
    ]
    for name, url, desc in resources:
        st.markdown(f"- **[{name}]({url})** — {t(desc)}")
    st.caption(t("Kaynakların telif hakları ve kullanım lisansları kendi sahiplerine aittir."))
