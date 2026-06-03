"""
visualization.py
----------------
Tüm Plotly grafiklerini üreten modül.
Renkler: beyazdan kırmızıya ısı haritaları, metro dark teması.
"""

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# ── Tema Sabitleri ─────────────────────────────────────────────────────────────

PRIMARY   = "#00B4D8"
SECONDARY = "#0077B6"
ACCENT    = "#90E0EF"
WARN      = "#FF6B6B"
SUCCESS   = "#51CF66"
BG        = "#0D1117"
PANEL     = "#161B22"

LAYOUT_DEFAULTS = dict(
    paper_bgcolor = BG,
    plot_bgcolor  = PANEL,
    font          = dict(color="#E6EDF3", family="Inter, sans-serif"),
    margin        = dict(l=40, r=20, t=50, b=40),
    colorway      = [PRIMARY, SECONDARY, ACCENT, WARN, SUCCESS, "#F8C537", "#B5179E"],
)


def _apply_layout(fig, title: str = ""):
    fig.update_layout(
        title      = dict(text=title, font=dict(size=16, color="#E6EDF3")),
        xaxis      = dict(gridcolor="#21262D", linecolor="#21262D"),
        yaxis      = dict(gridcolor="#21262D", linecolor="#21262D"),
        legend     = dict(bgcolor=PANEL, bordercolor="#21262D"),
        **LAYOUT_DEFAULTS,
    )
    return fig


# ── Veri Analizi Grafikleri ────────────────────────────────────────────────────

def plot_station_bar(station_df: pd.DataFrame) -> go.Figure:
    fig = px.bar(
        station_df,
        x="station_name",
        y="toplam_yolcu",
        color="toplam_yolcu",
        color_continuous_scale="Blues",
        labels={"station_name": "İstasyon", "toplam_yolcu": "Toplam Yolcu"},
    )
    fig.update_coloraxes(showscale=False)
    return _apply_layout(fig, "İstasyon Bazlı Toplam Yolcu Sayısı")


def plot_age_pie(age_df: pd.DataFrame) -> go.Figure:
    fig = px.pie(
        age_df,
        names="yas_grubu",
        values="yolcu_sayisi",
        color_discrete_sequence=[PRIMARY, SECONDARY, ACCENT, WARN, SUCCESS],
        hole=0.4,
    )
    fig.update_traces(textinfo="percent+label")
    return _apply_layout(fig, "Yaş Grubuna Göre Yolcu Dağılımı")


def plot_monthly_line(monthly_df: pd.DataFrame) -> go.Figure:
    fig = px.line(
        monthly_df,
        x="ay_label",
        y="passanger_cnt",
        markers=True,
        color_discrete_sequence=[PRIMARY],
        labels={"ay_label": "Ay", "passanger_cnt": "Yolcu Sayısı"},
    )
    fig.update_traces(line=dict(width=3), marker=dict(size=8))
    return _apply_layout(fig, "Aylık Yolcu Trendi")


def plot_seasonal_bar(seasonal_df: pd.DataFrame) -> go.Figure:
    renk_harita = {"İlkbahar": SUCCESS, "Yaz": WARN, "Sonbahar": ACCENT, "Kış": SECONDARY}
    renkler = [renk_harita.get(m, PRIMARY) for m in seasonal_df["season"]]
    fig = go.Figure(
        go.Bar(
            x=seasonal_df["season"],
            y=seasonal_df["yolcu_sayisi"],
            marker_color=renkler,
            text=seasonal_df["oran"].apply(lambda x: f"%{x}"),
            textposition="outside",
        )
    )
    return _apply_layout(fig, "Mevsimsel Yolcu Dağılımı")


def plot_station_age_heatmap(pivot_df: pd.DataFrame) -> go.Figure:
    """İstasyon × Yaş grubu ısı haritası (beyazdan kırmızıya)."""
    fig = px.imshow(
        pivot_df,
        color_continuous_scale=[[0, "white"], [0.5, "#FF9999"], [1.0, "#CC0000"]],
        aspect="auto",
        labels=dict(x="Yaş Grubu", y="İstasyon", color="Yolcu"),
    )
    fig.update_xaxes(side="top")
    fig.update_traces(
        colorbar=dict(tickfont=dict(color="#E6EDF3")),
    )
    return _apply_layout(fig, "İstasyon × Yaş Grubu Yolcu Isı Haritası")


