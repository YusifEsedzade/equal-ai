"""EQUAL AI - Ehtiyat (yedek) cevaplar.

Yapay zeka servisine ulasilamazsa (internet yok, API anahtari yok, bakiye bitti...) sayfa
hata vermez: kullaniciya kisa bir uyari ve ornek bir cevap gosterilir. Boylece canli
sunumda da platform calismaya devam eder.
"""
import json
import random
from urllib.parse import quote_plus

from core.i18n import code_for_ai_lang, lang as ui_lang

# ---------------------------------------------------------------- kisa metinler (5 dil)
P = {
    "note": {
        "tr": "⚠️ Örnek cevap: yapay zekâ servisine şu an ulaşılamıyor.",
        "az": "⚠️ Nümunə cavab: süni intellekt xidmətinə hazırda qoşulmaq mümkün deyil.",
        "en": "⚠️ Sample answer: the AI service can't be reached right now.",
        "ru": "⚠️ Пример ответа: сервис ИИ сейчас недоступен.",
        "ar": "⚠️ إجابة نموذجية: تعذّر الوصول إلى خدمة الذكاء الاصطناعي حاليًا."},
    "t_add": {"tr": "Toplama ve çıkarma", "az": "Toplama və çıxma", "en": "Addition and subtraction",
              "ru": "Сложение и вычитание", "ar": "الجمع والطرح"},
    "t_mul": {"tr": "Çarpma ve bölme", "az": "Vurma və bölmə", "en": "Multiplication and division",
              "ru": "Умножение и деление", "ar": "الضرب والقسمة"},
    "t_pct": {"tr": "Yüzde ve kesirler", "az": "Faiz və kəsrlər", "en": "Percentages and fractions",
              "ru": "Проценты и дроби", "ar": "النسب المئوية والكسور"},
    "t_eq": {"tr": "Denklemler", "az": "Tənliklər", "en": "Equations", "ru": "Уравнения",
             "ar": "المعادلات"},
    "t_pow": {"tr": "Üsler ve kökler", "az": "Qüvvət və köklər", "en": "Powers and roots",
              "ru": "Степени и корни", "ar": "القوى والجذور"},
    "of": {"tr": "{p}% × {n} = ?", "az": "{n} ədədinin {p}%-i = ?", "en": "{p}% of {n} = ?",
           "ru": "{p}% от {n} = ?", "ar": "{p}% من {n} = ?"},
    "why_wrong": {
        "tr": "**Senin cevabın:** {mine}  \n**Doğru cevap:** {right}\n\n"
              "Bu soru **{konu}** konusuyla ilgili. Çözümü adım adım tekrar yap, sonucu doğru "
              "cevapla karşılaştır ve aşağıdaki kaynaklardan konunun özetini oku. Sonra benzer "
              "bir soruyu kendin çöz.",
        "az": "**Sənin cavabın:** {mine}  \n**Doğru cavab:** {right}\n\n"
              "Bu sual **{konu}** mövzusu ilə bağlıdır. Həlli addım-addım yenidən et, nəticəni "
              "doğru cavabla müqayisə et və aşağıdakı mənbələrdən mövzunun xülasəsini oxu. Sonra "
              "oxşar bir sualı özün həll et.",
        "en": "**Your answer:** {mine}  \n**Correct answer:** {right}\n\n"
              "This question is about **{konu}**. Redo the solution step by step, compare your "
              "result with the correct answer and read a summary of the topic in the sources "
              "below. Then try a similar question on your own.",
        "ru": "**Твой ответ:** {mine}  \n**Правильный ответ:** {right}\n\n"
              "Вопрос по теме **{konu}**. Реши ещё раз шаг за шагом, сравни результат с "
              "правильным ответом и прочитай краткое изложение темы в источниках ниже. Затем "
              "реши похожую задачу сам.",
        "ar": "**إجابتك:** {mine}  \n**الإجابة الصحيحة:** {right}\n\n"
              "يتعلق هذا السؤال بموضوع **{konu}**. أعد الحل خطوة بخطوة، وقارن نتيجتك بالإجابة "
              "الصحيحة، واقرأ ملخص الموضوع في المصادر أدناه. ثم حل سؤالًا مشابهًا بنفسك."},
    "analysis": {
        "tr": ["Profiline göre öğrenme hedefine adım adım ilerleyebilirsin; önce seviyeni ölçmek "
               "en doğru başlangıç.",
               "İnternetin zayıfsa çevrimdışı ders paketlerini ve sesli dinlemeyi kullan.",
               "Seviye testini çöz; sonuçlarına göre 7 günlük kişisel plan oluşturulur.",
               "Öğretmenin ve velin gelişimini takip edip destek olabilir.",
               "Öneriler yalnızca profilindeki bilgilere dayanır; kesin bir yargı değildir."],
        "az": ["Profilinə görə öyrənmə hədəfinə addım-addım irəliləyə bilərsən; əvvəlcə "
               "səviyyəni ölçmək ən doğru başlanğıcdır.",
               "İnternetin zəifdirsə, oflayn dərs paketlərindən və səsli dinləmədən istifadə et.",
               "Səviyyə testini həll et; nəticələrinə görə 7 günlük fərdi plan hazırlanır.",
               "Müəllimin və valideynin inkişafını izləyib dəstək ola bilər.",
               "Tövsiyələr yalnız profilindəki məlumatlara əsaslanır; qəti hökm deyil."],
        "en": ["Based on your profile you can move toward your goal step by step; measuring your "
               "level first is the best start.",
               "If your internet is weak, use offline lesson packs and read-aloud.",
               "Take the level test; a 7-day personal plan is built from your results.",
               "Your teacher and parent can follow your progress and support you.",
               "These suggestions are based only on your profile; they are not a final judgment."],
        "ru": ["По твоему профилю можно двигаться к цели шаг за шагом; лучше всего начать с "
               "определения уровня.",
               "Если интернет слабый, используй офлайн-пакеты уроков и озвучивание.",
               "Пройди тест уровня: по результатам будет составлен личный план на 7 дней.",
               "Учитель и родитель смогут следить за прогрессом и поддерживать тебя.",
               "Рекомендации основаны только на профиле и не являются окончательной оценкой."],
        "ar": ["بناءً على ملفك يمكنك التقدم نحو هدفك خطوة بخطوة؛ وأفضل بداية هي قياس مستواك.",
               "إذا كان الإنترنت ضعيفًا فاستخدم حزم الدروس دون اتصال والاستماع الصوتي.",
               "أجرِ اختبار المستوى؛ وستُعدّ خطة شخصية لسبعة أيام بناءً على نتائجك.",
               "يمكن لمعلمك ووليّ أمرك متابعة تقدمك ودعمك.",
               "تعتمد هذه الاقتراحات على ملفك فقط وليست حكمًا نهائيًا."]},
    "plan_why": {"tr": "En düşük konulara öncelik verildi: {w}.",
                 "az": "Ən zəif mövzulara üstünlük verildi: {w}.",
                 "en": "The weakest topics come first: {w}.",
                 "ru": "Сначала самые слабые темы: {w}.",
                 "ar": "أُعطيت الأولوية للمواضيع الأضعف: {w}."},
    "plan_tasks": {"tr": ["Konu özetini oku (15 dk)", "5 alıştırma çöz", "Yanlışlarını not et"],
                   "az": ["Mövzunun xülasəsini oxu (15 dəq)", "5 tapşırıq həll et",
                          "Səhvlərini qeyd et"],
                   "en": ["Read the topic summary (15 min)", "Solve 5 exercises",
                          "Write down your mistakes"],
                   "ru": ["Прочитай краткое изложение темы (15 мин)", "Реши 5 упражнений",
                          "Запиши свои ошибки"],
                   "ar": ["اقرأ ملخص الموضوع (15 دقيقة)", "حل 5 تمارين", "دوّن أخطاءك"]},
    "plan_test": {"tr": "Deneme testi", "az": "Sınaq testi", "en": "Practice test",
                  "ru": "Пробный тест", "ar": "اختبار تجريبي"},
    "plan_rev": {"tr": "Genel tekrar", "az": "Ümumi təkrar", "en": "General review",
                 "ru": "Общее повторение", "ar": "مراجعة عامة"},
    "mentor": {
        "tr": "Güzel soru! Şu an yapay zekâ mentoruna bağlanamıyorum, ama birlikte düşünelim:\n\n"
              "1. Soruda **ne verilmiş**, **ne isteniyor**? Bunları ayrı ayrı yaz.\n"
              "2. Konuyla ilgili bildiğin bir kuralı veya örneği hatırla.\n"
              "3. Küçük bir örnekle dene, sonra asıl soruya dön.\n\n"
              "Sorun **Araştırma Kutusu**'na eklendi: bağlantı gelince otomatik araştırılacak "
              "ve cevap ana sayfanda görünecek.",
        "az": "Gözəl sualdır! Hazırda süni intellekt mentoruna qoşula bilmirəm, amma gəl birlikdə "
              "düşünək:\n\n"
              "1. Sualda **nə verilib**, **nə tələb olunur**? Bunları ayrıca yaz.\n"
              "2. Mövzu ilə bağlı bildiyin bir qaydanı və ya nümunəni xatırla.\n"
              "3. Kiçik bir nümunə ilə yoxla, sonra əsas suala qayıt.\n\n"
              "Sualın **Araşdırma qutusuna** əlavə olundu: bağlantı bərpa olunanda avtomatik "
              "araşdırılacaq və cavab ana səhifəndə görünəcək.",
        "en": "Great question! I can't reach the AI mentor right now, but let's think it "
              "through:\n\n"
              "1. What is **given** and what is **asked**? Write them separately.\n"
              "2. Recall a rule or example you know about this topic.\n"
              "3. Try a small example first, then return to the real question.\n\n"
              "Your question was added to the **Research Box**: it will be researched "
              "automatically when the connection is back and the answer will appear on your "
              "home page.",
        "ru": "Хороший вопрос! Сейчас я не могу связаться с ИИ-ментором, но давай подумаем "
              "вместе:\n\n"
              "1. Что **дано** и что **требуется**? Запиши отдельно.\n"
              "2. Вспомни правило или пример по этой теме.\n"
              "3. Попробуй на маленьком примере, потом вернись к задаче.\n\n"
              "Твой вопрос добавлен в **Исследовательский ящик**: когда появится связь, он "
              "будет исследован автоматически, а ответ появится на главной странице.",
        "ar": "سؤال رائع! لا أستطيع الوصول إلى المرشد الذكي الآن، لكن لنفكر معًا:\n\n"
              "1. ما **المعطى** وما **المطلوب**؟ اكتبهما منفصلين.\n"
              "2. تذكّر قاعدة أو مثالًا تعرفه عن الموضوع.\n"
              "3. جرّب مثالًا صغيرًا ثم عد إلى السؤال الأصلي.\n\n"
              "أُضيف سؤالك إلى **صندوق البحث**: سيُبحث تلقائيًا عند عودة الاتصال وتظهر الإجابة "
              "في صفحتك الرئيسية."},
    "same_text": {"tr": "Çeviri şu an yapılamadı; metnin aslı aşağıda.",
                  "az": "Tərcümə hazırda edilə bilmədi; mətnin əsli aşağıdadır.",
                  "en": "Translation isn't available right now; the original text is below.",
                  "ru": "Перевод сейчас недоступен; ниже исходный текст.",
                  "ar": "الترجمة غير متاحة حاليًا؛ النص الأصلي أدناه."},
    "alt": {"tr": "Görsel şu an açıklanamadı. Lütfen bağlantı gelince tekrar dene veya bir "
                  "öğretmenden görseli sesli anlatmasını iste.",
            "az": "Şəkil hazırda izah edilə bilmədi. Bağlantı gələndə yenidən cəhd et və ya "
                  "müəllimdən şəkli səsli izah etməsini xahiş et.",
            "en": "The image can't be described right now. Try again when you're connected or "
                  "ask a teacher to describe it aloud.",
            "ru": "Сейчас не удалось описать изображение. Попробуй позже или попроси учителя "
                  "описать его вслух.",
            "ar": "تعذّر وصف الصورة الآن. حاول مجددًا عند توفر الاتصال أو اطلب من معلم وصفها "
                  "بصوت عالٍ."},
    "tts": {"tr": "🔊 Tarayıcı sesiyle dinle", "az": "🔊 Brauzer səsi ilə dinlə",
            "en": "🔊 Listen with browser voice", "ru": "🔊 Слушать голосом браузера",
            "ar": "🔊 استمع بصوت المتصفح"},
    "stop": {"tr": "⏹ Durdur", "az": "⏹ Dayandır", "en": "⏹ Stop", "ru": "⏹ Стоп",
             "ar": "⏹ إيقاف"},
    "lesson": {
        "tr": "# {topic}\n\n## Konuya giriş\n**{topic}**, {subject} dersinin önemli "
              "konularından biridir. Önce temel kavramları öğren, sonra örneklerle pekiştir.\n\n"
              "## Nasıl çalışmalı?\n- Ders kitabındaki tanımları kendi cümlelerinle yaz.\n"
              "- Her kural için bir örnek bul.\n- Alıştırmaları kolaydan zora çöz.\n\n"
              "## Özet\nKonuyu küçük parçalara böl, her gün biraz tekrar et ve aşağıdaki "
              "alıştırmalarla kendini dene.",
        "az": "# {topic}\n\n## Mövzuya giriş\n**{topic}** {subject} fənninin vacib "
              "mövzularından biridir. Əvvəlcə əsas anlayışları öyrən, sonra nümunələrlə "
              "möhkəmləndir.\n\n## Necə çalışmalı?\n- Dərslikdəki tərifləri öz sözlərinlə yaz.\n"
              "- Hər qayda üçün bir nümunə tap.\n- Tapşırıqları asandan çətinə doğru həll et.\n\n"
              "## Xülasə\nMövzunu kiçik hissələrə böl, hər gün bir az təkrar et və aşağıdakı "
              "tapşırıqlarla özünü yoxla.",
        "en": "# {topic}\n\n## Introduction\n**{topic}** is an important topic in {subject}. "
              "Learn the key ideas first, then practise with examples.\n\n## How to study\n"
              "- Rewrite the textbook definitions in your own words.\n- Find an example for "
              "each rule.\n- Solve the exercises from easy to hard.\n\n## Summary\nSplit the "
              "topic into small parts, review a little every day and test yourself with the "
              "exercises below.",
        "ru": "# {topic}\n\n## Введение\n**{topic}** — важная тема курса «{subject}». Сначала "
              "изучи основные понятия, затем закрепи их на примерах.\n\n## Как заниматься\n"
              "- Перепиши определения из учебника своими словами.\n- Подбери пример к каждому "
              "правилу.\n- Решай упражнения от простых к сложным.\n\n## Итог\nРаздели тему на "
              "небольшие части, повторяй понемногу каждый день и проверь себя на упражнениях ниже.",
        "ar": "# {topic}\n\n## مقدمة\n**{topic}** من الموضوعات المهمة في مادة {subject}. تعلّم "
              "المفاهيم الأساسية أولًا ثم ثبّتها بالأمثلة.\n\n## كيف تذاكر؟\n- أعد كتابة "
              "التعريفات بأسلوبك.\n- ابحث عن مثال لكل قاعدة.\n- حل التمارين من السهل إلى "
              "الصعب.\n\n## الخلاصة\nقسّم الموضوع إلى أجزاء صغيرة وراجع قليلًا كل يوم واختبر "
              "نفسك بالتمارين أدناه."},
    "teacher": {
        "tr": "## {topic} · {grade} · {minutes} dk\n\n### 1) Kazanımlar\n- Öğrenci konunun temel "
              "kavramlarını açıklar.\n- Kavramları günlük hayattan örneklerle ilişkilendirir.\n\n"
              "### 2) Ders akışı\n- 0–5 dk: Merak uyandıran bir soru\n- 5–20 dk: Konu anlatımı\n"
              "- 20–{m2} dk: Grup etkinliği\n- {m2}–{minutes} dk: Mini test ve özet\n\n"
              "### 3) Seviyelere göre etkinlik\n{levels}\n\n### 4) Mini test\n5 kısa soru ile "
              "konuyu ölçün; yanlışları birlikte tartışın.",
        "az": "## {topic} · {grade} · {minutes} dəq\n\n### 1) Təlim nəticələri\n- Şagird mövzunun "
              "əsas anlayışlarını izah edir.\n- Anlayışları gündəlik həyatdan nümunələrlə "
              "əlaqələndirir.\n\n### 2) Dərsin gedişi\n- 0–5 dəq: Maraq oyadan sual\n- 5–20 dəq: "
              "Mövzunun izahı\n- 20–{m2} dəq: Qrup fəaliyyəti\n- {m2}–{minutes} dəq: Mini test və "
              "xülasə\n\n### 3) Səviyyələrə görə fəaliyyət\n{levels}\n\n### 4) Mini test\n5 qısa "
              "sualla mövzunu yoxlayın; səhvləri birlikdə müzakirə edin.",
        "en": "## {topic} · {grade} · {minutes} min\n\n### 1) Learning outcomes\n- Students "
              "explain the key ideas of the topic.\n- Students link them to everyday examples.\n\n"
              "### 2) Lesson flow\n- 0–5 min: A question that sparks curiosity\n- 5–20 min: "
              "Explanation\n- 20–{m2} min: Group activity\n- {m2}–{minutes} min: Mini quiz and "
              "summary\n\n### 3) Activities by level\n{levels}\n\n### 4) Mini quiz\nCheck "
              "understanding with 5 short questions and discuss mistakes together.",
        "ru": "## {topic} · {grade} · {minutes} мин\n\n### 1) Результаты обучения\n- Ученик "
              "объясняет основные понятия темы.\n- Связывает их с примерами из жизни.\n\n"
              "### 2) Ход урока\n- 0–5 мин: Вопрос, вызывающий интерес\n- 5–20 мин: Объяснение\n"
              "- 20–{m2} мин: Групповая работа\n- {m2}–{minutes} мин: Мини-тест и итог\n\n"
              "### 3) Задания по уровням\n{levels}\n\n### 4) Мини-тест\n5 коротких вопросов; "
              "ошибки обсудите вместе.",
        "ar": "## {topic} · {grade} · {minutes} دقيقة\n\n### 1) نواتج التعلم\n- يشرح الطالب "
              "المفاهيم الأساسية للموضوع.\n- يربطها بأمثلة من الحياة اليومية.\n\n### 2) سير "
              "الدرس\n- 0–5 د: سؤال يثير الفضول\n- 5–20 د: الشرح\n- 20–{m2} د: نشاط جماعي\n"
              "- {m2}–{minutes} د: اختبار قصير وخلاصة\n\n### 3) أنشطة حسب المستوى\n{levels}\n\n"
              "### 4) اختبار قصير\n5 أسئلة قصيرة، ثم ناقشوا الأخطاء معًا."},
    "lvl_act": {"tr": "- **{l}:** konuya uygun 2 alıştırma", "az": "- **{l}:** mövzuya uyğun 2 tapşırıq",
                "en": "- **{l}:** 2 matching exercises", "ru": "- **{l}:** 2 подходящих упражнения",
                "ar": "- **{l}:** تمرينان مناسبان"},
    "class": {"tr": "Sınıf sonuçları aşağıdaki tabloda. Ortalamanın altındaki öğrencilerle kısa "
                    "birebir görüşmeler yapın, en zayıf konuyu bir sonraki derste tekrar edin ve "
                    "çevrimdışı ders paketlerini önerin.",
              "az": "Sinfin nəticələri cədvəldədir. Ortalamadan aşağı olan şagirdlərlə qısa fərdi "
                    "söhbətlər edin, ən zəif mövzunu növbəti dərsdə təkrarlayın və oflayn dərs "
                    "paketlərini tövsiyə edin.",
              "en": "Class results are in the table. Hold short one-to-one talks with students "
                    "below average, revisit the weakest topic next lesson and recommend offline "
                    "lesson packs.",
              "ru": "Результаты класса — в таблице. Коротко поговорите с учениками ниже среднего, "
                    "повторите самую слабую тему на следующем уроке и предложите офлайн-пакеты.",
              "ar": "نتائج الفصل في الجدول. أجرِ أحاديث فردية قصيرة مع الطلاب دون المتوسط، وراجع "
                    "أضعف موضوع في الدرس القادم، واقترح حزم الدروس دون اتصال."},
    "report": {"tr": "## Platformdaki veriler\nYapay zekâ özeti şu an hazırlanamadı. Aşağıda "
                     "öğrencinin platformdaki verileri yer alıyor:",
               "az": "## Platformadakı məlumatlar\nSüni intellekt xülasəsi hazırda hazırlana "
                     "bilmədi. Aşağıda şagirdin platformadakı məlumatları var:",
               "en": "## Data on the platform\nThe AI summary isn't available right now. Here is "
                     "the student's data on the platform:",
               "ru": "## Данные на платформе\nСводку ИИ сейчас подготовить нельзя. Ниже данные "
                     "ученика на платформе:",
               "ar": "## البيانات على المنصة\nتعذّر إعداد ملخص الذكاء الاصطناعي الآن. فيما يلي "
                     "بيانات الطالب على المنصة:"},
    "parent": {"tr": "- Her gün 15 dakika birlikte çocuğunuzun o gün öğrendiklerini konuşun.\n"
                     "- Haftada bir kez öğrenme planındaki görevleri birlikte gözden geçirin.\n"
                     "- Başarıları küçük de olsa takdir edin; hatayı öğrenmenin parçası sayın.",
               "az": "- Hər gün 15 dəqiqə uşağınızla həmin gün öyrəndikləri barədə danışın.\n"
                     "- Həftədə bir dəfə öyrənmə planındakı tapşırıqları birlikdə nəzərdən "
                     "keçirin.\n- Uğurları, kiçik olsa belə, təqdir edin; səhvi öyrənmənin bir "
                     "hissəsi sayın.",
               "en": "- Spend 15 minutes a day talking with your child about what they learned.\n"
                     "- Once a week, review the tasks in the learning plan together.\n"
                     "- Praise progress, even small; treat mistakes as part of learning.",
               "ru": "- Каждый день 15 минут говорите с ребёнком о том, что он узнал.\n"
                     "- Раз в неделю вместе просматривайте задания учебного плана.\n"
                     "- Хвалите даже небольшие успехи; ошибки — часть обучения.",
               "ar": "- خصّص 15 دقيقة يوميًا للحديث مع طفلك عما تعلّمه.\n"
                     "- راجعا معًا مهام خطة التعلم مرة أسبوعيًا.\n"
                     "- امدح التقدم ولو كان صغيرًا، واعتبر الخطأ جزءًا من التعلم."},
    "research": {"tr": "Sorun alındı, ancak yapay zekâ şu an araştırma yapamıyor. Konuyu "
                       "aşağıdaki kaynaklardan inceleyebilir veya daha sonra tekrar "
                       "gönderebilirsin.",
                 "az": "Sualın alındı, amma süni intellekt hazırda araşdırma apara bilmir. "
                       "Mövzunu aşağıdakı mənbələrdən öyrənə və ya sonra yenidən göndərə "
                       "bilərsən.",
                 "en": "Your question was received, but the AI can't research right now. You "
                       "can explore the topic in the sources below or send it again later.",
                 "ru": "Вопрос получен, но ИИ сейчас не может провести исследование. Изучи тему "
                       "по источникам ниже или отправь вопрос позже.",
                 "ar": "تم استلام سؤالك، لكن الذكاء الاصطناعي لا يستطيع البحث الآن. يمكنك "
                       "دراسة الموضوع من المصادر أدناه أو إرساله لاحقًا."},
    "fc_unknown": {"tr": "Bu bilgi şu an otomatik olarak kontrol edilemedi.",
                   "az": "Bu məlumat hazırda avtomatik yoxlanıla bilmədi.",
                   "en": "This couldn't be checked automatically right now.",
                   "ru": "Сейчас не удалось проверить это автоматически.",
                   "ar": "تعذّر التحقق من هذه المعلومة تلقائيًا الآن."},
    "fc_steps": {"tr": ["Bilgiyi arama motorunda tırnak içinde ara.",
                        "Resmî kurumların ve güvenilir haber sitelerinin ne dediğine bak.",
                        "Doğrulama sitelerinde (ör. Teyit, Google Fact Check) kontrol et."],
                 "az": ["Məlumatı axtarış sistemində dırnaq içində axtar.",
                        "Rəsmi qurumların və etibarlı xəbər saytlarının nə dediyinə bax.",
                        "Yoxlama saytlarında (məs. Google Fact Check) yoxla."],
                 "en": ["Search the exact sentence in quotes.",
                        "See what official bodies and reliable news sites say.",
                        "Check fact-checking sites (e.g. Google Fact Check Explorer)."],
                 "ru": ["Найди точную фразу в кавычках в поисковике.",
                        "Посмотри, что пишут официальные органы и надёжные СМИ.",
                        "Проверь на сайтах фактчекинга (напр. Google Fact Check)."],
                 "ar": ["ابحث عن الجملة كما هي بين علامتي تنصيص.",
                        "انظر ماذا تقول الجهات الرسمية والمواقع الإخبارية الموثوقة.",
                        "تحقق في مواقع تدقيق الحقائق (مثل Google Fact Check)."]},
}

