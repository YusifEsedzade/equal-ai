"""Yonetim Paneli: yalnizca yonetici (Admin) tum ogrenci ve ogretmen verilerini gorur."""
import pandas as pd
import streamlit as st

from core import ui, avatar, classes, db, demo, insights
from core.i18n import grade_label, t, tsub

admin = db.get_user(st.session_state.get("uid")) if st.session_state.get("uid") else None
if not admin or admin.get("role") != "Admin":
    st.error(t("Bu sayfayı yalnızca yönetici görebilir."))
    st.stop()

ui.page_header("🛡️ " + t("Yönetim Paneli"), "🔒 " + t("Yönetici erişimi: veriler gizlidir, yalnızca eğitim desteği için kullanın."))

users = [u for u in db.list_users() if u["role"] != "Admin"]
students = [u for u in users if u["role"] == "Öğrenci"]
teachers = [u for u in users if u["role"] == "Öğretmen"]
parents = [u for u in users if u["role"] == "Veli"]
results = db.all_results()
cnt = db.counts()

c = st.columns(6)
c[0].metric(t("Öğrenciler"), len(students))
c[1].metric(t("Öğretmenler"), len(teachers))
c[2].metric(t("Veliler"), len(parents))
c[3].metric(t("Çözülen test"), len(results))
c[4].metric(t("Araştırma sorusu"), cnt["requests"])
c[5].metric(t("Yapay zekâ işlemi"), cnt["ai"])
st.page_link("views/equity.py", label=t("Eşitlik Göstergelerini aç"), icon=":material/arrow_forward:")

tab_users, tab_student, tab_teachers, tab_stats, tab_rewards, tab_manage = st.tabs([
    t("👥 Tüm kullanıcılar"), t("🧑‍🎓 Öğrenci detayları"), t("👩‍🏫 Öğretmenler"),
    t("📊 İstatistikler"), "🎁 " + t("Ödüller"), t("⚙️ Hesap yönetimi")])

by_id = {u["id"]: u for u in users}

