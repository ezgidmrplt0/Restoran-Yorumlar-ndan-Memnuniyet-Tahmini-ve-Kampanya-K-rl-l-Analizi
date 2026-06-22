@echo off
:: Set UTF-8 encoding for Turkish characters in console
chcp 65001 > nul
title Restoran Yorum Analizi Başlatıcı

echo =====================================================================
echo    🍔 RESTORAN YORUM ANALİZİ VE KAMPANYA SİMÜLATÖRÜ BAŞLATICI 🍔
echo =====================================================================
echo.

:: Check Python installation
where python >nul 2>nul
if %errorlevel% neq 0 (
    echo [HATA] Python sisteminizde kurulu görünmüyor!
    echo Lütfen Python'ı indirip yükleyin ve PATH'e eklediğinizden emin olun.
    echo İndirme adresi: https://www.python.org/downloads/
    echo.
    pause
    exit /b
)

:: Check if virtual environment exists, if not ask to create or use global
if not exist venv (
    echo [BİLGİ] Sanal ortam (venv) bulunamadı.
    echo Projenin temiz bir ortamda çalışması için sanal ortam (venv) oluşturulabilir.
    set /p create_venv="Yeni bir sanal ortam oluşturulsun mu? (E/H): "
    if /i "%create_venv%"=="E" (
        echo Sanal ortam oluşturuluyor (venv)...
        python -m venv venv
        if %errorlevel% neq 0 (
            echo [UYARI] Sanal ortam oluşturulamadı. Genel Python ortamı kullanılacak.
        ) else (
            echo Sanal ortam başarıyla oluşturuldu.
        )
    )
)

:: Activate venv if it exists
if exist venv\Scripts\activate.bat (
    echo [BİLGİ] Sanal ortam aktif ediliyor...
    call venv\Scripts\activate.bat
)

:: Check and install requirements
echo [BİLGİ] Gerekli kütüphaneler kontrol ediliyor ve yükleniyor...
pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo [HATA] Kütüphaneler yüklenirken bir sorun oluştu!
    echo Lütfen internet bağlantınızı kontrol edip tekrar deneyin.
    echo.
    pause
    exit /b
)

:: Check if trained model artifacts exist
if not exist outputs\best_model.pkl (
    echo.
    echo [UYARI] Eğitilmiş model dosyaları ('outputs\best_model.pkl' vb.) bulunamadı!
    echo Web sitesinin çalışması için önce veri analizinin ve model eğitiminin çalıştırılması gerekiyor.
    echo.
    set /p run_model="Model eğitimi ve veri hazırlama başlatılsın mı? (Bu işlem birkaç dakika sürebilir) (E/H): "
    if /i "%run_model%"=="E" (
        echo [BİLGİ] Model eğitimi ve Jupyter Notebook hazırlanıyor...
        python create_final_project.py
        if not exist outputs\best_model.pkl (
            echo [HATA] Model eğitimi tamamlanamadı veya veri üretilemedi!
            pause
            exit /b
        )
    ) else (
        echo [BİLGİ] Model eğitimi atlanıyor. Web sitesinde bazı özellikler çalışmayabilir.
    )
)

:: Run Streamlit application
echo.
echo [BİLGİ] Web sitesi başlatılıyor...
echo Streamlit arayüzü tarayıcınızda otomatik olarak açılacaktır.
echo.
streamlit run app.py

pause
