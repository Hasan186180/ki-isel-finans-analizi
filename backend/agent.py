# -*- coding: utf-8 -*-
"""
FinanceAgent Controller Sınıfı
Bu sınıf, Google Gemini ve Groq API (fallback) bağlantılarını kurar,
hata yönetimini sağlar ve finans analiz pipeline'ını (ayıklama, kategorizasyon, 
analiz, öneriler, bütçe kıyaslama) ardışık olarak yönetir.
"""

import os
import re
import logging
from dotenv import load_dotenv

# dotenv'i yükle
load_dotenv(override=True)

import sys

# Proje kök dizinini Python yoluna ekle (İçe aktarma sorunlarını önlemek için)
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(CURRENT_DIR)
if PROJECT_ROOT not in sys.path:
    sys.path.append(PROJECT_ROOT)

# Logger ayarları
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

# Prompt şablonlarını içe aktar
from backend.prompts import (
    SYSTEM_PROMPT,
    get_extraction_prompt,
    get_categorization_prompt,
    get_analysis_prompt,
    get_suggestion_prompt,
    get_budget_analysis_prompt,
)


class FinanceAgent:
    """
    Kişisel finans verilerini işleyen, LLM'ler arası fallback (Gemini -> Groq)
    mekanizmasına sahip akıllı finans asistanı sınıfı.
    """

    def __init__(self, gemini_api_key: str = None, groq_api_key: str = None):
        """
        API anahtarlarını yükler ve servis sağlayıcıların istemcilerini hazırlar.
        """
        self.gemini_api_key = gemini_api_key or os.getenv("GEMINI_API_KEY")
        self.groq_api_key = groq_api_key or os.getenv("GROQ_API_KEY")

        # API Key kontrolü ve uyarılar
        if not self.gemini_api_key:
            logger.warning("⚠️ GEMINI_API_KEY bulunamadı. Gemini çağrıları başarısız olabilir.")
        if not self.groq_api_key:
            logger.warning("⚠️ GROQ_API_KEY bulunamadı. Fallback Llama 3 çağrıları başarısız olabilir.")

        self._init_clients()

    def _init_clients(self):
        """
        Servis istemcilerini tembel yükleme (lazy init) ile başlatmaya hazır hale getirir.
        """
        self.gemini_configured = False
        self.groq_client = None

    def _call_llm(self, prompt: str) -> str:
        """
        LLM çağrısını gerçekleştirir. Önce Gemini 1.5 Flash denenir,
        hata durumunda Groq API üzerinden Llama 3.1 8B modeline geçiş (fallback) yapılır.
        """
        # 1. Google Gemini Denemesi
        if self.gemini_api_key and self.gemini_api_key != "your_gemini_api_key_here":
            try:
                import google.generativeai as genai

                if not self.gemini_configured:
                    genai.configure(api_key=self.gemini_api_key)
                    self.gemini_configured = True

                logger.info("🤖 Gemini API çağrısı yapılıyor...")
                # system_instruction parametresi ile sistem rolü verilir
                model = genai.GenerativeModel(
                    model_name="gemini-2.5-flash",
                    system_instruction=SYSTEM_PROMPT
                )
                response = model.generate_content(prompt)
                
                if response and response.text:
                    logger.info("🟢 Gemini çağrısı başarılı.")
                    return response.text
                else:
                    raise Exception("Gemini boş yanıt döndürdü.")

            except Exception as e:
                logger.error(f"❌ Gemini başarısız oldu. Hata: {str(e)}")
                logger.info("⚠️ Gemini başarısız, Groq fallback devrede...")
        else:
            logger.info("⚠️ Gemini API Key eksik veya varsayılan değerde. Doğrudan Groq deneniyor...")

        # 2. Groq Fallback Denemesi
        if self.groq_api_key and self.groq_api_key != "your_groq_api_key_here":
            try:
                from groq import Groq

                if not self.groq_client:
                    self.groq_client = Groq(api_key=self.groq_api_key)

                logger.info("🤖 Groq Llama 3 API çağrısı yapılıyor...")
                
                # Groq modelleri: llama-3.1-8b-instant veya llama-3.3-70b-versatile
                chat_completion = self.groq_client.chat.completions.create(
                    messages=[
                        {"role": "system", "content": SYSTEM_PROMPT},
                        {"role": "user", "content": prompt}
                    ],
                    model="llama-3.1-8b-instant"
                )
                
                result = chat_completion.choices[0].message.content
                if result:
                    logger.info("🟢 Groq Llama 3 çağrısı başarılı.")
                    return result
                else:
                    raise Exception("Groq boş yanıt döndürdü.")

            except Exception as e:
                logger.error(f"❌ Groq API çağrısı da başarısız oldu. Hata: {str(e)}")
                raise Exception(f"Her iki LLM de yanıt vermedi. Gemini Hatası / Groq Hatası: {str(e)}")
        else:
            raise Exception("API anahtarları eksik veya geçersiz. Lütfen .env dosyasını kontrol edin.")

    def analyze(self, user_input: str, income: float = None) -> dict:
        """
        Kullanıcının metin girdisini alan ve 5 adımlı pipeline'ı çalıştıran ana fonksiyon.
        Girdi olarak opsiyonel aylık gelir (income) parametresi alırsa 50/30/20 bütçe analizini de yapar.
        """
        logger.info("🏁 Finansal analiz pipeline'ı başlatıldı.")
        
        try:
            # Adım 1: Harcama Ayıklama
            logger.info("⚡ Adım 1 başlatılıyor: Harcama kalemleri ayıklanıyor...")
            extraction_prompt = get_extraction_prompt(user_input)
            extracted_expenses = self._call_llm(extraction_prompt)
            logger.info("✅ Adım 1 tamamlandı: Harcamalar ayıklandı.")

            # Adım 2: Kategorilere Ayırma
            logger.info("⚡ Adım 2 başlatılıyor: Kategorizasyon yapılıyor...")
            categorization_prompt = get_categorization_prompt(extracted_expenses)
            categorized_expenses = self._call_llm(categorization_prompt)
            logger.info("✅ Adım 2 tamamlandı: Harcamalar kategorilere atandı.")

            # Adım 3: Finansal Analiz
            logger.info("⚡ Adım 3 başlatılıyor: Harcamalar analiz ediliyor...")
            analysis_prompt = get_analysis_prompt(categorized_expenses)
            analysis_result = self._call_llm(analysis_prompt)
            logger.info("✅ Adım 3 tamamlandı: Harcama analizi raporu üretildi.")

            # Adım 4: Tasarruf Önerileri
            logger.info("⚡ Adım 4 başlatılıyor: Tasarruf önerileri hazırlanıyor...")
            suggestion_prompt = get_suggestion_prompt(analysis_result)
            suggestions = self._call_llm(suggestion_prompt)
            logger.info("✅ Adım 4 tamamlandı: Akıllı tasarruf önerileri oluşturuldu.")

            # Adım 5 (Opsiyonel): Bütçe Analizi (50/30/20)
            budget_analysis = None
            if income is not None and income > 0:
                logger.info("⚡ Adım 5 başlatılıyor: 50/30/20 bütçe analizi hesaplanıyor...")
                budget_prompt = get_budget_analysis_prompt(income, categorized_expenses)
                budget_analysis = self._call_llm(budget_prompt)
                logger.info("✅ Adım 5 tamamlandı: Bütçe analizi tamamlandı.")

            return {
                "status": "success",
                "extracted_expenses": extracted_expenses,
                "categorized_expenses": categorized_expenses,
                "analysis": analysis_result,
                "suggestions": suggestions,
                "budget_analysis": budget_analysis
            }

        except Exception as e:
            logger.error(f"🔴 Pipeline hatası: {str(e)}")
            return {
                "status": "error",
                "message": f"Pipeline analizi sırasında hata oluştu: {str(e)}"
            }

    def parse_for_charts(self, categorized_data: str) -> dict:
        """
        Kategorilere ayrılmış harcama metnini parse ederek grafikler için sayısal bir sözlük (dict) oluşturur.
        Format: {'kira': 5000.0, 'yemek': 2300.0, ...}
        """
        categories = {
            "kira": 0.0,
            "yemek": 0.0,
            "ulaşım": 0.0,
            "eğlence": 0.0,
            "abonelik": 0.0,
            "diğer": 0.0
        }
        
        if not categorized_data:
            return categories

        current_category = None
        lines = categorized_data.split("\n")
        
        for line in lines:
            line_clean = line.strip().lower()
            if not line_clean:
                continue

            # Kategori satırını yakala
            if "kategori:" in line_clean:
                cat_part = line_clean.split("kategori:")[-1].strip()
                # Eşleşen kategoriyi bul
                found = False
                for cat in categories.keys():
                    if cat in cat_part:
                        current_category = cat
                        found = True
                        break
                if not found:
                    # Yakın anlamlı kategori eşleştirmeleri
                    if "kira" in cat_part or "fatura" in cat_part or "konut" in cat_part:
                        current_category = "kira"
                    elif "yemek" in cat_part or "market" in cat_part or "gıda" in cat_part:
                        current_category = "yemek"
                    elif "ulaşım" in cat_part or "yol" in cat_part or "araba" in cat_part or "benzin" in cat_part or "taksi" in cat_part:
                        current_category = "ulaşım"
                    elif "eğlence" in cat_part or "aktivite" in cat_part or "sosyal" in cat_part or "tatil" in cat_part:
                        current_category = "eğlence"
                    elif "abonelik" in cat_part or "üye" in cat_part or "netflix" in cat_part or "spotify" in cat_part:
                        current_category = "abonelik"
                    else:
                        current_category = "diğer"
            
            # Harcama kalemini yakala (örn: "- market (1800 try)" veya "- Netflix 139 TL")
            elif (line_clean.startswith("-") or line_clean.startswith("*")) and current_category:
                # Satırdaki son sayısal değeri arayalım (genellikle parantez içindedir)
                # Önce parantez içine bakalım: örn. (1800 try) veya (120.50 tl)
                match_paren = re.search(r'\(([\d.,\s]+)', line_clean)
                if match_paren:
                    num_str = match_paren.group(1).replace(",", ".").strip()
                    # Sayısal olmayan karakterleri temizle (nokta hariç)
                    num_str = re.sub(r'[^\d.]', '', num_str)
                    try:
                        categories[current_category] += float(num_str)
                    except ValueError:
                        pass
                else:
                    # Parantez yoksa, satırdaki tüm sayıları bul ve en sonuncusunu al
                    nums = re.findall(r'[\d.,]+', line_clean)
                    if nums:
                        num_str = nums[-1].replace(",", ".").strip()
                        num_str = re.sub(r'[^\d.]', '', num_str)
                        try:
                            categories[current_category] += float(num_str)
                        except ValueError:
                            pass
                            
        return categories
