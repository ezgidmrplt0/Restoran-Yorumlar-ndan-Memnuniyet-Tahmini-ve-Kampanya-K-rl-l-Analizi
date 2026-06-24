# Restoran Yorumlarından Memnuniyet Tahmini ve Kampanya Kârlılığı Karar Destek Raporu

**Yönetici Özeti Raporu** · YBS 4. Sınıf — Python ile Veri Bilimi Dönem Sonu Projesi · 22 Haziran 2026

---

## 1. Problem Tanımı ve Veri Kaynakları

Restoran işletmeleri, Yelp gibi dijital platformlarda her gün yüzlerce müşteri yorumu alır. Şikayetçi müşterileri elle takip etmek operasyonel olarak maliyetli ve yavaştır; erken tespit edilemeyen memnuniyetsizlik müşteri kaybına (churn) ve marka değeri kaybına yol açar. Bu proje üç hedefe hizmet eder: **(1)** yorum metinlerinden müşteri memnuniyetini otomatik tahmin eden bir model kurmak, **(2)** bu tahminleri indirim kuponu kampanyasının **maliyet/fayda simülasyonuna** dönüştürerek somut bir finansal karar (karar eşiği) önermek, **(3)** yöneticiler için interaktif bir **Streamlit Karar Destek Paneli** sunmak.

