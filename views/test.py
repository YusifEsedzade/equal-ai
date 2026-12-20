"""Kademeli seviye testi: 20 soru, kolaydan cok zora, tek tek cevaplanir."""
import pandas as pd
import streamlit as st

from core import ui, ai, db
from core.i18n import ai_lang, t, tsub
from core.subjects import OTHER, SCHOOL_SUBJECTS, SEP, UNIVERSITY

user = db.get_user(st.session_state["uid"])
LETTERS = "ABCD"
# Soru sirasina gore zorluk bandi ve dogru cevap puani (sagird secemez)
BANDS = [(5, "🟢 Kolay", 1), (10, "🟡 Orta", 2), (15, "🔴 Zor", 3), (20, "🟣 Çok zor", 4)]


def band(i):
    for limit, name, pts in BANDS:
        if i < limit:
            return name, pts
    return BANDS[-1][1], BANDS[-1][2]


def labeled(options):
    return [f"{LETTERS[i]}) {o}" for i, o in enumerate(options)]


ui.page_header(f"📝 {t('Seviye Testi')}")
test = st.session_state.get("test")
if test and "answers" not in test:  # eski formatta kalmis test
    st.session_state.pop("test", None)
    test = None
in_progress = test and test.get("idx", 0) < len(test["qs"]) and "test_result" not in st.session_state

# ------------------------------------------------------------- 1) Ders secimi
if not in_progress and "test_result" not in st.session_state:
    st.write(t("Bir ders seç; yapay zekâ seviyene uygun 20 soruluk kademeli tanı testi "
               "hazırlasın. Sonuçta hangi konuda güçlü, hangi konuda desteğe ihtiyacın "
               "olduğunu göreceksin."))
    st.info(t("Test 20 sorudan oluşur. Sorular kolaydan başlayıp giderek zorlaşır; son sorular "
              "çok zordur. Her soruyu cevaplamadan sonrakine geçemezsin ve geçtikten sonra "
              "cevabını değiştiremezsin."))

    mode_labels = [t("🏫 Okul dersleri"), t("🎓 Üniversite alanları")]
    uni_default = 1 if user.get("stage") in ("Üniversite", "Yetişkin") else 0
    uni_mode = st.radio(t("Ders türü"), mode_labels, index=uni_default,
                        horizontal=True) == mode_labels[1]

    c1, _ = st.columns(2)
    subject = None
    if not uni_mode:
        labels = [t(s) for s in SCHOOL_SUBJECTS]
        subject = SCHOOL_SUBJECTS[labels.index(c1.selectbox(t("Ders"), labels))]
    else:
        fields = list(UNIVERSITY) + [OTHER]
        field_labels = [t(f) for f in fields]
        my_fac = user.get("faculty")
        field = fields[field_labels.index(c1.selectbox(
            t("Bölüm"), field_labels, index=fields.index(my_fac) if my_fac in fields else 0))]
        if field == OTHER:
            cf = c1.text_input(t("Bölüm adı"), placeholder=t("örn. Veteriner Hekimlik"))
            cc = c1.text_input(t("Ders adı"), placeholder=t("örn. Hayvan Anatomisi"))
            if cf.strip() and cc.strip():
                subject = f"{cf.strip()}{SEP}{cc.strip()}"
        else:
            course_labels = [t(c) for c in UNIVERSITY[field]]
            course = UNIVERSITY[field][course_labels.index(c1.selectbox(t("Ders"), course_labels))]
            subject = f"{field}{SEP}{course}"

    if st.button(t("Testi oluştur"), type="primary"):
        if not subject:
            st.warning(t("Lütfen bölüm ve ders adını yazın."))
            st.stop()
        with st.spinner(t("Sorular hazırlanıyor... (20 soru, yaklaşık 20-30 saniye)")):
            qs = ai.generate_test({**user, "language": ai_lang()}, subject)
        if len(qs) < 10:
            st.error(t("Sorular oluşturulamadı, lütfen tekrar deneyin."))
        else:
            st.session_state["test"] = {"subject": subject, "qs": qs, "idx": 0, "answers": []}
            st.session_state.pop("test_result", None)
            st.rerun()
    st.stop()

# ------------------------------------------------------------- 2) Sorular tek tek
if in_progress:
    qs, i = test["qs"], test["idx"]
    q = qs[i]
    name, pts = band(i)
    st.subheader(tsub(test["subject"]))
    st.progress(i / len(qs), text=t("Soru {i} / {n}", i=i + 1, n=len(qs)))
    st.caption(t("Zorluk: {level}", level=t(name)) + f" · +{pts} {t('EQUAL Puan')}")

    with st.container(border=True):
        st.markdown(f"### {i + 1}. {q['soru']}")
        st.caption(f"{t('Konu')}: {q['konu']}")
        opts = labeled(q["secenekler"])
        # Her soru icin yeni anahtar: onceki sorunun cevabi degistirilemez
        choice = st.radio(t("Cevabın"), opts, index=None, key=f"q_{id(test)}_{i}",
                          label_visibility="collapsed")

    last = i == len(qs) - 1
    label = t("Cevabı onayla ve testi bitir ✅") if last else t("Cevabı onayla ve devam et ➡️")
    if st.button(label, type="primary"):
        if choice is None:
            st.warning(t("Lütfen bir cevap seç."))
        else:
            test["answers"].append(opts.index(choice))
            test["idx"] = i + 1
            if test["idx"] >= len(qs):  # test bitti: sonucu hesapla ve kaydet
                topics, correct, points = {}, 0, 5
                for j, (qq, a) in enumerate(zip(qs, test["answers"])):
                    ok = a == qq["dogru"]
                    correct += ok
                    points += band(j)[1] * ok
                    s = topics.setdefault(qq["konu"], [0, 0])
                    s[0] += ok
                    s[1] += 1
                pct = {k: round(100 * v[0] / v[1]) for k, v in topics.items()}
                score = 100 * correct / len(qs)
                db.save_result(user["id"], test["subject"], score, pct, "Kademeli")
                points = db.add_points(user["id"], points, "test", daily_cap=100)
                st.session_state["test_result"] = {"score": score, "pct": pct, "correct": correct,
                                                   "points": points}
            st.rerun()
    st.caption(t("Her soruyu cevaplamadan sonrakine geçemezsin ve geçtikten sonra cevabını "
                 "değiştiremezsin."))
    st.stop()

