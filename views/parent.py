import pandas as pd
import streamlit as st

from core import ui, ai, db, insights
from core.i18n import ai_lang, grade_label, t, tsub

user = db.get_user(st.session_state["uid"])
ui.page_header(f"👨‍👩‍👧 {t('Veli Paneli')}")

child = db.get_user(user["child_id"]) if user.get("child_id") else None
if not child:
    st.info(t("Hesabınıza bağlı bir öğrenci bulunamadı."))
    st.stop()

if not child["parent_consent"]:
    st.warning(t("🔒 {name} gelişim bilgilerini veliyle paylaşmaya henüz izin vermedi. "
                 "Çocuğun verileri yalnızca izinle gösterilir.", name=child["name"]))
    st.stop()

st.subheader(f"{child['name']} · {grade_label(child.get('grade'))}")
results = db.results_for(child["id"])
plan = db.latest_plan(child["id"])

c1, c2, c3 = st.columns(3)
c1.metric(t("Çözülen test"), len(results))
c2.metric(t("Son başarı"), f"%{results[0]['score']:.0f}" if results else "—")
c3.metric(t("EQUAL Puan"), child["points"])

if results:
    last = results[0]
    st.markdown("#### " + t("Son test: {subject}", subject=tsub(last["subject"])))
    col_topic, col_score = t("Konu"), t("Başarı (%)")
    df = pd.DataFrame({col_topic: list(last["topics"]), col_score: list(last["topics"].values())})
    st.bar_chart(df, x=col_topic, y=col_score, horizontal=True)
    for k, v in last["topics"].items():
        status = (t("🟢 İyi gelişim") if v >= 75 else t("🟡 Tekrar önerilir") if v >= 50
                  else t("🔴 Ek desteğe ihtiyaç var"))
        st.markdown(f"- **{k}:** {status}")

progress = t("Plan yok")
if plan:
    total = len(plan["plan"].get("gunler", []))
    progress = t("{done}/{total} gün tamamlandı", done=min(len(plan["done"]), total), total=total)
    st.progress(min(1.0, len(plan["done"]) / max(total, 1)), text=t("Öğrenme planı: {p}", p=progress))

if st.button(t("💡 AI önerisi al"), type="primary", disabled=not results):
    with st.spinner(t("Öneriler hazırlanıyor...")):
        st.info(ai.parent_advice(child, [(r["subject"], r["topics"]) for r in results[:3]],
                                 progress, ai_lang()))

st.divider()
st.subheader(t("🌟 Güçlü alanlar ve ilgi alanları"))
insights.render(child, user)

st.divider()
st.subheader("📄 " + t("Tam gelişim raporu"))
st.caption(t("Yapay zekâ çocuğunuzun test sonuçlarını, planını, öğretmen jurnalini ve platform "
             "kullanımını toplayıp size özel bir rapor hazırlar."))
insights.render_full_report(child, user)