**Veri kaynakları (2 farklı kaynağın tarih bazlı harmanlanması — tek bir hazır dosya kullanılmamıştır):**
1. **Yelp Restaurant Reviews** — Kaggle veri seti: [Kaggle'da görüntüle](https://www.kaggle.com/datasets/farukalam/yelp-restaurant-reviews) (`farukalam/yelp-restaurant-reviews`) — 19.896 yorum, `kagglehub` ile **doğrudan Kaggle'dan indirilir** (orijinal ham hali `data/yelp_reviews_raw.csv` olarak da diske kaydedilir). Notebook sadece ham `Review_Text`, `Rating`, `Date` sütunlarını alır; tüm öznitelikler bu projede sıfırdan türetilir.
2. **Nager.Date API** — [date.nager.at](https://date.nager.at) — yorum tarihinin ABD resmi tatillerine ±7 gün yakınlığı, tarih eşleştirmesiyle veri setine entegre edilmiştir (API erişilemezse programatik yedek hesaplayıcı devreye girer).

**Ön işleme:** Eksik/yinelenen kayıtlar temizlendi, 3 kelimeden kısa yorumlar elendi. Hedef değişken: `Rating` 4-5 → Memnun (1), `Rating` 1-3 → Memnuniyetsiz (0). Sınıf dağılımı ~%80/%20 (dengesiz) olduğundan eğitimde *stratified* train/test (%80/%20) bölünmesi kullanılmıştır.

![Keşifçi Veri Analizi](outputs/eda_plots.png)

*Şekil 1: Müşteri memnuniyeti dağılımı, yıldız puanı dağılımı, yorum kelime uzunluğu, sentiment skoru, tatil yakınlığı ve değişkenler arası korelasyon matrisi.*

**EDA bulguları:** Veri setinin %77'si memnun (4-5 yıldız), %23'ü memnuniyetsiz müşteridir. Korelasyon matrisine göre `Satisfaction` ile en güçlü ilişki `sentiment_score`'da (+0.46) ve `complaint_keyword_count`'ta (-0.29) görülmektedir; `positive_keyword_count` daha zayıf pozitif (+0.17), `review_length` ise hafif negatif (-0.13) ilişkilidir — yani memnuniyetsiz müşteriler nispeten daha uzun şikayet yorumları yazma eğilimindedir. `is_weekend`'in memnuniyetle ilişkisi ihmal edilebilir düzeydedir (-0.01).

## 2. Özellik Mühendisliği (7 Yeni Değişken)

Ham metinden ve tarihten, iş mantığına dayalı 7 öznitelik türetilmiştir:

1. **`review_length`** — yorumun kelime sayısı.
2. **`sentiment_score`** — TextBlob duygu kutupsallık skoru (-1: tamamen olumsuz, +1: tamamen olumlu).
3. **`complaint_keyword_count`** — olumsuz anahtar kelime sıklığı (*bad, terrible, cold, rude, dirty, slow, expensive*...).
4. **`positive_keyword_count`** — olumlu anahtar kelime sıklığı (*good, great, delicious, friendly, clean, fast*...).
5. **`is_weekend`** — yorumun hafta sonu yazılıp yazılmadığı.
6. **`is_holiday`** — yorum tarihinin resmi tatile ±7 gün yakınlığı.
7. **`busy_period`** — yoğun dönem göstergesi (yaz/bahar ayı **veya** tatil yakınlığı).

> **Şeffaflık Notu — Veri Sızıntısı Tespiti ve Düzeltmesi:** Projenin ilk sürümünde, özellik mühendisliği aşamasında `star_sentiment_gap` adlı bir öznitelik (yıldız puanı ile duygu skoru arasındaki fark, `Rating - (sentiment_score×2+3)`) modele dahil edilmişti. Bu öznitelik hedef değişkeni (`Rating`'i ve dolayısıyla `Satisfaction`'ı) dolaylı olarak yeniden kodladığından, eğitilen modeller test setinde **%100'e yakın yapay accuracy/F1/ROC-AUC** skorları üretmişti. Gerçek dünyada metin+tablo verisiyle bu denli mükemmel bir sonuç elde edilmesi mümkün değildir; bu, klasik bir *data leakage* belirtisidir. Şüphe, SHAP analizinde bu özniteliğin diğer tüm özniteliklerden 2-4 kat daha yüksek etkiye sahip çıkmasıyla doğrulanmış, öznitelik tamamen kaldırılıp modeller sıfırdan, sızıntısız olarak yeniden eğitilmiştir. **Bu raporda ve notebook'ta yer alan tüm sonuçlar bu düzeltme sonrası elde edilen gerçek, doğrulanabilir performans değerleridir** (bkz. Bölüm 3).

![En Sık Geçen Kelimeler](outputs/word_frequency_plots.png)

*Şekil 2: Yorumlarda en sık geçen olumlu (sol) ve olumsuz (sağ) anahtar kelimelerin frekans dağılımı.*

## 3. Modelleme ve Açıklanabilir Yapay Zeka (XAI)

Yorum metinleri **TF-IDF** (en sık 3000 kelime, İngilizce stopword'ler hariç) ile sayısallaştırılıp 7 sayısal öznitelikle birleştirildi. **Logistic Regression**, **Random Forest** ve **Gradient Boosting** modelleri **GridSearchCV** (3-fold CV) ile eğitildi. Modelin hiç görmediği test setinde (3.979 yorum) elde edilen sonuçlar:

| Model | Accuracy | Precision | Recall (Sınıf 1) | Recall (Sınıf 0-Şikayet) | F1 (Sınıf 0-Şikayet) | ROC-AUC |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Logistic Regression (Seçilen)** | %90.47 | %91.40 | %96.74 | **%69.44** | **%76.99** | %94.45 |
| Gradient Boosting | %88.19 | %89.43 | %96.02 | %61.88 | %70.63 | %91.71 |
| Random Forest | %81.88 | %81.06 | %99.80 | %21.69 | %35.45 | %90.70 |

Şikayetçi müşteriyi (Sınıf 0) yakalamak öncelikli olduğundan **Recall/F1 (Sınıf 0)** baz alınmıştır — Sınıf 1 metrikleri veri setinin çoğunluğu olduğu için yüksek çıkması zaten beklenen, daha az bilgi veren rakamlardır. Random Forest genel doğrulukta iyi görünse de şikayetçileri yakalama oranı çok düşüktür (%21.69) — model neredeyse herkesi "memnun" tahmin etmektedir (sınıf dengesizliğinden kaynaklı kestirim kolaycılığı). Bu nedenle en dengeli model olan **Logistic Regression** seçilmiştir.

![SHAP Özet Grafiği](outputs/shap_summary_plot_final.png)

*Şekil 3: SHAP özet grafiği — her nokta bir test örneğini, rengi özniteliğin değerini (kırmızı: yüksek, mavi: düşük), x ekseni konumu modelin tahmini üzerindeki etkisini gösterir.*

**SHAP bulguları:** **(1)** En etkili değişken `sentiment_score`'dur — düşük duygu skoru memnuniyetsizlik tahminini en güçlü artıran faktördür. **(2)** İkinci sırada `positive_keyword_count` gelir. **(3)** Kelime bazında "dry", "okay", "overpriced", "mediocre" memnuniyetsizliği; "amazing", "good", "love", "delicious" memnuniyeti güçlendirir. **(4)** `complaint_keyword_count` da etkili ancak ilk ikisinden daha düşük etkilidir.

## 4. İş Senaryosu: Maliyet/Fayda Simülasyonu

İki tamamlayıcı bakış açısı, test setindeki **913 gerçek şikayetçi müşteri** üzerinde simüle edilmiştir.

**(A) Basit kampanya bütçesi** — 100 TL kupon, %30 geri kazanım, 350 TL AOV (%40 marj → 140 TL brüt kâr). Kupon maliyeti beklenen kazançtan ($140-100=40$ TL × %30 = 12 TL beklenen katkı) yüksek olduğundan, en az zararlı eşik **0.70**'tir (+2.400 TL net kâr); düşük eşiklerde (0.30-0.50) yanlış kupon gönderimi (FP) arttığı için kampanya zarar eder. 4×3×3×5=180 senaryolu taramada en kârlı kombinasyon 50 TL kupon / %40 geri dönüş / 400 TL AOV / 0.50 eşiktir (**+22.896 TL** net kâr).

**(B) Bütünsel bakış — kaçırılan şikayetçinin Müşteri Ömür Boyu Değeri (Lost CLV: 500 TL) dahil** (75 TL kupon, 200 TL katkı, %30 geri kazanım — Streamlit panelinin varsayılan parametreleri):

| Eşik | TP | FP | FN | Kampanya Maliyeti | Toplam Hata Maliyeti | Sağlanan Tasarruf | ROI |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **0.30** | 765 | 301 | 148 | 79.950 TL | 108.050 TL | **348.450 TL** | %-42.6 |
| 0.40 | 712 | 176 | 201 | 66.600 TL | 124.380 TL | 332.120 TL | %-35.9 |
| 0.50 | 634 | 100 | 279 | 55.050 TL | 156.510 TL | 299.990 TL | %-30.9 |
| 0.60 | 564 | 57 | 349 | 46.575 TL | 187.235 TL | 269.265 TL | %-27.3 |
| 0.70 | 475 | 33 | 438 | 38.100 TL | 228.600 TL | 227.900 TL | %-25.2 |

![Kârlılık ve ROI Eğrisi](outputs/profit_simulation_chart.png)

*Şekil 4: Basit kampanya bütçesi bakışında (100 TL kupon, %30 geri kazanım, 350 TL AOV), karar eşiğine göre net kâr (yeşil) ve ROI (mavi) değişimi.*

> **Finansal Karar:** Hiçbir aksiyon alınmazsa referans kayıp **456.500 TL**'dir (913 şikayetçi × 500 TL Lost CLV). Toplam Hata Maliyeti = (FP×75 TL) + (FN×500 TL) + (TP×15 TL net eylem maliyeti); Sağlanan Tasarruf = Referans Kayıp − Toplam Hata Maliyeti. Eşik yükseldikçe tasarruf monoton azalır çünkü kaçırılan şikayetçi sayısı (FN) artar ve bu kayıp (500 TL) kupon maliyetinden çok daha pahalıdır. **Bütçe disiplinini** önceliklendiren işletme **0.70** eşiğini, **müşteri kaybını önlemeyi** önceliklendiren işletme **0.30** eşiğini (en yüksek tasarruf) seçmelidir — bu iki bakış açısı birbirinin tam tersini önerir ve seçim işletmenin önceliğine bağlıdır.

## 5. CRM Aksiyon Planı ve Yönetimsel Öneriler

Model olasılığına (P) göre müşteriler 4 segmente ayrılır:

| Segment | Olasılık | Aksiyon |
| :--- | :---: | :--- |
| **Kritik Risk** | P≥0.85 | Birebir arama, VIP rezervasyon, 150 TL kupon |
| **Orta Risk** | 0.60-0.85 | Otomatik 75 TL kupon + özür e-postası |
| **Düşük Risk** | 0.40-0.60 | Geri bildirim anketi + 30 TL teşvik |
| **Güvenli Alan** | P<0.40 | Standart sadakat programı, teşekkür e-postası |

1. **Hedefli kampanya:** Rastgele indirim yerine modelin belirlediği şikayetçi müşteriler hedeflenmeli; eşik seçimi işletmenin önceliğine (bütçe disiplini vs. müşteri kaybını önleme) bağlıdır (bkz. Bölüm 4).
2. **Kampanya parametreleri revize edilmeli:** Kupon tutarı 100 TL'den 50 TL'ye düşürülmeli; hizmet kalitesi artırılarak geri dönüş oranı %30'dan %40'a yükseltilmeli; ortalama sipariş tutarı 400 TL'ye çıkarılmalıdır — bu üçü birlikte uygulandığında kampanya kendi bütçesi içinde de kârlı hale gelir.
3. **Canlı karar desteği:** `app.py` Streamlit paneli, notebook'un ürettiği gerçek model dosyalarını (`best_model.pkl`, `tfidf_vectorizer.pkl`, `scaler.pkl`) yeniden eğitim yapmadan doğrudan kullanır; kampanya simülatörü sekmesi modelin hiç görmediği gerçek test seti (`test_predictions.csv`) üzerinde çalışarak veri sızıntısını önler.

![Streamlit Karar Destek Paneli](outputs/app_screenshots_collage.png)

*Şekil 5: Canlı Streamlit panelinden dört sayfa görünümü (saat yönünde: Genel Bakış, Model & XAI, Finansal Etki, Kâr Simülatörü). Panelin tamamına ve daha büyük ekran görüntülerine GitHub deposundaki README üzerinden erişilebilir.*

**Proje deposu (kod, notebook, çıktılar ve canlı uygulama dahil):** [github.com/ezgidmrplt0/...-Analizi](https://github.com/ezgidmrplt0/Restoran-Yorumlar-ndan-Memnuniyet-Tahmini-ve-Kampanya-K-rl-l-Analizi)
