# Streamlit Cloud için giriş noktası
# Bu dosya, Streamlit Cloud'un frontend/streamlit_app.py'yi otomatik bulabilmesi için
# ana dizinde import eden bir köprü dosyasıdır.
import runpy
import os
import sys

# frontend alt klasörünü yola ekle
FRONTEND_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "frontend")
if FRONTEND_DIR not in sys.path:
    sys.path.insert(0, FRONTEND_DIR)

# Ana uygulamayı çalıştır
runpy.run_path(os.path.join(FRONTEND_DIR, "streamlit_app.py"), run_name="__main__")
