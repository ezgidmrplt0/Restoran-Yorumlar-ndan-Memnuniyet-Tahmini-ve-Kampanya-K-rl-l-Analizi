# -*- coding: utf-8 -*-
import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import re
import json
import joblib
from textblob import TextBlob
from scipy.sparse import hstack
import os

st.set_page_config(
    page_title="Restoran Zekası — Vaka Analizi",
    page_icon="📑",
    layout="wide",
    initial_sidebar_state="auto"
)

# ============================================================
# TASARIM SİSTEMİ — Koyu lacivert, resmi "kurumsal rapor" teması:
# derin lacivert zemin, tek bir kısıtlı altın vurgu rengi, serif
# başlıklar. Parlak gradyan/cam efekti/animasyon kullanılmaz —
# bir banka/danışmanlık raporunun koyu mod sunumu hissi verir.
# ============================================================
st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Source+Serif+4:opsz,wght@8..60,500;8..60,600;8..60,700&family=Inter:wght@400;500;600;700&display=swap');

    html, body, [class*="css"], .stApp {
        font-family: 'Inter', sans-serif !important;
        background-color: #0B1220 !important;
        color: #E5E8EE !important;
    }
    .block-container { padding-top: 1.6rem; max-width: 980px; }

    h1, h2, h3 { font-family: 'Inter', sans-serif !important; }

    /* ---- Rapor Başlığı (Cover) ---- */
    .report-hero { border-bottom: 3px solid #D4AF37; padding-bottom: 20px; margin-bottom: 30px; }
    .report-kicker {
        font-size: 12px; letter-spacing: 2.2px; text-transform: uppercase;
        color: #D4AF37 !important; font-weight: 700;
    }
    .report-title {
        font-family: 'Source Serif 4', serif; font-size: 38px; font-weight: 700;
        color: #F2F4F8 !important; margin: 8px 0 10px 0; line-height: 1.18;
    }
    .report-byline { font-size: 14.5px; color: #8B93A7 !important; }
    .report-byline b { color: #F2F4F8 !important; }

    /* ---- Bölüm numarası rozeti ---- */
    .section-head { display: flex; align-items: center; gap: 12px; margin: 30px 0 14px 0; }
    .section-num {
        width: 34px; height: 34px; border-radius: 50%; flex-shrink: 0;
        background: #D4AF37; color: #0B1220 !important; font-weight: 700; font-size: 14px;
        display: flex; align-items: center; justify-content: center;
    }
    .section-head h2 {
        font-family: 'Source Serif 4', serif !important; font-size: 24px !important;
        font-weight: 700 !important; color: #F2F4F8 !important; margin: 0 !important;
    }

    /* ---- Alıntı / Bulgu Kutusu ---- */
    .pull-quote {
        border-left: 4px solid #D4AF37; background: #131C30;
        padding: 14px 20px; border-radius: 0 10px 10px 0; margin: 16px 0;
        font-family: 'Source Serif 4', serif; font-style: italic; font-size: 16.5px;
        color: #E8E6DA !important; line-height: 1.55;
    }
    .pull-quote b { font-style: normal; color: #F0DCA0 !important; }

    .leak-note {
        border: 1px solid rgba(255,255,255,0.10); border-left: 4px solid #EF4444; background: #181024;
        padding: 14px 18px; border-radius: 0 10px 10px 0; margin: 16px 0; font-size: 14px;
        color: #D1D5DB !important; line-height: 1.6;
    }
    .leak-note b { color: #F87171 !important; }

    /* ---- Kod Etiketi ---- */
    .code-label {
        font-size: 11px; text-transform: uppercase; letter-spacing: 1.2px;
        color: #6B7280 !important; font-weight: 700; margin: 18px 0 6px 2px;
    }

    /* ---- KPI / İstatistik Kartı ---- */
    .kpi-card {
        background: #121A2C; border: 1px solid rgba(255,255,255,0.08); border-radius: 14px;
        padding: 18px 18px 15px 18px; box-shadow: 0 2px 12px rgba(0,0,0,0.35);
        border-top: 3px solid #D4AF37; margin-bottom: 12px;
    }
    .kpi-card h4 {
        color: #6B7280 !important; margin: 0 0 6px 0 !important; font-size: 11px !important;
        text-transform: uppercase; letter-spacing: 0.8px; font-weight: 700 !important;
    }
    .kpi-card h2 {
        color: #F2F4F8 !important; margin: 0 0 4px 0 !important; font-size: 23px !important; font-weight: 700 !important;
        font-family: 'Source Serif 4', serif !important;
    }
    .kpi-card p { color: #8B93A7 !important; margin: 0 !important; font-size: 12.5px !important; }

    /* ---- Sonuç / Karar Kartı ---- */
    .verdict-card { border-radius: 14px; padding: 24px 24px 20px 24px; margin-top: 6px; border: 1px solid; }
    .verdict-positive { background: #0F2019; border-color: rgba(52,211,153,0.35); }
    .verdict-negative { background: #281417; border-color: rgba(248,113,113,0.35); }
    .verdict-label { font-size: 13px; font-weight: 700; letter-spacing: 0.4px; text-transform: uppercase; }
    .verdict-value { font-family: 'Source Serif 4', serif; font-size: 42px; font-weight: 700; margin: 6px 0 2px 0; }
    .verdict-bar-track { background: rgba(255,255,255,0.08); border-radius: 999px; height: 9px; overflow: hidden; margin-top: 10px; }
    .verdict-bar-fill { height: 100%; border-radius: 999px; }

    /* ---- Liste rozeti (CRM segment vb.) ---- */
    .seg-card { background: #121A2C; border: 1px solid rgba(255,255,255,0.08); border-radius: 14px; padding: 16px; border-top: 3px solid; margin-bottom: 12px; }
    .seg-card h4 { margin: 0 0 4px 0 !important; font-size: 13px !important; color: #F2F4F8 !important; font-weight: 700 !important; }
    .seg-card h2 { margin: 0 0 2px 0 !important; font-family: 'Source Serif 4', serif !important; font-size: 22px !important; color: #F2F4F8 !important; }
    .seg-card p { margin: 0 !important; font-size: 12px !important; color: #8B93A7 !important; }

    /* ---- Üst gezinme (st.navigation position=top) ince ayar ---- */
    [data-testid="stHeader"] { background: #0B1220 !important; }

    /* ---- Butonlar ---- */
    div.stButton > button {
        background: #D4AF37 !important; color: #0B1220 !important; border-radius: 8px !important;
        padding: 8px 18px !important; font-weight: 600 !important; border: none !important;
        transition: all 0.15s ease-in-out !important; width: 100%;
    }
    div.stButton > button:hover { background: #E2C158 !important; }

    figure, .stImage { text-align: center; }
    </style>
""", unsafe_allow_html=True)


def section_head(num, title):
    st.markdown(f"<div class='section-head'><div class='section-num'>{num}</div><h2>{title}</h2></div>", unsafe_allow_html=True)


def kpi_card(label, value, sub):
    st.markdown(f"<div class='kpi-card'><h4>{label}</h4><h2>{value}</h2><p>{sub}</p></div>", unsafe_allow_html=True)


def seg_card(color, label, value, sub):
    st.markdown(f"<div class='seg-card' style='border-top-color:{color};'><h4>{label}</h4><h2>{value}</h2><p>{sub}</p></div>", unsafe_allow_html=True)


# Notebook'ta (create_final_project.py) eğitilen modelin beklediği sayısal öznitelik sırası.
# Sabit kodlamak yerine notebook'un kaydettiği tek doğruluk kaynağından (outputs/numerical_features.json)
# okunur; böylece app.py ile notebook hiçbir zaman birbirinden sapamaz.
def load_numerical_feature_order():
    with open("outputs/numerical_features.json", "r", encoding="utf-8") as f:
        return json.load(f)

# Notebook ile birebir aynı anahtar kelime listeleri (öznitelikler bu kelimelere göre türetildi)
negative_words = {'bad', 'terrible', 'cold', 'late', 'rude', 'dirty', 'expensive', 'slow', 'disappointed', 'awful', 'worst'}
positive_words = {'good', 'great', 'delicious', 'friendly', 'clean', 'fast', 'amazing', 'excellent', 'perfect'}


@st.cache_data
def load_data():
    if os.path.exists("data/yelp_reviews_raw.csv"):
        return pd.read_csv("data/yelp_reviews_raw.csv")
    st.error("HATA: 'data/yelp_reviews_raw.csv' dosyası bulunamadı. Lütfen önce Jupyter Notebook dosyasını çalıştırın (veri seti Kaggle'dan indirilip bu dosyaya kaydedilir).")
    return None


# Notebook'ta eğitilip diske kaydedilen GERÇEK model artefaktlarını yükler.
# Burada YENİDEN EĞİTİM yapılmaz: app.py, notebook'un ürettiği best_model.pkl /
# tfidf_vectorizer.pkl / scaler.pkl dosyalarını kullanır. Böylece arayüz ile notebook
# her zaman aynı modeli ve aynı performans rakamlarını gösterir.
@st.cache_resource
def load_trained_pipeline():
    required = ["outputs/best_model.pkl", "outputs/tfidf_vectorizer.pkl", "outputs/scaler.pkl", "outputs/numerical_features.json"]
    if not all(os.path.exists(p) for p in required):
        st.error("HATA: Eğitilmiş model artefaktları bulunamadı. Lütfen önce `python create_final_project.py` komutunu çalıştırarak notebook'u baştan üretin.")
        st.stop()
    model = joblib.load("outputs/best_model.pkl")
    tfidf = joblib.load("outputs/tfidf_vectorizer.pkl")
    scaler = joblib.load("outputs/scaler.pkl")
    numerical_cols = load_numerical_feature_order()
    return tfidf, scaler, model, numerical_cols


df = load_data()
if df is None:
    st.stop()

tfidf, scaler, model, numerical_cols = load_trained_pipeline()
df_perf = pd.read_csv("outputs/model_performance.csv") if os.path.exists("outputs/model_performance.csv") else None
df_clv = pd.read_csv("outputs/clv_savings_simulation.csv") if os.path.exists("outputs/clv_savings_simulation.csv") else None

if df_perf is not None:
    _best_row = df_perf.loc[df_perf['F1-score (Sınıf 0 - Şikayet)'].idxmax()]
    BEST_MODEL_NAME = _best_row['Model']
    BEST_F1 = _best_row['F1-score (Sınıf 0 - Şikayet)'] * 100
    BEST_RECALL = _best_row['Recall (Sınıf 0 - Şikayet)'] * 100
    BEST_ACC = _best_row['Accuracy'] * 100
else:
    BEST_MODEL_NAME, BEST_F1, BEST_RECALL, BEST_ACC = "—", 0, 0, 0

if df_clv is not None:
    _opt_row = df_clv.loc[df_clv['Sağlanan Tasarruf (TL)'].idxmax()]
    OPT_THRESHOLD = _opt_row['Threshold']
    OPT_SAVINGS = _opt_row['Sağlanan Tasarruf (TL)']
else:
    OPT_THRESHOLD, OPT_SAVINGS = 0, 0


# ============================================================
# SAYFA 1 — GENEL BAKIŞ
# ============================================================
def page_overview():
    st.markdown(f"""
        <div class='report-hero'>
            <div class='report-kicker'>Vaka Analizi · Karar Destek Raporu</div>
            <div class='report-title'>Restoran Yorumlarından Memnuniyet ve Kâr Zekası</div>
            <div class='report-byline'><b>YBS 4. Sınıf</b> · Python ile Veri Bilimi Dönem Sonu Projesi ·
            {len(df):,} Yelp yorumu analiz edildi</div>
        </div>
    """, unsafe_allow_html=True)

    st.markdown("""
    Restoran işletmeleri, dijital platformlarda her gün yüzlerce müşteri yorumu alır. Şikayetçi müşterileri elle
    takip etmek operasyonel olarak maliyetli ve yavaştır; erken tespit edilemeyen memnuniyetsizlik müşteri
    kaybına (*churn*) ve marka değeri kaybına yol açar. Bu vaka analizi üç hedefe hizmet eder:
    """)
    st.markdown("""
    1. Yorum metinlerinden müşteri memnuniyetini **otomatik tahmin eden** bir makine öğrenmesi modeli kurmak,
    2. Bu tahminleri indirim kuponu kampanyasının **maliyet/fayda simülasyonuna** dönüştürerek somut bir finansal karar önermek,
    3. Yöneticiler için **canlı, interaktif** bir karar destek deneyimi sunmak.
    """)

    col1, col2, col3 = st.columns(3)
    with col1:
        kpi_card("Veri Seti Boyutu", f"{len(df):,} Yorum", "Yelp Restaurant Reviews (Kaggle)")
    with col2:
        kpi_card("En Başarılı Model", BEST_MODEL_NAME, f"%{BEST_F1:.2f} F1 · %{BEST_RECALL:.2f} Recall (Sınıf 0)")
    with col3:
        kpi_card("En Yüksek Tasarruf Eşiği", f"{OPT_THRESHOLD:.2f}", f"{OPT_SAVINGS:,.0f} TL net tasarruf (Lost CLV dahil)")

    st.caption("Yukarıdaki rakamlar `outputs/model_performance.csv` ve `outputs/clv_savings_simulation.csv` dosyalarından canlı okunur.")

    section_head("→", "Bu Raporu Nasıl Okumalısınız")
    st.markdown("""
    Üstteki gezinme çubuğundan sırasıyla ilerleyebilirsiniz:
    - **Veri & Yöntem** — iki farklı veri kaynağının harmanlanması ve özellik mühendisliği (gerçek kod parçacıklarıyla).
    - **Model & Açıklanabilirlik** — algoritma karşılaştırması, SHAP analizi ve karşılaşılan bir veri sızıntısı hatasının şeffaf anlatımı.
    - **Finansal Etki** — tahminlerin somut bir kampanya kâr/zarar simülasyonuna dönüştürülmesi.
    - **AI Tahmin** ve **Kâr Simülatörü** — kendi yorumunuzu test edebileceğiniz, sürgülerle oynayabileceğiniz canlı araçlar.
    """)


# ============================================================
# SAYFA 2 — VERİ & YÖNTEM
# ============================================================
def page_data_methodology():
    st.markdown("<div class='report-kicker'>Bölüm 02</div>", unsafe_allow_html=True)
    st.markdown("<div class='report-title' style='font-size:30px;'>Veri & Yöntem</div>", unsafe_allow_html=True)

    section_head("1", "Veri Harmanlama (Data Fusion)")
    st.markdown("""
    Ödev şartı gereği tek bir hazır dosya kullanılmamıştır. Proje, **iki farklı veri kaynağını** tarih bazlı olarak birleştirir:
    """)
    st.markdown("""
    - **Yelp Restaurant Reviews** (Kaggle — [farukalam/yelp-restaurant-reviews](https://www.kaggle.com/datasets/farukalam/yelp-restaurant-reviews)):
      notebook her çalıştığında `kagglehub` ile **doğrudan Kaggle'dan indirilir**, ham hali `data/yelp_reviews_raw.csv` olarak diske kaydedilir.
    - **Nager.Date API**: yorum tarihlerinin ABD resmi tatillerine ±7 gün yakınlığı programatik olarak hesaplanır.
    """)
    st.markdown("<div class='code-label'>İlgili Kod — Tatil Verisinin Çekilmesi ve Harmanlanması</div>", unsafe_allow_html=True)
    st.code(
        'for year in unique_years:\n'
        '    url = f"https://date.nager.at/api/v3/publicholidays/{year}/US"\n'
        '    response = requests.get(url, timeout=10)\n'
        '    if response.status_code == 200:\n'
        '        holidays = response.json()\n'
        '        for h in holidays:\n'
        '            holiday_dates.add(h["date"])\n'
        '    else:\n'
        '        # API erişilemezse programatik yedek hesaplayıcı devreye girer\n'
        '        ...\n\n'
        '# Her tatile ±7 gün yakınlık penceresi oluşturulur\n'
        'for h_date in holiday_dates:\n'
        '    for diff in range(-7, 8):\n'
        '        near_holiday_set.add(h_date + timedelta(days=diff))',
        language="python"
    )
    st.caption("`create_final_project.py` dosyasından alınmıştır — API erişilemediğinde sabit bir ABD tatil listesi yedek olarak devreye girer.")

    section_head("2", "Özellik Mühendisliği (7 Yeni Değişken)")
    st.markdown("""
    Ham metinden ve tarihten, iş mantığına dayalı 7 öznitelik türetilmiştir: `review_length`, `sentiment_score`,
    `complaint_keyword_count`, `positive_keyword_count`, `is_weekend`, `is_holiday`, `busy_period`.
    """)
    st.markdown("<div class='code-label'>İlgili Kod — Duygu Skoru ve Anahtar Kelime Sayaçları</div>", unsafe_allow_html=True)
    st.code(
        "complaint_words = {'bad', 'terrible', 'cold', 'late', 'rude', 'dirty', 'expensive', 'slow', ...}\n"
        "positive_words = {'good', 'great', 'delicious', 'friendly', 'clean', 'fast', 'amazing', ...}\n\n"
        "df['sentiment_score'] = df['Review_Text'].apply(lambda x: TextBlob(str(x)).sentiment.polarity)\n\n"
        "def count_keywords(text, word_set):\n"
        "    words = re.findall(r'\\b[a-zA-Z]+\\b', str(text).lower())\n"
        "    return sum(1 for w in words if w in word_set)\n\n"
        "df['complaint_keyword_count'] = df['Review_Text'].apply(lambda x: count_keywords(x, complaint_words))\n"
        "df['positive_keyword_count'] = df['Review_Text'].apply(lambda x: count_keywords(x, positive_words))",
        language="python"
    )

    st.markdown("""
        <div class='leak-note'><b>Şeffaflık Notu — Veri Sızıntısı Tespiti ve Düzeltmesi:</b> Projenin ilk sürümünde
        <code>star_sentiment_gap</code> adlı bir öznitelik (<code>Rating - (sentiment_score×2+3)</code>) modele
        dahil edilmişti. Bu öznitelik hedef değişkeni dolaylı olarak yeniden kodladığından, modeller test setinde
        <b>%100'e yakın yapay accuracy/F1/ROC-AUC</b> skorları üretmişti — gerçek dünyada bu denli mükemmel bir
        sonuç mümkün değildir, klasik bir <i>data leakage</i> belirtisidir. SHAP analizinde bu özniteliğin diğer
        tüm özniteliklerden 2-4 kat daha yüksek etkiye sahip çıkmasıyla şüphe doğrulanmış, öznitelik tamamen
        kaldırılıp modeller sıfırdan, sızıntısız olarak yeniden eğitilmiştir. Bu sitede gösterilen tüm sonuçlar
        bu düzeltme sonrası elde edilen gerçek, doğrulanabilir değerlerdir.</div>
    """, unsafe_allow_html=True)

    section_head("3", "Keşifçi Veri Analizi (EDA)")
    if os.path.exists("outputs/eda_plots.png"):
        st.image("outputs/eda_plots.png", use_container_width=True)
        st.caption("Notebook çıktısı — Müşteri memnuniyeti dağılımı, yıldız puanı dağılımı, yorum uzunluğu, sentiment skoru, tatil yakınlığı ve korelasyon matrisi.")
    st.markdown("""
        <div class='pull-quote'>Veri setinin %77'si memnun (4-5 yıldız), %23'ü memnuniyetsiz müşteridir.
        Korelasyon matrisine göre <b>Satisfaction</b> ile en güçlü ilişki <b>sentiment_score</b>'da (+0.46) ve
        <b>complaint_keyword_count</b>'ta (-0.29) görülür; memnuniyetsiz müşteriler nispeten daha uzun şikayet
        yorumları yazma eğilimindedir (review_length: -0.13).</div>
    """, unsafe_allow_html=True)

    if os.path.exists("outputs/word_frequency_plots.png"):
        st.image("outputs/word_frequency_plots.png", use_container_width=True)
        st.caption("Notebook çıktısı — Yorumlarda en sık geçen olumlu (sol) ve olumsuz (sağ) anahtar kelimelerin frekans dağılımı.")


# ============================================================
# SAYFA 3 — MODEL & AÇIKLANABİLİRLİK
# ============================================================
def page_model_xai():
    st.markdown("<div class='report-kicker'>Bölüm 03</div>", unsafe_allow_html=True)
    st.markdown("<div class='report-title' style='font-size:30px;'>Model & Açıklanabilirlik (XAI)</div>", unsafe_allow_html=True)

    section_head("1", "Modelleme")
    st.markdown("""
    Yorum metinleri **TF-IDF** (en sık 3000 kelime, İngilizce stopword'ler hariç) ile sayısallaştırılıp 7 sayısal
    öznitelikle birleştirilmiştir. **Logistic Regression**, **Random Forest** ve **Gradient Boosting** modelleri
    **GridSearchCV** (3-fold) ile eğitilmiştir.
    """)
    st.markdown("<div class='code-label'>İlgili Kod — TF-IDF, Birleştirme ve GridSearchCV Döngüsü</div>", unsafe_allow_html=True)
    st.code(
        "tfidf = TfidfVectorizer(max_features=3000, stop_words='english')\n"
        "X_tfidf = tfidf.fit_transform(df['Clean_Review_Text'])\n\n"
        "scaler = StandardScaler()\n"
        "X_num = scaler.fit_transform(df[numerical_features])\n"
        "X_merged = hstack([X_tfidf, X_num]).tocsr()\n\n"
        "X_train, X_test, y_train, y_test = train_test_split(\n"
        "    X_merged, y, test_size=0.20, random_state=42, stratify=y)\n\n"
        "for name, config in models_config.items():\n"
        "    grid = GridSearchCV(config['model'], config['params'], cv=3, scoring='f1', n_jobs=-1)\n"
        "    grid.fit(X_train, y_train)\n"
        "    best_estimators[name] = grid.best_estimator_",
        language="python"
    )

    if df_perf is not None:
        st.write("##### Modelin Hiç Görmediği Test Setinde Elde Edilen Sonuçlar")
        show_cols = ['Model', 'Accuracy', 'Precision', 'Recall (Sınıf 1)', 'Recall (Sınıf 0 - Şikayet)', 'F1-score (Sınıf 0 - Şikayet)', 'ROC-AUC']
        df_show = df_perf[show_cols].copy()
        for c in show_cols[1:]:
            df_show[c] = (df_show[c] * 100).map(lambda v: f"%{v:.2f}")
        st.dataframe(df_show, use_container_width=True, hide_index=True)
        st.caption("`outputs/model_performance.csv` dosyasından canlı okunur.")

    st.markdown(f"""
        <div class='pull-quote'>Şikayetçi müşteriyi (Sınıf 0) yakalamak öncelikli olduğundan
        <b>Recall/F1 (Sınıf 0)</b> baz alınmıştır. Random Forest genel doğrulukta iyi görünse de şikayetçileri
        yakalama oranı çok düşüktür — model neredeyse herkesi "memnun" tahmin etmektedir. Bu nedenle en dengeli
        model olan <b>{BEST_MODEL_NAME}</b> seçilmiştir.</div>
    """, unsafe_allow_html=True)

    section_head("2", "Açıklanabilir Yapay Zeka (SHAP)")
    if os.path.exists("outputs/shap_summary_plot_final.png"):
        st.image("outputs/shap_summary_plot_final.png", use_container_width=True)
        st.caption("Notebook çıktısı — Her nokta bir test örneğini, rengi özniteliğin değerini (kırmızı: yüksek, mavi: düşük) temsil eder.")
    st.markdown("""
    1. En etkili değişken **`sentiment_score`**'dur — düşük duygu skoru memnuniyetsizlik tahminini en güçlü artıran faktördür.
    2. İkinci sırada **`positive_keyword_count`** gelir.
    3. Kelime bazında *"dry"*, *"okay"*, *"overpriced"*, *"mediocre"* memnuniyetsizliği; *"amazing"*, *"good"*, *"love"*, *"delicious"* memnuniyeti güçlendirir.
    4. `complaint_keyword_count` da etkili ancak ilk ikisinden daha düşük etkilidir.
    """)


# ============================================================
# SAYFA 4 — FİNANSAL ETKİ
# ============================================================
def page_financial():
    st.markdown("<div class='report-kicker'>Bölüm 04</div>", unsafe_allow_html=True)
    st.markdown("<div class='report-title' style='font-size:30px;'>Finansal Etki</div>", unsafe_allow_html=True)

    st.markdown("İki tamamlayıcı bakış açısı, modelin hiç görmediği gerçek test setindeki **913 şikayetçi müşteri** üzerinde simüle edilmiştir.")

    section_head("1", "Basit Kampanya Bütçesi Bakışı")
    st.markdown("""
    100 TL kupon, %30 geri kazanım, 350 TL AOV (%40 marj → 140 TL brüt kâr) varsayımıyla: kupon maliyeti beklenen
    kazançtan yüksek olduğundan, en az zararlı eşik **0.70**'tir (+2.400 TL net kâr). 180 senaryolu bir taramada
    en kârlı kombinasyon **50 TL kupon / %40 geri dönüş / 400 TL AOV / 0.50 eşik**'tir (**+22.896 TL** net kâr).
    """)
    if os.path.exists("outputs/profit_simulation_chart.png"):
        st.image("outputs/profit_simulation_chart.png", use_container_width=True)
        st.caption("Notebook çıktısı — Karar eşiğine göre net kâr (yeşil) ve ROI (mavi) değişimi.")

    section_head("2", "Bütünsel Bakış — Lost CLV Dahil")
    st.markdown("""
    Sadece kampanya bütçesine değil, kaçırılan şikayetçi müşterinin (FN) yol açtığı **Müşteri Ömür Boyu Değeri**
    kaybına da bakar (75 TL kupon, 200 TL katkı, 500 TL Lost CLV).
    """)
    st.markdown("<div class='code-label'>İlgili Kod — Bütünsel (CLV Tabanlı) Simülasyon Fonksiyonu</div>", unsafe_allow_html=True)
    st.code(
        "def simulate_clv(y_true, y_prob_d, threshold, kupon=75, katki=200, conversion=0.30, clv_loss=500):\n"
        "    targeted = (y_prob_d >= threshold)\n"
        "    tp = np.sum(targeted & (y_true == 0))\n"
        "    fp = np.sum(targeted & (y_true == 1))\n"
        "    fn = np.sum(~targeted & (y_true == 0))\n\n"
        "    net_action_cost = kupon - (conversion * katki)\n"
        "    toplam_hata_maliyeti = (fp * kupon) + (fn * clv_loss) + (tp * net_action_cost)\n"
        "    referans_kayip = np.sum(y_true == 0) * clv_loss\n"
        "    saglanan_tasarruf = referans_kayip - toplam_hata_maliyeti\n"
        "    return {'Threshold': threshold, 'Sağlanan Tasarruf (TL)': saglanan_tasarruf, ...}",
        language="python"
    )

    if df_clv is not None:
        st.write("##### Eşik Değerlerine Göre Karşılaştırma")
        show = df_clv[['Threshold', 'TP', 'FP', 'FN', 'Kampanya Maliyeti (TL)', 'Toplam Hata Maliyeti (TL)', 'Sağlanan Tasarruf (TL)', 'ROI']].copy()
        st.dataframe(
            show.style.format({
                'Kampanya Maliyeti (TL)': '{:,.0f} TL', 'Toplam Hata Maliyeti (TL)': '{:,.0f} TL',
                'Sağlanan Tasarruf (TL)': '{:,.0f} TL', 'ROI': '{:.1%}'
            }),
            use_container_width=True, hide_index=True
        )
        st.caption("`outputs/clv_savings_simulation.csv` dosyasından canlı okunur.")

    st.markdown(f"""
        <div class='pull-quote'>Hiçbir aksiyon alınmazsa referans kayıp <b>456.500 TL</b>'dir. Bütçe disiplinini
        önceliklendiren işletme <b>0.70</b> eşiğini, müşteri kaybını önlemeyi önceliklendiren işletme
        <b>{OPT_THRESHOLD:.2f}</b> eşiğini (en yüksek tasarruf: <b>{OPT_SAVINGS:,.0f} TL</b>) seçmelidir — bu iki
        bakış açısı birbirinin tam tersini önerir; seçim işletmenin önceliğine bağlıdır.</div>
    """, unsafe_allow_html=True)


# ============================================================
# SAYFA 5 — AI TAHMİN (Canlı Demo)
# ============================================================
def page_ai_demo():
    st.markdown("<div class='report-kicker'>Canlı Demo</div>", unsafe_allow_html=True)
    st.markdown("<div class='report-title' style='font-size:30px;'>AI Tahmin</div>", unsafe_allow_html=True)
    st.write("Aşağıdaki metin kutusuna İngilizce bir restoran yorumu yazarak yapay zekanın müşteri memnuniyetini nasıl tahmin ettiğini test edebilirsiniz.")

    st.write("**Hızlı Deneme İçin Örnek Yorumlar:**")
    col_s1, col_s2 = st.columns(2)
    with col_s1:
        if st.button("Olumlu Yorum Örneği"):
            st.session_state['custom_review'] = "The steaks were amazing and the service was extremely fast and friendly! We loved the clean environment."
    with col_s2:
        if st.button("Olumsuz Yorum Örneği"):
            st.session_state['custom_review'] = "The food was cold and overcooked. The waiter was very rude and the prices were expensive. Never coming back!"

    default_val = st.session_state.get('custom_review', "")
    user_input = st.text_area("Yorumunuzu girin (İngilizce):", value=default_val, height=120)

    col_c1, col_c2, col_c3 = st.columns(3)
    with col_c1:
        is_weekend = st.selectbox("Yorum Hafta Sonu mu Yazıldı?", ["Hayır (Hafta içi)", "Evet (Hafta sonu)"])
        weekend_val = 1 if is_weekend == "Evet (Hafta sonu)" else 0
    with col_c2:
        is_holiday = st.selectbox("Yorum Resmi Tatil Döneminde mi Yazıldı (±7 Gün)?", ["Hayır", "Evet"])
        holiday_val = 1 if is_holiday == "Evet" else 0
    with col_c3:
        review_month = st.selectbox("Yorum Hangi Ayda Yazıldı?", list(range(1, 13)), index=5, format_func=lambda m: f"{m}. Ay")

    if st.button("Tahmin Et"):
        if user_input.strip() == "":
            st.warning("Lütfen test etmek için bir yorum yazın.")
        else:
            # Metin Temizleme
            cleaned_text = user_input.lower()
            cleaned_text = re.sub(r'[^a-zA-Z\s]', '', cleaned_text)
            cleaned_text = re.sub(r'\s+', ' ', cleaned_text).strip()

            # TF-IDF Dönüşümü
            new_tfidf = tfidf.transform([cleaned_text])

            # Değişkenleri Hesapla (notebook'taki feature engineering ile birebir aynı mantık)
            length = len(user_input.split())

            words = re.findall(r'\b[a-zA-Z]+\b', user_input.lower())
            neg_count = sum(1 for w in words if w in negative_words)
            pos_count = sum(1 for w in words if w in positive_words)

            sentiment = TextBlob(user_input).sentiment.polarity
            busy_val = 1 if (review_month in [5, 6, 7, 8, 9] or holiday_val == 1) else 0

            # Sayısal Değişkenler Matrisi — sıra, notebook'un kaydettiği numerical_cols'tan gelir
            feature_values = {
                'review_length': length,
                'sentiment_score': sentiment,
                'complaint_keyword_count': neg_count,
                'positive_keyword_count': pos_count,
                'is_weekend': weekend_val,
                'is_holiday': holiday_val,
                'busy_period': busy_val,
            }
            new_num = scaler.transform([[feature_values[c] for c in numerical_cols]])

            # Birleştirme
            new_features = hstack([new_tfidf, new_num]).tocsr()

            # Tahmin
            prediction = model.predict(new_features)[0]
            prob = model.predict_proba(new_features)[0]

            st.write("---")

            col_res1, col_res2 = st.columns([1, 1])
            with col_res1:
                if prediction == 1:
                    pct = prob[1] * 100
                    st.markdown(f"""
                        <div class='verdict-card verdict-positive'>
                            <div class='verdict-label' style='color:#34D399;'>Sınıf: Memnun Müşteri</div>
                            <div class='verdict-value' style='color:#34D399;'>%{pct:.2f}</div>
                            <div style='color:#6B7280; font-size:13px;'>Memnuniyet Olasılığı</div>
                            <div class='verdict-bar-track'><div class='verdict-bar-fill' style='width:{pct:.1f}%; background:#22C55E;'></div></div>
                        </div>
                    """, unsafe_allow_html=True)
                else:
                    pct = prob[0] * 100
                    st.markdown(f"""
                        <div class='verdict-card verdict-negative'>
                            <div class='verdict-label' style='color:#F87171;'>Sınıf: Memnuniyetsiz Müşteri</div>
                            <div class='verdict-value' style='color:#F87171;'>%{pct:.2f}</div>
                            <div style='color:#6B7280; font-size:13px;'>Memnuniyetsizlik Olasılığı</div>
                            <div class='verdict-bar-track'><div class='verdict-bar-fill' style='width:{pct:.1f}%; background:#EF4444;'></div></div>
                        </div>
                    """, unsafe_allow_html=True)
                    st.warning("Bu müşteriye telafi indirim kuponu gönderilmesi önerilir.")

            with col_res2:
                st.write("**Hesaplanan Değişken Değerleri:**")
                st.write(f"- Kelime Sayısı (review_length): `{length}`")
                st.write(f"- Duygu (Sentiment Score): `{sentiment:.4f}`")
                st.write(f"- Olumlu Kelime Sayısı: `{pos_count}`")
                st.write(f"- Olumsuz Kelime Sayısı: `{neg_count}`")
                st.write(f"- Yoğun Dönem (busy_period): `{busy_val}`")

            st.write("#### Açıklanabilir Yapay Zeka Yorumu")
            if prediction == 0:
                st.info(f"Model, düşük sentiment skoru (`{sentiment:.2f}`), yüksek olumsuz kelime sıklığı (`{neg_count}`) ve yorum kelime uzunluğu (`{length}`) nedeniyle bu yorumun memnuniyetsiz bir müşteriye ait olduğunu tahmin etmiştir.")
            else:
                st.info(f"Model, yüksek sentiment skoru (`{sentiment:.2f}`), olumlu kelimelerin varlığı (`{pos_count}`) ve düşük olumsuz kelime sıklığı (`{neg_count}`) nedeniyle bu yorumun memnun bir müşteriye ait olduğunu tahmin etmiştir.")


# ============================================================
# SAYFA 6 — KÂR SİMÜLATÖRÜ (Canlı Demo)
# ============================================================
def page_simulator():
    st.markdown("<div class='report-kicker'>Canlı Demo</div>", unsafe_allow_html=True)
    st.markdown("<div class='report-title' style='font-size:30px;'>Kâr Simülatörü</div>", unsafe_allow_html=True)
    st.write("Memnuniyetsiz müşterilere indirim kuponu gönderilen pazarlama kampanyasının finansal simülasyonunu interaktif olarak yönetebilirsiniz.")

    # Test Seti Tahminlerini Yükleme — notebook tarafından eğitim sırasında AYRILMIŞ,
    # modelin hiç görmediği gerçek test seti üzerindeki tahminler kullanılır.
    # (Modeli burada yeniden eğitmek/yeniden tahmin almak, eğitimde görülen satırları
    # "test" gibi göstererek veri sızıntısına yol açar — bu yüzden kaydedilmiş
    # outputs/test_predictions.csv dosyası tek doğruluk kaynağıdır.)
    if not os.path.exists("outputs/test_predictions.csv"):
        st.error("HATA: 'outputs/test_predictions.csv' bulunamadı. Lütfen önce `python create_final_project.py` ile notebook'u çalıştırın.")
        st.stop()
    df_test_pred = pd.read_csv("outputs/test_predictions.csv")
    y_test_sim = df_test_pred['Satisfaction'].values
    y_prob_diss_test = df_test_pred['Prob_Dissatisfied'].values

    st.write("##### Kampanya ve Maliyet Parametreleri Ayarı")
    col_sl1, col_sl2, col_sl3, col_sl4 = st.columns(4)
    with col_sl1:
        kupon_maliyeti = st.slider("Kupon Maliyeti (TL):", min_value=20, max_value=150, value=75, step=5)
    with col_sl2:
        ortalama_siparis_katkisi = st.slider("Müşteri Sipariş Katkısı (TL):", min_value=100, max_value=500, value=200, step=10)
    with col_sl3:
        geri_kazanma_orani = st.slider("Geri Kazanma Oranı (%):", min_value=10, max_value=100, value=30, step=5) / 100.0
    with col_sl4:
        clv_loss = st.slider("Müşteri Kayıp Maliyeti (Lost CLV) (TL):", min_value=100, max_value=1000, value=500, step=50)

    def run_sim(threshold):
        targeted_mask = (y_prob_diss_test >= threshold)
        kupon_gonderilen = np.sum(targeted_mask)
        dogru_yakalanan = np.sum(targeted_mask & (y_test_sim == 0))  # TP
        yanlis_yakalanan = np.sum(targeted_mask & (y_test_sim == 1))  # FP
        kacan_memnuniyetsiz = np.sum(~targeted_mask & (y_test_sim == 0))  # FN

        kampanya_maliyeti = kupon_gonderilen * kupon_maliyeti
        geri_kazanilan = dogru_yakalanan * geri_kazanma_orani
        beklenen_gelir = geri_kazanilan * ortalama_siparis_katkisi
        net_kar = beklenen_gelir - kampanya_maliyeti

        toplam_memnuniyetsiz = np.sum(y_test_sim == 0)
        referans_kayip = toplam_memnuniyetsiz * clv_loss

        net_eylem_maliyeti = kupon_maliyeti - (geri_kazanma_orani * ortalama_siparis_katkisi)
        toplam_hata_maliyeti = (yanlis_yakalanan * kupon_maliyeti) + (kacan_memnuniyetsiz * clv_loss) + (dogru_yakalanan * net_eylem_maliyeti)

        saglanan_tasarruf = referans_kayip - toplam_hata_maliyeti
        roi = net_kar / kampanya_maliyeti if kampanya_maliyeti > 0 else 0

        return {
            'Threshold': threshold,
            'Kupon Gönderilen (TP+FP)': kupon_gonderilen,
            'Doğru Hedefleme (TP)': dogru_yakalanan,
            'Hatalı Hedefleme (FP)': yanlis_yakalanan,
            'Kaçırılan Şikayetçi (FN)': kacan_memnuniyetsiz,
            'Kampanya Maliyeti (TL)': kampanya_maliyeti,
            'Net Kâr (TL)': net_kar,
            'Toplam Hata Maliyeti (TL)': toplam_hata_maliyeti,
            'Sağlanan Tasarruf (TL)': saglanan_tasarruf,
            'ROI (%)': roi * 100
        }

    thresholds = [0.30, 0.40, 0.50, 0.60, 0.70]
    sim_data = [run_sim(t) for t in thresholds]
    df_sim = pd.DataFrame(sim_data)

    st.write("##### Karar Destek Karşılaştırma Sonuçları")
    st.dataframe(df_sim.style.format({
        'Kampanya Maliyeti (TL)': '{:,.2f} TL',
        'Net Kâr (TL)': '{:,.2f} TL',
        'Toplam Hata Maliyeti (TL)': '{:,.2f} TL',
        'Sağlanan Tasarruf (TL)': '{:,.2f} TL',
        'ROI (%)': '%{:.2f}'
    }), use_container_width=True)

    opt_idx = df_sim['Sağlanan Tasarruf (TL)'].idxmax()
    opt_t = df_sim.loc[opt_idx, 'Threshold']
    opt_savings = df_sim.loc[opt_idx, 'Sağlanan Tasarruf (TL)']
    opt_cost = df_sim.loc[opt_idx, 'Toplam Hata Maliyeti (TL)']

    st.write("##### Finansal Optimizasyon Eğrileri")
    NAVY, CARD, INK, MUTED, GOLD, RED = '#0B1220', '#121A2C', '#E5E8EE', '#8B93A7', '#D4AF37', '#F87171'
    fig, axes = plt.subplots(1, 2, figsize=(15, 5))
    fig.patch.set_facecolor(NAVY)
    for ax in axes:
        ax.set_facecolor(CARD)
        ax.tick_params(colors=MUTED)
        ax.xaxis.label.set_color(INK)
        ax.yaxis.label.set_color(INK)
        ax.title.set_color(INK)
        for spine in ax.spines.values():
            spine.set_color('#2A3550')
        ax.grid(color='#2A3550', linewidth=0.6, alpha=0.6)

    sns.lineplot(x='Threshold', y='Net Kâr (TL)', data=df_sim, marker='o', color=GOLD, linewidth=2.5, ax=axes[0])
    axes[0].set_title('Eşik Değerine Göre Kampanya Net Kârı')
    axes[0].axvline(x=opt_t, color=RED, linestyle='--', label=f'Optimum Eşik: {opt_t}')
    axes[0].legend(facecolor=CARD, edgecolor='#2A3550', labelcolor=INK)

    sns.lineplot(x='Threshold', y='Sağlanan Tasarruf (TL)', data=df_sim, marker='s', color='#60A5FA', linewidth=2.5, ax=axes[1])
    axes[1].set_title('Eşik Değerine Göre Sağlanan Tasarruf (TL)')
    axes[1].axvline(x=opt_t, color=RED, linestyle='--', label=f'Optimum Eşik: {opt_t}')
    axes[1].legend(facecolor=CARD, edgecolor='#2A3550', labelcolor=INK)
    st.pyplot(fig)

    st.write("##### Stratejik Karar Yorumu")
    st.info(f"""
    **Karar Destek Bulgusu:** Modelin en yüksek kârlılık ve tasarruf sağladığı optimum karar eşiği **{opt_t:.2f}** olarak belirlenmiştir.

    - **Hiçbir Şey Yapmama Senaryosu:** Müşteri kayıplarından dolayı referans zarar: **{np.sum(y_test_sim == 0) * clv_loss:,.2f} TL**.
    - **Model Odaklı Senaryo:** Eşik değerini **{opt_t:.2f}** ayarladığınızda, toplam hata maliyetiniz **{opt_cost:,.2f} TL**'ye düşer ve işletmeye **{opt_savings:,.2f} TL** net tasarruf sağlanır.
    """)

    st.markdown("---")
    st.write("##### Müşteri Segmentasyonu ve CRM Aksiyon Planı")
    st.write("Yapay zeka modelinin tahmin olasılıklarına dayanarak test setindeki müşteriler 4 stratejik CRM segmentine bölünmüştür:")

    total_test_count = len(y_prob_diss_test)
    high_risk_count = np.sum(y_prob_diss_test >= 0.85)
    medium_risk_count = np.sum((y_prob_diss_test >= 0.60) & (y_prob_diss_test < 0.85))
    low_risk_count = np.sum((y_prob_diss_test >= 0.40) & (y_prob_diss_test < 0.60))
    guvenli_count = np.sum(y_prob_diss_test < 0.40)

    col_c1, col_c2, col_c3, col_c4 = st.columns(4)
    with col_c1:
        seg_card("#DC2626", "Kritik Risk (P ≥ 0.85)", f"%{high_risk_count/total_test_count*100:.1f}", f"{high_risk_count} Müşteri")
    with col_c2:
        seg_card("#D97706", "Orta Risk (0.60-0.85)", f"%{medium_risk_count/total_test_count*100:.1f}", f"{medium_risk_count} Müşteri")
    with col_c3:
        seg_card("#2563EB", "Düşük Risk (0.40-0.60)", f"%{low_risk_count/total_test_count*100:.1f}", f"{low_risk_count} Müşteri")
    with col_c4:
        seg_card("#16A34A", "Güvenli Alan (P < 0.40)", f"%{guvenli_count/total_test_count*100:.1f}", f"{guvenli_count} Müşteri")

    st.write("##### Stratejik CRM Aksiyon Önerileri Tablosu")
    st.markdown("""
    | Segment | Tahmin Olasılığı | Önerilen CRM Aksiyonu |
    | :--- | :--- | :--- |
    | **Kritik Risk** | $P \\ge 0.85$ | Birebir arama, VIP rezervasyon teklifi, 150 TL kupon. |
    | **Orta Risk** | $0.60 \\le P < 0.85$ | Otomatik 75 TL kupon ve kişiselleştirilmiş özür e-postası. |
    | **Düşük Risk** | $0.40 \\le P < 0.60$ | Kısa geri bildirim anketi ve 30 TL indirim teşviki. |
    | **Güvenli Alan** | $P < 0.40$ | Teşekkür e-postası, sadakat puanı ve bülten listesine ekleme. |
    """)


# ============================================================
# GEZİNME — Üstte yatay, sayfa tabanlı (sidebar menü değil)
# ============================================================
pg = st.navigation([
    st.Page(page_overview, title="Genel Bakış", icon=":material/home:", default=True),
    st.Page(page_data_methodology, title="Veri & Yöntem", icon=":material/database:"),
    st.Page(page_model_xai, title="Model & XAI", icon=":material/psychology:"),
    st.Page(page_financial, title="Finansal Etki", icon=":material/payments:"),
    st.Page(page_ai_demo, title="AI Tahmin", icon=":material/auto_awesome:"),
    st.Page(page_simulator, title="Kâr Simülatörü", icon=":material/tune:"),
], position="top")
pg.run()
