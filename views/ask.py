"""Arastirma Kutusu: zayif internette soru gonder, cevap hazir olunca al."""
import uuid

import streamlit as st

from core import ui, db, offline
from core.i18n import ai_lang, lang, t

user = db.get_user(st.session_state["uid"])
ui.page_header("📨 " + t("Araştırma Kutusu"))
st.info(t("Zayıf internet için tasarlandı: sorun çok küçük bir paket olarak gönderilir, yapay "
          "zekâ sunucuda sillabus ve internet kaynaklarından araştırır. Sayfayı kapatabilir veya "
          "bağlantın kopabilir; araştırma devam eder. Cevap hazır olunca burada ve ana sayfada "
          "görünür, hafif bir dosya olarak telefonuna indirebilirsin."))

with st.form("ask_form", clear_on_submit=True):
    question = st.text_area(t("Sorun veya öğrenmek istediğin konu"), height=110, max_chars=2000)
    subject = st.text_input(t("Ders / alan (isteğe bağlı)"))
    syllabus = st.text_area(t("Sillabus veya konu listesi (isteğe bağlı)"), height=100)
    syl_file = st.file_uploader(t("veya sillabus dosyası yükle (.txt, .md)"), type=["txt", "md"])
    sent = st.form_submit_button(t("📨 Gönder"), type="primary")

if sent:
    if not question.strip():
        st.warning(t("Lütfen sorunu yaz."))
    else:
        syl = syllabus.strip()
        if syl_file:
            syl = (syl + "\n" + syl_file.getvalue().decode("utf-8", "ignore")).strip()
        rid = db.add_request(user["id"], question.strip(), subject.strip(), syl, ai_lang(),
                             client_id=str(uuid.uuid4()))
        st.success(t("✅ Sorun alındı (#{id}). Yapay zekâ sunucuda araştırıyor; sayfayı "
                     "kapatabilirsin. Cevap hazır olunca burada ve ana sayfada görünecek.", id=rid))

STATUS = {"pending": "⏳ Sırada", "working": "🔎 Araştırılıyor", "done": "✅ Hazır",
          "error": "⚠️ Hata"}
strings = {"question": t("Soru"), "sources": t("Kaynaklar")}

st.subheader(t("İsteklerim"))
waiting = any(r["status"] in ("pending", "working") for r in db.requests_for(user["id"]))


# Bekleyen istek varsa liste her 10 saniyede kendini yeniler (sayfanin geri kalani degil)
@st.fragment(run_every=10 if waiting else None)
def my_requests():
    reqs = db.requests_for(user["id"])
    if not reqs:
        st.caption(t("Henüz isteğin yok."))
        return
    for r in reqs:
        title = f"{t(STATUS[r['status']])} · #{r['id']} · {r['question'][:70]}"
        with st.expander(title, expanded=r["status"] == "done" and not r["seen"]):
            if r["status"] == "done":
                st.markdown(r["answer"])
                if r["sources"]:
                    st.markdown("**📚 " + t("Kaynaklar") + "**")
                    for s in r["sources"][:8]:
                        st.markdown(f"- [{s['title']}]({s['url']})")
                page = offline.build_answer_html(r["subject"] or t("Araştırma Kutusu"),
                                                 r["question"], r["answer"], r["sources"],
                                                 strings, rtl=lang() == "ar")
                c1, c2 = st.columns(2)
                c1.download_button(t("📥 Hafif dosya olarak indir (.html)"), page,
                                   f"equal_ai_cevap_{r['id']}.html", "text/html",
                                   key=f"h{r['id']}")
                c2.download_button(t("📥 Metin olarak indir (.txt)"),
                                   offline.build_answer_text(r["question"], r["answer"],
                                                             r["sources"], strings),
                                   f"equal_ai_cevap_{r['id']}.txt", "text/plain",
                                   key=f"x{r['id']}")
                st.caption(f"{len(page.encode()) // 1024 + 1} KB")
            elif r["status"] == "error":
                st.error(t("Araştırma tamamlanamadı. Tekrar denemek için butona bas."))
                if st.button(t("🔁 Tekrar dene"), key=f"r{r['id']}"):
                    db.retry_request(r["id"])
                    st.rerun()
            else:
                st.caption(t("Araştırma devam ediyor... Bu sayfa kendini otomatik yeniler; "
                             "istersen kapatabilirsin."))
    db.mark_requests_seen(user["id"])
    if waiting and not any(r["status"] in ("pending", "working") for r in reqs):
        st.rerun()  # hepsi bitti: otomatik yenilemeyi durdur


my_requests()
