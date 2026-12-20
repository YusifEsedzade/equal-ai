import pandas as pd
import streamlit as st

from core import ui, ai, classes, db, insights
from core.i18n import ai_lang, grade_label, t, tsub

ui.page_header(f"👩‍🏫 {t('Öğretmen Paneli')}")
viewer = db.get_user(st.session_state["uid"])
tj, t1, t2, t3, t4 = st.tabs([t("📒 Sınıf jurnali"), t("📚 AI Ders Planı"), t("📊 Öğrenci Sonuçları"),
                              t("🌟 Güçlü alanlar ve ilgi alanları"), "🏆 " + t("Ödüller")])

# =================================================================== Sinif jurnali
with tj:
    my_specs = db.teacher_specs(viewer["id"])
    all_cls = classes.all_classes()

    # ---- Ders verdigim siniflar: mevcut siniflardan sec veya yeni sinif tanimla
    with st.expander("➕ " + t("Ders verdiğim sınıfları ekle"), expanded=not my_specs):
        mode = st.radio(t("Sınıf ekleme yolu"), [t("Mevcut sınıflardan seç"), t("Yeni sınıf tanımla")],
                        horizontal=True, key="j_mode")
        spec = None
        if mode == t("Mevcut sınıflardan seç"):
            keys = sorted(all_cls, key=lambda k: all_cls[k][0])
            if keys:
                labels = [f"{all_cls[k][0]} ({len(all_cls[k][1])})" for k in keys]
                k = keys[labels.index(st.selectbox(t("Sınıf / grup"), labels, key="j_pick"))]
                spec = classes.spec_from_user(all_cls[k][1][0])
            else:
                st.caption(t("Henüz öğrenci yok."))
        else:
            kind = st.radio(t("Tür"), [t("Okul"), t("Üniversite")], horizontal=True, key="j_kind")
            c1, c2, c3 = st.columns(3)
            if kind == t("Okul"):
                inst = classes.suggest(t("Okul adı"), classes.institutions("school"), "j_inst",
                                       col=c1, default=viewer.get("institution"))
                g_labels = [grade_label(f"{n}. sınıf") for n in range(1, 13)]
                g = g_labels.index(c2.selectbox(t("Sınıf"), g_labels, index=8, key="j_grade")) + 1
                sec = classes.suggest(t("Şube (isteğe bağlı)"),
                                      classes.sections(inst, f"{g}. sınıf"), "j_sec", col=c3)
                if inst:
                    spec = {"stage": classes.stage_for_grade(g), "institution": inst,
                            "grade": f"{g}. sınıf", "group_no": sec, "faculty": ""}
            else:
                inst = classes.suggest(t("Üniversite adı"), classes.institutions("uni"), "j_uni",
                                       col=c1)
                grp = classes.suggest(t("Grup numarası"), classes.uni_values("group_no", inst),
                                      "j_grp", col=c2)
                fac_labels = {t(f): f for f in classes.UNIVERSITY_FIELDS}
                fac = classes.suggest(t("Fakülte / Bölüm"), list(fac_labels), "j_fac", col=c3)
                if inst and grp:
                    spec = {"stage": "Üniversite", "institution": inst, "grade": None,
                            "group_no": grp, "faculty": fac_labels.get(fac, fac)}
        if st.button(t("Sınıfı ekle"), type="primary", disabled=not spec, key="j_add"):
            if classes.spec_key(spec) not in [classes.spec_key(s) for _, s in my_specs]:
                db.add_teacher_spec(viewer["id"], spec)
            st.rerun()

    if not my_specs:
        st.info(t("Jurnali görmek için önce ders verdiğiniz sınıfları ekleyin."))
    else:
        labels = [classes.spec_label(s) for _, s in my_specs]
        idx = labels.index(st.selectbox(t("Sınıf seç"), labels, key="j_cls"))
        row_id, spec = my_specs[idx]
        members = classes.members_of(spec)
        c1, c2 = st.columns([4, 1])
        c1.subheader(f"📒 {labels[idx]} · {t('{n} öğrenci', n=len(members))}")
        if c2.button(t("Sınıfı listemden çıkar"), key=f"j_rm_{row_id}"):
            db.remove_teacher_spec(row_id, viewer["id"])
            st.rerun()

        journal = db.journal_for([m["id"] for m in members])
        rows = []
        for m in members:
            res = db.results_for(m["id"])
            plan = db.latest_plan(m["id"])
            marks = [float(j["value"]) for j in journal
                     if j["student_id"] == m["id"] and j["kind"] == "mark"
                     and str(j["value"]).replace(".", "").isdigit()]
            rows.append({
                t("Öğrenci"): m["name"], t("Kullanıcı adı"): "@" + (m.get("username") or "—"),
                t("Çözülen test"): len(res),
                t("Ortalama başarı"): round(sum(r["score"] for r in res) / len(res)) if res else None,
                t("Son ders"): tsub(res[0]["subject"]) if res else "—",
                t("Plan"): f"{len(plan['done'])}/{len(plan['plan'].get('gunler', []))}" if plan else "—",
                t("EQUAL Puan"): m.get("points") or 0,
                t("Not ortalaması"): round(sum(marks) / len(marks), 1) if marks else None,
                t("Son giriş"): (max([r["created"] for r in res], default="") or "—")[:10],
            })
        if rows:
            st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch")
        else:
            st.caption(t("Bu sınıfta henüz öğrenci yok. Aşağıdan öğrenci yerleştirebilirsiniz."))

        left, right = st.columns(2)
        # ---- Jurnale not / yorum
        with left.container(border=True):
            st.markdown("**✏️ " + t("Jurnale yaz") + "**")
            if members:
                names = [f"{m['name']} · @{m.get('username')}" for m in members]
                who = members[names.index(st.selectbox(t("Öğrenci"), names, key="j_who"))]
                kinds = {"mark": t("Not"), "note": t("Yorum"), "absent": t("Devamsızlık")}
                kind_lbl = st.radio(t("Tür"), list(kinds.values()), horizontal=True, key="j_kindw")
                kind = [k for k, v in kinds.items() if v == kind_lbl][0]
                subj = st.text_input(t("Ders"), viewer.get("goal") or "", key="j_subj")
                value = st.select_slider(t("Not"), list(range(1, 11)), value=8, key="j_val") \
                    if kind == "mark" else ""
                comment = st.text_input(t("Yorum (isteğe bağlı)"), key="j_com")
                if st.button(t("Kaydet"), type="primary", key="j_save"):
                    db.add_journal(viewer["id"], who["id"], kind, subj.strip(), str(value),
                                   comment.strip())
                    st.success(t("Kaydedildi."))
                    st.rerun()
            else:
                st.caption("—")
        # ---- Ogrenciyi bu sinifa yerlestir (sinifi/grubu bilinmeyenler once)
        with right.container(border=True):
            st.markdown("**➕ " + t("Öğrenciyi bu sınıfa yerleştir") + "**")
            member_ids = {m["id"] for m in members}
            cands = [s for s in db.list_users("Öğrenci") if s["id"] not in member_ids]
            cands.sort(key=lambda s: (classes.class_key(s) is not None, s["name"]))
            if cands:
                cl = [f"{s['name']} · @{s.get('username') or '—'} · "
                      + (classes.class_label(s) if classes.class_key(s) else t("sınıfı belli değil"))
                      for s in cands]
                pick = cands[cl.index(st.selectbox(t("Öğrenci seç"), cl, key="j_place"))]
                st.caption(t("Öğrencinin okul, sınıf ve şube/grup bilgisi bu sınıfa göre güncellenir."))
                if st.button(t("Bu sınıfa yerleştir"), key="j_place_btn"):
                    classes.assign(pick["id"], spec)
                    db.log_ai("Öğretmen", f"@{viewer['username']} öğrenciyi sınıfa yerleştirdi: "
                                          f"@{pick.get('username')} → {labels[idx]}")
                    st.success(t("Kaydedildi."))
                    st.rerun()
            else:
                st.caption("—")
            if members:
                rm_names = [f"{m['name']} · @{m.get('username')}" for m in members]
                rm = members[rm_names.index(st.selectbox(t("Sınıftan çıkarılacak öğrenci"), rm_names,
                                                          key="j_rmstu"))]
                if st.button(t("Sınıftan çıkar"), key="j_rm_btn"):
                    db.remove_from_class(rm["id"])
                    st.rerun()

        # ---- Son jurnal kayitlari
        if journal:
            st.markdown("**🗒️ " + t("Son jurnal kayıtları") + "**")
            kinds = {"mark": t("Not"), "note": t("Yorum"), "absent": t("Devamsızlık")}
            st.dataframe(pd.DataFrame([{
                t("Tarih"): j["created"][:16], t("Öğrenci"): j["student"],
                t("Tür"): kinds.get(j["kind"], j["kind"]), t("Ders"): j.get("subject") or "—",
                t("Not"): j["value"] if j["kind"] == "mark" else "",
                t("Yorum"): j.get("comment") or "", t("Öğretmen"): j.get("teacher") or ""}
                for j in journal[:50]]), hide_index=True, width="stretch")

        # ---- Ogrenci icin AI raporu
        if members:
            st.divider()
            st.markdown("#### 📄 " + t("Öğrenci için AI gelişim raporu"))
            names = [f"{m['name']} · @{m.get('username')}" for m in members]
            stu = members[names.index(st.selectbox(t("Öğrenci seç"), names, key="j_rep"))]
            insights.render_full_report(stu, viewer)

