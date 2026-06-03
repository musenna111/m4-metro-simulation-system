"""
app.py
------
Raylı Sistem Yolcu Yoğunluğu Analizi ve Simülasyonu
M4 Kadıköy – Kartal · Metro Operasyon Kontrol Merkezi

Çalıştırma:
    streamlit run app.py
"""

import os
import sys
import base64

import numpy as np
import pandas as pd
import streamlit as st
import plotly.graph_objects as go

sys.path.insert(0, os.path.dirname(__file__))

ASSETS = os.path.join(os.path.dirname(__file__), "assets")

# ── Sayfa ayarları ────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="M4 Metro Operasyon Merkezi",
    page_icon="assets/metro2.png" if os.path.exists("assets/metro2.png") else None,
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── CSS ───────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
  :root {
    --bg:        #020817;
    --card:      #0F172A;
    --border:    #1E293B;
    --blue:      #38BDF8;
    --orange:    #F97316;
    --text:      #E2E8F0;
    --muted:     #CBD5E1;
    --success:   #22C55E;
    --danger:    #EF4444;
  }

  .stApp                             { background-color: var(--bg); }
  section[data-testid="stSidebar"]   { background-color: #0A1020; border-right: 1px solid var(--border); }

  h1,h2,h3,h4      { color: var(--text) !important; letter-spacing: -0.3px; }
  p, li, span      { color: var(--muted); }
  label            { color: var(--muted) !important; }
  .stMarkdown p    { color: var(--muted); }

  div[data-testid="metric-container"] {
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 14px 18px;
  }
  div[data-testid="metric-container"] label {
    color: var(--muted) !important;
    font-size: 0.75rem !important;
    text-transform: uppercase;
    letter-spacing: 0.5px;
  }
  div[data-testid="metric-container"] [data-testid="metric-value"] {
    color: var(--blue) !important;
    font-size: 1.55rem !important;
    font-weight: 700;
  }

  hr { border-color: var(--border); margin: 1rem 0; }

  .stButton > button {
    background: linear-gradient(135deg, #1E3A5F, #1D4ED8) !important;
    color: #FFFFFF !important;
    border: 1px solid #2563EB !important;
    border-radius: 8px;
    font-weight: 600;
    letter-spacing: 0.3px;
    transition: all .2s;
  }
  .stButton > button:hover {
    background: linear-gradient(135deg, #1D4ED8, #2563EB) !important;
    box-shadow: 0 0 18px rgba(37,99,235,0.4);
  }

  .stDownloadButton > button {
    background: linear-gradient(135deg, #1E3A5F, #1D4ED8) !important;
    color: #FFFFFF !important;
    border: 1px solid #2563EB !important;
    border-radius: 8px !important;
    font-weight: 600 !important;
    transition: all .2s !important;
  }
  .stDownloadButton > button:hover {
    box-shadow: 0 0 20px rgba(37,99,235,0.4) !important;
  }

  .stAlert { border-radius: 10px; }
  div[data-testid="stInfoMessage"]    { background: rgba(14,165,233,0.12) !important; border-left: 3px solid #0EA5E9 !important; }
  div[data-testid="stSuccessMessage"] { background: rgba(34,197,94,0.12)  !important; border-left: 3px solid #22C55E !important; }
  div[data-testid="stWarningMessage"] { background: rgba(249,115,22,0.12) !important; border-left: 3px solid #F97316 !important; }

  .stSelectbox [data-baseweb="select"] > div {
    background: var(--card) !important;
    border: 1px solid var(--border) !important;
    color: var(--text) !important;
  }

  .stTabs [data-baseweb="tab-list"]  { background: var(--card); border-radius: 10px; border: 1px solid var(--border); }
  .stTabs [data-baseweb="tab"]       { color: var(--muted); }
  .stTabs [aria-selected="true"]     { color: var(--blue) !important; border-bottom: 2px solid var(--blue) !important; }

  .streamlit-expanderHeader  { background: var(--card) !important; color: var(--text) !important; border-radius: 8px; }
  .streamlit-expanderContent { background: var(--card) !important; border: 1px solid var(--border); }

  .stDataFrame { background: var(--card) !important; border-radius: 10px; overflow: hidden; }

  .sidebar-logo { font-size: 1.05rem; font-weight: 700; color: var(--blue); letter-spacing: 0.3px; }
  .sidebar-sub  { font-size: 0.72rem; color: var(--muted); }

  .info-card {
    background: linear-gradient(135deg, #0F172A, #0D1B2E);
    border: 1px solid #1E3A5F;
    border-left: 3px solid #38BDF8;
    border-radius: 10px;
    padding: 14px 18px;
    margin: 8px 0;
    box-shadow: 0 0 12px rgba(56,189,248,0.07);
  }
  .info-card p { color: #CBD5E1; font-size: 0.87rem; margin: 0; line-height: 1.6; }

  .stat-card {
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 16px 20px;
    text-align: center;
  }
  .stat-card .label { font-size: 0.72rem; color: var(--muted); text-transform: uppercase; letter-spacing: 0.8px; }
  .stat-card .value { font-size: 1.6rem; font-weight: 700; color: var(--blue); }

  .priority-table { width: 100%; border-collapse: separate; border-spacing: 0 6px; }
  .priority-table th { color: var(--muted); font-size: 0.72rem; text-transform: uppercase; padding: 6px 12px; }
  .priority-table td { background: var(--card); border: 1px solid var(--border); padding: 10px 14px; color: var(--text); font-size: 0.9rem; }
  .priority-table td:first-child { border-radius: 8px 0 0 8px; }
  .priority-table td:last-child  { border-radius: 0 8px 8px 0; }
  .badge-oncelikli { background: rgba(249,115,22,0.15); color: #F97316; padding: 2px 10px; border-radius: 20px; font-size: 0.78rem; font-weight: 600; }
  .badge-normal    { background: rgba(56,189,248,0.12); color: #38BDF8; padding: 2px 10px; border-radius: 20px; font-size: 0.78rem; font-weight: 600; }

  .metro-line {
    display: flex;
    align-items: center;
    justify-content: center;
    flex-wrap: wrap;
    gap: 0;
    padding: 20px 10px;
  }
  .metro-node {
    display: flex;
    flex-direction: column;
    align-items: center;
    position: relative;
    min-width: 100px;
  }
  .metro-dot {
    width: 14px; height: 14px;
    background: #38BDF8;
    border-radius: 50%;
    border: 2px solid #7DD3FC;
    box-shadow: 0 0 8px #38BDF8;
    z-index: 2;
  }
  .metro-dot.hot {
    background: #F97316;
    border-color: #FED7AA;
    box-shadow: 0 0 10px #F97316;
  }
  .metro-name { font-size: 0.68rem; color: #94A3B8; margin-top: 6px; text-align: center; max-width: 90px; }
  .metro-line-seg {
    width: 50px; height: 3px;
    background: linear-gradient(90deg, #1E3A5F, #38BDF8, #1E3A5F);
    align-self: flex-start;
    margin-top: 5px;
  }
</style>
""", unsafe_allow_html=True)


# ── Yardımcı ─────────────────────────────────────────────────────────────────
def img_base64(path: str) -> str:
    if os.path.exists(path):
        with open(path, "rb") as f:
            return base64.b64encode(f.read()).decode()
    return ""


@st.cache_data(show_spinner="Veri yükleniyor...")
def get_data():
    from src.data_loader import load_m4_data, build_simulation_input
    df     = load_m4_data()
    sim_in = build_simulation_input(df)
    return df, sim_in


@st.cache_data(show_spinner="Simülasyon çalıştırılıyor...")
def get_sim_result(
    sefer_araligi_dk, tren_sayisi, yogunluk_carpan,
    ariza_gecikme, ariza_istasyon, alt_rota_orani, nezaket_orani
):
    from src.simulation import run_simulation, compute_sim_metrics
    _, sim_in = get_data()
    sim_df   = run_simulation(
        sim_input        = sim_in,
        sefer_araligi_dk = sefer_araligi_dk,
        tren_sayisi      = tren_sayisi,
        yogunluk_carpan  = yogunluk_carpan,
        ariza_gecikme    = ariza_gecikme,
        ariza_istasyon   = ariza_istasyon,
        alt_rota_orani   = alt_rota_orani,
        nezaket_orani    = nezaket_orani,
    )
    metrics = compute_sim_metrics(sim_df)
    return sim_df, metrics


# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown('<div class="sidebar-logo">M4 Metro Analiz Sistemi</div>', unsafe_allow_html=True)
    st.markdown('<div class="sidebar-sub">Operasyon Kontrol Merkezi</div>', unsafe_allow_html=True)
    st.divider()

    sayfa = st.radio(
        "Navigasyon",
        options=[
            "Ana Sayfa",
            "Veri Analizi",
            "Saatlik Yogunluk",
            "Gun Bazli Analiz",
            "Mevsimsel Analiz",
            "Sefer Simulasyonu",
            "Ariza Senaryosu",
            "Istanbulkart / Nezaket",
            "Yogunluk Haritasi",
            "Sonuclar ve Rapor",
        ],
        label_visibility="collapsed",
    )

    st.divider()
    st.markdown('<div class="sidebar-sub">Veri: IBB Acik Veri Portali<br>Hat: M4 Kadiköy – Kartal<br>Yil: 2025</div>', unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════════════════════════════
# SAYFALAR
# ═══════════════════════════════════════════════════════════════════════════════

# ────────────────────────────────────────────────────────────────────────────────
# 1. ANA SAYFA
# ────────────────────────────────────────────────────────────────────────────────
if sayfa == "Ana Sayfa":

    hero_path = os.path.join(ASSETS, "metro2.png")
    if not os.path.exists(hero_path):
        hero_path = os.path.join(ASSETS, "metro-png.png")

    if os.path.exists(hero_path):
        b64 = img_base64(hero_path)
        st.markdown(f"""
        <div style="position:relative; border-radius:14px; overflow:hidden;
                    border:1px solid #1E293B; margin-bottom:24px;">
          <img src="data:image/png;base64,{b64}"
               style="width:100%; max-height:320px; object-fit:cover; display:block; opacity:0.85;" />
          <div style="position:absolute; bottom:0; left:0; right:0;
                      background:linear-gradient(transparent, #020817);
                      padding:30px 28px 22px;">
            <div style="font-size:0.72rem; color:#38BDF8; text-transform:uppercase;
                        letter-spacing:1.5px; margin-bottom:6px;">
              ISTANBUL · M4 HATTI · 2025
            </div>
            <div style="font-size:1.9rem; font-weight:800; color:#E2E8F0; line-height:1.2;">
              Raylı Sistem Yolcu Yoğunluğu<br>Analizi ve Simülasyonu
            </div>
            <div style="font-size:0.85rem; color:#94A3B8; margin-top:8px;">
              Gerçek Veri  ·  SimPy Simülasyonu  ·  Senaryo Analizi  ·  İstanbulkart Sistemi
            </div>
          </div>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown("""
        <div style="background:#0F172A; border:1px solid #1E293B; border-radius:14px;
                    padding:40px; text-align:center; margin-bottom:24px;">
          <div style="font-size:2rem; font-weight:800; color:#E2E8F0;">
            Raylı Sistem Yolcu Yoğunluğu Analizi
          </div>
          <div style="color:#94A3B8; margin-top:8px;">M4 Kadıköy – Kartal · İstanbul · 2025</div>
        </div>
        """, unsafe_allow_html=True)

    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown("""
        <div class="stat-card" style="text-align:left;">
          <div style="font-size:0.7rem; color:#38BDF8; text-transform:uppercase; letter-spacing:1px; margin-bottom:8px;">
            Proje Amacı
          </div>
          <div style="font-size:0.88rem; color:#CBD5E1; line-height:1.7;">
            M4 metro hattında <strong style="color:#E2E8F0;">gerçek yolcu verisi</strong> ile
            <strong style="color:#E2E8F0;">SimPy tabanlı ayrık olay simülasyonu</strong> birleştirilerek:<br><br>
            &bull; Yolcu yoğunluğu analizi<br>
            &bull; Arıza / sefer / mevsim senaryoları<br>
            &bull; İstanbulkart nezaket puanı sistemi
          </div>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown("""
        <div class="stat-card" style="text-align:left;">
          <div style="font-size:0.7rem; color:#38BDF8; text-transform:uppercase; letter-spacing:1px; margin-bottom:8px;">
            Kullanılan Teknolojiler
          </div>
          <div style="font-size:0.85rem; color:#CBD5E1; line-height:1.8;">
            <span style="color:#E2E8F0; font-weight:600;">Python</span>
            &nbsp;&mdash;&nbsp; Temel dil<br>
            <span style="color:#E2E8F0; font-weight:600;">Pandas / NumPy</span>
            &nbsp;&mdash;&nbsp; Veri analizi<br>
            <span style="color:#E2E8F0; font-weight:600;">SimPy</span>
            &nbsp;&mdash;&nbsp; Ayrık olay simülasyonu<br>
            <span style="color:#E2E8F0; font-weight:600;">Plotly</span>
            &nbsp;&mdash;&nbsp; İnteraktif grafikler<br>
            <span style="color:#E2E8F0; font-weight:600;">Streamlit</span>
            &nbsp;&mdash;&nbsp; Web arayüzü
          </div>
        </div>
        """, unsafe_allow_html=True)

    with col3:
        st.markdown("""
        <div class="stat-card" style="text-align:left;">
          <div style="font-size:0.7rem; color:#38BDF8; text-transform:uppercase; letter-spacing:1px; margin-bottom:8px;">
            Veri Seti
          </div>
          <div style="font-size:0.85rem; color:#CBD5E1; line-height:1.8;">
            <span style="color:#E2E8F0; font-weight:600;">Kaynak:</span> IBB Açık Veri Portalı<br>
            <span style="color:#E2E8F0; font-weight:600;">Hat:</span> M4 Kadıköy – Tavşantepe<br>
            <span style="color:#E2E8F0; font-weight:600;">İstasyon:</span> 7 seçili durak<br>
            <span style="color:#E2E8F0; font-weight:600;">Yaş Grubu:</span> 5 kategori<br>
            <span style="color:#E2E8F0; font-weight:600;">Dönem:</span> 2025, aylık granülarite
          </div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    st.markdown("""
    <div style="font-size:0.7rem; color:#38BDF8; text-transform:uppercase; letter-spacing:1.5px;
                margin-bottom:12px; margin-top:4px;">
      M4 Metro Simülasyon Sistemi — Teknik Parametreler
    </div>
    """, unsafe_allow_html=True)

    tc1, tc2, tc3, tc4 = st.columns(4)
    techcards = [
        ("Tren Yapısı", "4 Vagonlu Sistem"),
        ("Toplam Kapasite", "~1.100 Yolcu"),
        ("Oturan Kapasite", "~200 Yolcu"),
        ("Ayakta Kapasite", "~900 Yolcu"),
    ]
    for col, (lbl, val) in zip([tc1, tc2, tc3, tc4], techcards):
        col.markdown(f"""
        <div class="stat-card">
          <div class="label">{lbl}</div>
          <div class="value" style="font-size:1.15rem;">{val}</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    tc5, tc6, tc7, tc8 = st.columns(4)
    techcards2 = [
        ("Simülasyon Türü", "Gerçek Veri Destekli"),
        ("Motor", "SimPy DES"),
        ("Senaryo Sayısı", "8 Senaryo"),
        ("Veri Kaynağı", "IBB Açık Veri"),
    ]
    for col, (lbl, val) in zip([tc5, tc6, tc7, tc8], techcards2):
        col.markdown(f"""
        <div class="stat-card">
          <div class="label">{lbl}</div>
          <div class="value" style="font-size:1.15rem;">{val}</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    st.markdown("""
    <div style="font-size:0.7rem; color:#38BDF8; text-transform:uppercase;
                letter-spacing:1.5px; margin-bottom:4px;">
      Sistem Özeti — M4 Hat Güzergahı
    </div>
    """, unsafe_allow_html=True)

    ISTASYONLAR_HOT = ["Ayrılıkçeşme", "Kozyatağı"]
    ISTASYONLAR = [
        "Kadıköy (Doğu)", "Ayrılıkçeşme", "Ünalan",
        "Kozyatağı", "Bostancı (Doğu)", "Maltepe", "Kartal (Batı)"
    ]
    nodes_html = ""
    for i, ist in enumerate(ISTASYONLAR):
        dot_class = "metro-dot hot" if ist in ISTASYONLAR_HOT else "metro-dot"
        nodes_html += f'<div class="metro-node"><div class="{dot_class}"></div><div class="metro-name">{ist}</div></div>'
        if i < len(ISTASYONLAR) - 1:
            nodes_html += '<div class="metro-line-seg"></div>'

    st.markdown(f"""
    <div class="stat-card" style="padding:20px;">
      <div class="metro-line">{nodes_html}</div>
      <div style="font-size:0.72rem; color:#475569; text-align:center; margin-top:8px;">
        Turuncu: Yüksek yoğunluk istasyonları &nbsp;|&nbsp; Mavi: Normal istasyonlar
      </div>
    </div>
    """, unsafe_allow_html=True)

    try:
        df, _ = get_data()
        from src.analysis import compute_kpi
        from src.utils import format_number
        kpi = compute_kpi(df)
        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown("""
        <div style="font-size:0.7rem; color:#38BDF8; text-transform:uppercase;
                    letter-spacing:1.5px; margin-bottom:12px;">
          Veri Seti Özeti
        </div>
        """, unsafe_allow_html=True)
        k1, k2, k3, k4 = st.columns(4)
        k1.metric("Toplam Yolcu",      format_number(kpi["toplam_yolcu"]))
        k2.metric("Toplam Yolculuk",   format_number(kpi["toplam_yolculuk"]))
        k3.metric("Öncelikli Yolcu",   format_number(kpi["oncelikli_yolcu"]))
        k4.metric("En Yoğun İstasyon", kpi["en_yogun_istasyon"])
    except Exception as e:
        st.warning(f"Veri yüklenemedi: {e}")


# ────────────────────────────────────────────────────────────────────────────────
# 2. VERİ ANALİZİ
# ────────────────────────────────────────────────────────────────────────────────
elif sayfa == "Veri Analizi":
    st.markdown("## Veri Analizi")

    df, _ = get_data()
    from src.analysis import (
        station_summary, age_distribution, priority_summary, station_age_heatmap, compute_kpi
    )
    from src.visualization import plot_station_bar, plot_age_pie, plot_station_age_heatmap
    from src.utils import format_number

    with st.expander("Filtreleme Seçenekleri", expanded=False):
        secili_aylar = st.multiselect(
            "Ay Filtresi",
            options=sorted(df["transaction_month"].unique()),
            default=sorted(df["transaction_month"].unique()),
        )
        secili_yas = st.multiselect(
            "Yaş Grubu Filtresi",
            options=sorted(df["age"].unique()),
            default=sorted(df["age"].unique()),
        )

    df_f = df[df["transaction_month"].isin(secili_aylar) & df["age"].isin(secili_yas)]

    kpi = compute_kpi(df_f)
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Toplam Yolcu",    format_number(kpi["toplam_yolcu"]))
    k2.metric("Toplam Yolculuk", format_number(kpi["toplam_yolculuk"]))
    k3.metric("Öncelikli Yolcu", format_number(kpi["oncelikli_yolcu"]))
    k4.metric("Normal Yolcu",    format_number(kpi["normal_yolcu"]))

    st.divider()

    st.markdown("""
    <div class="info-card">
      <p><strong style="color:#38BDF8;">Ölçekleme Bilgisi:</strong> Gerçek yolcu verisi simülasyonda 1/10.000 oranında ölçeklenir. Böylece milyonluk veri, 4 vagonlu M4 tren kapasitesiyle karşılaştırılabilir ayrık olay simülasyonu girdisine dönüşür.</p>
    </div>
    <div class="info-card">
      <p><strong style="color:#38BDF8;">Kapasite Referansı:</strong> Her tren 1.100 yolcu kapasiteyle modellenir: 200 oturan ve 900 ayakta yolcu. Sefer, arıza ve nezaket senaryolarındaki tüm sonuçlar bu kapasiteye göre hesaplanır.</p>
    </div>
    """, unsafe_allow_html=True)

    c1, c2 = st.columns(2)
    with c1:
        st.plotly_chart(plot_station_bar(station_summary(df_f)),  use_container_width=True, key="va_station_bar")
    with c2:
        st.plotly_chart(plot_age_pie(age_distribution(df_f)),      use_container_width=True, key="va_age_pie")

    st.markdown("### Öncelikli vs Normal Yolcu Dağılımı")
    pr = priority_summary(df_f)
    rows_html = ""
    for _, row in pr.iterrows():
        badge = "badge-oncelikli" if row["priority_type"] == "öncelikli" else "badge-normal"
        label = "Öncelikli" if row["priority_type"] == "öncelikli" else "Normal"
        rows_html += f"""
        <tr>
          <td><span class="{badge}">{label}</span></td>
          <td style="text-align:right;">{format_number(row['yolcu_sayisi'])}</td>
          <td style="text-align:right;">%{row['oran']:.1f}</td>
        </tr>"""

    st.markdown(f"""
    <table class="priority-table">
      <thead>
        <tr>
          <th>Yolcu Tipi</th>
          <th style="text-align:right;">Yolcu Sayısı</th>
          <th style="text-align:right;">Oran</th>
        </tr>
      </thead>
      <tbody>{rows_html}</tbody>
    </table>
    """, unsafe_allow_html=True)


# ────────────────────────────────────────────────────────────────────────────────
# 3. SAATLİK YOĞUNLUK
# ────────────────────────────────────────────────────────────────────────────────
elif sayfa == "Saatlik Yogunluk":
    st.markdown("## Saatlik Yoğunluk Profili")

    from src.analysis import hourly_profile_df, DAY_MULTIPLIERS, SEASON_MULTIPLIERS
    from src.visualization import plot_hourly_profile

    col1, col2 = st.columns(2)
    with col1:
        secili_gun    = st.selectbox("Gün Seçin", list(DAY_MULTIPLIERS.keys()))
    with col2:
        secili_mevsim = st.selectbox("Mevsim Seçin", list(SEASON_MULTIPLIERS.keys()))

    hourly_df = hourly_profile_df(secili_gun, secili_mevsim)
    st.plotly_chart(plot_hourly_profile(hourly_df), use_container_width=True, key="sh_hourly")

    pik_saat = int(hourly_df.loc[hourly_df["yogunluk"].idxmax(), "saat"])
    max_yog  = float(hourly_df["yogunluk"].max())
    gun_carp = DAY_MULTIPLIERS[secili_gun]
    mev_carp = SEASON_MULTIPLIERS[secili_mevsim]

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Pik Saat",       f"{pik_saat:02d}:00")
    m2.metric("Maks. Yoğunluk", f"{max_yog:.2f}x")
    m3.metric("Gün Çarpanı",    f"{gun_carp:.2f}x")
    m4.metric("Mevsim Çarpanı", f"{mev_carp:.2f}x")

    # Açıklayıcı bilgi kutuları
    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown(f"""
        <div class="info-card">
          <p><strong style="color:#38BDF8;">Maks. Yoğunluk ({max_yog:.2f}x)</strong><br>
          Temel yolcu sayısının kaç katına ulaşıldığını gösterir.
          1.0x referans seviyedir; 1.6x demek pik saatte %60 daha fazla yolcu anlamına gelir.</p>
        </div>
        """, unsafe_allow_html=True)
    with c2:
        st.markdown(f"""
        <div class="info-card">
          <p><strong style="color:#38BDF8;">Gün Çarpanı ({gun_carp:.2f}x)</strong><br>
          Seçilen günün ortalamaya oranı. Cuma (1.60x) en yoğun gündür;
          Pazar (0.50x) en sakin. Hafta sonu profili gece geç saatlere kayar.</p>
        </div>
        """, unsafe_allow_html=True)
    with c3:
        st.markdown(f"""
        <div class="info-card">
          <p><strong style="color:#38BDF8;">Mevsim Çarpanı ({mev_carp:.2f}x)</strong><br>
          Yaz dönemi okul tatili etkisiyle yolcu sayısı %30 düşer (0.70x).
          Sonbahar en yoğun mevsimdir (1.05x); İlkbahar referans (1.00x).</p>
        </div>
        """, unsafe_allow_html=True)

    with st.expander("Saat Bazlı Detay"):
        tablo = hourly_df[["saat", "yogunluk"]].copy()
        tablo["Saat"]             = tablo["saat"].apply(lambda x: f"{x:02d}:00")
        tablo["Yoğunluk Çarpanı"] = tablo["yogunluk"].apply(lambda x: f"{x:.2f}x")
        st.markdown("""
        <style>
          .saatlik-table { width:100%; border-collapse:separate; border-spacing:0 4px; }
          .saatlik-table th { color:#94A3B8; font-size:0.72rem; text-transform:uppercase; padding:4px 12px; }
          .saatlik-table td { background:#0F172A; border:1px solid #1E293B; padding:8px 14px;
                              color:#E2E8F0; font-size:0.88rem; }
          .saatlik-table td:first-child { border-radius:6px 0 0 6px; }
          .saatlik-table td:last-child  { border-radius:0 6px 6px 0; color:#38BDF8; font-weight:600; }
        </style>
        """, unsafe_allow_html=True)
        rows = ""
        for _, r in tablo.iterrows():
            rows += f"<tr><td>{r['Saat']}</td><td>{r['Yoğunluk Çarpanı']}</td></tr>"
        st.markdown(f"""
        <table class="saatlik-table">
          <thead><tr><th>Saat</th><th>Yoğunluk Çarpanı</th></tr></thead>
          <tbody>{rows}</tbody>
        </table>
        """, unsafe_allow_html=True)


# ────────────────────────────────────────────────────────────────────────────────
# 4. GÜN BAZLI ANALİZ
# ────────────────────────────────────────────────────────────────────────────────
elif sayfa == "Gun Bazli Analiz":
    st.markdown("## Gün Bazlı Yoğunluk Karşılaştırması")

    from src.analysis import DAY_MULTIPLIERS, SEASON_MULTIPLIERS
    from src.visualization import plot_day_comparison

    secili_gunler = st.multiselect(
        "Karşılaştırılacak Günleri Seçin",
        options=list(DAY_MULTIPLIERS.keys()),
        default=["Pazartesi", "Cuma", "Pazar"],
    )
    secili_mevsim = st.selectbox("Mevsim", list(SEASON_MULTIPLIERS.keys()))

    if secili_gunler:
        st.plotly_chart(
            plot_day_comparison(secili_gunler, secili_mevsim),
            use_container_width=True, key="gun_day_compare"
        )

    st.markdown("### Gün Yoğunluk Çarpanları")

    gun_rows = ""
    for gun, carpan in DAY_MULTIPLIERS.items():
        seviye = "Çok Yoğun" if carpan >= 1.5 else ("Yoğun" if carpan >= 1.2 else ("Normal" if carpan >= 0.8 else "Düşük"))
        badge_color = "#EF4444" if carpan >= 1.5 else ("#F97316" if carpan >= 1.2 else ("#38BDF8" if carpan >= 0.8 else "#94A3B8"))
        gun_rows += f"""
        <tr>
          <td>{gun}</td>
          <td style="text-align:right;">{carpan:.2f}x</td>
          <td style="text-align:center;">
            <span style="background:rgba(0,0,0,0.3); color:{badge_color};
                         border:1px solid {badge_color}; padding:2px 10px;
                         border-radius:20px; font-size:0.76rem; font-weight:600;">
              {seviye}
            </span>
          </td>
        </tr>"""

    st.markdown(f"""
    <table class="priority-table">
      <thead><tr><th>Gün</th><th style="text-align:right;">Çarpan</th><th style="text-align:center;">Seviye</th></tr></thead>
      <tbody>{gun_rows}</tbody>
    </table>
    """, unsafe_allow_html=True)

    st.markdown("""
    <div class="info-card" style="margin-top:14px;">
      <p>Çarpan mantığı: Temel yolcu sayısı bu katsayıyla çarpılarak simülasyona girdi oluşturulur.
      Cuma akşamı (1.60x) en yoğun senaryodur. Hafta sonu günleri için farklı saatlik profil uygulanır —
      pik sabah yerine öğle saatlerine kayar.</p>
    </div>
    """, unsafe_allow_html=True)


# ────────────────────────────────────────────────────────────────────────────────
# 5. MEVSİMSEL ANALİZ
# ────────────────────────────────────────────────────────────────────────────────
elif sayfa == "Mevsimsel Analiz":
    st.markdown("## Mevsimsel Yolcu Analizi")

    df, _ = get_data()
    from src.analysis import seasonal_summary, monthly_trend, SEASON_MULTIPLIERS
    from src.visualization import plot_seasonal_bar, plot_monthly_line

    c1, c2 = st.columns(2)
    with c1:
        st.plotly_chart(plot_seasonal_bar(seasonal_summary(df)), use_container_width=True, key="mev_seasonal")
    with c2:
        st.plotly_chart(plot_monthly_line(monthly_trend(df)),    use_container_width=True, key="mev_monthly")

    # Mevsim kategorileri — 3 katmanlı
    st.markdown("### Mevsim Simülasyon Çarpanları")

    # Çarpanlara göre kategorilendirme eşikleri
    def mevsim_kategori(carpan):
        if carpan >= 1.02:
            return ("Yüksek Sezon", "#22C55E")
        elif carpan >= 0.85:
            return ("Orta Sezon", "#38BDF8")
        else:
            return ("Düşük Sezon", "#F97316")

    mev_rows = ""
    for mev, carpan in SEASON_MULTIPLIERS.items():
        kategori, renk = mevsim_kategori(carpan)
        mev_rows += f"""
        <tr>
          <td>{mev}</td>
          <td style="text-align:right;">{carpan:.2f}x</td>
          <td style="text-align:center;">
            <span style="background:rgba(0,0,0,0.3); color:{renk};
                         border:1px solid {renk}; padding:2px 10px;
                         border-radius:20px; font-size:0.76rem; font-weight:600;">
              {kategori}
            </span>
          </td>
        </tr>"""

    st.markdown(f"""
    <table class="priority-table">
      <thead><tr><th>Mevsim</th><th style="text-align:right;">Çarpan</th><th style="text-align:center;">Kategori</th></tr></thead>
      <tbody>{mev_rows}</tbody>
    </table>
    """, unsafe_allow_html=True)

    st.markdown("""
    <div class="info-card" style="margin-top:14px;">
      <p>Kategoriler: <strong style="color:#22C55E;">Yüksek Sezon</strong> (&ge;1.02x) — okul dönemi + iş
      yoğunluğunun birleşimi; <strong style="color:#38BDF8;">Orta Sezon</strong> (0.85x–1.02x) — referans
      düzeyine yakın; <strong style="color:#F97316;">Düşük Sezon</strong> (&lt;0.85x) — yaz tatili etkisiyle
      yolcu sayısı belirgin düşüş. Yaz (0.70x) ve Sonbahar (1.05x) arasındaki fark ~%50'dir.</p>
    </div>
    """, unsafe_allow_html=True)


# ────────────────────────────────────────────────────────────────────────────────
# 6. SEFER ARALIĞI SİMÜLASYONU
# ────────────────────────────────────────────────────────────────────────────────
elif sayfa == "Sefer Simulasyonu":
    st.markdown("## Sefer Aralığı Simülasyonu")

    col1, col2, col3 = st.columns(3)
    with col1:
        sefer_araligi = st.select_slider("Sefer Aralığı (dk)", options=[3, 5, 7, 10], value=5)
        tren_sayisi   = st.slider("Tren Sayısı", 5, 25, 12)
    with col2:
        yogunluk_mult = st.slider("Yoğunluk Çarpanı", 0.5, 2.0, 1.0, 0.1)
        nezaket       = st.slider("Nezaket Oranı", 0.0, 1.0, 0.5, 0.05)
    with col3:
        st.markdown(f"""
        <div class="stat-card" style="text-align:left; margin-top:4px;">
          <div class="label" style="margin-bottom:10px;">Seçilen Parametreler</div>
          <div style="font-size:0.88rem; color:#CBD5E1; line-height:2;">
            Sefer Aralığı &nbsp;<span style="color:#38BDF8; font-weight:700;">{sefer_araligi} dk</span><br>
            Tren Sayısı &nbsp;&nbsp;<span style="color:#38BDF8; font-weight:700;">{tren_sayisi}</span><br>
            Yoğunluk &nbsp;&nbsp;&nbsp;&nbsp;<span style="color:#38BDF8; font-weight:700;">{yogunluk_mult:.1f}x</span><br>
            Nezaket &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;<span style="color:#38BDF8; font-weight:700;">%{int(nezaket*100)}</span>
          </div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    if st.button("Simülasyonu Başlat", use_container_width=True):
        from src.visualization import plot_sim_doluluk, plot_sim_bekleme, plot_sim_binemeyen
        from src.utils import format_number

        with st.spinner("SimPy simülasyonu çalıştırılıyor..."):
            sim_df, metrics = get_sim_result(
                sefer_araligi_dk = sefer_araligi,
                tren_sayisi      = tren_sayisi,
                yogunluk_carpan  = yogunluk_mult,
                ariza_gecikme    = 0,
                ariza_istasyon   = "",
                alt_rota_orani   = 0.0,
                nezaket_orani    = nezaket,
            )

        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Toplam Binen",  format_number(metrics.get("toplam_binen", 0)))
        m2.metric("Maks. Doluluk", f"%{metrics.get('maks_doluluk_pct', 0):.1f}")
        m3.metric("Ort. Bekleme",  f"{metrics.get('ort_bekleme_dk', 0):.1f} dk")
        m4.metric("Biniş Oranı",   f"%{metrics.get('binis_orani_pct', 0):.1f}")

        st.markdown(f"""
        <div class="info-card">
          <p><strong style="color:#38BDF8;">Hesaplama Mantığı:</strong> Sefer aralığı kısaldıkça tren başına biriken yolcu azalır. Tren sayısı ve nezaket oranı arttıkça biniş akışı rahatlar; yoğunluk çarpanı arttıkça doluluk ve bekleme baskısı yükselir.</p>
        </div>
        <div class="info-card">
          <p><strong style="color:#38BDF8;">Kapasite:</strong> Sonuçlar 1.100 yolcu/tren kapasitesine göre üretilir. Maksimum doluluk, bekleme ve binemeyen yolcu grafikleri aynı simülasyon çıktısından hesaplanır.</p>
        </div>
        """, unsafe_allow_html=True)

        st.divider()
        c1, c2 = st.columns(2)
        with c1:
            st.plotly_chart(plot_sim_doluluk(sim_df),   use_container_width=True, key="sf_doluluk")
        with c2:
            st.plotly_chart(plot_sim_bekleme(sim_df),   use_container_width=True, key="sf_bekleme")
        st.plotly_chart(plot_sim_binemeyen(sim_df),     use_container_width=True, key="sf_binemeyen")

        with st.expander("Ham Simülasyon Verisi"):
            st.dataframe(sim_df, use_container_width=True)


# ────────────────────────────────────────────────────────────────────────────────
# 7. ARIZA SENARYOSU
# ────────────────────────────────────────────────────────────────────────────────
elif sayfa == "Ariza Senaryosu":
    st.markdown("## Arıza Senaryosu")

    st.markdown("""
    <div class="info-card">
      <p>Arıza senaryosunda bekleme süresi kademeli artar: yoğunluk çarpanı 1.20x'e kadar orta etki
      (ort. bekleme 8–15 dk), 1.50x'e kadar ciddi baskı (15–25 dk), 2.00x kriz senaryosu (&le;45 dk).
      Bekleme süresi gerçekçi bir tavanla sınırlıdır.</p>
    </div>
    """, unsafe_allow_html=True)

    from src.data_loader import SECILEN_ISTASYONLAR

    c1, c2, c3 = st.columns(3)
    with c1:
        ariza_istasyon = st.selectbox("Arıza İstasyonu", SECILEN_ISTASYONLAR, index=3)
    with c2:
        ariza_sure = st.select_slider("Arıza Süresi (dk)", options=[5, 10, 20, 30], value=10)
    with c3:
        sefer_a   = st.select_slider("Sefer Aralığı (dk)", options=[3, 5, 7, 10], value=5)
        yog_mult  = st.slider("Yoğunluk Çarpanı", 0.5, 2.0, 1.2, 0.1)

    # Kademeli etki açıklaması
    etki_label = "Normal etki" if yog_mult < 1.2 else (
        "Orta etki" if yog_mult < 1.5 else (
        "Ciddi baskı" if yog_mult < 2.0 else "Kriz senaryosu"))
    st.markdown(f"""
    <div class="info-card">
      <p>Seçilen yoğunluk çarpanı <strong style="color:#38BDF8;">{yog_mult:.1f}x</strong> —
      <strong style="color:#F97316;">{etki_label}</strong>. Arıza süresi: {ariza_sure} dk.</p>
    </div>
    """, unsafe_allow_html=True)

    if st.button("Arıza Simülasyonunu Başlat", use_container_width=True):
        from src.visualization import plot_sim_doluluk, plot_sim_bekleme, plot_sim_binemeyen
        from src.utils import format_number

        with st.spinner("Arıza senaryosu simüle ediliyor..."):
            sim_df, metrics = get_sim_result(
                sefer_araligi_dk = sefer_a,
                tren_sayisi      = 12,
                yogunluk_carpan  = yog_mult,
                ariza_gecikme    = ariza_sure,
                ariza_istasyon   = ariza_istasyon,
                alt_rota_orani   = 0.0,
                nezaket_orani    = 0.5,
            )

        st.warning(f"{ariza_istasyon} istasyonunda {ariza_sure} dakika arıza simüle edildi.")

        m1, m2, m3 = st.columns(3)
        m1.metric("Maks. Doluluk",   f"%{metrics.get('maks_doluluk_pct', 0):.1f}")
        m2.metric("Ort. Bekleme",    f"{metrics.get('ort_bekleme_dk', 0):.1f} dk")
        m3.metric("Biniş Oranı",     f"%{metrics.get('binis_orani_pct', 0):.1f}")

        st.markdown("""
        <div class="info-card">
          <p><strong style="color:#38BDF8;">Doluluk Grafiği:</strong> Arıza süresince tren gelişleri geciktiği için bazı istasyonlarda kapasite kullanımı yükselir.</p>
        </div>
        <div class="info-card">
          <p><strong style="color:#38BDF8;">Bekleme Grafiği:</strong> Arıza yapılan istasyon ve sonrasındaki istasyonlarda bekleme süresi kademeli olarak artar; sonuçlar 45 dakika tavanıyla sınırlandırılır.</p>
        </div>
        """, unsafe_allow_html=True)

        c1, c2 = st.columns(2)
        with c1:
            st.plotly_chart(plot_sim_doluluk(sim_df),  use_container_width=True, key="ar_doluluk")
        with c2:
            st.plotly_chart(plot_sim_bekleme(sim_df),  use_container_width=True, key="ar_bekleme")

        ariza_data = sim_df[sim_df["istasyon"] == ariza_istasyon][
            ["tren_no", "zaman", "toplam_yolcu", "doluluk_orani",
             "bekleme_suresi", "ariza_gecikme", "binemeyen_oncelikli", "binemeyen_normal"]
        ]
        if not ariza_data.empty:
            st.markdown(f"### {ariza_istasyon} — Arıza Etkisi Detayı")
            st.dataframe(ariza_data, use_container_width=True)


# ────────────────────────────────────────────────────────────────────────────────
# 9. İSTANBULKART / NEZAKET
# ────────────────────────────────────────────────────────────────────────────────
elif sayfa == "Istanbulkart / Nezaket":
    st.markdown("## İstanbulkart Nezaket Puanı Sistemi")

    nez_path = os.path.join(ASSETS, "nezaket_puani.png")
    col_img, col_info = st.columns([2, 2])   # 2 katı genişletilmiş görsel

    with col_img:
        if os.path.exists(nez_path):
            b64 = img_base64(nez_path)
            st.markdown(f"""
            <div style="background:#0F172A; border:1px solid #1E293B; border-radius:12px;
                        padding:12px; text-align:center;">
              <img src="data:image/png;base64,{b64}"
                   style="width:100%; border-radius:8px;" />
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown("""
            <div class="stat-card" style="padding:32px; text-align:center;">
              <div style="font-size:2.5rem;">
              </div>
              <div style="color:#38BDF8; font-size:1.1rem; font-weight:700; margin-top:8px;">Nezaket Puanı Sistemi</div>
              <div style="color:#CBD5E1; font-size:0.85rem; margin-top:6px;">İstanbulkart entegrasyonu</div>
            </div>
            """, unsafe_allow_html=True)

    with col_info:
        st.markdown("""
        <div class="stat-card" style="text-align:left;">
          <div style="font-size:0.7rem; color:#38BDF8; text-transform:uppercase;
                      letter-spacing:1px; margin-bottom:10px;">Sistem Nasıl Çalışır?</div>
          <div style="font-size:0.87rem; color:#CBD5E1; line-height:1.9;">
            Öncelikli yolculara (<strong style="color:#E2E8F0;">yaşlı, engelli, hamile, çocuklu</strong>)
            yer veren yolcular İstanbulkart puanı kazanır.<br><br>
            <span style="color:#38BDF8; font-weight:600;">Yer vermek:</span>
            &nbsp;+5 puan<br>
            <span style="color:#38BDF8; font-weight:600;">Aylık maksimum:</span>
            &nbsp;100 puan<br>
            <span style="color:#38BDF8; font-weight:600;">Ay sonu:</span>
            &nbsp;Kullanılmayan puanlar sıfırlanır
          </div>
        </div>
        """, unsafe_allow_html=True)

    # Ödül tablosu
    st.markdown("### Ödül Eşikleri")
    st.markdown("""
    <table class="priority-table">
      <thead><tr><th>Eşik (Puan)</th><th>Ödül</th></tr></thead>
      <tbody>
        <tr><td>+5 puan</td><td>Yer Verme (kazanılan)</td></tr>
        <tr><td>5 puan toplam</td><td><span class="badge-normal">%20 Aktarma İndirimi</span></td></tr>
        <tr><td>10 puan toplam</td><td><span style="background:rgba(249,115,22,0.15); color:#F97316;
            padding:2px 10px; border-radius:20px; font-size:0.78rem; font-weight:600;">
            %50 Aktarma İndirimi</span></td></tr>
        <tr><td>20 puan toplam</td><td><span style="background:rgba(34,197,94,0.15); color:#22C55E;
            padding:2px 10px; border-radius:20px; font-size:0.78rem; font-weight:600;">
            Ücretsiz Geçiş</span></td></tr>
      </tbody>
    </table>
    """, unsafe_allow_html=True)

    st.divider()

    c1, c2 = st.columns(2)
    with c1:
        nezaket_oran = st.slider("Yer Verme Oranı (Nezaket)", 0.0, 1.0, 0.5, 0.05)
        yog_mult     = st.slider("Yoğunluk Çarpanı", 0.5, 2.0, 1.3, 0.1)
    with c2:
        sefer_a      = st.select_slider("Sefer Aralığı (dk)", options=[3, 5, 7, 10], value=5)

        sefer_yorum = {3: "3 dk — daha rahat, düşük doluluk",
                       5: "5 dk — normal işletme",
                       7: "7 dk — yoğun, öncelikli ayakta riski artar",
                       10: "10 dk — kalabalık, nezaket baskısı yüksek"}
        st.markdown(f"""
        <div class="info-card">
          <p>{sefer_yorum.get(sefer_a, "")}</p>
        </div>
        """, unsafe_allow_html=True)

    if st.button("Nezaket Sistemini Simüle Et", use_container_width=True):
        from src.utils import format_number

        with st.spinner("Nezaket senaryosu çalıştırılıyor..."):
            sim_df, metrics = get_sim_result(
                sefer_araligi_dk=sefer_a, tren_sayisi=12, yogunluk_carpan=yog_mult,
                ariza_gecikme=0, ariza_istasyon="", alt_rota_orani=0.0,
                nezaket_orani=nezaket_oran,
            )

        puan = metrics.get("aylik_puan", 0)
        ucretsiz = metrics.get("ucretsiz_adet", 0)

        if puan >= 20:
            mesaj = f"Simülasyon sonucunda {ucretsiz} ücretsiz geçiş hakkı oluştu."
            st.success(mesaj)
        elif puan >= 10:
            st.info("Simülasyon sonucunda %50 aktarma indirimi seviyesine ulaşıldı.")
        elif puan >= 5:
            st.info("Simülasyon sonucunda %20 aktarma indirimi seviyesine ulaşıldı.")
        else:
            st.info(f"Bir sonraki ödül için {5 - puan} puan daha gerekiyor.")

        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Aylık Puan",       puan)
        m2.metric("Yer Verme",        format_number(metrics.get("toplam_yer_verme", 0)))
        m3.metric("%20 İndirim Adet", metrics.get("indirim20_adet", 0))
        m4.metric("Ücretsiz Geçiş",   metrics.get("ucretsiz_adet", 0))

        st.divider()
        m5, m6, m7 = st.columns(3)
        m5.metric("%20 İndirim Maliyet", f"TL {metrics.get('maliyet20_tl', 0):.2f}")
        m6.metric("%50 İndirim Maliyet", f"TL {metrics.get('maliyet50_tl', 0):.2f}")
        m7.metric("Ücretsiz Geçiş TL",   f"TL {metrics.get('maliyet_fr_tl', 0):.2f}")

        from src.visualization import plot_sim_yer_verme
        st.plotly_chart(plot_sim_yer_verme(sim_df), use_container_width=True, key="nez_yer_verme")

        st.markdown("### İstasyon Bazlı Öncelikli Yolcu Oturma Durumu")
        onc_df = sim_df.groupby("istasyon", as_index=False).agg(
            oturan_oncelikli=("oturan_oncelikli", "mean"),
            ayakta_oncelikli=("ayakta_oncelikli", "mean"),
        )
        onc_df["oturma_orani_pct"] = (
            onc_df["oturan_oncelikli"] /
            (onc_df["oturan_oncelikli"] + onc_df["ayakta_oncelikli"] + 0.001) * 100
        ).round(1)

        rows_html = ""
        for _, r in onc_df.iterrows():
            oran = r["oturma_orani_pct"]
            bar_color = "#22C55E" if oran >= 70 else ("#F97316" if oran >= 40 else "#EF4444")
            rows_html += f"""
            <tr>
              <td>{r['istasyon']}</td>
              <td style="text-align:right;">{r['oturan_oncelikli']:.1f}</td>
              <td style="text-align:right;">{r['ayakta_oncelikli']:.1f}</td>
              <td>
                <div style="background:#1E293B; border-radius:4px; height:8px; width:100%;">
                  <div style="background:{bar_color}; border-radius:4px; height:8px;
                               width:{min(oran,100):.0f}%;"></div>
                </div>
                <div style="font-size:0.75rem; color:{bar_color}; text-align:right; margin-top:2px;">
                  %{oran:.1f}
                </div>
              </td>
            </tr>"""

        st.markdown(f"""
        <table class="priority-table">
          <thead>
            <tr>
              <th>İstasyon</th>
              <th style="text-align:right;">Ort. Oturan</th>
              <th style="text-align:right;">Ort. Ayakta</th>
              <th>Oturma Oranı</th>
            </tr>
          </thead>
          <tbody>{rows_html}</tbody>
        </table>
        """, unsafe_allow_html=True)


# ────────────────────────────────────────────────────────────────────────────────
# 10. YOĞUNLUK HARİTASI
# ────────────────────────────────────────────────────────────────────────────────
elif sayfa == "Yogunluk Haritasi":
    st.markdown("## Yoğunluk Haritaları")

    df, _ = get_data()
    from src.analysis import (
        station_hour_heatmap_data,
        station_day_heatmap_data,
        station_season_heatmap_data,
    )
    from src.visualization import (
        plot_station_hour_heatmap,
        plot_station_day_heatmap,
        plot_station_season_heatmap,
    )

    tab1, tab2, tab3 = st.tabs(["İstasyon × Saat", "İstasyon × Gün", "İstasyon × Mevsim"])

    with tab1:
        heatmap_df = station_hour_heatmap_data(df)
        st.plotly_chart(
            plot_station_hour_heatmap(heatmap_df),
            use_container_width=True, key="hm_saat"
        )
        st.markdown("""
        <div class="info-card">
          <p>Bu ısı haritası, gün içindeki saatlere göre istasyon bazlı yolcu yoğunluğunu göstermektedir.
          Kırmızı tonlar daha yüksek yolcu yoğunluğunu temsil eder. Sabah ve akşam pik saatlerinde
          Ayrılıkçeşme, Ünalan ve Kozyatağı istasyonlarında yoğunluk artışı gözlemlenmektedir.</p>
        </div>
        """, unsafe_allow_html=True)

    with tab2:
        day_heatmap = station_day_heatmap_data(df)
        st.plotly_chart(
            plot_station_day_heatmap(day_heatmap),
            use_container_width=True, key="hm_gun"
        )
        st.markdown("""
        <div class="info-card">
          <p>Bu harita istasyonların gün bazlı yolcu yükünü karşılaştırır. Cuma ve Pazartesi tüm
          istasyonlarda belirgin yoğunluk gösterirken, Pazar en sakin gündür. Yoğunluk farkı
          Kadıköy ve Kozyatağı gibi merkezi istasyonlarda daha belirgindir.</p>
        </div>
        """, unsafe_allow_html=True)

    with tab3:
        season_heatmap = station_season_heatmap_data(df)
        st.plotly_chart(
            plot_station_season_heatmap(season_heatmap),
            use_container_width=True, key="hm_mevsim"
        )
        st.markdown("""
        <div class="info-card">
          <p>Mevsimsel haritada Yaz dönemi tüm istasyonlarda belirgin düşüş gösterir (okul tatili etkisi).
          Sonbahar en yüksek yoğunluklu mevsimdir. Renk skalası beyazdan kırmızıya: kırmızı en
          yüksek yolcu yoğunluğunu temsil eder.</p>
        </div>
        """, unsafe_allow_html=True)


# ────────────────────────────────────────────────────────────────────────────────
# 11. SONUÇLAR VE RAPOR
# ────────────────────────────────────────────────────────────────────────────────
elif sayfa == "Sonuclar ve Rapor":
    st.markdown("## Senaryo Karşılaştırması")

    from src.scenarios import HAZIR_SENARYOLAR
    from src.utils import format_number

    # Senaryo listesi
    st.markdown("### Senaryo Listesi")
    sen_rows = ""
    for s in HAZIR_SENARYOLAR:
        sen_rows += f"""
        <tr>
          <td style="color:#38BDF8; font-weight:600;">{s.name}</td>
          <td>{s.aciklama}</td>
          <td style="text-align:center;">{s.sefer_araligi_dk} dk</td>
          <td style="text-align:center;">{s.yogunluk_carpan:.1f}x</td>
          <td style="text-align:center;">%{int(s.nezaket_orani*100)}</td>
        </tr>"""

    st.markdown(f"""
    <table class="priority-table">
      <thead>
        <tr>
          <th>Senaryo</th>
          <th>Açıklama</th>
          <th style="text-align:center;">Sefer Aralığı</th>
          <th style="text-align:center;">Yoğunluk</th>
          <th style="text-align:center;">Nezaket</th>
        </tr>
      </thead>
      <tbody>{sen_rows}</tbody>
    </table>
    """, unsafe_allow_html=True)

    if st.button("Tüm Senaryoları Çalıştır", use_container_width=True):
        sonuclar = []
        progress = st.progress(0)

        for i, senaryo in enumerate(HAZIR_SENARYOLAR):
            kwargs = senaryo.to_sim_kwargs()
            sim_df, metrics = get_sim_result(**kwargs)
            sonuclar.append({
                "Senaryo":         senaryo.name,
                "Gün":             senaryo.gun,
                "Mevsim":          senaryo.mevsim,
                "Sefer Aralığı":   f"{senaryo.sefer_araligi_dk} dk",
                "Yoğunluk":        f"{senaryo.yogunluk_carpan:.1f}x",
                "Nezaket":         f"%{int(senaryo.nezaket_orani*100)}",
                "Maks Doluluk %":  round(metrics.get("maks_doluluk_pct", 0), 1),
                "Ort Bekleme dk":  round(metrics.get("ort_bekleme_dk", 0), 1),
                "Biniş Oranı %":   round(metrics.get("binis_orani_pct", 0), 1),
                "Binemeyen":       metrics.get("toplam_binemeyen", 0),
                "Toplam Binen":    metrics.get("toplam_binen", 0),
                "Nezaket Puanı":   metrics.get("aylik_puan", 0),
                "Ücretsiz Geçiş":  metrics.get("ucretsiz_adet", 0),
            })
            progress.progress((i + 1) / len(HAZIR_SENARYOLAR))

        sonuc_df = pd.DataFrame(sonuclar)
        st.success(f"{len(HAZIR_SENARYOLAR)} senaryo tamamlandı.")

        # Sonuç tablosu
        result_rows = ""
        for _, r in sonuc_df.iterrows():
            result_rows += "<tr>" + "".join(f"<td>{v}</td>" for v in r) + "</tr>"

        st.markdown(f"""
        <div style="overflow-x:auto;">
        <table class="priority-table">
          <thead><tr>{''.join(f'<th>{c}</th>' for c in sonuc_df.columns)}</tr></thead>
          <tbody>{result_rows}</tbody>
        </table>
        </div>
        """, unsafe_allow_html=True)

        # Excel indirme (düzgün başlıklı)
        import io
        buffer = io.BytesIO()
        with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
            sonuc_df.to_excel(writer, index=False, sheet_name="Senaryo Sonuçları")
            # Sütun genişliklerini ayarla
            ws = writer.sheets["Senaryo Sonuçları"]
            for col in ws.columns:
                max_len = max(len(str(cell.value or "")) for cell in col) + 4
                ws.column_dimensions[col[0].column_letter].width = min(max_len, 40)
        buffer.seek(0)

        st.download_button(
            "Sonuçları Excel Olarak İndir",
            data      = buffer,
            file_name = "senaryo_sonuclari.xlsx",
            mime      = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )

        import plotly.express as px
        fig = px.bar(
            sonuc_df,
            x="Senaryo",
            y="Maks Doluluk %",
            color="Maks Doluluk %",
            color_continuous_scale="Reds",
            title="Senaryolara Göre Maks. Kapasite Kullanım Oranı",
        )
        fig.update_layout(
            paper_bgcolor="#020817",
            plot_bgcolor="#0F172A",
            font=dict(color="#E2E8F0"),
            xaxis_tickangle=-35,
            coloraxis_showscale=False,
        )
        st.plotly_chart(fig, use_container_width=True, key="rapor_bar")

    # Beklenen çıktılar
    st.divider()
    st.markdown("### Senaryolar ve Beklenen Çıktılar")

    beklenen = [
        ("1 – Pazartesi Sabah Piki",         "Kapasite %85+ doluluk, uzun bekleme"),
        ("2 – Cuma İş Çıkışı Piki",          "Kapasite aşımı, binemeyen yolcu oluşur"),
        ("3 – En Düşük Yoğunluk (Yaz Pazar)","Çok düşük doluluk, kısa bekleme"),
        ("4 – En Yüksek Yoğunluk (Snb Cuma)","Maksimum kapasite baskısı"),
        ("5 – Arıza 10 dk",                  "Arızalı istasyonda yolcu birikimi, 12–20 dk bekleme"),
        ("6 – Alt. Rota %30",                 "Doluluk oranı ~%25 düşer"),
        ("7A – Sefer 3 dk",                  "Bekleme minimumda, yüksek biniş oranı"),
        ("7B – Sefer 10 dk",                 "Bekleme artışı, kapasite baskısı"),
        ("8 – Düşük Nezaket",                "Öncelikli yolcular ayakta kalıyor"),
        ("9 – Yüksek Nezaket",               "Öncelikli oturma oranı belirgin artar"),
    ]
    bek_rows = ""
    for sen, bek in beklenen:
        bek_rows += f"""
        <tr>
          <td style="color:#38BDF8; font-weight:600;">{sen}</td>
          <td style="color:#CBD5E1;">{bek}</td>
        </tr>"""

    st.markdown(f"""
    <table class="priority-table">
      <thead><tr><th>Senaryo</th><th>Beklenen Etki</th></tr></thead>
      <tbody>{bek_rows}</tbody>
    </table>
    """, unsafe_allow_html=True)