# ── Saatlik / Gün Bazlı ───────────────────────────────────────────────────────

def plot_hourly_profile(hourly_df: pd.DataFrame) -> go.Figure:
    """Saatlik yoğunluk profili — pik saatler gün+mevsime göre değişir."""
    from src.analysis import GUN_SABAH_PIK, GUN_AKSAM_PIK

    gun    = hourly_df["gun"].iloc[0]    if not hourly_df.empty else "Pazartesi"
    mevsim = hourly_df["mevsim"].iloc[0] if not hourly_df.empty else "İlkbahar"

    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=hourly_df["saat"],
        y=hourly_df["yogunluk"],
        fill="tozeroy",
        fillcolor="rgba(0,180,216,0.20)",
        line=dict(color=PRIMARY, width=3),
        mode="lines+markers",
        marker=dict(size=7, color=PRIMARY),
        name="Yoğunluk",
    ))

    # Pik işaretleri doğrudan üretilen yoğunluk değerinden seçilir.
    # Böylece gün/mevsim kombinasyonlarında çizgi yanlış saate düşmez.
    sabah_df = hourly_df[(hourly_df["saat"] >= 6) & (hourly_df["saat"] <= 10)]
    aksam_df = hourly_df[(hourly_df["saat"] >= 16) & (hourly_df["saat"] <= 20)]
    sabah_pik = int(sabah_df.loc[sabah_df["yogunluk"].idxmax(), "saat"]) if not sabah_df.empty else None
    aksam_pik = int(aksam_df.loc[aksam_df["yogunluk"].idxmax(), "saat"]) if not aksam_df.empty else None

    if sabah_pik is not None:
        fig.add_vline(x=sabah_pik, line_color=WARN, line_dash="dash",
                      annotation_text="Sabah Piki", annotation_font_color=WARN)
    if aksam_pik is not None:
        fig.add_vline(x=aksam_pik, line_color="#F8C537", line_dash="dash",
                      annotation_text="Akşam Piki", annotation_font_color="#F8C537")

    return _apply_layout(fig, f"Saatlik Yoğunluk Profili — {gun} / {mevsim}")


def plot_day_comparison(gun_listesi: list, mevsim: str = "İlkbahar") -> go.Figure:
    from src.analysis import hourly_profile_df

    fig = go.Figure()
    for gun in gun_listesi:
        df = hourly_profile_df(gun, mevsim)
        fig.add_trace(go.Scatter(
            x=df["saat"],
            y=df["yogunluk"],
            mode="lines+markers",
            name=gun,
        ))
    return _apply_layout(fig, "Günlere Göre Saatlik Yoğunluk Karşılaştırması")


# ── Isı Haritaları (beyazdan kırmızıya) ───────────────────────────────────────

_ISIHARITA_SCALE = [[0, "white"], [0.4, "#FF9999"], [1.0, "#CC0000"]]


def plot_station_hour_heatmap(heatmap_df: pd.DataFrame) -> go.Figure:
    """İstasyon × Saat — beyazdan kırmızıya."""
    fig = px.imshow(
        heatmap_df,
        color_continuous_scale=_ISIHARITA_SCALE,
        aspect="auto",
        labels=dict(x="Saat", y="İstasyon", color="Yolcu"),
    )
    fig.update_xaxes(
        tickvals=list(range(len(heatmap_df.columns))),
        ticktext=[f"{s}:00" for s in heatmap_df.columns],
    )
    return _apply_layout(fig, "İstasyon × Saat Yolcu Yoğunluk Haritası")


def plot_station_day_heatmap(heatmap_df: pd.DataFrame) -> go.Figure:
    """İstasyon × Gün — beyazdan kırmızıya."""
    fig = px.imshow(
        heatmap_df,
        color_continuous_scale=_ISIHARITA_SCALE,
        aspect="auto",
        labels=dict(x="Gün", y="İstasyon", color="Yolcu"),
    )
    return _apply_layout(fig, "İstasyon × Gün Yolcu Yoğunluk Haritası")


def plot_station_season_heatmap(heatmap_df: pd.DataFrame) -> go.Figure:
    """İstasyon × Mevsim — beyazdan kırmızıya."""
    fig = px.imshow(
        heatmap_df,
        color_continuous_scale=_ISIHARITA_SCALE,
        aspect="auto",
        labels=dict(x="Mevsim", y="İstasyon", color="Yolcu"),
    )
    return _apply_layout(fig, "İstasyon × Mevsim Yolcu Yoğunluk Haritası")


