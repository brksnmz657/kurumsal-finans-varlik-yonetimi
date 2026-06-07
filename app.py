import streamlit as st
import sqlite3
import pandas as pd
from database import veritabanini_kur
from api_service import canli_kurlari_getir

# Sayfa ayarlarını yapalım
st.set_page_config(page_title="Kurumsal Finans Portalı", page_icon="💼", layout="wide")

# İlk açılışta veritabanını otomatik kursun
veritabanini_kur()

# Canlı kurları çekelim
kurlar = canli_kurlari_getir()

st.title("💼 Kurumsal Finans & Varlık Yönetimi Portalı")
st.markdown("Şirket nakit akışı ve canlı döviz varlığı takip paneli.")

# Yan Menü (Sidebar) - Döviz Kurları Gösterimi
st.sidebar.header("🚨 Canlı Piyasalar")
st.sidebar.metric(label="USD / TRY", value=f"{kurlar['USD']} TL")
st.sidebar.metric(label="EUR / TRY", value=f"{kurlar['EUR']} TL")

# Veritabanından verileri çekme fonksiyonları
def verileri_yukle(tablo_adi):
    conn = sqlite3.connect("finans.db")
    df = pd.read_sql_query(f"SELECT * FROM {tablo_adi}", conn)
    conn.close()
    return df

varliklar_df = verileri_yukle("varliklar")
islemler_df = verileri_yukle("islemler")

# --- HESAPLAMALAR VE KPI'LAR ---
# Canlı kurlar sözlüğüne TRY = 1.0 ekleyelim ki TL varlıklar kendisiyle çarpılsın
kurlar_genisletilmis = kurlar.copy()
kurlar_genisletilmis["TRY"] = 1.0

# Her varlığın canlı kurla TL değerini hesaplayalım
# 'tur' sütunundaki değerleri (TRY, USD, EUR) genişletilmiş kurlar sözlüğüyle eşleştiriyoruz
varliklar_df["Kur"] = varliklar_df["tur"].map(kurlar_genisletilmis).fillna(1.0)
varliklar_df["Toplam_TL"] = varliklar_df["miktar"] * varliklar_df["Kur"]
toplam_varlik_tl = varliklar_df["Toplam_TL"].sum()

# Üst Bilgi Kartları (Metrics)
col1, col2, col3 = st.columns(3)
with col1:
    st.metric(label="💰 Toplam Varlık (TL Karşılığı)", value=f"{toplam_varlik_tl:,.2f} TL")
with col2:
    topham_gelir = islemler_df[islemler_df["tip"] == "Gelir"]["tutar"].sum() if not islemler_df.empty else 0.0
    st.metric(label="📈 Toplam Aylık Gelir", value=f"{topham_gelir:,.2f} TL", delta="+= Satışlar")
with col3:
    toplam_gider = islemler_df[islemler_df["tip"] == "Gider"]["tutar"].sum() if not islemler_df.empty else 0.0
    st.metric(label="📉 Toplam Aylık Gider", value=f"{toplam_gider:,.2f} TL", delta="- İşletme Maliyeti", delta_color="inverse")

st.write("---")

# --- GRAFİKLER VE LİSTELER ---
sol_col, sag_col = st.columns(2)

with sol_col:
    st.subheader("📊 Kasa ve Hesap Dağılımı (TL)")
    if not varliklar_df.empty and toplam_varlik_tl > 0:
        # Streamlit'in kendi bar chart'ını kullanalım
        st.bar_chart(data=varliklar_df, x="varlik_adi", y="Toplam_TL", color="#1f77b4")
    else:
        st.info("Grafik gösterilecek aktif bir varlık bulunmuyor.")

with sag_col:
    st.subheader("📝 Yeni İşlem (Gelir/Gider) Ekle")
    with st.form("islem_formu", clear_on_submit=True):
        tip = st.selectbox("İşlem Tipi", ["Gelir", "Gider"])
        kategori = st.text_input("Kategori / Açıklama (Örn: Ofis Kirası, Sunucu Gideri)")
        tutar = st.number_input("Tutar", min_value=0.0, step=100.0)
        para_birimi = st.selectbox("Para Birimi", ["TRY", "USD", "EUR"])
        tarih = st.date_input("İşlem Tarihi")
        submit = st.form_submit_button("Sisteme İşle")
        
        if submit and kategori:
            conn = sqlite3.connect("finans.db")
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO islemler (tip, kategori, tutar, para_birimi, tarih)
                VALUES (?, ?, ?, ?, ?)
            """, (tip, kategori, tutar, para_birimi, str(tarih)))
            conn.commit()
            conn.close()
            st.success("İşlem başarıyla kaydedildi! Sayfayı yenileyebilirsiniz.")
            st.rerun()

# Alt Kısım: Son İşlemler Tablosu
st.subheader("📋 Son Finansal İşlemler Geçmişi")
st.dataframe(islemler_df.sort_index(ascending=False), use_container_width=True)

# --- VERİ SİLME BÖLÜMÜ ---
st.write("---")
st.subheader("🗑️ Hatalı İşlem Silme Paneli")

if not islemler_df.empty:
    silinecek_id = st.selectbox(
        "Silmek istediğiniz işlemin ID numarasını seçin:", 
        options=islemler_df["id"].values
    )
    
    islem_detay = islemler_df[islemler_df["id"] == silinecek_id].iloc[0]
    st.warning(f"Seçilen İşlem: {islem_detay['tarih']} tarihindeki {islem_detay['kategori']} ({islem_detay['tutar']} {islem_detay['para_birimi']}) silinecektir.")
    
    if st.button("❌ Seçilen İşlemi Veritabanından Sil", type="primary"):
        conn = sqlite3.connect("finans.db")
        cursor = conn.cursor()
        cursor.execute("DELETE FROM islemler WHERE id = ?", (int(silinecek_id),))
        conn.commit()
        conn.close()
        
        st.success(f"ID {silinecek_id} olan işlem başarıyla silindi!")
        st.rerun()
else:
    st.info("Sistemde silinecek herhangi bir işlem geçmişi bulunamadı.")

# --- FOOTER (KİŞİSEL BİLGİLER VE İLETİŞİM) ---
st.write("---")
st.markdown(
    """
    <style>
    .footer {
        text-align: center;
        color: #777777;
        padding: 10px;
        line-height: 1.6;
    }
    .footer a {
        color: #ff4b4b;
        text-decoration: none;
    }
    .footer a:hover {
        text-decoration: underline;
    }
    </style>
    <div class="footer">
        <p><b>Geliştirici:</b> Burak Sönmez</p>
        <p>🎓 ESOGÜ - Siyaset Bilimi ve Kamu Yönetimi &nbsp;|&nbsp; 🎓 AÖF - Yönetim Bilişim Sistemleri</p>
        <p>📩 <a href="mailto:sonmezburak2007@gmail.com">sonmezburak2007@gmail.com</a> &nbsp;|&nbsp; 💼 <a href="https://www.linkedin.com/in/buraks%C3%B6nmez" target="_blank">LinkedIn Profilim</a></p>
    </div>
    """,
    unsafe_allow_html=True
)