with t1:
    st.write(t("Konuyu yaz; yapay zekâ ders planı, farklı seviyelerde etkinlikler ve mini test "
               "hazırlasın."))
    c1, c2, c3 = st.columns(3)
    topic = c1.text_input(t("Konu"), t("Hücre ve organelleri"))
    grade = c2.text_input(t("Sınıf"), t("7. sınıf"))
    minutes = c3.number_input(t("Süre (dk)"), 20, 120, 40, step=5)
    level_labels = [t(x) for x in ("Temel", "Orta", "İleri")]
    levels = st.multiselect(t("Seviyeler"), level_labels, placeholder=t("Seçin..."), default=level_labels)
    if st.button(t("Ders planı hazırla"), type="primary"):
        with st.spinner(t("Ders planı hazırlanıyor...")):
            st.session_state["lesson"] = ai.teacher_lesson(
                topic, grade, minutes, levels or [t("Orta")], ai_lang())
    if st.session_state.get("lesson"):
        st.markdown(st.session_state["lesson"])
        st.download_button(t("📥 Planı indir"), st.session_state["lesson"],
                           "ders_plani.md", "text/markdown")

with t2:
    # Sinif filtresi: ayni okul/sinif/sube veya universite grubu
    all_cls = classes.all_classes()
    keys = sorted(all_cls, key=lambda k: all_cls[k][0])
    labels = [t("Tüm sınıflar")] + [f"{all_cls[k][0]} ({len(all_cls[k][1])})" for k in keys]
    choice = labels.index(st.selectbox(t("Sınıf / grup"), labels, key="t_cls"))
    pool = all_cls[keys[choice - 1]][1] if choice else db.list_users("Öğrenci")
    rows = []
    for s in pool:
        res = db.results_for(s["id"])
        plan = db.latest_plan(s["id"])
        rows.append({
            t("Öğrenci"): s["name"],
            t("Sınıf"): grade_label(s.get("grade")),
            t("Okul"): s.get("institution") or "—",
            t("İnternet"): t(s["internet"]) if s.get("internet") else "—",
            t("Son ders"): tsub(res[0]["subject"]) if res else "—",
            t("Zorluk"): t(res[0]["level"]) if res and res[0].get("level") else "—",
            t("Son başarı (%)"): round(res[0]["score"]) if res else None,
            t("Zayıf konular"): ", ".join(k for k, v in res[0]["topics"].items() if v < 50) if res else "—",
            t("Plan"): f"{len(plan['done'])}/{len(plan['plan'].get('gunler', []))}" if plan else "—",
            t("Puan"): s["points"],
        })
    if not rows:
        st.info(t("Henüz öğrenci yok."))
    else:
        df = pd.DataFrame(rows)
        st.dataframe(df, width="stretch", hide_index=True)
        chart = df.dropna(subset=[t("Son başarı (%)")])
        if not chart.empty:
            st.bar_chart(chart, x=t("Öğrenci"), y=t("Son başarı (%)"))
        if st.button(t("🧠 AI sınıf analizi"), type="primary"):
            with st.spinner(t("Sınıf analiz ediliyor...")):
                st.markdown(ai.class_summary(rows, ai_lang()))

