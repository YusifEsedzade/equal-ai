"""Esitlik gostergeleri paneli (yonetici ve ogretmen)."""
import pandas as pd
import streamlit as st

from core import classes, db, equity, ui
from core.i18n import t

viewer = db.get_user(st.session_state["uid"])
KIND_LABEL = {"offline": "📥 Çevrimdışı paket", "tts": "🔊 Sesli dinleme",
              "research": "📨 Araştırma Kutusu", "voice": "🎤 Sesli soru",
              "factcheck": "🔎 Bilgi kontrolü", "a11y": "♿ Erişilebilirlik modu",
              "subtitle": "🎬 Altyazı"}

ui.page_header("📊 " + t("Eşitlik Göstergeleri"), t("Platform fırsat eşitsizliğini ölçüyor mu, azaltıyor mu? Bu sayfa, interneti zayıf "
             "olan ve özel ihtiyacı olan öğrencilerle diğerleri arasındaki farkı ve bu farkın "
             "zamanla nasıl değiştiğini gösterir."))

# ---- Kapsam: yonetici tum ogrencileri, ogretmen yalnizca kendi siniflarini gorur
students = db.list_users("Öğrenci")
if viewer["role"] == "Öğretmen":
    ids = set()
    for _, spec in db.teacher_specs(viewer["id"]):
        ids |= {s["id"] for s in classes.members_of(spec)}
    students = [s for s in students if s["id"] in ids]
    if not students:
        st.info(t("Göstergeleri görmek için Öğretmen Paneli → Sınıf jurnali bölümünden ders "
                  "verdiğiniz sınıfları ekleyin."))
        st.stop()
else:
    insts = sorted({s.get("institution") for s in students if s.get("institution")})
    all_label = t("Tüm kurumlar")
    pick = st.selectbox(t("Kurum"), [all_label] + insts)
    if pick != all_label:
        students = [s for s in students if s.get("institution") == pick]

if not students:
    st.info(t("Henüz öğrenci yok."))
    st.stop()

d = equity.compute(students)


def fmt(x, sign=False):
    if x is None:
        return "—"
    return (f"{x:+.0f}" if sign else f"{x:.0f}")


# ---- Ana mesaj
g1, g2 = d["gap_first"], d["gap_last"]
if g1 is not None and g2 is not None:
    if g2 < g1:
        head = t("Fark {a} puandan {b} puana düştü", a=fmt(g1), b=fmt(g2))
        sub = t("İnterneti zayıf olan öğrenciler ile interneti iyi olanlar arasındaki ortalama "
                "sonuç farkı azalıyor.")
    elif g2 > g1:
        head = t("Fark {a} puandan {b} puana çıktı", a=fmt(g1), b=fmt(g2))
        sub = t("Dikkat: fark büyüyor. Aşağıdaki listedeki öğrencilere destek araçlarını önerin.")
    else:
        head = t("Fark değişmedi: {a} puan", a=fmt(g1))
        sub = t("Daha fazla test sonucu geldikçe eğilim netleşecek.")
    ui.hero(head, sub, "⚖️", pills=[
        t("{n} öğrenci", n=len(students)),
        t("{n} zayıf internetli", n=d["weak_total"]),
        t("{n} özel ihtiyaçlı", n=d["special"]["n"])], light=True)
else:
    ui.hero(t("Eşitlik Göstergeleri"),
            t("Karşılaştırma için her iki gruptan da test sonucu gerekiyor."), "⚖️", light=True)

ui.stats([
    ("📏", t("Başlangıçtaki fark (puan)"), fmt(g1)),
    ("🎯", t("Şimdiki fark (puan)"), fmt(g2)),
    ("📈", t("Zayıf internetlilerin ort. ilerlemesi"), fmt(d["weak"]["gain"], sign=True)),
    ("🤝", t("Destek alan zayıf internetliler"),
     f"{d['reached']}/{d['weak_total']}" if d["weak_total"] else "—"),
])
st.write("")

GOOD, WEAK = t("İnterneti iyi"), t("İnterneti zayıf / sınırlı")
c1, c2 = st.columns([3, 2])
with c1:
    st.subheader("📉 " + t("Fark zamanla nasıl değişiyor?"))
    if len(d["trend"]) >= 2:
        df = pd.DataFrame(d["trend"]).rename(columns={"date": t("Tarih"), "good": GOOD,
                                                      "weak": WEAK})
        st.line_chart(df, x=t("Tarih"), y=[GOOD, WEAK], color=[equity.COLOR_GOOD, equity.COLOR_WEAK],
                      y_label=t("Ortalama sonuç (%)"), height=300)
        st.caption(t("Her tarihte her öğrencinin o güne kadarki son test sonucu alınır ve grup "
                     "ortalaması hesaplanır."))
    else:
        st.info(t("Eğilim çizgisi için farklı tarihlerde yeterli test sonucu yok."))
