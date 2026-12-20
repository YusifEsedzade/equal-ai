"""Ders materyalleri: ders/bolum secilince konu listesi ve konu materyali otomatik hazirlanir.
Anlatim + gercek hayat ornekleri + laboratuvar/uygulama + gercek fotograflar (Wikimedia Commons).
Uretilen icerik paylasilan onbellege yazilir: ayni konuyu acan diger ogrenciler icin ucretsizdir."""
import streamlit as st

from core import ai, db, fallback, images, ui
from core.i18n import ai_lang, grade_label, t, tsub
from core.subjects import OTHER, SCHOOL_SUBJECTS, SEP, UNIVERSITY

user = db.get_user(st.session_state["uid"])
lang = ai_lang()
ui.page_header("📖 " + t("Ders Materyalleri"), t("Bir ders seç: yapay zekâ konuları çıkarır ve seçtiğin konuyu gerçek hayattan "
             "örneklerle, laboratuvar/uygulama etkinliğiyle ve gerçek fotoğraflarla anlatır."))

# ------------------------------------------------------------------ ders / bolum secimi
mode_labels = [t("🏫 Okul dersleri"), t("🎓 Üniversite alanları")]
uni_mode = st.radio(t("Ders türü"), mode_labels, horizontal=True, key="mat_mode",
                    index=1 if user.get("stage") in ("Üniversite", "Yetişkin") else 0) == mode_labels[1]
c1, c2, c3 = st.columns(3)
subject = None
if not uni_mode:
    labels = [t(s) for s in SCHOOL_SUBJECTS]
    subject = SCHOOL_SUBJECTS[labels.index(c1.selectbox(t("Ders"), labels, key="mat_subj"))]
    g_opts = [f"{n}. sınıf" for n in range(1, 13)]
    g_labels = [grade_label(g) for g in g_opts]
    default = g_opts.index(user["grade"]) if user.get("grade") in g_opts else 8
    level = g_opts[g_labels.index(c2.selectbox(t("Sınıf"), g_labels, index=default, key="mat_grade"))]
else:
    fields = list(UNIVERSITY) + [OTHER]
    f_labels = [t(f) for f in fields]
    my_fac = user.get("faculty")
    field = fields[f_labels.index(c1.selectbox(t("Bölüm"), f_labels, key="mat_field",
                                               index=fields.index(my_fac) if my_fac in fields else 0))]
    if field == OTHER:
        cf = c2.text_input(t("Bölüm adı"), key="mat_cf")
        cc = c3.text_input(t("Ders adı"), key="mat_cc")
        subject = f"{cf.strip()}{SEP}{cc.strip()}" if cf.strip() and cc.strip() else None
    else:
        c_labels = [t(c) for c in UNIVERSITY[field]]
        course = UNIVERSITY[field][c_labels.index(c2.selectbox(t("Ders"), c_labels, key="mat_course"))]
        subject = f"{field}{SEP}{course}"
    level = (f"{t('Üniversite')} · {user.get('specialty') or ''} · {user.get('grade') or ''}"
             if user.get("stage") == "Üniversite" else t("Üniversite"))

if not subject:
    st.info(t("Bölüm ve ders adını yazın."))
    st.stop()

# ------------------------------------------------------------------ konu listesi (otomatik)
tkey = f"topics|{subject}|{level}|{lang}"
topics = db.cache_get(tkey)
if topics is None:
    with st.spinner(t("Konular hazırlanıyor...")):
        topics = ai.topic_list(tsub(subject), level, lang)
    if topics:
        db.cache_set(tkey, topics)
own = "✏️ " + t("Kendi konumu yazacağım")
pick = st.selectbox(t("Konu"), (topics or []) + [own], key=f"mat_topic_{tkey}")
topic = pick
if pick == own:
    topic = st.text_input(t("Konu adı"), key="mat_own", placeholder=t("örn. Fotosentez")).strip()
if not topic:
    st.stop()

# ------------------------------------------------------------------ materyal (otomatik)
mkey = f"mat|{subject}|{level}|{topic.lower()}|{lang}"
mat = db.cache_get(mkey)
if mat is None:
    with st.spinner(t("Ders materyali hazırlanıyor (10-20 saniye)...")):
        mat = ai.study_material(tsub(subject), topic, level, lang)
        mat["images"] = images.for_keywords(mat.get("gorsel_anahtar"))
    if not mat.get("fallback"):  # yedek cevap kaydedilmez; baglanti gelince yeniden denenir
        db.cache_set(mkey, mat)
        db.log_usage(user["id"], "research")

st.divider()
ui.hero(mat.get("baslik") or topic, mat.get("giris") or "", "📖",
        pills=[tsub(subject), grade_label(level) if not uni_mode else t("Üniversite")], light=True)