with t3:
    students = db.list_users("Öğrenci")
    if not students:
        st.info(t("Henüz öğrenci yok."))
    else:
        names = [f"{s['name']} · {grade_label(s.get('grade'))}" for s in students]
        pick = students[names.index(st.selectbox(t("Öğrenci seç"), names))]
        insights.render(pick, viewer)


# =================================================================== Oduller
with t4:
    from core import rewards as rw

    specs = db.teacher_specs(viewer["id"])
    if not specs:
        st.info(t("Jurnali görmek için önce ders verdiğiniz sınıfları ekleyin."))
    else:
        my_ids = {m["id"] for _, sp in specs for m in classes.members_of(sp)}
        # ---- Teslim edilecek hediyeler
        st.markdown("#### 🎁 " + t("Teslim edilecek hediyeler"))
        pending = db.claims(my_ids, status="pending")
        if not pending:
            st.caption(t("Bekleyen hediye yok."))
        for c in pending:
            c1, c2 = st.columns([4, 1])
            c1.markdown(f"{c['emoji']} **{c['student']}** — {t(c['title'])} · "
                        f"<span class='eq-muted'>{c['created'][:10]}</span>", unsafe_allow_html=True)
            if c2.button("✅ " + t("Teslim edildi"), key=f"deliv_{c['id']}"):
                db.set_claim_status(c["id"], "delivered", viewer["id"])
                st.rerun()
        promos = [c for c in db.claims(my_ids) if c["kind"] == "promo"]
        if promos:
            with st.expander("🎟️ " + t("Öğrencilerin aldığı promokodlar ({n})", n=len(promos))):
                for c in promos:
                    st.markdown(f"- {c['student']}: {t(c['title'])} · `{c['code']}` · {c['expires']}")

        # ---- Onur unvanlari
        st.divider()
        st.markdown("#### 🏆 " + t("Onur unvanları"))
        c1, c2 = st.columns(2)
        per_labels = [t("Son 3 ay"), t("Yıllık")]
        period = ["quarter", "year"][per_labels.index(c1.radio(t("Dönem"), per_labels,
                                                                horizontal=True, key="aw_per"))]
        spec_labels = [classes.spec_label(sp) for _, sp in specs]
        si = spec_labels.index(c2.selectbox(t("Sınıf / grup"), spec_labels, key="aw_cls"))
        cls_label = spec_labels[si]
        members = classes.members_of(specs[si][1])
        rows = rw.standings(members, period)
        _, plabel = rw.period_info(period)
        if not rows:
            st.caption(t("Henüz öğrenci yok."))
        else:
            import pandas as pd
            st.dataframe(pd.DataFrame([{
                t("Öğrenci"): r["name"], t("Toplanan puan"): r["points"],
                t("Öğrenme etkinliği"): r["activity"], t("Aktif gün"): r["days"],
                t("Test ortalaması"): r["accuracy"],
                t("İlerleme"): r["improvement"],
                t("Toplam puan (0-100)"): r["score"]} for r in rows]),
                hide_index=True, width="stretch")
            ckey = str(classes.spec_key(specs[si][1]))
            given = {a["category"]: a for a in db.awards()
                     if a["class_key"] == ckey and a["period_label"] == plabel}
            st.markdown(f"**{t('Adaylar')} · {plabel}**")
            for key, w in rw.winners(rows).items():
                label = t(rw.category_label(key, period))
                c1, c2 = st.columns([4, 1])
                if key in given:
                    c1.markdown(f"✅ **{label}** — {given[key]['student']}")
                    continue
                c1.markdown(f"**{label}** — {w['name']}")
                if c2.button(t("Onayla ve ilan et"), key=f"aw_{period}_{si}_{key}"):
                    db.give_award(w["id"], ckey, cls_label, period, plabel, key, w["score"],
                                  viewer["id"])
                    st.toast(t("Unvan verildi! Öğrenci ve velisi görebilir. 🎉"))
                    st.rerun()
            st.caption(t("Adayları sistem hesaplar, kararı siz verirsiniz. Ölçütler: %30 puan, %25 "
                         "test doğruluğu, %20 düzenli çalışma, %15 öğrenme etkinliği, %10 ilerleme."))
