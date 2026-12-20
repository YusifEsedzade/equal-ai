"""EQUAL AI - Ders ve bolum listeleri.

Yeni bolum/ders eklemek icin buraya Turkce adini yazin ve core/i18n.py icindeki
T sozlugune 4 dildeki cevirisini ekleyin.
"""

SCHOOL_SUBJECTS = ["Matematik", "Fen Bilimleri", "Türkçe", "İngilizce", "Fizik", "Kimya",
                   "Biyoloji"]

UNIVERSITY = {
    "Tıp": ["Anatomi", "Fizyoloji", "Biyokimya", "Farmakoloji", "Patoloji", "Mikrobiyoloji"],
    "Mimarlık": ["Mimari Tasarım", "Yapı Statiği", "Mimarlık Tarihi", "Yapı Malzemeleri",
                 "Kentsel Tasarım", "Teknik Çizim"],
    "Bilgisayar Mühendisliği": ["Programlamaya Giriş", "Veri Yapıları ve Algoritmalar",
                                "Veritabanı Sistemleri", "İşletim Sistemleri",
                                "Bilgisayar Ağları", "Yapay Zekâ"],
    "Siber Güvenlik": ["Ağ Güvenliği", "Kriptografi", "Sızma Testi ve Etik Hacking",
                       "Güvenli Yazılım Geliştirme", "Dijital Adli Bilişim",
                       "Bilgi Güvenliği Yönetimi"],
    "Elektronik Mühendisliği": ["Devre Analizi", "Analog Elektronik", "Sayısal Elektronik",
                                "Sinyaller ve Sistemler", "Mikroişlemciler",
                                "Elektromanyetik Alanlar"],
    "Makine Mühendisliği": ["Statik", "Dinamik", "Termodinamik", "Akışkanlar Mekaniği",
                            "Malzeme Bilimi", "Makine Elemanları"],
    "İnşaat Mühendisliği": ["Mukavemet", "Yapı Analizi", "Zemin Mekaniği", "Betonarme",
                            "Hidrolik", "Ulaştırma Mühendisliği"],
    "İşletme ve Ekonomi": ["Mikroekonomi", "Makroekonomi", "Muhasebe", "Pazarlama",
                           "Finansal Yönetim", "İstatistik"],
    "Psikoloji": ["Genel Psikoloji", "Gelişim Psikolojisi", "Sosyal Psikoloji",
                  "Bilişsel Psikoloji", "Araştırma Yöntemleri", "Klinik Psikolojiye Giriş"],
}

OTHER = "Diğer"
SEP = " · "  # universite dersleri "Bolum · Ders" olarak saklanir


def is_university(subject):
    return SEP in (subject or "")

INTERESTS = ["Matematik ve mantık", "Fen ve doğa", "Teknoloji ve programlama",
             "Mühendislik ve robotik", "Sağlık ve tıp", "Sanat ve tasarım", "Müzik",
             "Edebiyat ve okuma", "Yabancı diller", "Tarih ve sosyal bilimler", "Spor",
             "Girişimcilik"]