# ------------------------------------------------------------------ Tum kullanicilar
with tab_users:
    c1, c2 = st.columns(2)
    roles = ["Tümü", "Öğrenci", "Öğretmen", "Veli"]
    role_labels = [t(r) for r in roles]
    role = roles[role_labels.index(c1.selectbox(t("Rol"), role_labels))]
    q = c2.text_input(t("Ara (ad veya kullanıcı adı)")).strip().lower()
    rows = []
    for u in users:
        if role != "Tümü" and u["role"] != role:
            continue
        if q and q not in (u["name"] or "").lower() and q not in (u.get("username") or ""):
            continue
        child = by_id.get(u.get("child_id"))
        rows.append({
            t("Ad Soyad"): u["name"], t("Kullanıcı adı"): "@" + (u.get("username") or "—"),
            t("Rol"): t(u["role"]),
            t("Eğitim kademesi"): t(u["stage"]) if u.get("stage") else "—",
            t("Sınıf"): grade_label(u.get("grade")) or "—",
            t("Okul"): u.get("institution") or "—",
            t("Sınıf / grup"): classes.class_label(u) if classes.class_key(u) else "—",
            t("Öğrenme dili"): u.get("language") or "—",
            t("İnternet"): t(u["internet"]) if u.get("internet") else "—",
            t("EQUAL Puan"): u.get("points") or 0,
            t("Veli izni"): ("✅" if u["parent_consent"] else "❌") if u["role"] == "Öğrenci" else "",
            t("Bağlı öğrenci"): child["name"] if child else "",
            t("Durum"): t("✅ Aktif") if u.get("active", 1) else t("🚫 Engelli"),
            t("Kayıt tarihi"): (u.get("created") or "")[:16],
        })
    st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch")
    if rows:
        st.download_button(t("📥 Listeyi indir (CSV)"),
                           pd.DataFrame(rows).to_csv(index=False).encode("utf-8-sig"),
                           "equal_ai_kullanicilar.csv", "text/csv")

    # Giris kilitleri (3 hatali sifre -> 1 saat)
    locked = db.locked_accounts()
    st.markdown("**🔐 " + t("Kilitli girişler") + "**")
    if not locked:
        st.caption(t("Şu anda kilitli hesap yok."))
    for lk in locked:
        c1, c2 = st.columns([4, 1])
        import time as _time
        c1.markdown(f"@{lk['username']} · " + t("Kalan süre: {m} dakika",
                                                m=int((lk["locked_until"] - _time.time()) // 60) + 1))
        if c2.button(t("Kilidi aç"), key=f"unlock_{lk['username']}"):
            db.reset_fails(lk["username"])
            db.log_ai("Yönetici", f"@{admin['username']} giriş kilidini açtı: @{lk['username']}")
            st.rerun()

# ------------------------------------------------------------------ Ogrenci detaylari
with tab_student:
    if not students:
        st.info(t("Henüz öğrenci yok."))
    else:
        names = [f"{s['name']} · @{s.get('username') or ''}" for s in students]
        s = students[names.index(st.selectbox(t("Öğrenci seç"), names))]
        # Seffaflik kaydi: yonetici baska bir ogrenciyi sectiginde yazilir
        if "admin_viewed" not in st.session_state:
            st.session_state["admin_viewed"] = s["id"]
        elif st.session_state["admin_viewed"] != s["id"]:
            db.log_ai("Yönetici", f"@{admin['username']} öğrenci verilerini inceledi: @{s.get('username')}")
            st.session_state["admin_viewed"] = s["id"]

        st.markdown("#### " + t("Profil bilgileri"))
        declared = s.get("interests") or {}
        parent_names = [p["name"] for p in parents if p.get("child_id") == s["id"]]
        info = {
            t("Ad Soyad"): s["name"], t("Kullanıcı adı"): "@" + (s.get("username") or ""),
            t("Yaş"): s.get("age"), t("Eğitim kademesi"): t(s["stage"]) if s.get("stage") else "—",
            t("Sınıf"): grade_label(s.get("grade")), t("Okul"): s.get("institution") or "—",
            t("Fakülte / Bölüm"): t(s["faculty"]) if s.get("faculty") else "—",
            t("İxtisas / program"): s.get("specialty") or "—",
            t("Derece"): t(s["degree"]) if s.get("degree") else "—",
            t("Grup numarası"): s.get("group_no") or "—",
            t("Öğrenme dili"): s.get("language"),
            t("İnternet"): t(s["internet"]) if s.get("internet") else "—",
            t("Öğrenme ihtiyaçları"): ", ".join(t(x) for x in s.get("needs", [])) or "—",
            t("Hedefin ne?"): s.get("goal") or "—",
            t("İlgi alanların"): ", ".join([t(x) for x in declared.get("list", [])] +
                                           ([declared["other"]] if declared.get("other") else []))
                                  or "—",
            t("Bağlantı kodu"): s.get("link_code") or "—",
            t("Veli izni"): "✅" if s["parent_consent"] else "❌",
            t("Veliler"): ", ".join(parent_names) or "—",
            t("EQUAL Puan"): s.get("points"),
        }
        st.dataframe(pd.DataFrame({"": list(info), " ": [str(v) for v in info.values()]}),
                     hide_index=True, width="stretch")

        st.markdown("#### " + t("Test sonuçları"))
        res = db.results_for(s["id"])
        if res:
            st.dataframe(pd.DataFrame([{
                t("Ders"): tsub(r["subject"]),
                t("Zorluk"): t(r["level"]) if r.get("level") else "—",
                t("Başarı (%)"): round(r["score"]),
                t("Zayıf konular"): ", ".join(k for k, v in r["topics"].items() if v < 50) or "—",
                t("Tarih"): r["created"][:16]} for r in res]), hide_index=True, width="stretch")
        else:
            st.caption("—")
        plan = db.latest_plan(s["id"])
        if plan:
            total = len(plan["plan"].get("gunler", []))
            st.progress(min(1.0, len(plan["done"]) / max(total, 1)),
                        text=t("Öğrenme planı: {p}", p=t("{done}/{total} gün tamamlandı",
                                                         done=min(len(plan["done"]), total), total=total)))

        st.markdown("#### " + t("🌟 Güçlü alanlar ve ilgi alanları"))
        insights.render(s, admin)
        st.markdown("#### 📄 " + t("Tam gelişim raporu"))
        insights.render_full_report(s, admin)

# ------------------------------------------------------------------ Ogretmenler
with tab_teachers:
    if not teachers:
        st.info("—")
    else:
        st.dataframe(pd.DataFrame([{
            t("Ad Soyad"): u["name"], t("Kullanıcı adı"): "@" + (u.get("username") or ""),
            t("Branş"): u.get("goal") or "—", t("Öğrenme dili"): u.get("language") or "—",
            t("Kayıt tarihi"): (u.get("created") or "")[:16]} for u in teachers]),
            hide_index=True, width="stretch")

# ------------------------------------------------------------------ Istatistikler
with tab_stats:
    if not results:
        st.info(t("Henüz yeterli veri yok. Öğrenci test çözdükçe ve platformu kullandıkça bu "
                  "bölüm dolacak."))
    else:
        df = pd.DataFrame([{"subject": tsub(r["subject"]), "score": r["score"],
                            "day": r["created"][:10]} for r in results])
        left, right = st.columns(2)
        with left:
            st.markdown("**" + t("Derslere göre ortalama başarı") + "**")
            avg = df.groupby("subject")["score"].mean().round().reset_index()
            avg.columns = [t("Ders"), t("Başarı (%)")]
            st.bar_chart(avg, x=t("Ders"), y=t("Başarı (%)"), horizontal=True)
        with right:
            st.markdown("**" + t("Günlere göre çözülen test") + "**")
            per_day = df.groupby("day").size().reset_index()
            per_day.columns = [t("Gün"), t("Test sayısı")]
            st.bar_chart(per_day, x=t("Gün"), y=t("Test sayısı"))
    # Siniflar ve ogretmenleri
    st.markdown("**🏫 " + t("Sınıflar ve öğretmenleri") + "**")
    cls_all = classes.all_classes()
    tmap = {}
    for tid, sp in db.all_teacher_specs():
        k = classes.spec_key(sp)
        tname = by_id.get(tid, {}).get("name", "?")
        tmap.setdefault(k, []).append(tname)
    keys = set(cls_all) | set(k for k in tmap if k)
    if keys:
        st.dataframe(pd.DataFrame([{
            t("Sınıf / grup"): cls_all[k][0] if k in cls_all else "—",
            t("Öğrenciler"): len(cls_all[k][1]) if k in cls_all else 0,
            t("Öğretmenler"): ", ".join(tmap.get(k, [])) or "—"} for k in keys]),
            hide_index=True, width="stretch")
    else:
        st.caption("—")
    st.markdown("**" + t("🔍 Şeffaflık kaydı") + "**")
    logs = db.recent_logs(50)
    if logs:
        st.dataframe(pd.DataFrame(logs).rename(columns={
            "module": t("Modül"), "summary": t("İstek özeti"), "created": t("Zaman (UTC)")}),
            hide_index=True, width="stretch")

# ------------------------------------------------------------------ Hesap yonetimi
with tab_manage:
    with st.expander("🧪 " + t("Demo verisi: herkesi sil ve örnek verileri kur")):
        st.warning(t("Yönetici dışındaki TÜM hesaplar ve verileri (testler, planlar, jurnal, "
                     "raporlar, istekler) silinir; yerine 10 öğrenci, 3 öğretmen ve 10 veli "
                     "eklenir. Tüm demo şifreleri: equal123"))
        ok1 = st.checkbox(t("Anladım, yönetici dışındaki herkes silinsin."), key="demo_ok")
        typed = st.text_input(t("Onaylamak için SIL yazın"), key="demo_typed")
        if st.button(t("🧪 Demo verisini kur"), type="primary",
                     disabled=not (ok1 and typed.strip().upper() in ("SIL", "SİL"))):
            demo.reset_demo()
            db.log_ai("Yönetici", f"@{admin['username']} demo verisini yeniden kurdu")
            st.session_state["demo_done"] = True
            st.rerun()
        if st.session_state.pop("demo_done", False):
            st.success(t("Demo verisi kuruldu. Tüm şifreler: equal123"))
        rows = demo.credentials()
        st.dataframe([{t("Kullanıcı adı"): u, t("Ad Soyad"): n, t("Rol"): t(r), t("Okul"): o}
                      for u, n, r, o in rows], hide_index=True, width="stretch")

    if not users:
        st.info("—")
    else:
        labels = [f"{'🚫 ' if not u.get('active', 1) else ''}{u['name']} · @{u.get('username') or '—'}"
                  f" · {t(u['role'])}" for u in users]
        target = users[labels.index(st.selectbox(t("Kullanıcı seç"), labels, key="manage_user"))]
        tid, tname = target["id"], target.get("username") or ""
        active = bool(target.get("active", 1))
        st.markdown(f"**{target['name']}** · @{tname} · {t(target['role'])} · "
                    + (t("✅ Aktif") if active else t("🚫 Engelli")))

        # 1) Profil
        with st.expander("✏️ " + t("Profili düzenle")):
            with st.form(f"edit_{tid}"):
                new_name = st.text_input(t("Ad Soyad"), target["name"] or "")
                new_grade = st.text_input(t("Sınıf / Kurs"), target.get("grade") or "")
                if st.form_submit_button(t("Kaydet"), type="primary"):
                    if new_name.strip():
                        db.update_profile(tid, new_name.strip(), new_grade.strip())
                        db.log_ai("Yönetici", f"@{admin['username']} profili düzenledi: @{tname}")
                        st.success(t("Kaydedildi."))
                        st.rerun()

        # 1b) Profil sekli (uygunsuz fotograflarin kaldirilmasi)
        with st.expander("🖼️ " + t("Profil şekli")):
            st.markdown(avatar.html(target, 90), unsafe_allow_html=True)
            if target.get("avatar"):
                if st.button("🗑️ " + t("Profil şeklini kaldır"), key=f"rmav_{tid}"):
                    db.remove_avatar(tid)
                    db.log_ai("Yönetici", f"@{admin['username']} profil şeklini kaldırdı: @{tname}")
                    st.success(t("Kaydedildi."))
                    st.rerun()
            else:
                st.caption(t("Profil şekli yok; baş harfler gösteriliyor."))

        # 2) Veli-ogrenci baglantisi
        if target["role"] == "Veli":
            with st.expander("🔗 " + t("Bağlı öğrenciyi değiştir")):
                opts = [None] + [s["id"] for s in students]
                names = {None: t("Bağlantı yok")} | {s["id"]: f"{s['name']} · @{s.get('username')}"
                                                       for s in students}
                cur = target.get("child_id") if target.get("child_id") in opts else None
                choice = st.selectbox(t("Bağlı öğrenci"), opts, index=opts.index(cur),
                                      format_func=names.get, key=f"link_{tid}")
                if st.button(t("Kaydet"), key=f"linkbtn_{tid}"):
                    db.set_parent_link(tid, choice)
                    db.log_ai("Yönetici", f"@{admin['username']} veli bağlantısını değiştirdi: @{tname}")
                    st.success(t("Kaydedildi."))
                    st.rerun()

        # 3) Sifre sifirlama
        with st.expander("🔑 " + t("Şifre sıfırla")):
            with st.form(f"pw_{tid}", clear_on_submit=True):
                new_pw = st.text_input(t("Yeni şifre"), type="password",
                                       help=t("En az 6 karakter"), autocomplete="new-password")
                ok = st.form_submit_button(t("Şifreyi değiştir"), type="primary")
            if ok:
                if len(new_pw.strip()) < 6:
                    st.error(t("Şifre en az 6 karakter olmalı."))
                else:
                    db.set_password(tid, new_pw)
                    db.log_ai("Yönetici", f"@{admin['username']} şifre sıfırladı: @{tname}")
                    st.success(t("Şifre değiştirildi: @{username}", username=tname))

        # 4) Engelle / engeli kaldir
        with st.expander("🚫 " + t("Hesabı engelle / engeli kaldır")):
            st.caption(t("Engellenen kullanıcı giriş yapamaz; verileri silinmez."))
            if active:
                if st.button(t("🚫 Hesabı engelle"), key=f"block_{tid}"):
                    db.set_active(tid, False)
                    db.log_ai("Yönetici", f"@{admin['username']} hesabı engelledi: @{tname}")
                    st.rerun()
            elif st.button(t("✅ Engeli kaldır"), key=f"unblock_{tid}", type="primary"):
                db.set_active(tid, True)
                db.log_ai("Yönetici", f"@{admin['username']} engeli kaldırdı: @{tname}")
                st.rerun()

        # 5) Kalici silme (onayli)
        with st.expander("🗑️ " + t("Hesabı kalıcı olarak sil")):
            st.warning(t("Bu işlem geri alınamaz: hesap ve tüm verileri (test sonuçları, "
                         "planlar, paketler, araştırma istekleri, analizler) kalıcı olarak "
                         "silinir."))
            sure = st.checkbox(t("Bu hesabın ve tüm verilerinin kalıcı olarak silineceğini "
                                 "anlıyorum."), key=f"sure_{tid}")
            typed = st.text_input(t("Onaylamak için kullanıcı adını yazın: {username}",
                                    username=tname), key=f"typed_{tid}")
            if st.button(t("🗑️ Kalıcı olarak sil"), key=f"del_{tid}",
                         disabled=not (sure and typed.strip().lower() == tname)):
                if db.delete_user(tid):
                    db.log_ai("Yönetici", f"@{admin['username']} hesabı sildi: @{tname}")
                    st.session_state["deleted_msg"] = tname
                    st.rerun()
        if st.session_state.get("deleted_msg"):
            st.success(t("Hesap silindi: @{username}", username=st.session_state.pop("deleted_msg")))


# ------------------------------------------------------------------ Oduller
with tab_rewards:
    from core import rewards as rw

    st.markdown("#### 🎁 " + t("Ödül kataloğu"))
    st.caption(t("İş ortaklarını ve puan eşiklerini buradan düzenleyin. Gerçek bir iş ortağının "
                 "adını yalnızca anlaşma yapıldıktan sonra yazın. Tür: promo = promokod (hemen "
                 "verilir), book = kitap, accessory = hediye (öğretmen teslim eder)."))
    cat = db.rewards(active_only=False)
    cols = ["id", "emoji", "title", "partner", "kind", "points", "description", "code_prefix",
            "active"]
    df = pd.DataFrame([{k: r.get(k) for k in cols} for r in cat], columns=cols)
    df["active"] = df["active"].astype(bool)
    edited = st.data_editor(
        df, num_rows="dynamic", hide_index=True, width="stretch", key="rw_editor",
        column_config={
            "id": st.column_config.NumberColumn("ID", disabled=True),
            "emoji": st.column_config.TextColumn("🙂", width="small"),
            "title": st.column_config.TextColumn(t("Ödül"), required=True),
            "partner": st.column_config.TextColumn(t("İş ortağı")),
            "kind": st.column_config.SelectboxColumn(t("Tür"), options=["promo", "book", "accessory"],
                                                     required=True),
            "points": st.column_config.NumberColumn(t("Puan eşiği"), min_value=1, step=10,
                                                    required=True),
            "description": st.column_config.TextColumn(t("Açıklama")),
            "code_prefix": st.column_config.TextColumn(t("Kod öneki")),
            "active": st.column_config.CheckboxColumn(t("Aktif"))})
    if st.button("💾 " + t("Kataloğu kaydet"), type="primary"):
        n = 0
        for row in edited.to_dict("records"):
            if not str(row.get("title") or "").strip() or not row.get("points"):
                continue
            data = {k: row.get(k) for k in cols if k != "id"}
            data["points"] = int(data["points"])
            data["active"] = 0 if row.get("active") is False else 1
            data["kind"] = data.get("kind") or "accessory"
            rid = row.get("id")
            db.save_reward(data, int(rid) if rid == rid and rid else None)
            n += 1
        db.log_ai("Yönetici", f"Ödül kataloğu güncellendi ({n})")
        st.success(t("Kaydedildi."))
        st.rerun()

    st.markdown("#### 🧾 " + t("Alınan ödüller"))
    allc = db.claims()
    if allc:
        st.dataframe(pd.DataFrame([{
            t("Öğrenci"): c["student"], t("Ödül"): f"{c['emoji']} {t(c['title'])}",
            t("İş ortağı"): c["partner"], t("Kod"): c["code"] or "—",
            t("Durum"): {"ready": "🎟️", "pending": "⏳", "delivered": "✅"}.get(c["status"], c["status"]),
            t("Tarih"): c["created"][:10]} for c in allc]), hide_index=True, width="stretch")
    else:
        st.caption(t("Henüz ödül alınmadı."))

    st.markdown("#### 🏆 " + t("Verilen onur unvanları"))
    aw = db.awards()
    if aw:
        st.dataframe(pd.DataFrame([{
            t("Öğrenci"): a["student"], t("Unvan"): t(rw.category_label(a["category"], a["period"])),
            t("Sınıf / grup"): a["class_label"], t("Dönem"): a["period_label"],
            t("Tarih"): a["created"][:10]} for a in aw]), hide_index=True, width="stretch")
    else:
        st.caption(t("Henüz onur unvanı verilmedi."))
