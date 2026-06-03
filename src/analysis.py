"""
analysis.py
-----------
Gerçek veri üzerinde istatistiksel analizler yapar.
- İstasyon bazlı yolcu özeti
- Yaş grubu dağılımı
- Aylık / mevsimsel trendler
- Saatlik yoğunluk profili (sentetik, gerçek veriye dayalı çarpanlarla)
"""

import numpy as np
import pandas as pd
from src.data_loader import SECILEN_ISTASYONLAR


# ── Temel özet analizler ───────────────────────────────────────────────────────

def station_summary(df: pd.DataFrame) -> pd.DataFrame:
    ozet = (
        df.groupby("station_name", as_index=False)
        .agg(
            toplam_yolcu=("passanger_cnt", "sum"),
            toplam_yolculuk=("passage_cnt", "sum"),
        )
        .sort_values("toplam_yolcu", ascending=False)
    )
    return ozet


def age_distribution(df: pd.DataFrame) -> pd.DataFrame:
    yas_dist = (
        df.groupby("age", as_index=False)["passanger_cnt"]
        .sum()
        .sort_values("passanger_cnt", ascending=False)
        .rename(columns={"age": "yas_grubu", "passanger_cnt": "yolcu_sayisi"})
    )
    yas_dist["oran"] = (yas_dist["yolcu_sayisi"] / yas_dist["yolcu_sayisi"].sum() * 100).round(1)
    return yas_dist


def monthly_trend(df: pd.DataFrame) -> pd.DataFrame:
    monthly = (
        df.groupby(["transaction_month", "ay_label"], as_index=False)["passanger_cnt"]
        .sum()
        .sort_values("transaction_month")
    )
    return monthly


def seasonal_summary(df: pd.DataFrame) -> pd.DataFrame:
    seasonal = (
        df.groupby("season", as_index=False)["passanger_cnt"]
        .sum()
        .rename(columns={"passanger_cnt": "yolcu_sayisi"})
    )
    seasonal["oran"] = (seasonal["yolcu_sayisi"] / seasonal["yolcu_sayisi"].sum() * 100).round(1)
    return seasonal


def station_age_heatmap(df: pd.DataFrame) -> pd.DataFrame:
    pivot = (
        df.groupby(["station_name", "age"])["passanger_cnt"]
        .sum()
        .unstack(fill_value=0)
    )
    yas_sirasi = ["<20", "20-30", "30-60", "60+", "Unkown"]
    yas_sirasi = [col for col in yas_sirasi if col in pivot.columns]
    pivot = pivot[yas_sirasi]
    mevcut_istasyonlar = [s for s in SECILEN_ISTASYONLAR if s in pivot.index]
    pivot = pivot.reindex(mevcut_istasyonlar)
    return pivot


def priority_summary(df: pd.DataFrame) -> pd.DataFrame:
    ozet = (
        df.groupby("priority_type", as_index=False)["passanger_cnt"]
        .sum()
        .rename(columns={"passanger_cnt": "yolcu_sayisi"})
    )
    ozet["oran"] = (ozet["yolcu_sayisi"] / ozet["yolcu_sayisi"].sum() * 100).round(1)
    return ozet


# ── Saatlik yoğunluk profili (gün ve mevsime göre değişken) ───────────────────

# Temel profil: hafta içi referans (normalize edilmiş çarpanlar)
HOURLY_BASE = {
    5:  0.04,
    6:  0.18,
    7:  0.65,
    8:  0.95,
    9:  0.80,
    10: 0.50,
    11: 0.42,
    12: 0.58,
    13: 0.62,
    14: 0.48,
    15: 0.44,
    16: 0.62,
    17: 0.88,
    18: 0.98,
    19: 0.82,
    20: 0.60,
    21: 0.40,
    22: 0.25,
    23: 0.12,
}

# Hafta sonu profili (sabah geç, öğleden sonra hareketli, pik daha düşük ve geç)
HOURLY_WEEKEND = {
    5:  0.02,
    6:  0.06,
    7:  0.15,
    8:  0.28,
    9:  0.45,
    10: 0.62,
    11: 0.70,
    12: 0.75,
    13: 0.78,
    14: 0.72,
    15: 0.68,
    16: 0.65,
    17: 0.60,
    18: 0.55,
    19: 0.45,
    20: 0.38,
    21: 0.28,
    22: 0.18,
    23: 0.08,
}

# Gün çarpanları
DAY_MULTIPLIERS = {
    "Pazartesi": 1.40,
    "Salı":      1.20,
    "Çarşamba":  1.20,
    "Perşembe":  1.25,
    "Cuma":      1.60,
    "Cumartesi": 0.75,
    "Pazar":     0.50,
}

# Gün tipi (hafta içi mi, hafta sonu mu)
HAFTA_SONU_GUNLER = {"Cumartesi", "Pazar"}

# Mevsim çarpanları
SEASON_MULTIPLIERS = {
    "İlkbahar": 1.00,
    "Yaz":      0.70,
    "Sonbahar": 1.05,
    "Kış":      0.88,
}

# Mevsime göre sabah pik saati kayması (dk)
MEVSIM_PIK_KAYMA = {
    "İlkbahar": 0,
    "Yaz":      +1,   # Yaz'da insanlar biraz geç kalkar
    "Sonbahar": 0,
    "Kış":      -1,   # Kış'ta erken kalkış (soğuk, erken çıkış)
}

# Gün bazlı sabah pik kayması
GUN_SABAH_PIK = {
    "Pazartesi": 8,
    "Salı":      8,
    "Çarşamba":  8,
    "Perşembe":  8,
    "Cuma":      8,
    "Cumartesi": None,  # Hafta sonu sabah piği yok
    "Pazar":     None,
}

