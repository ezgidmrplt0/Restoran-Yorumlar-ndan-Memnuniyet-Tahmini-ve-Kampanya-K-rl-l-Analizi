# Restoran Yorumlarından Memnuniyet Tahmini ve Kampanya Kârlılığı Analizi

**Yönetim Bilişim Sistemleri (YBS) 4. Sınıf - Python ile Veri Bilimi Dersi Dönem Sonu Final Projesi**

---

## 📌 Proje Hakkında ve Amacı
Bu proje, restoran müşterilerinin dijital platformlarda (Yelp vb.) bıraktığı yazılı yorumlardan, yıldız puanlarından ve yorum tarihlerinden yararlanarak **müşteri memnuniyetini otomatik olarak tahmin eden** bir makine öğrenmesi pipeline'ı oluşturmayı amaçlar. 

Sadece teknik doğrulukla yetinilmeyip, tahmin sonuçları **Maliyet/Fayda Simülasyonu** ve **Threshold (Karar Eşiği) Optimizasyonu** ile birleştirilerek restoranın finansal kârlılığını maksimize eden (hata maliyetlerini minimize eden) pazarlama kararlarına dönüştürülmüştür. Yöneticilerin stratejik kararlar almasını kolaylaştırmak için interaktif bir **Streamlit** karar destek paneli de projeye dahil edilmiştir.

---

## 🖥️ Streamlit Karar Destek Paneli — Ekran Görüntüleri

Panel, koyu lacivert + altın vurgulu kurumsal bir tema ile 6 sayfalık üst gezinme çubuğu üzerinden çalışır. Her sayfa, notebook'tan üretilen gerçek model/çıktı dosyalarını canlı olarak okur (yeniden eğitim yapılmaz).

| Genel Bakış | Veri & Yöntem |
| :---: | :---: |
| ![Genel Bakış](screenshots/01_genel_bakis.png) | ![Veri & Yöntem](screenshots/02_veri_yontem.png) |

| Model & XAI | Finansal Etki |
| :---: | :---: |
| ![Model & XAI](screenshots/03_model_xai.png) | ![Finansal Etki](screenshots/04_finansal_etki.png) |

| AI Tahmin (Canlı Demo) | Kâr Simülatörü (İnteraktif) |
| :---: | :---: |
| ![AI Tahmin](screenshots/05_ai_tahmin.png) | ![Kâr Simülatörü](screenshots/06_kar_simulatoru.png) |

