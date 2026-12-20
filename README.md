# 🎓 EQUAL AI – Eğitimde Fırsat Eşitliği Platformu

Eğitim fırsatlarını herkes için erişilebilir kılan yapay zekâ ekosistemi.
**Bir kullanıcı – üç çözüm:** Engelsiz Erişim · Kişisel Öğrenme Yolu · Güçlü Ekosistem.

## Özellikler
| Modül | Özellikler |
|---|---|
| 🧠 AI Orchestrator | Profil analizi, doğru modüle yönlendirme, "Neden bu öneri?" açıklaması |
| 🗺️ Learning AI | AI tanı testi, konu bazlı bilgi profili, 7 günlük uyarlanabilir plan, AI mentor |
| 🌍 Access AI | Çeviri + sadeleştirme, sesli okuma, görsel açıklama, çevrimdışı ders paketi (telefona inen tek HTML: ders + test + ses; internet gelince sonuç senkronizasyonu), ücretsiz kaynaklar |
| 🤝 Ecosystem AI | Öğretmen ders planı asistanı, sınıf analizi, izinli veli paneli ve önerileri |
| ⚖️ Fair AI | Tüm isteklere eklenen adalet kuralları, şeffaflık kaydı |
| ⭐ EQUAL Puan | Puan ve rozetlerle motivasyon |
| 🔐 Güvenli giriş | Kullanıcı adı + şifre (PBKDF2 hash), hatalı deneme kilidi, veli bağlantı kodu ve izin sistemi |
| 🌐 5 dil | Türkçe, Azərbaycanca, English, Русский, العربية (Arapça için sağdan sola düzen) |

## Teknolojiler
Python · Streamlit · OpenAI API (gpt-4o-mini) · SQLite

## Çalıştırma
```bash
pip install -r requirements.txt
# .streamlit/secrets.toml dosyasına: OPENAI_API_KEY = "sk-..."
streamlit run app.py
```
Ana sayfadaki **"Örnek hesapları yükle"** butonu hazır hesaplar oluşturur (kullanıcı adları: ayse, elif, mehmet, fatma · şifre: equal123).