# ------------------------------------------------------------- 3) Sonuc
res = st.session_state["test_result"]
qs, answers = test["qs"], test["answers"]
n = len(qs)
st.subheader("📊 " + t("Test sonucu") + " · " + tsub(test["subject"]))
c1, c2, c3, c4 = st.columns(4)
c1.metric(t("Doğru"), f"{res['correct']} / {n}")
c2.metric(t("Yanlış"), n - res["correct"])
c3.metric(t("Başarı"), f"%{res['score']:.0f}")
c4.metric(t("Kazanılan puan"), f"+{res['points']}")
st.success(t("Başarın: %{score} · +{points} EQUAL Puan kazandın! 🎉",
             score=f"{res['score']:.0f}", points=res["points"]))

left, right = st.columns(2)
with left:
    st.markdown("**" + t("Zorluk seviyelerine göre doğru sayısı") + "**")
    rows = []
    for k, (limit, name, _) in enumerate(BANDS):
        lo = BANDS[k - 1][0] if k else 0
        idxs = range(lo, min(limit, n))
        if len(idxs):
            rows.append({t("Zorluk"): t(name),
                         t("Doğru"): f"{sum(answers[j] == qs[j]['dogru'] for j in idxs)} / {len(idxs)}"})
    st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch")
with right:
    st.markdown("**" + t("Konu bazlı bilgi profilin") + "**")
    col_topic, col_score = t("Konu"), t("Başarı (%)")
    df = pd.DataFrame({col_topic: list(res["pct"]), col_score: list(res["pct"].values())})
    st.bar_chart(df, x=col_topic, y=col_score, horizontal=True)
st.caption(t("Bu sonuç yeteneğin hakkında bir hüküm değildir; sadece bugünkü cevaplarını "
             "gösterir."))

# Yanlis cevaplar: zorluga gore ayrintili aciklama + internet kaynaklari
wrong = [j for j in range(n) if answers[j] != qs[j]["dogru"]]
st.subheader("❌ " + t("Yanlış cevapların ayrıntılı açıklaması"))
if not wrong:
    st.balloons()
    st.success(t("🎉 Tüm soruları doğru cevapladın!"))
else:
    if "explanations" not in res:
        items = []
        for j in wrong:
            opts = labeled(qs[j]["secenekler"])
            items.append({"subject": test["subject"], "konu": qs[j]["konu"],
                          "zorluk": qs[j].get("zorluk", 5), "soru": qs[j]["soru"],
                          "secenekler": opts, "mine": opts[answers[j]],
                          "right": opts[qs[j]["dogru"]]})
        with st.spinner(t("Yapay zekâ yanlış cevaplarını internetteki kaynaklardan araştırıp "
                          "açıklıyor...")):
            res["explanations"] = ai.explain_mistakes(items, ai_lang())
    for j, ex in zip(wrong, res["explanations"]):
        opts = labeled(qs[j]["secenekler"])
        with st.expander(f"❌ {j + 1}. {qs[j]['soru'][:90]} · {t(band(j)[0])}"):
            st.markdown(f"**{t('Senin cevabın')}:** {opts[answers[j]]}  \n"
                        f"**{t('Doğru cevap')}:** {opts[qs[j]['dogru']]}")
            st.markdown(ex["text"])
            st.markdown("**📚 " + t("Kaynaklar") + "**")
            for s in ex["sources"][:5]:
                st.markdown(f"- [{s['title']}]({s['url']})")
            if not ex.get("web"):
                st.caption(t("İnternet araması yapılamadı; konuyla ilgili arama bağlantıları "
                             "verildi."))
    st.caption(t("Kaynaklar internetten yapay zekâ tarafından bulunur; bilgileri kontrol "
                 "etmeyi unutma."))

with st.expander(t("Tüm sorular ve cevaplar")):
    for j, q in enumerate(qs):
        opts = labeled(q["secenekler"])
        icon = "✅" if answers[j] == q["dogru"] else "❌"
        st.markdown(f"{icon} **{j + 1}. {q['soru']}**  \n{t('Senin cevabın')}: {opts[answers[j]]}"
                    f" · {t('Doğru cevap')}: **{opts[q['dogru']]}**  \n_{q.get('aciklama', '')}_")

c0, c1, c2 = st.columns(3)
if c0.button("🚀 " + t("Üç çözümü birlikte hazırla"), type="primary"):
    st.switch_page("views/three.py")
if c1.button(t("🗺️ Bu sonuca göre kişisel planımı oluştur")):
    st.switch_page("views/plan.py")
if c2.button(t("🔄 Yeni test başlat")):
    st.session_state.pop("test", None)
    st.session_state.pop("test_result", None)
    st.rerun()
