"""Bir kullanici - uc cozum: tek tusla Engelsiz Erisim + Kisisel Ogrenme Yolu + Guclu Ekosistem."""
import streamlit as st

from core import ai, db, insights, packs, ui
from core.i18n import ai_lang, t, tsub

user = db.get_user(st.session_state["uid"])
ui.page_header("🚀 " + t("Bir kullanıcı – üç çözüm"), t("Tek tuşla üç yön birlikte çalışır: yapay zekâ senin için internetsiz ders paketi "
             "hazırlar, kişisel planını kurar ve öğretmenine ve veline gelişim raporu gönderir."))

results = db.results_for(user["id"])
if not results:
    st.info(t("Önce bir seviye testi çöz; üç çözüm test sonucuna göre hazırlanır."))
    st.page_link("views/test.py", label=t("Seviye testine git"), icon=":material/arrow_forward:")
    st.stop()

last = results[0]
weak = sorted(last["topics"], key=last["topics"].get)
weak_net = user.get("internet") in ("Sınırlı", "Çok zayıf / Yok")

# ---- Sistem ne biliyor? (seffaflik)
needs = ", ".join(t(n) for n in user.get("needs") or []) or "—"
ui.stats([("📶", t("İnternet erişimi"), t(user["internet"]) if user.get("internet") else "—"),
          ("📝", t("Son test"), f"{tsub(last['subject'])} · %{round(last['score'])}"),
          ("🎯", t("En zayıf konu"), weak[0] if weak else "—"),
          ("🧩", t("İhtiyaçlar"), needs)], small=True)
st.write("")

c1, c2 = st.columns(2)
day_labels = [t("{n} gün", n=7), t("{n} gün", n=30)]
n_days = [7, 30][day_labels.index(c1.radio(
    t("Plan süresi"), day_labels, index=1 if "Sınav hazırlığı" in (user.get("needs") or []) else 0,
    horizontal=True, key="three_days"))]
topic = c2.selectbox(t("Ders paketi konusu"), weak or [last["subject"]], key="three_topic")

if st.button("🚀 " + t("Üç çözümü birlikte hazırla"), type="primary", width="stretch"):
    lang = ai_lang()
    u = {**user, "language": lang}
    out = {}
    with st.status(t("Yapay zekâ üç çözümü hazırlıyor..."), expanded=True) as status:
        st.write("🌍 " + t("1/3 Engelsiz Erişim: internetsiz ders paketi hazırlanıyor..."))
        lesson, qs = ai.offline_pack_full(u, tsub(last["subject"]), topic)
        out["pack"] = packs.build(user, tsub(last["subject"]), topic, lesson, qs)

        st.write("🗺️ " + t("2/3 Kişisel Öğrenme Yolu: {n} günlük plan kuruluyor...", n=n_days))
        plan = ai.make_plan(u, last["subject"], last["topics"], days=n_days)
        db.save_plan(user["id"], last["subject"], plan)
        out["plan"] = plan

        st.write("👩‍🏫 " + t("3/3 Güçlü Ekosistem: öğretmen ve veli raporları yazılıyor..."))
        data = insights.full_data(user)
        rep_t = ai.full_report(user, data, "teacher", lang)
        db.save_report(user["id"], "full_teacher", lang, rep_t)
        out["teacher"] = rep_t
        if user.get("parent_consent"):
            rep_p = ai.full_report(user, data, "parent", lang)
            db.save_report(user["id"], "full_parent", lang, rep_p)
            out["parent"] = rep_p
        db.add_points(user["id"], 10, "three", daily_cap=10)
        status.update(label=t("Hazır! Üç çözüm oluşturuldu. (+10 EQUAL Puan)"), state="complete",
                      expanded=False)
    db.log_ai("Orchestrator", f"Bir kullanıcı – üç çözüm: {last['subject']} / {topic}")
    st.session_state["three"] = out

out = st.session_state.get("three")
if out:
    a, b, c = st.columns(3)
    with a:
        st.markdown(f'<div class="eq-tile" style="--c1:#7C3AED;--c2:#A855F7"><div class="e">🌍</div>'
                    f'<div class="t">{ui.esc(t("Engelsiz Erişim"))}</div>'
                    f'<div class="d">{ui.esc(t("İnternetsiz ders paketi: konu anlatımı + 10 soruluk test"))}'
                    f'</div></div>', unsafe_allow_html=True)
        pk = out["pack"]
        st.download_button(t("📥 Çevrimdışı paketi indir (.html)"), pk["html"],
                           f"{pk['name']}.html", "text/html", type="primary", width="stretch")
        if weak_net:
            st.caption(t("İnternetin zayıf olduğu için paketi telefonuna indir; internetsiz açılır."))
    with b:
        st.markdown(f'<div class="eq-tile" style="--c1:#EC4899;--c2:#F472B6"><div class="e">🗺️</div>'
                    f'<div class="t">{ui.esc(t("Kişisel Öğrenme Yolu"))}</div>'
                    f'<div class="d">{ui.esc(t("{n} günlük plan, en zayıf konulardan başlıyor", n=len(out["plan"].get("gunler", []))))}'
                    f'</div></div>', unsafe_allow_html=True)
        for d in out["plan"].get("gunler", [])[:4]:
            st.markdown(f"- **{t('{n}. gün', n=d.get('gun'))}:** {d.get('baslik', '')}")
        st.page_link("views/plan.py", label=t("Planın tamamını aç"), icon=":material/arrow_forward:")
    with c:
        st.markdown(f'<div class="eq-tile" style="--c1:#06B6D4;--c2:#3B82F6"><div class="e">👩‍🏫</div>'
                    f'<div class="t">{ui.esc(t("Güçlü Ekosistem"))}</div>'
                    f'<div class="d">{ui.esc(t("Öğretmenine ve veline gelişim raporu gönderildi"))}'
                    f'</div></div>', unsafe_allow_html=True)
        st.success("✅ " + t("Öğretmen raporu öğretmen panelinde görünür."))
        if out.get("parent"):
            st.success("✅ " + t("Veli raporu veli panelinde görünür."))
        else:
            st.warning("🔒 " + t("Veliyle paylaşım izni kapalı olduğu için veli raporu oluşturulmadı."))
    st.caption(t("Raporlar öğretmen ve veli içindir; yapay zekâ yeteneğin hakkında kesin karar "
                 "vermez, önemli kararlar öğretmen ve veliye bırakılır."))
