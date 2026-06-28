# -*- coding: utf-8 -*-
"""
FastAPI REST API
Kişisel Finans AI Agent'ını dış dünyaya açan servis katmanı.
Streamlit arayüzü veya diğer harici uygulamalar bu servis üzerinden analiz yapar.
"""

import os
import sys
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

# Proje kök dizinini Python yoluna ekle (İçe aktarma sorunlarını önlemek için)
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(CURRENT_DIR)
if PROJECT_ROOT not in sys.path:
    sys.path.append(PROJECT_ROOT)

from backend.agent import FinanceAgent

app = FastAPI(
    title="AI Finans Asistanı API",
    description="Kullanıcı metinlerinden harcama verilerini ayıklayan ve finansal öneriler sunan API.",
    version="1.0.0"
)

# CORS Ayarları (Frontend / Streamlit erişimi için)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Geliştirme aşaması için tüm kökenlere izin veriyoruz
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class AnalyzeRequest(BaseModel):
    """
    Kullanıcıdan gelen analiz isteği şeması.
    """
    user_input: str = Field(
        ...,
        min_length=10,
        description="Analiz edilecek harcama metni (örn: SMS, not, liste)",
        json_schema_extra={"example": "Bu ay kira 7500 TL, market 1800 TL, Netflix 139 TL ödedim. Taksiye 350 TL verdim."}
    )
    income: float = Field(
        default=None,
        description="Kullanıcının aylık geliri (50/30/20 bütçe analizi için opsiyonel)",
        json_schema_extra={"example": 30000.0}
    )


class AnalyzeResponse(BaseModel):
    """
    API'den dönen analiz sonucu şeması.
    """
    status: str = Field(..., description="İşlem durumu ('success' veya 'error')")
    extracted_expenses: str = Field(..., description="Metinden ayıklanan harcama listesi")
    categorized_expenses: str = Field(..., description="Kategorize edilmiş harcama listesi")
    analysis: str = Field(..., description="Genel harcama analizi ve yorumlar")
    suggestions: str = Field(..., description="Akıllı tasarruf önerileri")
    budget_analysis: str = Field(default=None, description="Bütçe analizi (50/30/20) sonuçları")


@app.get("/health")
def health_check():
    """
    Servisin çalışıp çalışmadığını kontrol eden sağlık testi endpoint'i.
    """
    return {"status": "ok", "message": "Finans Asistanı API çalışıyor"}


@app.post("/analyze", response_model=AnalyzeResponse)
def analyze_expenses(request: AnalyzeRequest):
    """
    Kullanıcının gönderdiği harcama metnini FinanceAgent ile işler.
    Tüm pipeline adımlarını çalıştırır ve sonuçları döndürür.
    """
    # Her istekte yeni bir agent nesnesi oluşturuyoruz veya tekil (singleton) yapabiliriz.
    # Burada temiz bir yapı için her istekte oluşturulması tercih edilmiştir.
    agent = FinanceAgent()
    
    result = agent.analyze(user_input=request.user_input, income=request.income)
    
    if result["status"] == "error":
        raise HTTPException(
            status_code=500,
            detail=result.get("message", "Bilinmeyen bir agent hatası oluştu.")
        )
    
    return AnalyzeResponse(
        status=result["status"],
        extracted_expenses=result["extracted_expenses"],
        categorized_expenses=result["categorized_expenses"],
        analysis=result["analysis"],
        suggestions=result["suggestions"],
        budget_analysis=result.get("budget_analysis")
    )


if __name__ == "__main__":
    import uvicorn
    # Uygulamayı 8000 portunda başlatıyoruz
    uvicorn.run("backend.app:app", host="0.0.0.0", port=8000, reload=True)
