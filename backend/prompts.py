# -*- coding: utf-8 -*-
"""
Kişisel Finans AI Agent Prompt Şablonları
Bu dosya, finansal verileri analiz eden, harcamaları ayıklayan, kategorize eden
ve bütçe tavsiyeleri veren tüm LLM prompt şablonlarını içerir.
"""

# AI Ajanının genel karakterini ve uzmanlık alanını belirleyen sistem prompt'u
SYSTEM_PROMPT = """Sen deneyimli ve sertifikalı bir kişisel finans danışmanısın.
Kullanıcıların harcama alışkanlıklarını analiz eder, gereksiz giderleri tespit eder,
bütçe disiplini oluşturmalarına yardımcı olur ve net, uygulanabilir tasarruf önerileri sunarsın.
Cevapların her zaman açık, anlaşılır, Türkçe, maddeli ve sade olmalıdır.
Finansal analizlerinde gerçekçi ve motive edici bir ton kullan."""


def get_extraction_prompt(user_input: str) -> str:
    """
    Kullanıcının girdiği serbest metinden harcama kalemlerini ayıklar.
    Para birimlerini normalize eder, tekrarlı harcamaları birleştirir ve yaklaşık değerleri işaretler.
    """
    return f"""Aşağıdaki serbest metni analiz et ve harcama kalemlerini ayıkla.

Kurallar:
1. Sadece net harcamaları çıkar. Gelir veya borç alma gibi durumları harcama olarak ekleme.
2. Tutar belirtilmemişse tahminde bulunma, "belirtilmemiş" yaz.
3. Para birimlerini standartlaştır (TL, TRY, ₺, lira gibi tüm ifadeleri sadece sayısal değere çevir. Varsayılan para birimi Türk Lirası'dır).
4. Eğer aynı kalemden birden fazla kez harcandığı belirtilmişse (örn: "2 kez sinema toplam 300 TL" veya "sinemaya 100 ve 200 TL verdim"), bunları tek bir kalemde birleştir ve toplam tutarı yaz.
5. "Yaklaşık", "ortalama", "civarında" gibi belirsizlik bildiren ifadeler varsa bunu işaretle.
6. Çıktıyı SADECE aşağıdaki formatta satır satır ver. Başka hiçbir açıklama, giriş veya sonuç cümlesi ekleme.

Format:
Kalem: [Kalem Adı] | Tutar: [Sayısal Değer veya "belirtilmemiş"] | Para Birimi: [TRY/USD/EUR] | Yaklaşık: [Evet/Hayır]

Örnek Giriş:
"Bu ay kira için 7500 TL, markete yaklaşık 1800 TL ve Netflix'e 139 TL ödedim. Ayrıca arkadaşımdan 500 TL borç aldım. İki kez taksiye bindim biri 150 TL diğeri 200 TL tuttu."

Örnek Çıktı:
Kalem: Kira | Tutar: 7500 | Para Birimi: TRY | Yaklaşık: Hayır
Kalem: Market | Tutar: 1800 | Para Birimi: TRY | Yaklaşık: Evet
Kalem: Netflix Aboneliği | Tutar: 139 | Para Birimi: TRY | Yaklaşık: Hayır
Kalem: Taksi | Tutar: 350 | Para Birimi: TRY | Yaklaşık: Hayır

Analiz edilecek metin:
{user_input}
"""


