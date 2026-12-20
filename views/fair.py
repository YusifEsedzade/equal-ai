import pandas as pd
import streamlit as st

from core import ui, db
from core.i18n import t

ui.page_header(f"⚖️ {t('Adil Yapay Zekâ')}")
st.write(t("EQUAL AI'deki her yapay zekâ isteğine aşağıdaki ilkeler otomatik olarak eklenir."))

principles = [
    ("💰", "Maddi duruma göre temel eğitim imkânları kısıtlanmaz."),
    ("🌐", "Dil, bölge ve sosyal aidiyete göre ayrımcılık yapılmaz."),
    ("♿", "Engelli bireylerin ihtiyaçları gözetilir."),
    ("🔍", "Yapay zekâ önerilerinin nedenini açıklar."),
    ("🔒", "Kişisel veriler korunur; çocuğun verisi veliye yalnızca izinle gösterilir."),
    ("🔐", "Şifreler açık metin olarak değil, şifrelenmiş (hash) olarak saklanır."),
    ("🛡️", "Yönetici tüm kullanıcıların verilerini görebilir; her yönetici incelemesi şeffaflık kaydına yazılır."),
    ("👁️", "Güçlü yönler ve ilgi alanları analizini yalnızca öğretmen ve veli görür; AI Mentor sohbetleri bu analizde kullanılmaz."),
    ("🧑‍🏫", "Önemli eğitim kararları insan (öğretmen/veli) kontrolünde kalır."),
    ("🚫", "Yapay zekâ kimsenin yeteneği hakkında kesin hüküm vermez."),
]
cols = st.columns(2)
for i, (icon, text) in enumerate(principles):
    cols[i % 2].success(f"{icon} {t(text)}")

st.subheader(t("Nasıl çalışır?"))
st.markdown(t("**Kullanıcı profili** → **AI analiz ve yönlendirme motoru** → doğru modül:"))
st.dataframe(pd.DataFrame({
    t("Modül"): ["🌍 Access AI", "🗺️ Learning AI", "🤝 Ecosystem AI", "⚖️ Fair AI"],
    t("Görevi"): [t("Çeviri, sadeleştirme, sesli okuma, görsel açıklama, çevrimdışı paket"),
                  t("Tanı testi, kişisel plan, AI mentor"),
                  t("Öğretmen ders planı, sınıf analizi, veli önerileri"),
                  t("Tüm modüllere eklenen adalet ve şeffaflık kuralları")],
}), width="stretch", hide_index=True)
st.caption(t("Dört ayrı model yoktur: tek bir büyük dil modeli, her modülün kendi "
             "talimatlarıyla çalışır."))

st.subheader(t("🔍 Şeffaflık kaydı"))
st.caption(t("Platformda yapılan son yapay zekâ işlemleri:"))
logs = db.recent_logs()
if logs:
    st.dataframe(pd.DataFrame(logs).rename(columns={
        "module": t("Modül"), "summary": t("İstek özeti"), "created": t("Zaman (UTC)")}),
        width="stretch", hide_index=True)
else:
    st.write(t("Henüz kayıt yok."))
