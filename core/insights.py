"""EQUAL AI - Guclu yonler ve ilgi alanlari (yalnizca ogretmen ve veli gorur).

Veriler: test sonuclari, cevrimdisi paketler ve Arastirma Kutusu istekleri.
Gizlilik: AI Mentor sohbetleri ve arastirma sorularinin metni kullanilmaz; yalnizca
ders/alan adlari ve sayilar kullanilir.
"""
from collections import Counter, defaultdict

import pandas as pd
import streamlit as st

from core import ai, db
from core.i18n import ai_lang, t, tsub

ALLOWED_ROLES = ("Öğretmen", "Veli", "Admin")


def compute(uid):
    results = db.results_for(uid)
    packs = db.packs_for(uid)
    requests = db.requests_for(uid)

    by_subject, by_topic = defaultdict(list), defaultdict(list)
    for r in results:
        by_subject[r["subject"]].append(r["score"])
        for topic, v in r["topics"].items():
            by_topic[(r["subject"], topic)].append(v)
    subject_avg = {s: round(sum(v) / len(v)) for s, v in by_subject.items()}
    topic_avg = [(s, tp, round(sum(v) / len(v))) for (s, tp), v in by_topic.items()]

    interest = Counter()
    for r in results:
        interest[r["subject"]] += 1
    for p in packs:
        interest[p["subject"]] += 1
    for q in requests:
        if q.get("subject"):
            interest[q["subject"]] += 1

    return {
        "tests": len(results), "packs": len(packs), "requests": len(requests),
        "avg": round(sum(r["score"] for r in results) / len(results)) if results else None,
        "subject_avg": dict(sorted(subject_avg.items(), key=lambda x: -x[1])),
        "strong": sorted([x for x in topic_avg if x[2] >= 75], key=lambda x: -x[2])[:8],
        "weak": sorted([x for x in topic_avg if x[2] < 50], key=lambda x: x[2])[:6],
        "interest": interest.most_common(6),
    }


def summary_text(d, student=None):
    declared = (student or {}).get("interests") or {}
    return (f"Öğrencinin kendi belirttiği ilgi alanları: {declared.get('list') or '-'}; "
            f"diğer/hobiler: {declared.get('other') or '-'}\n"f"Çözülen test: {d['tests']}, ortalama başarı: {d['avg']}%\n"
            f"Derslere göre ortalama (%): {d['subject_avg']}\n"
            f"Güçlü konular (≥75%): {[(s, tp, v) for s, tp, v in d['strong']]}\n"
            f"Zayıf konular (<50%): {[(s, tp, v) for s, tp, v in d['weak']]}\n"
            f"En çok çalıştığı dersler (etkinlik sayısı): {d['interest']}\n"
            f"Çevrimdışı paket: {d['packs']}, araştırma isteği: {d['requests']}")


def render(student, viewer):
    """Ogrencinin guclu yonleri ve ilgi alanlari. Ogrenci kendisi bu bolumu goremez."""
    if not viewer or viewer.get("role") not in ALLOWED_ROLES:
        return
    audience = "parent" if viewer["role"] == "Veli" else "teacher"
    st.caption("🔒 " + t("Bu bilgileri yalnızca öğretmen ve veli görür; öğrenci görmez."))
    d = compute(student["id"])

    c1, c2, c3, c4 = st.columns(4)
    c1.metric(t("Çözülen test"), d["tests"])
    c2.metric(t("Ortalama başarı"), f"%{d['avg']}" if d["avg"] is not None else "—")
    c3.metric(t("Çevrimdışı paket"), d["packs"])
    c4.metric(t("Araştırma sorusu"), d["requests"])

    declared = student.get("interests") or {}
    st.markdown("**" + t("🗣️ Öğrencinin belirttiği ilgi alanları") + "**")
    tags = [t(x) for x in declared.get("list", [])]
    if declared.get("other"):
        tags.append(declared["other"])
    st.markdown(" · ".join(f"`{x}`" for x in tags) if tags else t("Belirtilmedi"))

    if not d["tests"] and not d["packs"] and not d["requests"]:
        st.info(t("Henüz yeterli veri yok. Öğrenci test çözdükçe ve platformu kullandıkça bu "
                  "bölüm dolacak."))
        return

    left, right = st.columns(2)
    with left:
        if d["subject_avg"]:
            st.markdown("**" + t("Derslere göre ortalama başarı") + "**")
            col_s, col_v = t("Ders"), t("Başarı (%)")
            st.bar_chart(pd.DataFrame({col_s: [tsub(s) for s in d["subject_avg"]],
                                       col_v: list(d["subject_avg"].values())}),
                         x=col_s, y=col_v, horizontal=True)
        st.markdown("**" + t("❤️ İlgi alanları (en çok çalıştığı konular)") + "**")
        for subj, n in d["interest"]:
            st.markdown(f"- {tsub(subj)} · {t('{n} etkinlik', n=n)}")
    with right:
        st.markdown("**" + t("💪 En güçlü konular") + "**")
        for s, tp, v in d["strong"] or []:
            st.markdown(f"- 🟢 {tp} ({tsub(s)}) · %{v}")
        if not d["strong"]:
            st.caption("—")
        st.markdown("**" + t("🎯 Desteğe ihtiyaç duyulan konular") + "**")
        for s, tp, v in d["weak"] or []:
            st.markdown(f"- 🔴 {tp} ({tsub(s)}) · %{v}")
        if not d["weak"]:
            st.caption("—")

    st.markdown("#### " + t("🧠 AI ile yetenek ve ilgi analizi"))
    lang = ai_lang()
    rep = db.latest_report(student["id"], audience, lang)
    label = t("🔄 Analizi güncelle") if rep else t("🧠 AI ile yetenek ve ilgi analizi")
    if st.button(label, type="primary", key=f"talent_{student['id']}"):
        with st.spinner(t("Analiz hazırlanıyor...")):
            text = ai.talent_report(student, summary_text(d, student), audience, lang)
        db.save_report(student["id"], audience, lang, text)
        rep = db.latest_report(student["id"], audience, lang)
    if rep:
        st.caption(t("Son analiz: {date}", date=rep["created"][:16]))
        with st.container(border=True):
            st.markdown(rep["report"])
        st.caption(t("Bu analiz bir yönlendirmedir, kesin bir hüküm değildir; çocuğun geleceğine "
                     "dair kararlar onunla birlikte verilmelidir."))