LAB = {
    "ohm": {"tr": "**I = V / R = {V} / {R} = {I} A.** Gerilim artınca akım artar, direnç artınca "
                  "akım azalır; bu yüzden ampulün parlaklığı değişti. **Şimdi dene:** direnci yarıya "
                  "indir; akım iki katına çıkacak.",
            "az": "**I = V / R = {V} / {R} = {I} A.** Gərginlik artanda cərəyan artır, müqavimət "
                  "artanda cərəyan azalır; buna görə lampanın parlaqlığı dəyişdi. **İndi sına:** "
                  "müqaviməti yarıya endir; cərəyan iki dəfə artacaq.",
            "en": "**I = V / R = {V} / {R} = {I} A.** More voltage means more current; more "
                  "resistance means less current, which is why the bulb's brightness changed. "
                  "**Try now:** halve the resistance; the current will double.",
            "ru": "**I = U / R = {V} / {R} = {I} А.** Чем больше напряжение, тем больше ток; чем "
                  "больше сопротивление, тем меньше ток — поэтому изменилась яркость лампы. "
                  "**Попробуй:** уменьши сопротивление вдвое — ток удвоится.",
            "ar": "**I = V / R = {V} / {R} = {I} A.** كلما زاد الجهد زاد التيار، وكلما زادت المقاومة "
                  "قلّ التيار؛ لذلك تغيّر سطوع المصباح. **جرّب الآن:** اجعل المقاومة النصف وسيتضاعف "
                  "التيار."},
    "ph": {"tr": "**pH {p}: {k}.** pH 7'den küçükse asit, 7 ise nötr, büyükse bazdır. İndikatör "
                 "pH'a göre renk değiştirir. **Şimdi dene:** sabunlu su ile limon suyunu karşılaştır.",
           "az": "**pH {p}: {k}.** pH 7-dən kiçikdirsə turşu, 7-dirsə neytral, böyükdürsə "
                 "qələvidir. İndikator pH-a görə rəng dəyişir. **İndi sına:** sabunlu su ilə limon "
                 "suyunu müqayisə et.",
           "en": "**pH {p}: {k}.** Below 7 is acidic, 7 is neutral, above 7 is basic. The "
                 "indicator changes colour with pH. **Try now:** compare soapy water with lemon juice.",
           "ru": "**pH {p}: {k}.** Меньше 7 — кислота, 7 — нейтрально, больше 7 — щёлочь. "
                 "Индикатор меняет цвет в зависимости от pH. **Попробуй:** сравни мыльную воду и "
                 "лимонный сок.",
           "ar": "**pH {p}: {k}.** أقل من 7 حمضي، و7 متعادل، وأكثر من 7 قاعدي. يتغير لون الكاشف "
                 "حسب pH. **جرّب الآن:** قارن الماء والصابون بعصير الليمون."},
    "pendulum": {"tr": "**T = 2π√(L/g) = 2π√({L}/{g}) ≈ {T} s.** Sarkaç uzadıkça daha yavaş sallanır; "
                       "yerçekimi zayıfsa (Ay) periyot uzar. **Şimdi dene:** aynı uzunlukla Ay'ı seç.",
                 "az": "**T = 2π√(L/g) = 2π√({L}/{g}) ≈ {T} s.** Rəqqas uzandıqca daha yavaş yellənir; "
                       "cazibə zəifdirsə (Ay) period uzanır. **İndi sına:** eyni uzunluqla Ay-ı seç.",
                 "en": "**T = 2π√(L/g) = 2π√({L}/{g}) ≈ {T} s.** A longer pendulum swings more slowly; "
                       "weaker gravity (the Moon) makes the period longer. **Try now:** pick the Moon "
                       "with the same length.",
                 "ru": "**T = 2π√(L/g) = 2π√({L}/{g}) ≈ {T} с.** Чем длиннее маятник, тем медленнее "
                       "качания; при слабой гравитации (Луна) период больше. **Попробуй:** выбери "
                       "Луну с той же длиной.",
                 "ar": "**T = 2π√(L/g) = 2π√({L}/{g}) ≈ {T} ث.** كلما طال البندول تأرجح أبطأ، والجاذبية "
                       "الأضعف (القمر) تطيل الزمن الدوري. **جرّب الآن:** اختر القمر بنفس الطول."},
}


