"""Tarama ayarları. Kaynak eklemek / çıkarmak için bu dosyayı düzenleyin."""

# Resmi sayfalar: bu sitelerdeki her "tatil" duyurusu bizi ilgilendirir
# (site zaten Konya'ya / ilgili ilçeye ait).
OFFICIAL_PAGES = [
    # scope "il": duyuru metninde hedef ilçe ya da il geneli de aranır
    {"name": "Konya Valiliği", "url": "https://www.konya.gov.tr/", "scope": "il"},
    {"name": "Konya Valiliği Duyurular", "url": "https://www.konya.gov.tr/duyurular", "scope": "il"},
    {"name": "Konya Valiliği Haberler", "url": "https://www.konya.gov.tr/haberler", "scope": "il"},
    {"name": "Konya İl MEB", "url": "https://konya.meb.gov.tr/", "scope": "il"},
    {"name": "Selçuklu İlçe MEB", "url": "https://selcuklu.meb.gov.tr/"},
    {"name": "Meram İlçe MEB", "url": "https://meram.meb.gov.tr/"},
    {"name": "Karatay İlçe MEB", "url": "https://karatay.meb.gov.tr/"},
    {"name": "Ilgın İlçe MEB", "url": "https://ilgin.meb.gov.tr/"},
    {"name": "Ilgın Kaymakamlığı", "url": "https://www.ilgin.gov.tr/"},
    {"name": "Ilgın Belediyesi", "url": "https://www.ilgin.bel.tr/"},
]

# Haber akışları (RSS). Burada "Konya" + hedef ilçe/il geneli şartı aranır.
# Google Haberler, tragikkonya / konyaakom gibi hesapların paylaştığı
# haberleri yerel sitelerden birkaç dakika içinde yakalar.
NEWS_FEEDS = [
    {
        "name": "Google Haberler: Konya kar tatili",
        "url": "https://news.google.com/rss/search?q=Konya+okullar+tatil+when:2d&hl=tr&gl=TR&ceid=TR:tr",
    },
    {
        "name": "Google Haberler: Ilgın tatil",
        "url": "https://news.google.com/rss/search?q=Ilg%C4%B1n+okullar+tatil+when:2d&hl=tr&gl=TR&ceid=TR:tr",
    },
]

# İsteğe bağlı: X / Instagram hesapları için RSS adresleri
# (ör. rss.app, RSSHub). GitHub'da EXTRA_FEEDS adlı bir "secret" veya
# "variable" olarak, her satıra bir adres gelecek şekilde girilebilir.
# Bu akışlar haber akışı gibi değerlendirilir.

TARGET_PLACES = ["selçuklu", "meram", "karatay", "ılgın", "ilgın"]
WHOLE_PROVINCE = [
    "il genelinde", "il genelindeki", "tüm ilçe", "tüm okullar", "bütün ilçe",
    "merkez ilçe", "merkezde", "merkezdeki", "konya merkez", "konya genelinde", "31 ilçe", "31 ilçesinde", "31 ilçede",
]

# "Konya'da (yarın) okullar tatil" gibi ilçe belirtmeyen başlıklar il geneli sayılır
PROVINCE_PATTERNS = [r"konya'?(da|daki)( yarın| bugün)?( de| da)?( tüm| bütün)? okullar"]

HOLIDAY_WORDS = [
    "tatil", "eğitime ara", "eğitim öğretime ara", "eğitim-öğretime ara",
    "eğitime 1 gün ara", "ara verildi", "ara verilmiştir",
]
CONTEXT_PATTERNS = [r"\bkar\b", r"\bkar ", r"karla", r"kar yağ", r"buzlanma", r"olumsuz hava",
                    r"hava koşul", r"fırtına", r"\bdon\b", r"\bokul", r"eğitim"]
EXCLUDE_WORDS = ["yarıyıl", "yaz tatili", "ara tatil", "bayram", "sömestr", "15 tatil"]

# Haber akışlarında bu kadar saatten eski haberler yok sayılır.
NEWS_MAX_AGE_HOURS = 36
