import streamlit as st

from core import ui, ai, db
from core.i18n import ai_lang, t, tsub

user = db.get_user(st.session_state["uid"])
ui.page_header(f"🗺️ {t('Kişisel Öğrenme Planım')}")

results = db.results_for(user["id"])
plan = db.latest_plan(user["id"])

if not results and not plan:
    st.info(t("Plan oluşturmak için önce bir seviye testi çöz."))
    st.page_link("views/test.py", label=t("Seviye testine git"), icon=":material/arrow_forward:")
    st.stop()

if results:
    last = results[0]
    st.write(t("Son test: **{subject}** · Konu sonuçları: {topics}", subject=tsub(last["subject"]),
               topics=", ".join(f"{k} %{v}" for k, v in last["topics"].items())))
    label = t("Planımı güncelle (gelişimime göre)") if plan else t("Planımı oluştur")
    day_labels = [t("{n} gün", n=7), t("{n} gün", n=30)]
    n_days = [7, 30][day_labels.index(st.radio(t("Plan süresi"), day_labels, horizontal=True,
                                               key="plan_days"))]
    if st.button(label, type="primary"):
        done = plan["done"] if plan else None
        with st.spinner(t("Yapay zekâ planını hazırlıyor...")):
            new_plan = ai.make_plan({**user, "language": ai_lang()}, last["subject"],
                                    last["topics"], done, days=n_days)
        db.save_plan(user["id"], last["subject"], new_plan)
        st.rerun()

if plan:
    days = plan["plan"].get("gunler", [])
    day_nums = {d.get("gun") for d in days}
    done = [n for n in plan["done"] if n in day_nums]  # plana ait olmayan gunler sayilmaz
    st.subheader(t("{subject} · {n} günlük planın", subject=tsub(plan["subject"]), n=len(days)))
    st.progress(min(1.0, len(done) / max(len(days), 1)),
                text=t("{done}/{total} gün tamamlandı", done=len(done), total=len(days)))
    with st.expander(t("⚖️ Planı neden böyle kurdum?")):
        st.write(plan["plan"].get("neden", ""))

    lang = ai_lang()
    weak_net = user.get("internet") in ("Sınırlı", "Çok zayıf / Yok")
    st.caption("📚 " + t("Her günün konusunu yapay zekâ internette araştırabilir: kısa anlatım, "
                        "güvenilir kaynaklar ve kendini sınama soruları. Araştırma bir kez yapılır "
                        "ve kaydedilir."))
    for d in days:
        n = d.get("gun")
        is_done = n in done
        title = d.get("baslik", "")
        research = db.get_day_research(plan["id"], n, lang)
        with st.container(border=True):
            c1, c2 = st.columns([5, 1])
            day_label = t("{n}. gün", n=n)
            c1.markdown(f"**{'✅' if is_done else '📌'} {day_label} – {title}**")
            for g in d.get("gorevler", []):
                c1.markdown(f"- {g}")
            if not is_done and c2.button(t("Tamamladım"), key=f"done{plan['id']}_{n}"):
                db.set_done(plan["id"], done + [n])
                got = 5 + (db.add_points(user["id"], 2, "plan_bonus") if research else 0)
                db.add_points(user["id"], 5, "plan")
                st.toast(t("+{n} EQUAL Puan! 🎉", n=got))
                st.rerun()
            # ---- Gunun konusu: yapay zeka arastirmasi ve kaynaklar
            if research:
                with st.expander("📚 " + t("Konu anlatımı ve kaynaklar"), expanded=not is_done):
                    st.markdown(research["text"])
                    if research["sources"]:
                        st.markdown("**🔗 " + t("Kaynaklar") + "**")
                        for src in research["sources"][:6]:
                            st.markdown(f"- [{src['title']}]({src['url']})")
                    st.caption(t("Kaynaklar internetten yapay zekâ tarafından bulunur; bilgileri "
                                 "kontrol etmeyi unutma."))
            else:
                b1, b2 = st.columns(2)
                if b1.button("📚 " + t("Bu konuyu araştır"), key=f"res{plan['id']}_{n}"):
                    with st.spinner(t("Konu güvenilir kaynaklarda araştırılıyor...")):
                        out = ai.plan_day_research({**user, "language": lang}, tsub(plan["subject"]),
                                                   title, d.get("gorevler", []), lang)
                    if out.get("fallback"):  # AI yok: kaydetme, baglantilari goster
                        st.session_state[f"res_fb_{plan['id']}_{n}"] = out
                    else:
                        db.save_day_research(plan["id"], n, lang, out["text"], out["sources"])
                        st.rerun()
                if weak_net and b2.button("📨 " + t("Araştırma Kutusu'na gönder"),
                                          key=f"box{plan['id']}_{n}"):
                    rid = db.add_request(user["id"], t("{subject} dersinde '{title}' konusunu "
                                                       "anlat ve güvenilir kaynaklar öner.",
                                                       subject=tsub(plan["subject"]), title=title),
                                         tsub(plan["subject"]), "", lang, client_id=None)
                    st.success(t("✅ Sorun alındı (#{id}). Yapay zekâ sunucuda araştırıyor; sayfayı "
                                 "kapatabilirsin. Cevap hazır olunca burada ve ana sayfada "
                                 "görünecek.", id=rid))
                fb = st.session_state.get(f"res_fb_{plan['id']}_{n}")
                if fb:
                    for src in fb["sources"]:
                        st.markdown(f"- [{src['title']}]({src['url']})")
    st.caption(t("Plan sabit değildir: yeni test sonuçlarına ve tamamladığın günlere göre "
                 "güncellenir."))
