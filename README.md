# 💰 AI Finans Asistan Agent (v1.0 MVP)

AI Finans Asistan Agent, kullanıcının serbest metin olarak girdiği harcama verilerini (banka SMS'leri, faturalar, alışveriş listeleri, el yazısı notlar vb.) alarak yapay zeka ile otomatik olarak ayıklayan, kategorize eden, bütçesini analiz eden ve kişiye özel tasarruf önerileri üreten akıllı bir finansal asistan uygulamasıdır.

---

## 🎯 Ne Yapar?

- **Harcama Ayıklama**: Serbest metinlerden harcanan kalemleri, para birimlerini ve tutarları net bir şekilde ayıklar, tekrarlı harcamaları akıllıca birleştirir.
- **Akıllı Kategorizasyon**: Harcamaları `kira`, `yemek`, `ulaşım`, `eğlence`, `abonelik` ve `diğer` olarak 6 ana kategoriye atar.
- **Detaylı Finansal Yorum**: Bütçedeki en büyük harcama kalemlerini ve tasarruf edilebilecek riskli/gereksiz alanları analiz eder.
- **50/30/20 Bütçe Kıyaslama**: Gelirinize göre harcama alışkanlıklarınızı analiz edip bütçe kurallarına ne kadar uyduğunuzu gösterir.
- **Kişiselleştirilmiş Öneriler**: Günlük hayata uygun, gerçekçi ve bütçe disiplini sağlayan 3 ila 7 adet tasarruf önerisi sunar.
- **Premium Arayüz & Görselleştirme**: Plotly destekli pasta (kategori dağılımı), bar (en yüksek harcamalar) ve gauge (finansal sağlık skoru) grafikleriyle bütçenizi görselleştirir.

---

## 🏗️ Mimari & Çalışma Akışı

```text
               +-------------------------------------------------+
               |              Kullanıcı Serbest Girdisi          |
               +-----------------------+-------------------------+
                                       |
                                       v
               +-------------------------------------------------+
               |   Adım 1: Harcama Kalemi Ayıklama (Extraction)   |
               +-----------------------+-------------------------+
                                       |
                                       v
               +-------------------------------------------------+
               |   Adım 2: Kategori Atama (Categorization)       |
               +-----------------------+-------------------------+
                                       |
                                       v
               +-------------------------------------------------+
               |   Adım 3: Harcama & Risk Analizi (Analysis)     |
               +-----------------------+-------------------------+
                                       |
                                       v
               +-------------------------------------------------+
               |   Adım 4: Tasarruf Önerileri (Suggestions)       |
               +-----------------------+-------------------------+
                                       |
                                       v
               +-------------------------------------------------+
               |   Adım 5: Bütçe Karşılaştırması (50/30/20)      |
               +-----------------------+-------------------------+
                                       |
                                       v
               +-------------------------------------------------+
               |   Görsel Dashboard & Grafikler (Streamlit UI)   |
               +-------------------------------------------------+
```

---

## ⚙️ Kurulum & Çalıştırma

### Gereksinimler
- Python 3.11+
- Google Gemini API Key (Google AI Studio'dan ücretsiz alınabilir)
- Groq API Key (console.groq.com'dan ücretsiz alınabilir)

### Çalıştırma Adımları

1. **Depoyu Klonlayın veya İlgili Dizin Açın**:
   ```bash
   cd c:\Users\PC\Desktop\kişisel-finans-analizi
   ```

2. **Sanal Ortam (Virtual Environment) Oluşturun ve Aktifleştirin**:
   ```bash
   python -m venv venv
   # Windows için:
   .\venv\Scripts\activate
   # macOS/Linux için:
   # source venv/bin/activate
   ```

3. **Gerekli Kütüphaneleri Kurun**:
   ```bash
   pip install -r requirements.txt
   ```

4. **API Anahtarlarını Yapılandırın**:
   Proje ana dizinindeki `.env` dosyasını açarak API anahtarlarınızı girin:
   ```env
   GEMINI_API_KEY=AIzaSy...
   GROQ_API_KEY=gsk_...
   BACKEND_URL=http://localhost:8000
   ```

5. **FastAPI Backend Sunucusunu Başlatın**:
   ```bash
   python backend/app.py
   ```
   *Backend sunucusu varsayılan olarak `http://localhost:8000` portunda çalışacaktır.*

6. **Streamlit Frontend Uygulamasını Başlatın**:
   Yeni bir terminal açıp sanal ortamı aktif ettikten sonra:
   ```bash
   streamlit run frontend/streamlit_app.py
   ```
   *Uygulama otomatik olarak tarayıcınızda açılacaktır.*

---

## 🚀 Streamlit Cloud'a Deploy Etme

Streamlit Cloud'da FastAPI backend çalıştırılamayacağı için uygulama **Standalone (Bağımsız) Ajan Modu**nu destekler. Bu modda Streamlit, backend'e ihtiyaç duymadan doğrudan `FinanceAgent` sınıfını kullanarak LLM servislerine bağlanır.

1. Kodlarınızı bir **GitHub** deposuna yükleyin.
2. Deponuzda `.env` dosyasının **olmadığından** ve `.gitignore` dosyasının bunu hariç tuttuğundan emin olun.
3. [share.streamlit.io](https://share.streamlit.io) adresine gidin ve GitHub deponuzu bağlayın.
4. Deployment ayarlarında **Advanced Settings (Gelişmiş Ayarlar)** butonuna tıklayarak **Secrets** bölümüne API anahtarlarınızı ekleyin:
   ```toml
   GEMINI_API_KEY = "AIzaSy..."
   GROQ_API_KEY = "gsk_..."
   ```
5. Uygulamanızı yayınlayın (Deploy). Standalonde mod sayesinde backend sunucusu olmadan da uygulamanız sorunsuz çalışacaktır!

---

## 📁 Proje Klasör Yapısı

```text
kişisel-finans-analizi/
│
├── backend/
│   ├── __init__.py
│   ├── agent.py         # Gemini ve Groq (Llama 3) fallback'li agent controller
│   ├── app.py           # FastAPI backend endpoints
│   └── prompts.py       # Ajanın kullandığı 5 adet fonksiyonel prompt şablonu
│
├── frontend/
│   └── streamlit_app.py # Premium dark temalı, Plotly grafikli Streamlit arayüzü
│
├── scratch/
│   └── test_agent.py    # Test ve doğrulama betiği
│
├── .env                 # API keyleri ve backend URL (Lokal)
├── .env.example         # Çevre değişkenleri şablonu
├── requirements.txt     # Bağımlılık paketleri listesi
└── README.md            # Detaylı proje dökümantasyonu
```

---

## 📝 Örnek Senaryo Kullanımı

**Girdi Metni**:
> "Kira için 7500 TL ödedim. Market alışverişi yaklaşık 1800 TL tuttu. Netflix aboneliğim 139 TL, taksiye ise 350 TL verdim."

**Ajan Analiz Süreci**:
- **extraction**: Harcama kalemlerini ayıklar: Kira (7500 TRY), Market (1800 TRY - Yaklaşık), Netflix (139 TRY), Taksi (350 TRY).
- **categorization**: Harcamaları kira, yemek, abonelik ve ulaşım olarak kategorize eder.
- **analysis**: Toplam harcamanın 9,789 TRY olduğunu hesaplar ve ana giderin kira (%76.6) olduğunu analiz eder.
- **suggestions**: Netflix abonelik seviyesini düşürmek, market alışverişlerinde bütçe yapmak gibi uygulanabilir tavsiyeler üretir.
- **budget_analysis**: Aylık gelire göre 50/30/20 bütçe oranını hesaplar.

---

## 🛠️ Kullanılan Teknolojiler

- **Python 3.11+**
- **FastAPI** — Hızlı ve asenkron web API'leri oluşturmak için.
- **Streamlit** — Hızlı ve etkileşimli veri uygulamaları geliştirmek için.
- **Google Gemini 1.5 Flash** — Birincil, hızlı ve akıllı büyük dil modeli.
- **Groq API / Llama 3 (8B)** — Gemini hata verdiğinde devreye giren yedek (fallback) dil modeli.
- **Plotly** — Göz alıcı, interaktif veri görselleştirme grafikleri için.
- **Pydantic** — FastAPI için veri şeması doğrulama kütüphanesi.