# Gercek fotograflar
imgs = mat.get("images") or []
if imgs:
    cols = st.columns(len(imgs))
    for col, im in zip(cols, imgs):
        with col:
            st.markdown(f'<img src="{ui.esc(im["url"])}" alt="{ui.esc(im.get("title", ""))}" '
                        f'style="width:100%;height:200px;object-fit:cover;border-radius:14px">',
                        unsafe_allow_html=True)
            st.caption(f"📷 [{im['author']}]({im['page']}) · {im['license']} · Wikimedia Commons")
elif not mat.get("fallback"):
    if st.button("🔄 " + t("Fotoğrafları yeniden ara"), key="mat_img_retry"):
        mat["images"] = images.for_keywords(mat.get("gorsel_anahtar"))
        db.cache_set(mkey, mat)
        st.rerun()
    st.caption(t("Fotoğraflar için internet bağlantısı gerekir."))

left, right = st.columns([3, 2])
with left:
    st.markdown("### 📘 " + t("Konu anlatımı"))
    st.markdown(mat.get("anlatim") or "")
    ui.html_widget(fallback.browser_tts_html(f"{mat.get('baslik', '')}. {mat.get('anlatim', '')}",
                                             lang), 60)
with right:
    if mat.get("gercek_hayat"):
        st.markdown("### 🌍 " + t("Gerçek hayatta"))
        for ex in mat["gercek_hayat"]:
            st.markdown(f'<div class="eq-note"><b>{ui.esc(ex.get("baslik", ""))}</b><br>'
                        f'{ui.esc(ex.get("aciklama", ""))}</div>', unsafe_allow_html=True)
    if mat.get("ozet"):
        st.markdown("### 📌 " + t("Özet"))
        for o in mat["ozet"]:
            st.markdown(f"- {o}")

app = mat.get("uygulama") or {}
if app.get("adimlar"):
    st.markdown(f"### 🧪 {t('Uygulama / laboratuvar')}: {app.get('baslik', '')}")
    with st.container(border=True):
        a1, a2 = st.columns([1, 2])
        with a1:
            st.markdown(f"**{t('Tür')}:** {app.get('tur', '')}")
            st.markdown("**🧰 " + t("Malzemeler") + "**")
            for m in app.get("malzemeler", []):
                st.markdown(f"- {m}")
        with a2:
            st.markdown("**👣 " + t("Adımlar") + "**")
            for i, step in enumerate(app.get("adimlar", []), 1):
                st.markdown(f"{i}. {step}")
            if app.get("gozlem"):
                st.success("👀 " + t("Ne gözlenir?") + " " + app["gozlem"])
            if app.get("guvenlik"):
                st.warning("⚠️ " + t("Güvenlik") + ": " + app["guvenlik"])
    if any(k in subject for k in ("Fizik", "Kimya", "Fen", "Elektronik")):
        st.page_link("views/lab.py", label=t("Sanal Laboratuvar'da dene"), icon=":material/arrow_forward:")

if mat.get("sorular"):
    st.markdown("### ✅ " + t("Kendini sına"))
    for i, q in enumerate(mat["sorular"], 1):
        with st.expander(f"{i}. {q.get('soru', '')}"):
            st.write(q.get("cevap", ""))

if mat.get("sources"):
    st.markdown("**🔗 " + t("Kaynaklar") + "**")
    for s_ in mat["sources"]:
        st.markdown(f"- [{s_['title']}]({s_['url']})")

md = (f"# {mat.get('baslik') or topic}\n\n{mat.get('giris', '')}\n\n{mat.get('anlatim', '')}\n\n"
      + "".join(f"- **{e.get('baslik', '')}:** {e.get('aciklama', '')}\n" for e in mat.get("gercek_hayat", []))
      + ("\n## " + app.get("baslik", "") + "\n" + "".join(f"{i}. {s}\n" for i, s in enumerate(app.get("adimlar", []), 1))
         if app.get("adimlar") else ""))
c1, c2 = st.columns(2)
c1.download_button("📥 " + t("Materyali indir (.md)"), md, f"{topic[:40]}.md", "text/markdown")
if user["role"] in ("Öğretmen", "Admin") and not mat.get("fallback"):
    if c2.button("🔄 " + t("Materyali yeniden hazırla")):
        db.cache_delete(mkey)
        st.rerun()
st.caption(t("Materyal yapay zekâ tarafından hazırlanır; önemli bilgileri ders kitabından ve "
             "öğretmeninden kontrol et. Fotoğraflar Wikimedia Commons'tan, yazar ve lisans bilgisiyle."))
