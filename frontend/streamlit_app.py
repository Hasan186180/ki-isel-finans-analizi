# -*- coding: utf-8 -*-
"""
Streamlit Web UI Dashboard
Kullanıcı dostu, modern, premium ve interaktif harcama asistanı arayüzü.
FastAPI backend'e istek atabilir veya bağımsız (standalone) çalışabilir.
"""

import os
import sys
import requests
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go

# Proje kök dizinini Python yoluna ekle (Ajanı doğrudan import edebilmek için)
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(CURRENT_DIR)
if PROJECT_ROOT not in sys.path:
    sys.path.append(PROJECT_ROOT)

from backend.agent import FinanceAgent

# 1. SAYFA YAPILANDIRMASI
st.set_page_config(
    page_title="AI Kişisel Finans Asistanı",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# 2. PREMIUM TASARIM (CUSTOM CSS ENJEKSİYONU)
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;800&family=Plus+Jakarta+Sans:wght@300;400;600;700&display=swap');
    
    /* Genel Font Tanımları */
    html, body, [class*="css"], .stMarkdown {
        font-family: 'Plus Jakarta Sans', sans-serif;
    }
    
    h1, h2, h3 {
        font-family: 'Outfit', sans-serif;
        font-weight: 800;
    }
    
    /* Sidebar'ı ve kontrol butonunu tamamen gizle */
    [data-testid="collapsedControl"] {
        display: none !important;
    }
    section[data-testid="stSidebar"] {
        display: none !important;
    }
    .main .block-container {
        padding-left: 5rem !important;
        padding-right: 5rem !important;
        padding-top: 3rem !important;
    }
    
    /* Göz Alıcı Gradient Başlık */
    .gradient-text {
        background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-size: 3.2rem;
        font-weight: 800;
        margin-bottom: 0.2rem;
        text-shadow: 0px 10px 20px rgba(17, 153, 142, 0.15);
    }
    
    .gradient-subtitle {
        color: #8fa0b5;
        font-size: 1.15rem;
        font-weight: 400;
        margin-bottom: 2rem;
    }
    
    /* Glassmorphism Kart Yapısı */
    .premium-card {
        background: rgba(255, 255, 255, 0.03);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 16px;
        padding: 1.5rem;
        backdrop-filter: blur(12px);
        -webkit-backdrop-filter: blur(12px);
        margin-bottom: 1.5rem;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
        box-shadow: 0 4px 30px rgba(0, 0, 0, 0.1);
    }
    
    .premium-card:hover {
        transform: translateY(-4px);
        border-color: rgba(56, 239, 125, 0.4);
        box-shadow: 0 10px 30px rgba(56, 239, 125, 0.05);
    }
    
    /* Özel Başlık ve İkon */
    .card-title {
        font-size: 1.25rem;
        font-weight: 700;
        color: #ffffff;
        margin-bottom: 1rem;
        display: flex;
        align-items: center;
        gap: 0.5rem;
    }
    
    /* Tab Özelleştirmeleri */
    .stTabs [data-baseweb="tab-list"] {
        gap: 12px;
        background-color: rgba(255, 255, 255, 0.02);
        padding: 8px;
        border-radius: 12px;
        border: 1px solid rgba(255, 255, 255, 0.05);
    }
    
    .stTabs [data-baseweb="tab"] {
        height: 48px;
        background-color: transparent;
        border-radius: 8px;
        color: #8fa0b5;
        font-weight: 600;
        font-size: 15px;
        transition: all 0.2s ease;
        padding: 0 20px;
        border: none !important;
    }
    
    .stTabs [aria-selected="true"] {
        background-color: rgba(56, 239, 125, 0.1) !important;
        color: #38ef7d !important;
        border-radius: 8px;
    }
    
    /* Custom input ve button tasarımları */
    div.stButton > button:first-child {
        background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%) !important;
        color: white !important;
        border: none !important;
        font-weight: 700 !important;
        border-radius: 10px !important;
        padding: 0.6rem 2rem !important;
        box-shadow: 0 4px 15px rgba(56, 239, 125, 0.2) !important;
        transition: all 0.3s ease !important;
    }
    
    div.stButton > button:first-child:hover {
        transform: scale(1.02);
        box-shadow: 0 6px 20px rgba(56, 239, 125, 0.4) !important;
    }

    /* Kategori Badgeleri */
    .category-badge {
        display: inline-block;
        padding: 4px 10px;
        border-radius: 20px;
        font-size: 0.85rem;
        font-weight: 700;
        margin-right: 5px;
        text-transform: uppercase;
    }
    .badge-kira { background-color: rgba(52, 152, 219, 0.2); color: #3498db; border: 1px solid #3498db; }
    .badge-yemek { background-color: rgba(230, 126, 34, 0.2); color: #e67e22; border: 1px solid #e67e22; }
    .badge-ulasim { background-color: rgba(155, 89, 182, 0.2); color: #9b59b6; border: 1px solid #9b59b6; }
    .badge-eglence { background-color: rgba(241, 196, 15, 0.2); color: #f1c40f; border: 1px solid #f1c40f; }
    .badge-abonelik { background-color: rgba(26, 188, 156, 0.2); color: #1abc9c; border: 1px solid #1abc9c; }
    .badge-diger { background-color: rgba(149, 165, 166, 0.2); color: #95a5a6; border: 1px solid #95a5a6; }
</style>
""", unsafe_allow_html=True)


# 3. YARDIMCI VERİ VE ŞABLONLAR
SCENARIOS = {
    "Şablon Seçiniz (İsteğe Bağlı)...": "",
    "🎓 Öğrenci Harcamaları": "Kira için 3200 TL ödedim. Market alışverişi 1100 TL tuttu. Arkadaşlarımızla kafede oturduk 400 TL verdik. Spotify aboneliğim 59 TL, Netflix ise 139 TL. Sinemaya gittim 180 TL, yol masrafım ise otobüs kartı yüklemesi 250 TL.",
    "💼 Standart Çalışan Harcamaları": "Bu ay ev kirası 12000 TL, site aidatı 850 TL. Faturalar elektrik 450 TL, doğalgaz 900 TL, internet 220 TL tuttu. Market alışverişlerine Migros ve kasap dahil toplam 4800 TL ödedim. İşe gidip gelirken benzin harcamam 2200 TL oldu. Hafta sonu yemeğe çıktık 1200 TL, tiyatro bileti 450 TL. Youtube Premium ise 79 TL.",
    "📱 Banka SMS Formatsız Veriler": "Hesap sonu özeti: 25.06 tarihinde Netflix.com 139.00 TL, 26.06 BP Akaryakit 1200.00 TL, 27.06 Migros Sanal Market 1450.00 TL, 28.06 Getir Yemek 380.00 TL, fatura odeme kurumu elektrik 410 TL. Ayrica arkadasima kira payi yolladim 4500 TL.",
    "🌐 Karışık/Bilingual Harcamalar": "Kira paid 8000 Lira. Supermarket grocery shopping: 1500 TL. Uber ride to airport cost me 450 TL. Movie ticket 120 TL, pop-corn 80 TL. Spotify subscription monthly charge 59 TL. Disarida dinner yedik: 650 TRY."
}


# 4. ANA İÇERİK BÖLÜMÜ
st.markdown('<div class="gradient-text">💰 AI Kişisel Finans Asistanı</div>', unsafe_allow_html=True)
st.markdown('<div class="gradient-subtitle">Harcama bilgilerinizi girerek kişiselleştirilmiş bütçe analiz raporunuzu ve tasarruf önerilerinizi anında alın.</div>', unsafe_allow_html=True)

# Kontrol Paneli (Gelir ve Şablon Seçimi)
col_left, col_right = st.columns(2)

with col_left:
    income = st.number_input(
        "💵 Aylık Net Geliriniz (İsteğe Bağlı - TRY)",
        min_value=0.0,
        value=30000.0,
        step=500.0,
        help="50/30/20 bütçe oranınızı hesaplamak için gereklidir."
    )

with col_right:
    selected_scenario = st.selectbox("📝 Örnek Harcama Şablonu Yükle", list(SCENARIOS.keys()))

# Giriş Alanı
placeholder_text = "Örnek: Bu ay kira için 7500 TL, markete 1800 TL ve Netflix'e 139 TL ödedim. Arkadaşımla yemeğe çıktık 450 TL verdim. Ulaşım kartıma 200 TL yükledim."
default_text = SCENARIOS[selected_scenario] if selected_scenario != "Şablon Seçiniz (İsteğe Bağlı)..." else ""

user_input = st.text_area(
    "✍️ Harcama Bilgilerinizi Girin (Serbest Metin, SMS veya Fatura Bilgileri)",
    value=default_text,
    placeholder=placeholder_text,
    height=180
)

st.markdown('<div style="height: 10px;"></div>', unsafe_allow_html=True)
analyze_btn = st.button("🔍 Harcamaları Analiz Et", type="primary", use_container_width=True)


# 5. YANIT ÜRETİMİ VE ENTEGRASYON
def run_standalone_agent(text: str, income_val: float) -> dict:
    """Doğrudan Streamlit Üzerinden FinanceAgent Çağırır"""
    try:
        # API anahtarlarını sistem env veya secrets'tan çek
        gemini_key = os.getenv("GEMINI_API_KEY", "")
        groq_key = os.getenv("GROQ_API_KEY", "")
        
        if not gemini_key and "GEMINI_API_KEY" in st.secrets:
            gemini_key = st.secrets["GEMINI_API_KEY"]
        if not groq_key and "GROQ_API_KEY" in st.secrets:
            groq_key = st.secrets["GROQ_API_KEY"]
            
        agent = FinanceAgent(gemini_api_key=gemini_key, groq_api_key=groq_key)
        
        inc = income_val if income_val > 0 else None
        return agent.analyze(user_input=text, income=inc)
    except Exception as e:
        return {"status": "error", "message": f"Ajan Hatası: {str(e)}"}


# 6. ANALİZ TETİKLEME & SONUÇLAR
if analyze_btn:
    if len(user_input.strip()) < 10:
        st.warning("⚠️ Lütfen analizin sağlıklı olabilmesi için en az 10 karakterlik bir harcama metni girin.")
    else:
        # Spinner
        with st.spinner("🤖 AI Finans Asistanı harcamalarınızı inceliyor, lütfen bekleyin..."):
            results = run_standalone_agent(user_input, income)
                
        if results.get("status") == "success":
            st.balloons()
            st.success("✅ Finansal analiz başarıyla tamamlandı!")
            
            # Sonuçları state'e kaydet
            st.session_state["results"] = results
            st.session_state["income"] = income
        else:
            st.error(f"❌ Hata: {results.get('message', 'Bilinmeyen bir hata oluştu.')}")


# Sonuçlar yüklendiyse göster
if "results" in st.session_state:
    res = st.session_state["results"]
    inc = st.session_state.get("income", 0.0)
    
    # Ajanı grafik parse fonksiyonu için başlatalım
    agent = FinanceAgent()
    chart_data = agent.parse_for_charts(res.get("categorized_expenses", ""))
    total_spent = sum(chart_data.values())
    
    st.markdown("### 📊 Analiz Sonuçları Raporu")
    
    # 4 SEKMELİ YAPI
    tab_list = ["📊 Özet & Grafikler", "🗂️ Harcama Kategorileri", "📈 Detaylı Analiz & Bütçe", "💡 Akıllı Tasarruf Önerileri"]
    tab1, tab2, tab3, tab4 = st.tabs(tab_list)
    
    # --- TAB 1: ÖZET VE PLOTLY GRAFİKLERİ ---
    with tab1:
        st.markdown('<div class="premium-card">', unsafe_allow_html=True)
        st.markdown('<div class="card-title">📊 Finansal Durum Özeti</div>', unsafe_allow_html=True)
        
        # 3'lü Özet Metrikleri
        m1, m2, m3 = st.columns(3)
        with m1:
            st.metric("Toplam Gelir", f"{inc:,.2f} ₺" if inc > 0 else "Belirtilmemiş")
        with m2:
            st.metric("Tespit Edilen Toplam Harcama", f"{total_spent:,.2f} ₺", delta=f"-{total_spent:,.2f} ₺" if total_spent > 0 else None)
        with m3:
            if inc > 0:
                savings = inc - total_spent
                color_delta = "normal" if savings >= 0 else "inverse"
                st.metric("Kalan Bütçe / Tasarruf", f"{savings:,.2f} ₺", delta=f"{((savings/inc)*100):.1f}%" if inc > 0 else None, delta_color=color_delta)
            else:
                st.metric("Tasarruf Durumu", "Gelir Belirtilmedi")
        st.markdown('</div>', unsafe_allow_html=True)
        
        # Grafikler
        if total_spent > 0:
            g1, g2 = st.columns(2)
            
            with g1:
                st.markdown('<div class="premium-card">', unsafe_allow_html=True)
                st.markdown('<div class="card-title">🍕 Kategori Dağılımı</div>', unsafe_allow_html=True)
                
                # Plotly Pie Chart
                fig_pie = px.pie(
                    names=list(chart_data.keys()),
                    values=list(chart_data.values()),
                    hole=0.4,
                    color_discrete_sequence=px.colors.qualitative.Pastel2
                )
                fig_pie.update_layout(
                    paper_bgcolor='rgba(0,0,0,0)',
                    plot_bgcolor='rgba(0,0,0,0)',
                    font_color='white',
                    margin=dict(t=10, b=10, l=10, r=10),
                    height=300
                )
                st.plotly_chart(fig_pie, use_container_width=True)
                st.markdown('</div>', unsafe_allow_html=True)
                
            with g2:
                st.markdown('<div class="premium-card">', unsafe_allow_html=True)
                st.markdown('<div class="card-title">📊 En Yüksek Harcama Kalemleri</div>', unsafe_allow_html=True)
                
                # Sıralı bar chart için veriyi hazırla
                sorted_cats = sorted(chart_data.items(), key=lambda x: x[1], reverse=True)
                sorted_names = [x[0].capitalize() for x in sorted_cats]
                sorted_vals = [x[1] for x in sorted_cats]
                
                fig_bar = px.bar(
                    x=sorted_vals,
                    y=sorted_names,
                    orientation='h',
                    labels={'x': 'Harcama Tutarı (₺)', 'y': 'Kategori'},
                    color=sorted_vals,
                    color_continuous_scale='Viridis'
                )
                fig_bar.update_layout(
                    paper_bgcolor='rgba(0,0,0,0)',
                    plot_bgcolor='rgba(0,0,0,0)',
                    font_color='white',
                    margin=dict(t=10, b=10, l=10, r=10),
                    height=300,
                    coloraxis_showscale=False
                )
                st.plotly_chart(fig_bar, use_container_width=True)
                st.markdown('</div>', unsafe_allow_html=True)
                
            # Harcama Sağlık Skoru (Gauge Chart)
            if inc > 0:
                st.markdown('<div class="premium-card">', unsafe_allow_html=True)
                st.markdown('<div class="card-title">🎯 Finansal Sağlık Skoru</div>', unsafe_allow_html=True)
                
                # Skor hesaplama: Tasarruf oranı ne kadar yüksekse o kadar iyi.
                # %30+ tasarruf 100 puan, %0 tasarruf 50 puan, bütçe aşımı <50 puan
                ratio = total_spent / inc
                if ratio > 1.2:
                    score = 10
                elif ratio > 1.0:
                    score = 30
                elif ratio > 0.8:
                    score = 60
                elif ratio > 0.7:
                    score = 80
                else:
                    score = 95
                    
                fig_gauge = go.Figure(go.Indicator(
                    mode="gauge+number",
                    value=score,
                    domain={'x': [0, 1], 'y': [0, 1]},
                    title={'text': "Tasarruf & Bütçe Dengesi Skoru", 'font': {'size': 16, 'color': "white"}},
                    gauge={
                        'axis': {'range': [0, 100], 'tickwidth': 1, 'tickcolor': "white"},
                        'bar': {'color': "#38ef7d"},
                        'bgcolor': "rgba(0,0,0,0.1)",
                        'borderwidth': 2,
                        'bordercolor': "gray",
                        'steps': [
                            {'range': [0, 50], 'color': 'rgba(231, 76, 60, 0.3)'},
                            {'range': [50, 80], 'color': 'rgba(241, 196, 15, 0.3)'},
                            {'range': [80, 100], 'color': 'rgba(46, 204, 113, 0.3)'}
                        ]
                    }
                ))
                fig_gauge.update_layout(
                    paper_bgcolor='rgba(0,0,0,0)',
                    plot_bgcolor='rgba(0,0,0,0)',
                    font_color='white',
                    height=220,
                    margin=dict(t=30, b=10, l=10, r=10)
                )
                st.plotly_chart(fig_gauge, use_container_width=True)
                st.markdown('</div>', unsafe_allow_html=True)
        else:
            st.info("Grafiklerin çizilebilmesi için herhangi bir harcama kalemi tespit edilemedi.")
            
        # Ham Ayıklanan Veriler
        st.markdown('<div class="premium-card">', unsafe_allow_html=True)
        st.markdown('<div class="card-title">🔍 Ayıklanan Ham Harcamalar</div>', unsafe_allow_html=True)
        st.code(res.get("extracted_expenses", "Harcama listesi yok."), language="text")
        st.markdown('</div>', unsafe_allow_html=True)

    # --- TAB 2: HARCAMA KATEGORİLERİ ---
    with tab2:
        st.markdown('<div class="premium-card">', unsafe_allow_html=True)
        st.markdown('<div class="card-title">🗂️ Harcama Kalemlerinin Kategorizasyonu</div>', unsafe_allow_html=True)
        
        # Kategorize edilmiş veriyi görsel olarak daha zengin gösterelim
        raw_cat = res.get("categorized_expenses", "")
        
        # Paragraf ve listeleri HTML yapılarına dönüştürerek gösterelim
        st.markdown("Yapay zeka tarafından kategorize edilen harcama kalemleri:")
        
        lines = raw_cat.split("\n")
        formatted_html = "<div style='line-height:1.8;'>"
        for line in lines:
            line_str = line.strip()
            if not line_str:
                continue
            if line_str.lower().startswith("kategori:"):
                cat_name = line_str.split(":")[-1].strip().lower()
                badge_class = f"badge-{cat_name}" if f"badge-{cat_name}" in ["badge-kira", "badge-yemek", "badge-ulasim", "badge-eglence", "badge-abonelik", "badge-diger"] else "badge-diger"
                # Türkçe etiket karşılığı
                cat_tr = {
                    "kira": "🏠 KİRA / FATURA / KONUT",
                    "yemek": "🍔 YEMEK / MUTFAK / MARKET",
                    "ulaşım": "🚗 ULAŞIM / YOL / BENZİN",
                    "eğlence": "🎉 EĞLENCE / SOSYAL AKTİVİTE",
                    "abonelik": "📱 ABONELİKLER / DİJİTAL ÜYELİK",
                    "diğer": "📦 DİĞER GİDERLER"
                }.get(cat_name, f"📦 {cat_name.upper()}")
                
                formatted_html += f"<div style='margin-top: 15px; font-weight: 700; font-size: 1.1rem; color: #38ef7d;'>{cat_tr}</div>"
            elif line_str.startswith("-") or line_str.startswith("*"):
                item_desc = line_str[1:].strip()
                formatted_html += f"<div style='margin-left: 20px; color: #d1d5db;'>⚡ {item_desc}</div>"
            else:
                formatted_html += f"<div style='color: #9ca3af; font-style: italic;'>{line_str}</div>"
        formatted_html += "</div>"
        
        st.markdown(formatted_html, unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

    # --- TAB 3: DETAYLI ANALİZ VE BÜTÇE ---
    with tab3:
        # Genel Analiz
        st.markdown('<div class="premium-card">', unsafe_allow_html=True)
        st.markdown('<div class="card-title">📈 Detaylı Harcama Analizi</div>', unsafe_allow_html=True)
        st.markdown(res.get("analysis", "Analiz verisi yüklenemedi."))
        st.markdown('</div>', unsafe_allow_html=True)
        
        # 50/30/20 Bütçe Analizi
        if res.get("budget_analysis"):
            st.markdown('<div class="premium-card" style="border-color: rgba(52, 152, 219, 0.4);">', unsafe_allow_html=True)
            st.markdown('<div class="card-title" style="color: #3498db;">💼 50/30/20 Bütçe Kuralı Uyumluluğu</div>', unsafe_allow_html=True)
            st.markdown(res.get("budget_analysis"))
            st.markdown('</div>', unsafe_allow_html=True)
        else:
            st.info("💡 50/30/20 bütçe analizi raporunu görmek için lütfen yukarıdaki alandan net gelirinizi girip tekrar analiz edin.")

    # --- TAB 4: AKILLI TASARRUF ÖNERİLERİ ---
    with tab4:
        st.markdown('<div class="premium-card" style="border-color: rgba(46, 204, 113, 0.4);">', unsafe_allow_html=True)
        st.markdown('<div class="card-title" style="color: #2ecc71;">💡 Kişiselleştirilmiş Akıllı Tasarruf Önerileri</div>', unsafe_allow_html=True)
        
        # Önerileri gösterme
        st.markdown(res.get("suggestions", "Öneriler yüklenemedi."))
        st.markdown('</div>', unsafe_allow_html=True)

# 8. FOOTER
st.markdown("---")
st.markdown(
    """
    <div style="text-align: center; color: #6b7280; font-size: 0.85rem;">
        🤖 Bu uygulama <b>Google Gemini 1.5 Flash</b> ve <b>Groq Llama 3</b> yapay zeka ajan teknolojilerini kullanmaktadır.<br>
        © 2025 AI Finans Asistan Ajanı | <a href="https://github.com" target="_blank" style="color: #38ef7d; text-decoration: none;">GitHub Proje Kaynağı</a>
    </div>
    """,
    unsafe_allow_html=True
)
