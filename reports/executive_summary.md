# Restoran Yorumlarından Memnuniyet Tahmini ve Kampanya Kârlılığı Karar Destek Raporu

## 1. Problem Tanımı
Restoran yöneticileri için yazılı yorumlardan şikayetçi müşterileri zamanında tespit etmek operasyonel bir zorluktur.

## 2. Veri Tabanı ve Entegrasyon
*   **Veri Seti:** Yelp Restaurant Reviews veri seti ile Nager.Date API tatil verileri birleştirilmiştir.
*   **Türetilen Değişkenler:** `review_length`, `sentiment_score`, `complaint_keyword_count`, `positive_keyword_count`, `is_weekend`, `is_holiday` ve `busy_period`.

## 3. En Başarılı Model ve Başarı Metrikleri
Eğitilen modeller arasında memnuniyetsiz müşterileri en dengeli yakalayan model **Logistic Regression** olarak belirlenmiştir.
Model Performansı (gerçek, sızıntısız test seti sonucu):
*   Accuracy: %90.47
*   F1-Score (Sınıf 0 - Şikayet): %76.99
*   Recall (Sınıf 0 - Şikayet): %69.44
*   ROC-AUC: %94.45

## 4. Açıklanabilir Yapay Zeka (SHAP) Yorumu
SHAP analizleri modelin düşük sentiment skoru ve yüksek olumsuz kelime sayılarına ağırlık verdiğini doğrulamıştır.

## 5. Finansal Kampanya Simülasyonu Sonuçları
*   **Baseline Karar Eşiği (100 TL kupon, %30 geri kazanım, 350 TL AOV):** En az zararlı karar eşiği **0.70** olarak bulunmuştur (Net Kâr: 2,400.00 TL).
*   **Optimum Kupon Önerisi:** Çoklu senaryo simülasyonuna göre en yüksek net kâr, **50 TL kupon tutarı**, **%40 geri kazanım oranı** ve **400 TL sipariş tutarı** altında, **0.50** eşiğinde elde edilmiştir (Net Kâr: 22,896.00 TL).
*   **Bütünsel Karar Destek (Lost CLV Dahil, 75 TL kupon / 200 TL katkı / 500 TL CLV):** Kaçırılan şikayetçi müşterilerin müşteri ömür boyu değer kaybı da hesaba katıldığında, en yüksek net tasarrufu sağlayan karar eşiği **0.30** olarak bulunmuş ve bu eşikte işletmeye **348,450.00 TL** net tasarruf sağlandığı hesaplanmıştır.
