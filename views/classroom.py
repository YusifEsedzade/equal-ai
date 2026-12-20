"""Sinifim: ayni okul/sinif/sube veya ayni universite grubundaki ogrenciler."""
import streamlit as st

from core import avatar, classes, db, ui
from core.i18n import grade_label, t

user = db.get_user(st.session_state["uid"])
ui.page_header("👥 " + t("Sınıfım"))

stage = user.get("stage")
key = classes.class_key(user)

# ------------------------------------------------------------- Sinif bilgisi yoksa
if not key:
    if stage not in classes.SCHOOL_STAGES and stage != "Üniversite":
        st.info(t("Sınıf sistemi okul ve üniversite öğrencileri içindir."))
        st.stop()
    st.info(t("Sınıfını bulabilmemiz için okul/üniversite ve sınıf/grup bilgilerini ekle."))
    with st.container(border=True):
        c1, c2 = st.columns(2)
        if stage in classes.SCHOOL_STAGES:
            inst = classes.suggest(t("Okul adı"), classes.institutions("school"), "cls_inst",
                                   col=c1, default=user.get("institution"))
            grade = classes.suggest(t("Sınıf"), [f"{g}. sınıf" for g in range(1, 13)],
                                    "cls_grade", col=c2, default=user.get("grade"))
            group = classes.suggest(t("Şube (isteğe bağlı)"), classes.sections(inst, grade),
                                    "cls_group", col=c1,
                                    default=user.get("group_no"))
            faculty = None
        else:
            inst = classes.suggest(t("Üniversite adı"), classes.institutions("uni"), "cls_inst",
                                   col=c1, default=user.get("institution"))
            group = classes.suggest(t("Grup numarası"), classes.uni_values("group_no", inst),
                                    "cls_group", col=c2,
                                    default=user.get("group_no"))
            grade, faculty = user.get("grade"), None
        if st.button(t("Kaydet"), type="primary", disabled=not (inst and (group or grade))):
            db.update_class_info(user["id"], inst, grade, group, faculty)
            st.rerun()
    st.stop()

# ------------------------------------------------------------- Sinif
members = classes.classmates(user)
st.subheader("🏫 " + classes.class_label(user))
st.caption(t("{n} öğrenci", n=len(members)))

# Onur panosu: ogretmenin onayladigi unvanlar
from core import rewards as rw  # noqa: E402

wall = [a for a in db.awards() if a["class_key"] == str(key)]
if wall:
    st.markdown("#### 🏆 " + t("Sınıfımın onur panosu"))
    wcols = st.columns(min(3, len(wall)))
    for i, a in enumerate(wall[:3]):
        wcols[i].markdown(f'<div class="eq-tile" style="--c1:#F59E0B;--c2:#EA580C;min-height:110px">'
                          f'<div class="e">🏆</div><div class="t">{ui.esc(a["student"])}</div>'
                          f'<div class="d">{t(rw.category_label(a["category"], a["period"]))} · '
                          f'{a["period_label"]}</div></div>', unsafe_allow_html=True)

with st.container(border=True):
    share = st.toggle(t("Sınıf arkadaşlarım bilgilerimi görebilsin (adım ve soyadım her zaman "
                        "görünür)"), value=bool(user.get("share_profile", 1)))
    if share != bool(user.get("share_profile", 1)):
        db.set_share(user["id"], share)
        st.rerun()
    st.caption(t("Kapatırsan sınıf arkadaşların yalnızca adını ve soyadını görür; puanın, "
                 "ilgi alanların ve diğer bilgilerin gizlenir. Öğretmen ve velin etkilenmez."))

cols = st.columns(3)
for i, m in enumerate(sorted(members, key=lambda x: (x["id"] != user["id"], x["name"]))):
    with cols[i % 3].container(border=True):
        me = m["id"] == user["id"]
        visible = me or bool(m.get("share_profile", 1))
        you = f" · <i>{ui.esc(t('sen'))}</i>" if me else ""
        st.markdown(f'<div style="display:flex;gap:10px;align-items:center">'
                    f'{avatar.html(m, 44, show_photo=visible)}<b>{ui.esc(m["name"])}</b>{you}</div>',
                    unsafe_allow_html=True)
        if not m.get("share_profile", 1) and not me:
            st.caption("🔒 " + t("Bilgilerini gizledi"))
            continue
        st.caption(f"@{m.get('username') or '—'} · {grade_label(m.get('grade'))}")
        if m.get("specialty"):
            st.caption(m["specialty"])
        st.markdown(f"⭐ {m.get('points') or 0} {t('EQUAL Puan')} · "
                    f"📝 {len(db.results_for(m['id']))} {t('test')}")
        badges = db.badges(m.get("points") or 0)
        if badges:
            st.caption(" ".join(t(b) for b in badges))
        interests = (m.get("interests") or {}).get("list", [])
        if interests:
            st.caption("❤️ " + ", ".join(t(x) for x in interests[:4]))
        if me and not m.get("share_profile", 1):
            st.caption("🔒 " + t("Bilgilerin sınıf arkadaşlarından gizli"))