def plan_day_research(u, subject, title, tasks, lang):
    """AI yoksa: konu icin arama baglantilari (kaydedilmez, baglanti gelince tekrar denenir)."""
    c = code(lang)
    q = quote_plus(f"{title} {subject}")
    links = search_links(title, c) + [
        {"title": f"YouTube: {title}", "url": f"https://www.youtube.com/results?search_query={q}"}]
    return {"text": note(c), "sources": links, "web": False, "fallback": True}


def topic_list(subject, level, lang):
    return []  # sayfa elle konu yazmayi onerir


def study_material(subject, topic, level, lang):
    c = code(lang)
    return {"baslik": topic, "giris": note(c), "anlatim": p("lesson", c, topic=topic, subject=subject),
            "gercek_hayat": [], "uygulama": {}, "gorsel_anahtar": [topic], "ozet": [],
            "sorular": [], "sources": search_links(topic, c), "fallback": True}


def make_subtitles(file_bytes, filename):
    """Altyazi icin ses tanima gerekir; internet yoksa bos doner (sayfa uyari gosterir)."""
    return "", ""


def lab_explain(kind, params, lang):
    c = code(lang)
    return f"{note(c)}\n\n" + LAB[kind].get(c, LAB[kind]["tr"]).format(**params)


# Bilgi kontrolu sayfasindaki ornekler icin hazir, dogrulanmis cevaplar
FACTS = {
    "wall": {"keys": ["Çin Seddi uzay", "Çin səddi kosmos", "Great Wall of China is visible",
                      "Китайскую стену видно", "سور الصين العظيم يُرى"],
             "karar": "yanlis", "guven": 95,
             "src": [("NASA – Great Wall of China", "https://www.nasa.gov/image-article/great-wall/"),
                     ("Wikipedia", "https://en.wikipedia.org/wiki/Great_Wall_of_China")],
             "txt": {"tr": ("Yanlış: Çin Seddi uzaydan çıplak gözle görülmez.",
                            "Sur çok uzun ama dar (çoğu yerde 5–8 m) ve çevresiyle aynı renkte. "
                            "Uzay istasyonundaki astronotlar da onu çıplak gözle seçemediklerini "
                            "söylemiştir.", "Sur yalnızca fotoğraf makinesi ve yakınlaştırma ile "
                            "görülebilir."),
                     "az": ("Yanlışdır: Çin səddi kosmosdan adi gözlə görünmür.",
                            "Sədd çox uzundur, amma ensizdir (əksər yerdə 5–8 m) və ətrafı ilə "
                            "eyni rəngdədir. Kosmik stansiyadakı astronavtlar da onu adi gözlə "
                            "görmədiklərini deyiblər.", "Sədd yalnız fotoaparat və yaxınlaşdırma "
                            "ilə görünə bilər."),
                     "en": ("False: the Great Wall is not visible from space with the naked eye.",
                            "The wall is very long but narrow (mostly 5–8 m) and the same colour "
                            "as its surroundings. Astronauts on the space station have said they "
                            "could not pick it out unaided.", "It can only be seen with cameras "
                            "and zoom lenses."),
                     "ru": ("Неправда: Великую стену не видно из космоса невооружённым глазом.",
                            "Стена очень длинная, но узкая (в основном 5–8 м) и сливается с "
                            "местностью. Астронавты МКС говорили, что не могли разглядеть её "
                            "без оптики.", "Её можно увидеть только с камерой и зумом."),
                     "ar": ("خطأ: لا يُرى سور الصين من الفضاء بالعين المجردة.",
                            "السور طويل جدًا لكنه ضيق (غالبًا 5–8 م) وبلون ما حوله. وقد قال رواد "
                            "محطة الفضاء إنهم لم يتمكنوا من تمييزه دون أدوات.",
                            "لا يُرى إلا بالكاميرات وعدسات التقريب.")}},
    "brain": {"keys": ["%10'unu kullan", "10%-dən istifadə", "only 10% of their brain",
                       "только 10% мозга", "10% فقط من أدمغتهم"], "karar": "yanlis", "guven": 95,
              "src": [("Scientific American – Do people only use 10 percent of their brains?",
                       "https://www.scientificamerican.com/article/do-people-only-use-10-percent-of-their-brains/"),
                      ("Wikipedia – Ten percent of the brain myth",
                       "https://en.wikipedia.org/wiki/Ten_percent_of_the_brain_myth")],
              "txt": {"tr": ("Yanlış: İnsanlar beynin neredeyse tamamını kullanır.",
                             "Beyin görüntüleme çalışmaları gün içinde beynin hemen her bölgesinin "
                             "aktif olduğunu gösterir. Küçük bir hasar bile işlev kaybına yol "
                             "açabilir; bu da 'kullanılmayan %90' fikriyle çelişir.",
                             "Beynin tüm bölgeleri kullanılır, ancak hepsi aynı anda değil."),
                      "az": ("Yanlışdır: İnsanlar beynin demək olar ki, hamısından istifadə edir.",
                             "Beyin görüntüləmə tədqiqatları gün ərzində beynin demək olar ki, "
                             "bütün hissələrinin aktiv olduğunu göstərir. Kiçik bir zədə belə "
                             "funksiya itkisinə səbəb ola bilər.",
                             "Beynin bütün hissələri işləyir, amma hamısı eyni anda yox."),
                      "en": ("False: people use virtually all of their brain.",
                             "Brain imaging shows nearly every region is active over a day. Even "
                             "small damage can cause loss of function, which contradicts the "
                             "idea of an 'unused 90%'.",
                             "All parts of the brain are used, just not all at the same time."),
                      "ru": ("Неправда: люди используют практически весь мозг.",
                             "Нейровизуализация показывает, что за день активны почти все "
                             "области. Даже небольшое повреждение может нарушить функции.",
                             "Работают все области мозга, но не все одновременно."),
                      "ar": ("خطأ: يستخدم البشر الدماغ كله تقريبًا.",
                             "تُظهر صور الدماغ أن معظم مناطقه تنشط خلال اليوم، وحتى الضرر الصغير "
                             "قد يسبب فقدان وظيفة.",
                             "تُستخدم كل مناطق الدماغ، لكن ليس كلها في الوقت نفسه.")}},
    "honey": {"keys": ["Bal doğru saklanırsa", "Bal düzgün saxlanılsa", "Honey stored properly",
                       "мёд не портится", "العسل المحفوظ"],
              "karar": "dogru", "guven": 85,
              "src": [("Smithsonian Magazine – The Science Behind Honey's Eternal Shelf Life",
                       "https://www.smithsonianmag.com/science-nature/the-science-behind-honeys-eternal-shelf-life-1218690/"),
                      ("Wikipedia – Honey", "https://en.wikipedia.org/wiki/Honey")],
              "txt": {"tr": ("Büyük ölçüde doğru: kapalı ve kuru saklanan bal çok uzun süre bozulmaz.",
                             "Balın şeker oranı yüksek, suyu az ve asidiktir; bu yüzden bakteriler "
                             "çoğalamaz. Antik Mısır mezarlarında yenebilir durumda bal bulunduğu "
                             "bildirilmiştir.", "Nem alırsa mayalanabilir; kristalleşmesi ise "
                             "bozulduğu anlamına gelmez."),
                      "az": ("Əsasən doğrudur: qapalı və quru saxlanan bal çox uzun müddət xarab olmur.",
                             "Balda şəkər çox, su az olur və turşdur; buna görə bakteriyalar "
                             "çoxala bilmir. Qədim Misir məzarlarında yeyilə bilən bal tapıldığı "
                             "bildirilir.", "Nəm çəkərsə qıcqıra bilər; şəkərlənməsi isə xarab "
                             "olduğu demək deyil."),
                      "en": ("Mostly true: honey kept sealed and dry lasts an extremely long time.",
                             "Honey is high in sugar, low in water and acidic, so bacteria can't "
                             "grow. Edible honey has reportedly been found in ancient Egyptian "
                             "tombs.", "If it absorbs moisture it can ferment; crystallising "
                             "does not mean it has spoiled."),
                      "ru": ("В основном правда: закрытый и сухой мёд хранится очень долго.",
                             "В мёде много сахара, мало воды и высокая кислотность, поэтому "
                             "бактерии не размножаются.", "Если мёд впитает влагу, он может "
                             "забродить; засахаривание — не порча."),
                      "ar": ("صحيح غالبًا: العسل المحكم الجاف يدوم وقتًا طويلًا جدًا.",
                             "العسل غني بالسكر وقليل الماء وحمضي، فلا تتكاثر البكتيريا فيه.",
                             "قد يتخمّر إذا امتص الرطوبة، أما التبلور فلا يعني أنه فسد.")}},
}


