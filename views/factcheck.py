"""Dijital okuryazarlik: 'Bu bilgi doğru mu?' - internette gorulen bilginin kontrolu."""
import streamlit as st

from core import ai, db, ui
from core.i18n import ai_lang, t

user = db.get_user(st.session_state["uid"])
ui.page_header("🔎 " + t("Bu bilgi doğru mu?"), t("İnternette veya sosyal medyada gördüğün bir bilgiyi yapıştır: yapay zekâ güvenilir "
             "kaynaklarda araştırır, sonucu kaynaklarıyla gösterir ve bir dahaki sefere kendin "
             "nasıl kontrol edebileceğini öğretir."))

VERDICT = {
    "dogru": ("✅", "Doğru bilgi", "#15803D", "#F0FDF4"),
    "yanlis": ("❌", "Yanlış bilgi", "#B91C1C", "#FEF2F2"),
    "kismen": ("⚠️", "Kısmen doğru", "#B45309", "#FFFBEB"),
    "belirsiz": ("❔", "Belirsiz / kanıt yetersiz", "#475569", "#F1F5F9"),
}
EXAMPLES = ["Çin Seddi uzaydan çıplak gözle görülebilir.",
            "İnsanlar beyinlerinin sadece %10'unu kullanır.",
            "Bal doğru saklanırsa yüzyıllarca bozulmaz."]

left, right = st.columns([3, 2])
with left:
    st.markdown("**" + t("Örnekler:") + "**")
    ex_cols = st.columns(len(EXAMPLES))
    for i, ex in enumerate(EXAMPLES):
        if ex_cols[i].button(t(ex), key=f"fc_ex{i}", width="stretch"):
            st.session_state["fc_text"] = t(ex)
    text = st.text_area(t("Kontrol edilecek bilgi, haber veya iddia"), key="fc_text", height=140,
                        max_chars=4000,
                        placeholder=t("Örn: Bir mesajda 'Bu suyu içen herkes hastalanıyor, hemen "
                                      "paylaş!' yazıyordu..."))
    if st.button("🔎 " + t("Kontrol et"), type="primary", disabled=not text.strip()):
        with st.spinner(t("Güvenilir kaynaklarda araştırılıyor...")):
            res = ai.fact_check(text.strip(), ai_lang())
        st.session_state["fc_result"] = {"text": text.strip(), **res}
        st.session_state.setdefault("fc_history", []).insert(0, st.session_state["fc_result"])
        db.log_usage(user["id"], "factcheck")
        if user["role"] == "Öğrenci":
            db.add_points(user["id"], 2, "factcheck", daily_cap=10)

with right:
    st.markdown(f'<div class="eq-card"><b>🧠 {ui.esc(t("Paylaşmadan önce 5 soru"))}</b><ol>'
                + "".join(f"<li>{ui.esc(t(q))}</li>" for q in [
                    "Kim yazmış? Yazar veya kurum belli mi?",
                    "Kaynak gösterilmiş mi? Kaynağa tıklayıp kontrol et.",
                    "Ne zaman yazılmış? Eski bir haber yeniden mi paylaşılıyor?",
                    "Başka güvenilir kaynaklar da aynı şeyi söylüyor mu?",
                    "Seni korkutmaya, kızdırmaya veya 'hemen paylaş' demeye mi çalışıyor?"])
                + "</ol></div>", unsafe_allow_html=True)

res = st.session_state.get("fc_result")
if res:
    icon, label, ink, bg = VERDICT.get(res["karar"], VERDICT["belirsiz"])
    try:
        conf = max(0, min(100, int(float(res.get("guven") or 0))))
    except (TypeError, ValueError):
        conf = 0
    st.divider()
    st.markdown(
        f'<div style="border-left:6px solid {ink};background:{bg};border-radius:16px;'
        f'padding:16px 20px"><div style="font-size:1.5rem;font-weight:700;color:{ink}">'
        f'{icon} {ui.esc(t(label))}</div><div style="margin-top:6px">{ui.esc(res.get("ozet") or "")}'
        f'</div><div class="eq-muted" style="margin-top:6px">{ui.esc(t("Güven düzeyi"))}: %{conf}</div></div>',
        unsafe_allow_html=True)
    st.write("")
    if res.get("aciklama"):
        st.markdown(res["aciklama"])
    if res.get("dogru_bilgi"):
        st.success("💡 " + t("Doğrusu:") + " " + str(res["dogru_bilgi"]))
    c1, c2 = st.columns(2)
    with c1:
        st.markdown("**🚩 " + t("Yanlış bilgi işaretleri") + "**")
        flags = [f for f in (res.get("isaretler") or []) if f]
        if flags:
            for f in flags:
                st.markdown(f"- {f}")
        else:
            st.caption(t("Belirgin bir işaret bulunmadı."))
    with c2:
        st.markdown("**🧭 " + t("Bir dahaki sefere kendin nasıl kontrol edersin?") + "**")
        for step in res.get("nasil_kontrol") or []:
            st.markdown(f"- {step}")
    if res.get("sources"):
        st.markdown("**📚 " + t("Kaynaklar") + "**")
        for s in res["sources"][:8]:
            st.markdown(f"- [{s['title']}]({s['url']})")
    st.caption(t("Yapay zekâ da hata yapabilir: önemli kararlar için kaynakları kendin aç ve "
                 "bir öğretmene danış."))

hist = st.session_state.get("fc_history", [])[1:6]
if hist:
    with st.expander("🕘 " + t("Önceki kontroller")):
        for h in hist:
            icon, label, *_ = VERDICT.get(h["karar"], VERDICT["belirsiz"])
            st.markdown(f"{icon} **{t(label)}** — {h['text'][:120]}")