Paneli kendi bilgisayarınızda çalıştırmak için aşağıdaki [Kurulum ve Çalıştırma Adımları](#-kurulum-ve-çalıştırma-adımları) bölümüne bakabilirsiniz.

---

## 📚 Veri Kaynakları (Veri Harmanlama)
Proje, ödev gereksinimi doğrultusunda **iki farklı veri kaynağını** tarih bazlı olarak birleştirir; tek bir hazır CSV kullanılmamıştır:
1. **Yelp Restaurant Reviews** (Kaggle) — [kaggle.com/datasets/farukalam/yelp-restaurant-reviews](https://www.kaggle.com/datasets/farukalam/yelp-restaurant-reviews): notebook çalıştırıldığında veri seti `kagglehub` kütüphanesiyle **doğrudan Kaggle'dan indirilir** (19.896 yorum, orijinal ham hali). İndirilen dosya `data/yelp_reviews_raw.csv` olarak diske kaydedilir. Sadece ham `Review_Text`, `Rating`, `Date` sütunları kullanılır; tüm öznitelikler bu ham veriden yeniden türetilir. İnternet/Kaggle erişimi yoksa, bu dosyanın depodaki önceden indirilmiş nüshası otomatik olarak devreye girer.
2. **Nager.Date API** — `https://date.nager.at/api/v3/publicholidays/{yıl}/US`: ABD resmi tatil günleri programatik olarak çekilir ve yorum tarihlerine ±7 gün yakınlık olarak eşleştirilir (API erişilemezse sabit bir yedek tatil listesi devreye girer).

---

## 📂 Klasör Yapısı
Proje, sınav teslim standartlarına uygun olarak aşağıdaki gibi yapılandırılmıştır:

```text
PythonFinalProjesi/
│
├── data/
│   └── yelp_reviews_raw.csv          # Kaggle'dan indirilen GERÇEK orijinal ham veri (notebook her çalıştığında yeniden indirilir; internet/Kaggle erişimi yoksa bu dosya yedek olarak kullanılır)
│
├── notebooks/
│   └── restaurant_satisfaction_profit_analysis.ipynb  # Ana Jupyter Notebook (Tüm analizleri içerir)
│
├── outputs/
│   ├── best_model.pkl                # Eğitilen en başarılı makine öğrenmesi modeli (joblib formatında)
│   ├── tfidf_vectorizer.pkl          # Eğitimde kullanılan TF-IDF vectorizer (Streamlit app aynısını yükler)
│   ├── scaler.pkl                    # Eğitimde kullanılan StandardScaler (Streamlit app aynısını yükler)
│   ├── numerical_features.json       # Modelin beklediği sayısal öznitelik sırası
│   ├── model_performance.csv         # Modellerin (LR, RF, GB) performans karşılaştırma tablosu
│   ├── test_predictions.csv          # Modelin GÖRMEDİĞİ test setindeki gerçek etiket ve tahmin olasılıkları
│   ├── threshold_profit_simulation.csv # Çoklu senaryo kârlılık analizi tablosu (basit kampanya bütçesi bakışı)
│   ├── clv_savings_simulation.csv    # Lost CLV dahil bütünsel karar destek simülasyonu tablosu
│   ├── feature_importance.csv        # Modele ait öznitelik önem dereceleri listesi
│   ├── profit_simulation_chart.png   # Karar eşiğine göre kârlılık/ROI değişim grafiği
│   ├── eda_plots.png                 # Keşifçi veri analizi grafikleri (korelasyon matrisi dahil)
│   └── word_frequency_plots.png      # En sık geçen olumlu/olumsuz kelime frekansları
│
├── reports/
│   └── executive_summary.md          # Yönetim Bilişim Sistemleri (YBS) Yönetici Raporu
│
├── screenshots/                      # Streamlit panelinin ekran görüntüleri (bu README'de kullanılır)
│
├── app.py                            # Streamlit Karar Destek Paneli
├── requirements.txt                  # Gerekli Python kütüphaneleri listesi
├── run_app.bat                       # Streamlit arayüzünü tek tıkla çalıştıran bat dosyası
├── create_final_project.py           # Notebook'u programatik olarak derleyen ve çalıştıran betik
└── README.md                         # Proje açıklama dokümanı (Bu dosya)
```

---

## 🔌 Kurulum ve Çalıştırma Adımları

### 1. Gerekli Kütüphanelerin Yüklenmesi
Terminal veya komut satırını açarak proje dizinine gidin ve aşağıdaki komutu çalıştırarak gerekli kütüphaneleri yükleyin:
```bash
pip install -r requirements.txt
```

### 2. Jupyter Notebook'un Çalıştırılması
Notebook'u açmak ve incelemek için:
```bash
jupyter notebook notebooks/restaurant_satisfaction_profit_analysis.ipynb
```
*Not: Eğer tüm çıktılarla birlikte notebook'u programatik olarak yeniden derlemek isterseniz, proje kök dizininde `python create_final_project.py` komutunu çalıştırabilirsiniz. Bu betik, notebook'u otomatik oluşturur, modelleri eğitir, simülasyonları çalıştırır ve tüm çıktıları `outputs/` ile `reports/` klasörlerine kaydeder.*

### 3. Streamlit Arayüzünün Çalıştırılması
Yöneticiler için hazırlanan interaktif web paneline erişmek için `run_app.bat` dosyasına çift tıklayabilir veya terminalden şu komutu yürütebilirsiniz:
```bash
streamlit run app.py
```

---

## 🛠️ Üretilen Öznitelikler (Feature Engineering)
Ham verilerden, iş mantığı doğrultusunda 7 yeni öznitelik üretilmiştir:
1.  **`review_length`:** Yorum metnindeki kelime sayısı.
2.  **`sentiment_score`:** TextBlob kullanılarak hesaplanan duygu polarite skoru (-1: Tamamen Olumsuz, 1: Tamamen Olumlu).
3.  **`is_weekend`:** Yorumun hafta sonu yazılıp yazılmadığı (1: Cumartesi/Pazar, 0: Hafta içi).
4.  **`is_holiday`:** Yorum tarihinin resmi tatil günlerine ±7 gün yakınlık durumu (1/0) [Nager.Date API entegrasyonu].
5.  **`complaint_keyword_count`:** Yorumda geçen olumsuz anahtar kelimelerin sayısı (*bad, terrible, cold, rude, dirty, slow, expensive* vb.).
6.  **`positive_keyword_count`:** Yorumda geçen olumlu anahtar kelimelerin sayısı (*good, great, delicious, friendly, clean, fast* vb.).
7.  **`busy_period`:** Yoğun dönem göstergesi (yaz/bahar ayları **veya** resmi tatil yakınlığı).

> **Not (Veri Sızıntısından Kaçınma):** Hedef değişken (`Satisfaction`) doğrudan `Rating`'den türetildiği için, `Rating`'i yeniden kodlayan hiçbir öznitelik (örn. "yıldız puanı - duygu skoru farkı" gibi bir değişken) modele dahil edilmemiştir. Böyle bir öznitelik etiketi sızdırır (*data leakage*) ve gerçekte var olmayan, yapay olarak %100'e yakın doğruluk skorlarına yol açar.

---

## 🤖 Modelleme Yaklaşımı ve Sonuçlar
*   **Doğal Dil İşleme:** Yorum metinleri temizlenerek **TF-IDF Vectorizer** (en önemli 3000 kelime, stop words: English) yöntemiyle sayısallaştırılmış ve sayısal öznitelik matrisiyle birleştirilmiştir.
*   **Algoritmalar:** **Logistic Regression**, **Random Forest** ve **Gradient Boosting Classifier** modelleri 3-Fold Cross-Validation (GridSearchCV) ile eğitilmiştir.
*   **Metrik Seçimi:** Müşteri kaybını önlemek ana hedef olduğundan şikayetçi müşterilerin (Sınıf 0) doğru yakalanma oranı olan **Recall** ve genel dengeli performans ölçüsü **F1-Score** baz alınmıştır.

Test setinde (3.979 yorum, model eğitim sırasında hiç görmedi) elde edilen **gerçek, sızıntısız** sonuçlar:

| Model | Accuracy | Precision | Recall (Sınıf 1) | F1 (Sınıf 1) | Recall (Sınıf 0-Şikayet) | F1 (Sınıf 0-Şikayet) | ROC-AUC |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Logistic Regression (Seçilen)** | %90.47 | %91.40 | %96.74 | %93.99 | **%69.44** | **%76.99** | %94.45 |
| Gradient Boosting | %88.19 | %89.43 | %96.02 | %92.61 | %61.88 | %70.63 | %91.71 |
| Random Forest | %81.88 | %81.06 | %99.80 | %89.46 | %21.69 | %35.45 | %90.70 |

En dengeli model **Logistic Regression** olarak seçilmiştir (en yüksek F1-Score Sınıf 0). Random Forest'ın Sınıf 1 Recall'u çok yüksek görünse de (%99.80), Sınıf 0 (şikayetçi) Recall'unun çok düşük olması (%21.69) modelin neredeyse her müşteriyi "memnun" tahmin ettiğini, dolayısıyla sınıf dengesizliğinden zarar gördüğünü gösterir. Tüm rakamlar `outputs/model_performance.csv`'de yer alır ve `python create_final_project.py` her çalıştırıldığında otomatik güncellenir.

---

## 💸 Finansal Simülasyon ve Karar Eşiği Mantığı
Projede iki farklı, birbirini tamamlayan finansal bakış açısı sunulur:

### A) Basit Kampanya Bütçesi Bakışı (`outputs/threshold_profit_simulation.csv`)
*   **Kupon Tutarı:** 100 TL · **Geri Dönüş Oranı:** %30 · **AOV:** 350 TL (%40 marj → 140 TL brüt kâr)
*   **Formül:** $\text{Net Kâr} = (\text{TP} \times \text{Conversion} \times (\text{AOV} \times \text{Margin} - \text{Coupon})) - (\text{FP} \times \text{Coupon})$
*   **Sonuç:** Test setinde en az zararlı/en kârlı eşik **0.70**'tir (Net Kâr: **+2.400 TL**). Daha düşük eşiklerde (0.30-0.50) yanlışlıkla kupon gönderilen memnun müşteri sayısı (FP) arttığı için kampanya zarar etmektedir.
*   Kupon tutarı, geri dönüş oranı ve AOV için 4×3×3×5 = 180 senaryo denenmiş; en yüksek net kârı **50 TL kupon / %40 geri dönüş / 400 TL AOV / 0.50 eşik** kombinasyonu vermiştir (Net Kâr: **+22.896 TL**).

### B) Bütünsel Karar Destek Bakışı — Lost CLV Dahil (`outputs/clv_savings_simulation.csv`)
Sadece kampanya bütçesine değil, kaçırılan şikayetçi müşterinin (FN) yol açtığı **Müşteri Ömür Boyu Değeri (CLV) kaybına** da bakar (Streamlit panelindeki varsayılan parametreler: 75 TL kupon, 200 TL sipariş katkısı, %30 geri kazanım, 500 TL Lost CLV).
*   **Hiçbir Eylem Yapılmama Senaryosu:** Test setindeki 913 şikayetçi müşterinin tamamı kaybedilirse referans kayıp **456.500 TL**'dir.
*   **Sonuç:** Test edilen eşikler arasında en yüksek net tasarrufu sağlayan eşik **0.30**'dur — bu eşikte toplam hata maliyeti 108.050 TL'ye düşmekte ve işletmeye **348.450 TL net tasarruf** sağlanmaktadır.

---

## 📈 Bulgular ve Kararların Yorumlanması
*   **XAI (Açıklanabilir Yapay Zeka):** SHAP analizleri modelin en çok düşük `sentiment_score`, düşük `positive_keyword_count` ve "dry", "okay", "overpriced", "mediocre" gibi olumsuz kelimelerin varlığına bakarak memnuniyetsizlik kararı verdiğini doğrulamıştır (bkz. `outputs/shap_summary_plot_final.png`).
*   **Eşik Optimizasyonu:** Basit kampanya bakışında kupon maliyeti beklenen brüt kârdan yüksek olduğu için, False Positive'leri kısmak amacıyla karar eşiğinin yüksek (0.70) tutulması en az zararlı sonucu verir. Lost CLV dahil edildiğinde ise tablo tersine döner: düşük eşik (0.30) daha fazla şikayetçi müşteriyi yakalayarak müşteri kaybını azaltır ve toplamda daha fazla tasarruf sağlar.
*   **Stratejik Karar:** Restoranın hangi eşiği seçeceği, yönetimin "kampanya bütçesini mi" yoksa "toplam müşteri kaybını mı" önceliklendirdiğine bağlıdır. Bu iki bakış açısı arasındaki gerilim, Streamlit panelindeki "Kampanya Kârlılık Simülatörü" sekmesinde sürgülerle interaktif olarak keşfedilebilir.
