# EQUAL AI – layihə qeydləri (Claude Code üçün)

BİLTAG Hackathon (Fırat Üniversitesi) üçün təhsil bərabərliyi platforması. Jüri Türkcədir.
Komanda başlanğıc səviyyəlidir: izahlar sadə və addım-addım olsun, cavablar Azərbaycan dilində.

## Texnologiyalar
- Python 3.12 + Streamlit (`st.navigation` ilə çoxsəhifəli), SQLite, OpenAI API (`gpt-4o-mini`, səs üçün `gpt-4o-mini-tts`)
- İşə salmaq (Windows):
  `C:\Users\ASUS\AppData\Local\Python\pythoncore-3.12-64\python.exe -m streamlit run app.py`
- Paket quraşdırmaq: eyni `python.exe -m pip install ...` (Python 3.15 istifadə etmə, paketlər işləmir)

## Struktur
- `app.py` – giriş nöqtəsi, menyu, dil seçimi, rola görə səhifələr
- `core/db.py` – SQLite, şifrə hash-i (PBKDF2), istifadəçilər, nəticələr, planlar, AI jurnalı
- `core/ai.py` – BÜTÜN AI sorğuları `ask()` funksiyasından keçir; `FAIR_RULES` hər sorğuya əlavə olunur
- `core/subjects.py` – məktəb fənləri və universitet ixtisasları/fənləri (yeni fənn bura + i18n-ə)
- `core/offline.py` – oflayn paket: tək HTML faylı (dərs + test + səs), nəticə kodu və sinxronlaşdırma
- `core/worker.py` – Araşdırma qutusu üçün arxa plan işçisi (thread); sorğuları bazadan götürüb araşdırır
- `views/ask.py` – Araşdırma qutusu: zəif internetdə sual göndər, cavab hazır olanda yüngül fayl kimi al
- `core/insights.py` – güclü sahələr və maraqlar (YALNIZ müəllim və valideyn görür; şagird səhifələrində göstərmə)
- `views/admin.py` – Yönetim paneli (rol "Admin"); admin qeydiyyatla yaranmır, `secrets.toml`-dakı ADMIN_USERNAME/ADMIN_PASSWORD ilə yaradılır. Admin şifrəsini koda YAZMA
- `core/classes.py` + `views/classroom.py` – siniflər: eyni məktəb+sinif+şöbə və ya universitet+qrup avtomatik bir sinifdir; qeydiyyatda əvvəlki dəyərlər seçim kimi təklif olunur; `share_profile=0` olanın ad-soyadından başqa məlumatı sinif yoldaşlarına göstərilmir
- `core/i18n.py` – 5 dil: tr, az, en, ru, ar. `t("Türkcə mətn")` tərcüməni qaytarır
- `views/*.py` – səhifələr (home, test, plan, mentor, access, teacher, parent, fair)

## Qaydalar (mütləq)
1. **İnterfeysdəki hər yeni yazı** `t("...")` ilə yazılmalı və `core/i18n.py`-dakı `T` lüğətinə
   4 tərcümə ilə əlavə olunmalıdır: `"Türkcə": ["az", "en", "ru", "ar"]`. Türkcə açar özü tr-dir.
2. Bazada rol, kademe, internet və s. dəyərləri **Türkcə** saxlanılır; ekranda `t()` ilə göstərilir.
3. Yeni AI funksiyası `core/ai.py`-da `ask()` ilə yazılsın (Fair AI qaydaları və jurnal avtomatik işləsin).
4. Şifrələri heç vaxt açıq saxlama; `pw_hash` heç vaxt səhifəyə ötürülməsin.
5. `.streamlit/secrets.toml` faylını oxuma, dəyişmə və GitHub-a əlavə etmə (API açarı oradadır).
6. Böyük dəyişiklikdən əvvəl qısa plan göstər, sonra et. Dəyişiklikdən sonra tətbiqin xətasız açıldığını yoxla.
7. Bu hackathon üçündür: sadə, işləyən həllər üstündür; yeni ağır kitabxana əlavə etmə.
