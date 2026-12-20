"""Cevrimdisi ders paketi sayfasinin (tek HTML dosyasi) olusturulmasi.
Engelsiz Erisim ve "Bir kullanici - uc cozum" sayfalari ortak kullanir."""
from urllib.parse import urlsplit

import streamlit as st

from core import db, offline
from core.i18n import lang, t


def build(user, subj, topic, lesson, qs, audio=None):
    pack_id = db.save_pack(user["id"], subj, topic, qs)
    strings = {
        "offline": t("Bu paket internetsiz çalışır."), "lesson": t("Ders anlatımı"),
        "audio": "🔊 " + t("Sesli anlatım"), "quiz": t("Alıştırma testi"),
        "rules": t("Her soruyu cevaplamadan sonrakine geçemezsin ve geçtikten sonra "
                   "cevabını değiştiremezsin."),
        "start": t("Teste başla"), "qn": t("Soru {i} / {n}"),
        "next": t("Cevabı onayla ve devam et ➡️"),
        "finish": t("Cevabı onayla ve testi bitir ✅"), "choose": t("Lütfen bir cevap seç."),
        "result": t("Test sonucu"), "correct": t("Doğru"), "yours": t("Senin cevabın"),
        "right": t("Doğru cevap"), "save": t("Sonuç dosyasını kaydet"),
        "sync": t("İnternet geldiğinde bu dosyayı EQUAL AI'de Engelsiz Erişim → Çevrimdışı "
                  "Ders Paketi → Senkronize et bölümüne yükle."),
        "orcode": t("Dosya kaydedilemezse bu kodu kopyala ve platforma yapıştır:"),
        "askTitle": t("✉️ İnternetsiz soru yaz"),
        "askHelp": t("Sorunu yaz; telefonunda saklanır. İnternet olduğunda Gönder'e bas: "
                     "platform açılır, giriş yapınca soru otomatik gönderilir."),
        "askAdd": t("Sıraya ekle"), "askPending": t("Bekleyen sorular"),
        "askSend": t("📨 Gönder"),
    }
    try:
        parts = urlsplit(st.context.url or "")
        app_url = f"{parts.scheme}://{parts.netloc}/" if parts.netloc else ""
    except Exception:
        app_url = ""
    page = offline.build_html(pack_id, user.get("username") or "", f"{subj} · {topic}",
                              lesson, qs, strings, rtl=lang() == "ar", audio_bytes=audio,
                              app_url=app_url)
    safe = "".join(ch if ch.isalnum() else "_" for ch in f"{subj}_{topic}")[:40]
    return {"html": page, "md": lesson, "name": f"{safe}_{pack_id}"}