def get_categorization_prompt(expense_list: str) -> str:
    """
    Ayıklanmış harcama listesini belirlenen kategorilere ayırır.
    Kategoriler: kira, yemek, ulaşım, eğlence, abonelik, diğer
    """
    return f"""Aşağıda verilen harcama listesini analiz et ve her bir kalemi aşağıdaki 6 kategoriden birine ata:
Kategoriler: kira, yemek, ulaşım, eğlence, abonelik, diğer

Kurallar:
1. Her harcama kalemi sadece bir kategoriye ait olabilir.
2. Çıktı formatına kesinlikle sadık kal.
3. Başka hiçbir açıklama metni yazma.

Format:
Kategori: [Kategori Adı]
- [Kalem Adı] ([Tutar] [Para Birimi])
- [Kalem Adı] ([Tutar] [Para Birimi])

Örnek Liste:
Kalem: Kira | Tutar: 7500 | Para Birimi: TRY | Yaklaşık: Hayır
Kalem: Market | Tutar: 1800 | Para Birimi: TRY | Yaklaşık: Evet
Kalem: Netflix | Tutar: 139 | Para Birimi: TRY | Yaklaşık: Hayır
Kalem: Taksi | Tutar: 350 | Para Birimi: TRY | Yaklaşık: Hayır

Örnek Çıktı:
Kategori: kira
- Kira (7500 TRY)
Kategori: yemek
- Market (1800 TRY)
Kategori: abonelik
- Netflix (139 TRY)
Kategori: ulaşım
- Taksi (350 TRY)

Harcama Listesi:
{expense_list}
"""


def get_analysis_prompt(categorized_data: str) -> str:
    """
    Kategorilere ayrılmış harcamaları analiz ederek en yüksek harcama alanlarını,
    riskli veya gereksiz harcamaları tespit eder.
    """
    return f"""Kategorilere ayrılmış harcama verilerini detaylıca analiz et.

Senden istenenler:
1. Toplam harcama tutarını hesapla ve belirt.
2. En yüksek harcama yapılan ilk 3 alanı/kategoriyi belirle ve oranlarını yorumla.
3. Riskli, gereksiz veya azaltılabilecek (özellikle eğlence, abonelik veya tekrarlı ufak harcamalar gibi) harcama kalemlerini tespit et.
4. Genel harcama örüntüsü hakkında profesyonel finansal yorumunu yap (örn: bütçe dengeli mi, tasarrufa alan kalıyor mu?).

Kurallar:
- Analizini maddeler halinde ve net başlıklarla sun.
- Türkçe yaz. Anlaşılır ve motive edici finansal terimler kullan.

Kategorize Edilmiş Veri:
{categorized_data}
"""


def get_suggestion_prompt(analysis_result: str) -> str:
    """
    Finansal analiz sonuçlarına dayanarak kullanıcıya özel, uygulanabilir tasarruf önerileri üretir.
    """
    return f"""Aşağıdaki finansal analiz sonucuna dayanarak kullanıcı için tasarruf önerileri üret.

Kurallar:
1. Öneriler net, pratik ve günlük hayatta kolayca uygulanabilir olsun.
2. En az 3, en fazla 7 öneri sun.
3. Her öneri için bir başlık yaz ve bu öneriyi neden sunduğunu, kullanıcıya ayda yaklaşık ne kadar tasarruf sağlayabileceğini kısaca açıkla.
4. Önerileri önem sırasına göre sırala.

Finansal Analiz Sonucu:
{analysis_result}
"""


def get_budget_analysis_prompt(income: float, categorized_data: str) -> str:
    """
    Kullanıcının geliri ve kategorize edilmiş harcamaları doğrultusunda 50/30/20 kuralı analizi yapar.
    """
    return f"""Kullanıcının aylık geliri: {income} TRY
Kategorize edilmiş harcama verisi:
{categorized_data}

Bu verileri kişisel finansın altın kuralı olan "50/30/20 Kuralı"na göre analiz et:
- %50 İhtiyaçlar (Kira, faturalar, temel yemek, ulaşım vb.)
- %30 İstekler (Eğlence, dışarıda yemek, abonelikler vb.)
- %20 Tasarruf ve Yatırım (Veya borç ödeme)

Senden istenenler:
1. Kullanıcının mevcut harcamalarını İhtiyaç, İstek ve Tasarruf olarak sınıflandır.
2. Bu üç kategorinin toplam harcama içindeki tutarlarını ve gelire göre yüzdelik oranlarını hesapla.
3. 50/30/20 kuralı limitleriyle karşılaştırarak bütçe aşımı olup olmadığını değerlendir.
4. Kullanıcıya bütçesini bu kurala uydurması için net ve somut hedefler ver.

Çıktıyı başlıklar halinde, net ve anlaşılır bir şekilde sun.
"""