# ── Simülasyon Grafikleri ──────────────────────────────────────────────────────

def plot_sim_doluluk(sim_df: pd.DataFrame) -> go.Figure:
    ozet = (
        sim_df.groupby("istasyon", as_index=False)["doluluk_orani"]
        .mean()
        .sort_values("doluluk_orani", ascending=True)
    )
    renk = [WARN if d > 90 else (ACCENT if d > 70 else SUCCESS) for d in ozet["doluluk_orani"]]
    fig = go.Figure(go.Bar(
        x=ozet["doluluk_orani"],
        y=ozet["istasyon"],
        orientation="h",
        marker_color=renk,
        text=ozet["doluluk_orani"].apply(lambda x: f"%{x:.1f}"),
        textposition="outside",
    ))
    fig.add_vline(x=80, line_dash="dash", line_color=WARN,
                  annotation_text="Kritik Eşik %80")
    return _apply_layout(fig, "İstasyon Bazlı Ortalama Kapasite Kullanım Oranı")


def plot_sim_bekleme(sim_df: pd.DataFrame) -> go.Figure:
    ozet = (
        sim_df.groupby("istasyon", as_index=False)["bekleme_suresi"]
        .mean()
    )
    fig = px.bar(
        ozet,
        x="istasyon",
        y="bekleme_suresi",
        color="bekleme_suresi",
        color_continuous_scale="Reds",
        labels={"istasyon": "İstasyon", "bekleme_suresi": "Ort. Bekleme (dk)"},
    )
    fig.update_coloraxes(showscale=False)
    return _apply_layout(fig, "İstasyon Bazlı Ortalama Bekleme Süresi (dk)")


def plot_sim_yer_verme(sim_df: pd.DataFrame) -> go.Figure:
    ozet = sim_df.groupby("istasyon", as_index=False).agg(
        yer_verme=("yer_verme_sayisi", "sum"),
        puan=("kazanilan_puan", "sum"),
    )
    fig = make_subplots(specs=[[{"secondary_y": True}]])
    fig.add_trace(go.Bar(
        x=ozet["istasyon"],
        y=ozet["yer_verme"],
        name="Yer Verme Sayısı",
        marker_color=PRIMARY,
    ), secondary_y=False)
    fig.add_trace(go.Scatter(
        x=ozet["istasyon"],
        y=ozet["puan"],
        name="Kazanılan Puan",
        mode="lines+markers",
        marker=dict(color=WARN, size=8),
        line=dict(color=WARN, width=2),
    ), secondary_y=True)
    fig.update_yaxes(title_text="Yer Verme Sayısı", secondary_y=False)
    fig.update_yaxes(title_text="Kazanılan Puan",   secondary_y=True)
    return _apply_layout(fig, "İstasyon Bazlı Yer Verme ve Puan Dağılımı")


def plot_sim_binemeyen(sim_df: pd.DataFrame) -> go.Figure:
    """Binemeyen yolcu — öncelikli ve normal ayrı gösterilir."""
    ozet = sim_df.groupby("istasyon", as_index=False).agg(
        binemeyen_oncelikli=("binemeyen_oncelikli", "sum"),
        binemeyen_normal=("binemeyen_normal", "sum"),
    )
    fig = go.Figure()
    fig.add_trace(go.Bar(
        name="Öncelikli Binemeyen",
        x=ozet["istasyon"],
        y=ozet["binemeyen_oncelikli"],
        marker_color=WARN,
    ))
    fig.add_trace(go.Bar(
        name="Normal Binemeyen",
        x=ozet["istasyon"],
        y=ozet["binemeyen_normal"],
        marker_color=SECONDARY,
    ))
    fig.update_layout(barmode="stack")
    return _apply_layout(fig, "İstasyon Bazlı Binemeyen Yolcu Sayısı (Kapasite Aşımı)")


def plot_senaryo_karsilastirma(results_list: list) -> go.Figure:
    df = pd.DataFrame(results_list)
    fig = px.bar(
        df,
        x="senaryo",
        y="deger",
        color="metrik",
        barmode="group",
        labels={"deger": "Değer", "senaryo": "Senaryo", "metrik": "Metrik"},
    )
    return _apply_layout(fig, "Senaryo Karşılaştırması")