with c2:
    st.subheader("🧮 " + t("İlk test ve son test"))
    cmp_rows = []
    for label, gkey in ((GOOD, "good"), (WEAK, "weak"), (t("Özel ihtiyacı olmayan"), "other"),
                        (t("Özel ihtiyaçlı (görme, işitme, okuma)"), "special")):
        g = d[gkey]
        cmp_rows.append({t("Grup"): label, t("Öğrenci"): g["n"], t("İlk test"): fmt(g["first"]),
                         t("Son test"): fmt(g["last"]), t("İlerleme"): fmt(g["gain"], sign=True)})
    st.dataframe(pd.DataFrame(cmp_rows), hide_index=True, width="stretch")
    if d["sgap_first"] is not None and d["sgap_last"] is not None:
        note = ui.esc(t("Özel ihtiyaçlı öğrencilerle diğerleri arasındaki fark: {a} → {b} puan",
                        a=fmt(d["sgap_first"]), b=fmt(d["sgap_last"])))
        st.markdown(f'<div class="eq-note">♿ {note}</div>', unsafe_allow_html=True)

st.subheader("🧰 " + t("Destek araçlarını kim kullanıyor?"))
k_rows = [{t("Araç"): t(KIND_LABEL[k]), WEAK: v["weak"], GOOD: v["good"]}
          for k, v in d["kinds"].items()]
kc1, kc2 = st.columns([3, 2])
with kc1:
    st.bar_chart(pd.DataFrame(k_rows), x=t("Araç"), y=[GOOD, WEAK],
                 color=[equity.COLOR_GOOD, equity.COLOR_WEAK], stack=False, horizontal=True,
                 x_label=t("Kullanım sayısı"), height=300)
with kc2:
    weak_uses = sum(v["weak"] for v in d["kinds"].values())
    share = round(100 * weak_uses / d["total_uses"]) if d["total_uses"] else 0
    msg = ui.esc(t("Destek kullanımının %{p}'i zayıf internetli öğrencilere gidiyor", p=share))
    why = ui.esc(t("Araçlar en çok ihtiyacı olanlara ulaşıyorsa platform eşitsizliği azaltıyor "
                   "demektir."))
    st.markdown(f'<div class="eq-card"><b>{msg}</b><p class="eq-muted">{why}</p></div>',
                unsafe_allow_html=True)
    st.dataframe(pd.DataFrame(k_rows), hide_index=True, width="stretch")

st.subheader("⚠️ " + t("Desteğe ihtiyacı olan öğrenciler"))
if d["attention"]:
    for x in d["attention"]:
        why = []
        if not x["tests"]:
            why.append(t("henüz test çözmedi"))
        elif x["last"] is not None and x["last"] < 50:
            why.append(t("son sonuç %{s}", s=fmt(x["last"])))
        if x["support"] == 0:
            why.append(t("destek araçlarını hiç kullanmadı"))
        tags = ([t("zayıf internet")] if x["weak"] else []) + ([t("özel ihtiyaç")] if x["special"] else [])
        st.markdown(f'<div class="eq-alert"><b>{ui.esc(x["name"])}</b> · {ui.esc(", ".join(tags))}'
                    f' — {ui.esc("; ".join(why))}</div>', unsafe_allow_html=True)
    st.caption(t("Öneri: bu öğrencilere çevrimdışı ders paketi, sesli dinleme veya Araştırma "
                 "Kutusu'nu tanıtın."))
else:
    st.success(t("Zayıf internetli ve özel ihtiyaçlı öğrencilerin hepsi destek alıyor."))

with st.expander("📋 " + t("Öğrenci bazında tablo")):
    table = pd.DataFrame([{
        t("Ad Soyad"): x["name"], t("İnternet erişimi"): t(x["internet"]),
        t("Özel ihtiyaç"): ", ".join(t(n) for n in x["needs"]) or "—",
        t("Test"): x["tests"], t("İlk test"): fmt(x["first"]), t("Son test"): fmt(x["last"]),
        t("İlerleme"): fmt(x["change"], sign=True), t("Destek kullanımı"): x["support"]}
        for x in d["rows"]])
    st.dataframe(table, hide_index=True, width="stretch")
    st.download_button(t("CSV indir"), table.to_csv(index=False).encode("utf-8-sig"),
                       "esitlik_gostergeleri.csv", "text/csv")

with st.expander("ℹ️ " + t("Nasıl hesaplanıyor?")):
    st.markdown(t(
        "- **Fark** = interneti iyi olan öğrencilerin ortalama sonucu − interneti zayıf/sınırlı "
        "olanların ortalama sonucu.\n"
        "- **Başlangıçtaki fark** her öğrencinin ilk testiyle, **şimdiki fark** son testiyle "
        "hesaplanır.\n"
        "- **İlerleme** = son test − ilk test (en az iki testi olan öğrenciler).\n"
        "- Hesaplama yapay zekâ kullanmaz; yalnızca platformdaki test sonuçları ve araç "
        "kullanım kayıtları kullanılır. Kişisel veriler gruplar halinde gösterilir."))