# ---------------- Kapsamli AI raporu (ogretmen / veli / yonetici) ----------------
def full_data(student):
    from core import classes
    d = compute(student["id"])
    results = db.results_for(student["id"])
    plan = db.latest_plan(student["id"])
    journal = db.journal_for([student["id"]])
    declared = student.get("interests") or {}
    lines = [
        f"Ad: {student['name']}; Kademe: {student.get('stage')}; Sınıf/kurs: {student.get('grade')}; "
        f"Okul: {student.get('institution') or '-'}; Bölüm: {student.get('faculty') or '-'}; "
        f"Sınıf/grup: {classes.class_label(student) if classes.class_key(student) else '-'}",
        f"Hedef: {student.get('goal') or '-'}; İhtiyaçlar: {student.get('needs') or '-'}; "
        f"İnternet: {student.get('internet') or '-'}; EQUAL puan: {student.get('points')}",
        f"Belirttiği ilgi alanları: {declared.get('list') or '-'} / {declared.get('other') or '-'}",
        "Test geçmişi (tarih, ders, seviye, başarı %, konu sonuçları):",
    ]
    for r in reversed(results[:15]):
        lines.append(f"- {r['created'][:10]} | {r['subject']} | {r.get('level') or '-'} | "
                     f"{round(r['score'])}% | {r['topics']}")
    if plan:
        lines.append(f"Öğrenme planı: {plan['subject']}, {len(plan['done'])}/"
                     f"{len(plan['plan'].get('gunler', []))} gün tamamlandı")
    lines.append(f"Çevrimdışı paket: {d['packs']}, araştırma isteği: {d['requests']}")
    if journal:
        lines.append("Öğretmen jurnali (tarih, tür, ders, değer, yorum):")
        for j in journal[:20]:
            lines.append(f"- {j['created'][:10]} | {j['kind']} | {j.get('subject') or '-'} | "
                         f"{j.get('value') or '-'} | {j.get('comment') or ''}")
    return "\n".join(lines)


def render_full_report(student, viewer):
    """Butun verileri toplayan AI raporu; yalnizca ogretmen, veli ve yonetici."""
    if not viewer or viewer.get("role") not in ALLOWED_ROLES:
        return
    audience = "parent" if viewer["role"] == "Veli" else "teacher"
    lang = ai_lang()
    rep = db.latest_report(student["id"], "full_" + audience, lang)
    label = t("🔄 Raporu güncelle") if rep else t("📄 AI ile tam gelişim raporu hazırla")
    if st.button(label, type="primary", key=f"full_{student['id']}_{audience}"):
        with st.spinner(t("Yapay zekâ öğrencinin tüm verilerini topluyor ve raporu "
                          "hazırlıyor...")):
            text = ai.full_report(student, full_data(student), audience, lang)
        db.save_report(student["id"], "full_" + audience, lang, text)
        rep = db.latest_report(student["id"], "full_" + audience, lang)
    if rep:
        from core import offline
        st.caption(t("Son analiz: {date}", date=rep["created"][:16]))
        with st.container(border=True):
            st.markdown(rep["report"])
        page = offline.build_answer_html(student["name"], t("Tam gelişim raporu"), rep["report"],
                                         [], {"question": t("Rapor"), "sources": t("Kaynaklar")})
        safe = "".join(ch if ch.isalnum() else "_" for ch in student["name"])
        c1, c2 = st.columns(2)
        c1.download_button(t("📥 Raporu indir (.html)"), page, f"rapor_{safe}.html", "text/html",
                           key=f"rh_{student['id']}_{audience}")
        c2.download_button(t("📥 Raporu indir (.md)"), rep["report"], f"rapor_{safe}.md",
                           "text/markdown", key=f"rm_{student['id']}_{audience}")
        st.caption(t("Bu analiz bir yönlendirmedir, kesin bir hüküm değildir; çocuğun geleceğine "
                     "dair kararlar onunla birlikte verilmelidir."))