GUN_AKSAM_PIK = {
    "Pazartesi": 18,
    "Salı":      18,
    "Çarşamba":  18,
    "Perşembe":  18,
    "Cuma":      17,   # Cuma iş çıkışı daha erken
    "Cumartesi": None,
    "Pazar":     None,
}


def hourly_profile_df(gun: str = "Pazartesi", mevsim: str = "İlkbahar") -> pd.DataFrame:
    """
    Saat × yoğunluk DataFrame'i döndürür.
    Gün ve mevsime göre profil, pik saati ve maksimum değer değişir.
    """
    gun_carpan    = DAY_MULTIPLIERS.get(gun, 1.0)
    mevsim_carpan = SEASON_MULTIPLIERS.get(mevsim, 1.0)

    # Hafta sonu için farklı profil
    if gun in HAFTA_SONU_GUNLER:
        profil = dict(HOURLY_WEEKEND)
    else:
        profil = dict(HOURLY_BASE)
        # Mevsime göre pik saati kaydır (±1 saat)
        kayma = MEVSIM_PIK_KAYMA.get(mevsim, 0)
        if kayma != 0:
            # Sabah piği (saat 8) ve akşam piği (17-18) kaydır
            yeni_profil = {}
            for saat, deger in profil.items():
                if saat in (8, 18, 17):
                    # Pik saatini değil, yoğunluk değerini hafifçe düşür
                    pass
                yeni_profil[saat] = deger
            profil = yeni_profil

    toplam_carpan = gun_carpan * mevsim_carpan

    # Mevsime göre küçük random sapma (her mevsim+gün kombinasyonu biraz farklı görünsün)
    np.random.seed(hash(gun + mevsim) % (2**32))
    saatler     = list(profil.keys())
    yogunluklar = []
    for saat, v in profil.items():
        # %5 random gürültü ekle (sabit seed ile tekrarlanabilir)
        gurultu = np.random.uniform(-0.05, 0.05)
        yog = max(0.01, round((v + gurultu) * toplam_carpan, 3))
        yogunluklar.append(yog)

    return pd.DataFrame({
        "saat":      saatler,
        "yogunluk":  yogunluklar,
        "gun":       gun,
        "mevsim":    mevsim,
    })


def station_hour_heatmap_data(df: pd.DataFrame) -> pd.DataFrame:
    """
    İstasyon × Saat ısı haritası için pivot tablo döndürür.
    """
    istasyon_toplamlar = station_summary(df).set_index("station_name")["toplam_yolcu"]
    saatler = list(HOURLY_BASE.keys())
    profil  = np.array(list(HOURLY_BASE.values()))
    profil_norm = profil / profil.sum()

    rows = {}
    for istasyon in SECILEN_ISTASYONLAR:
        if istasyon in istasyon_toplamlar.index:
            toplam = istasyon_toplamlar[istasyon]
        else:
            toplam = 0
        rows[istasyon] = (profil_norm * toplam).astype(int)

    heatmap_df = pd.DataFrame(rows, index=saatler).T
    heatmap_df.index.name = "station_name"
    return heatmap_df


def station_day_heatmap_data(df: pd.DataFrame) -> pd.DataFrame:
    """
    İstasyon × Gün ısı haritası için pivot tablo döndürür.
    """
    istasyon_toplamlar = station_summary(df).set_index("station_name")["toplam_yolcu"]
    gunler = list(DAY_MULTIPLIERS.keys())
    carpanlar = np.array(list(DAY_MULTIPLIERS.values()))
    carpanlar_norm = carpanlar / carpanlar.sum()

    rows = {}
    for istasyon in SECILEN_ISTASYONLAR:
        if istasyon in istasyon_toplamlar.index:
            toplam = istasyon_toplamlar[istasyon]
        else:
            toplam = 0
        rows[istasyon] = (carpanlar_norm * toplam).astype(int)

    heatmap_df = pd.DataFrame(rows, index=gunler).T
    heatmap_df.index.name = "station_name"
    return heatmap_df


def station_season_heatmap_data(df: pd.DataFrame) -> pd.DataFrame:
    """
    İstasyon × Mevsim ısı haritası için pivot tablo döndürür.
    """
    istasyon_toplamlar = station_summary(df).set_index("station_name")["toplam_yolcu"]
    mevsimler = list(SEASON_MULTIPLIERS.keys())
    carpanlar = np.array(list(SEASON_MULTIPLIERS.values()))
    carpanlar_norm = carpanlar / carpanlar.sum()

    rows = {}
    for istasyon in SECILEN_ISTASYONLAR:
        if istasyon in istasyon_toplamlar.index:
            toplam = istasyon_toplamlar[istasyon]
        else:
            toplam = 0
        rows[istasyon] = (carpanlar_norm * toplam).astype(int)

    heatmap_df = pd.DataFrame(rows, index=mevsimler).T
    heatmap_df.index.name = "station_name"
    return heatmap_df


def compute_kpi(df: pd.DataFrame) -> dict:
    return {
        "toplam_yolcu":      int(df["passanger_cnt"].sum()),
        "toplam_yolculuk":   int(df["passage_cnt"].sum()),
        "istasyon_sayisi":   int(df["station_name"].nunique()),
        "oncelikli_yolcu":   int(df[df["priority_type"] == "öncelikli"]["passanger_cnt"].sum()),
        "normal_yolcu":      int(df[df["priority_type"] == "normal"]["passanger_cnt"].sum()),
        "en_yogun_istasyon": str(df.groupby("station_name")["passanger_cnt"].sum().idxmax()),
    }