def code(lang_name=None):
    if lang_name:
        return code_for_ai_lang(lang_name)
    try:
        return ui_lang()
    except Exception:
        return "tr"


def p(key, c, **kw):
    v = P[key].get(c) or P[key]["tr"]
    return v.format(**kw) if kw and isinstance(v, str) else v


def note(c):
    return P["note"].get(c, P["note"]["tr"])


# ---------------------------------------------------------------- matematik soru bankasi
def _opts(right, rng, spread=None):
    spread = spread or max(2, abs(int(right)) // 5 + 2)
    opts = {right}
    while len(opts) < 4:
        cand = right + rng.choice([-1, 1]) * rng.randint(1, spread)
        if cand != right:
            opts.add(cand)
    opts = [str(o) for o in opts]
    rng.shuffle(opts)
    return opts, opts.index(str(right))


def _question(z, rng, c):
    if z <= 2:
        a, b = rng.randint(12, 60), rng.randint(5, 40)
        if rng.random() < .5:
            s, r, k, ex = f"{a} + {b} = ?", a + b, "t_add", f"{a} + {b} = {a + b}"
        else:
            a = a + b
            s, r, k, ex = f"{a} − {b} = ?", a - b, "t_add", f"{a} − {b} = {a - b}"
    elif z <= 4:
        a, b = rng.randint(6, 19), rng.randint(3, 12)
        if rng.random() < .5:
            s, r, k, ex = f"{a} × {b} = ?", a * b, "t_mul", f"{a} × {b} = {a * b}"
        else:
            s, r, k, ex = f"{a * b} ÷ {b} = ?", a, "t_mul", f"{b} × {a} = {a * b}  →  {a * b} ÷ {b} = {a}"
    elif z <= 6:
        pct, n = rng.choice([10, 20, 25, 50, 75]), rng.choice([40, 80, 120, 200, 360])
        r = pct * n // 100
        s, k, ex = p("of", c, p=pct, n=n), "t_pct", f"{n} × {pct}/100 = {r}"
    elif z <= 8:
        x, a, b = rng.randint(2, 12), rng.randint(2, 9), rng.randint(1, 20)
        s, r, k = f"{a}x + {b} = {a * x + b}  →  x = ?", x, "t_eq"
        ex = f"{a}x = {a * x + b} − {b} = {a * x}  →  x = {a * x} ÷ {a} = {x}"
    else:
        a, b = rng.choice([(144, 81), (169, 36), (225, 64), (196, 49)])
        e = rng.randint(3, 5)
        r = int(a ** .5) + int(b ** .5) + 2 ** e
        s, k = f"√{a} + √{b} + 2^{e} = ?", "t_pow"
        ex = f"{int(a ** .5)} + {int(b ** .5)} + {2 ** e} = {r}"
    opts, right = _opts(r, rng)
    return {"konu": p(k, c), "zorluk": z, "soru": s, "secenekler": opts, "dogru": right,
            "aciklama": ex}


def questions(n, c, seed=None):
    rng = random.Random(seed)
    return [_question(min(10, 1 + i * 10 // n), rng, c) for i in range(n)]


def search_links(topic, c):
    q = quote_plus(topic)
    wiki = c if c in ("tr", "az", "en", "ru", "ar") else "en"
    return [{"title": f"Wikipedia: {topic}",
             "url": f"https://{wiki}.wikipedia.org/w/index.php?search={q}"},
            {"title": f"Khan Academy: {topic}",
             "url": f"https://www.khanacademy.org/search?page_search_query={q}"}]


# ---------------------------------------------------------------- yedek cevaplar
def analyze_profile(u, lang, last_result=None):
    c = code(lang)
    s = p("analysis", c)
    return {"ozet": s[0], "erisim": s[1], "ogrenme": s[2], "ekosistem": s[3], "neden": s[4]}


def generate_test(u, subject):
    return questions(20, code())


def explain_mistakes(items, lang):
    c = code(lang)
    return [{"text": p("why_wrong", c, mine=it["mine"], right=it["right"], konu=it["konu"]),
             "sources": search_links(it["konu"], c), "web": False} for it in items]


def make_plan(u, subject, topics, done_days=None, days=7):
    c = code()
    weak = sorted(topics or {}, key=(topics or {}).get)[:3] or [subject]
    out = []
    for i in range(days):
        k = i % 7  # her hafta: 5 gun zayif konular, 1 gun deneme, 1 gun tekrar
        title = weak[(i - i // 7 * 2) % len(weak)] if k < 5 else \
            (p("plan_test", c) if k == 5 else p("plan_rev", c))
        out.append({"gun": i + 1, "baslik": title, "gorevler": p("plan_tasks", c)})
    days = out
    return {"neden": p("plan_why", c, w=", ".join(weak)), "gunler": days}


def mentor_reply(u, history, message, topics=None):
    """Soru kaybolmasin: Arastirma Kutusu'na eklenir, baglanti gelince cevaplanir."""
    if (u or {}).get("id") and (message or "").strip():
        import uuid
        from core import db
        db.add_request(u["id"], message.strip(), "", "", u.get("language") or "Türkçe",
                       client_id=str(uuid.uuid4()))
    return p("mentor", code())


def transform_text(text, target_lang, simplify):
    return f"_{p('same_text', code())}_\n\n{text}"


def alt_text(image_bytes, mime, lang="Türkçe"):
    return p("alt", code(lang))


def offline_pack_full(u, subject, topic):
    c = code()
    return p("lesson", c, topic=topic, subject=subject), questions(10, c)


def offline_pack(u, subject, topic):
    return p("lesson", code(), topic=topic, subject=subject)


def teacher_lesson(topic, grade, minutes, levels, lang):
    c = code(lang)
    lv = "\n".join(p("lvl_act", c, l=x) for x in levels) or "-"
    return p("teacher", c, topic=topic, grade=grade, minutes=minutes,
             m2=max(25, int(minutes) - 10), levels=lv)


def class_summary(rows, lang):
    return p("class", code(lang))


def full_report(student, data, audience, lang):
    return p("report", code(lang)) + f"\n\n```\n{data}\n```"


def talent_report(student, summary, audience, lang):
    return p("report", code(lang)) + f"\n\n{summary}"


def parent_advice(child, results, plan_progress, lang):
    return p("parent", code(lang))


def research_answer(question, subject, lang):
    c = code(lang)
    topic = subject or question[:60]
    return f"{note(c)}\n\n{p('research', c)}", search_links(topic, c)


def fact_check(text, lang):
    c = code(lang)
    for f in FACTS.values():
        if any(k.lower() in text.lower() for k in f["keys"]):
            ozet, aciklama, dogru = f["txt"].get(c, f["txt"]["en"])
            return {"karar": f["karar"], "guven": f["guven"], "ozet": ozet, "aciklama": aciklama,
                    "isaretler": [], "nasil_kontrol": p("fc_steps", c),
                    "dogru_bilgi": dogru if f["karar"] != "dogru" else "",
                    "sources": [{"title": a, "url": b} for a, b in f["src"]]}
    q = quote_plus(text[:120])
    return {"karar": "belirsiz", "guven": 0, "ozet": p("fc_unknown", c), "aciklama": "",
            "isaretler": [], "nasil_kontrol": p("fc_steps", c), "dogru_bilgi": "",
            "sources": [{"title": "Google", "url": f"https://www.google.com/search?q={q}"},
                        {"title": "Google Fact Check Explorer",
                         "url": f"https://toolbox.google.com/factcheck/explorer/search/{q}"}]}


BCP47 = {"tr": "tr-TR", "az": "az-AZ", "en": "en-US", "ru": "ru-RU", "ar": "ar-SA"}


def browser_tts_html(text, lang_name=None):
    """OpenAI sesi yoksa: tarayicinin kendi sesiyle (Web Speech API) okuma dugmesi."""
    c = code(lang_name)
    return (f"""<div style="font-family:sans-serif">
<button id="s" style="padding:8px 14px;border-radius:10px;border:1px solid #ccc;cursor:pointer">
{P['tts'][c]}</button>
<button id="x" style="padding:8px 14px;border-radius:10px;border:1px solid #ccc;cursor:pointer">
{P['stop'][c]}</button></div>
<script>
const txt = {json.dumps(text[:6000]).replace("</", "<\\/")};
document.getElementById("s").onclick = () => {{
  speechSynthesis.cancel();
  const u = new SpeechSynthesisUtterance(txt); u.lang = "{BCP47[c]}"; u.rate = 0.95;
  speechSynthesis.speak(u);
}};
document.getElementById("x").onclick = () => speechSynthesis.cancel();
</script>""")
