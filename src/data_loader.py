"""
data_loader.py
--------------
Veri yükleme ve ön-filtreleme modülü.
Ham CSV dosyasını okur, M4 hattını filtreler,
seçili istasyonları döndürür.
"""

import os
import pandas as pd

# ── Proje genelinde kullanılan sabitler ────────────────────────────────────────

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")
RAW_FILE  = os.path.join(DATA_DIR, "rayli_sistem_yolcu_verisi.csv")

HAT_ADI = "M4-KADIKOY-TAVSANTEPE"

# Simülasyonda kullanılacak istasyonlar (metro güzergâhı sırasıyla)
SECILEN_ISTASYONLAR = [
    "Kadıköy (Doğu)",
    "Ayrılıkçeşme",
    "Ünalan",
    "Kozyatağı",
    "Bostancı (Doğu)",
    "Maltepe",
    "Kartal (Batı)",
]

# Yaş grubuna göre öncelikli yolcu etiketi
ONCELIKLI_YAS_GRUPLARI = {"60+"}

# ── Fonksiyonlar ───────────────────────────────────────────────────────────────

def load_raw_data() -> pd.DataFrame:
    """Ham CSV'yi okur. Büyük dosya olduğundan dtype optimizasyonu yapılır."""
    dtype_map = {
        "transaction_year":  "int16",
        "transaction_month": "int8",
        "transaction_day":   "int8",
        "passage_cnt":       "int32",
        "passanger_cnt":     "int32",
    }
    df = pd.read_csv(RAW_FILE, sep=";", dtype=dtype_map, low_memory=False)
    # Sütun adlarını küçük harfe ve boşluksuz yap
    df.columns = df.columns.str.strip().str.lower()
    return df


def load_m4_data() -> pd.DataFrame:
    """
    Ham veriden M4 hattını ve seçili istasyonları filtreler.
    Dönen DataFrame'e 'priority_type' ve 'ay_label' sütunları eklenir.
    """
    df = load_raw_data()

    # M4 hattını filtrele
    m4 = df[df["line"] == HAT_ADI].copy()

    # Seçili istasyonları filtrele
    filtered = m4[m4["station_name"].isin(SECILEN_ISTASYONLAR)].copy()

    # Öncelikli yolcu etiketi
    filtered["priority_type"] = filtered["age"].apply(
        lambda x: "öncelikli" if str(x) in ONCELIKLI_YAS_GRUPLARI else "normal"
    )

    # Ay etiketi (sayıdan isim)
    ay_isimleri = {
        1: "Ocak", 2: "Şubat", 3: "Mart", 4: "Nisan",
        5: "Mayıs", 6: "Haziran", 7: "Temmuz", 8: "Ağustos",
        9: "Eylül", 10: "Ekim", 11: "Kasım", 12: "Aralık",
    }
    filtered["ay_label"] = filtered["transaction_month"].map(ay_isimleri)

    # Mevsim etiketi
    filtered["season"] = filtered["transaction_month"].map(_mevsim_map)

    return filtered


def _mevsim_map(ay: int) -> str:
    """Ay numarasından mevsim döndürür."""
    if ay in (12, 1, 2):
        return "Kış"
    elif ay in (3, 4, 5):
        return "İlkbahar"
    elif ay in (6, 7, 8):
        return "Yaz"
    else:
        return "Sonbahar"


def build_simulation_input(df: pd.DataFrame) -> pd.DataFrame:
    """
    İstasyon + öncelik tipine göre gruplanmış yolcu sayılarını döndürür.
    simulation.py tarafından kullanılır.
    """
    sim_input = (
        df.groupby(["station_name", "priority_type"], as_index=False)["passanger_cnt"]
        .sum()
    )
    # İstasyon sırasını koru
    sim_input["station_name"] = pd.Categorical(
        sim_input["station_name"],
        categories=SECILEN_ISTASYONLAR,
        ordered=True,
    )
    sim_input = sim_input.sort_values("station_name").reset_index(drop=True)
    return sim_input


def save_simulation_input(df: pd.DataFrame) -> None:
    """Simülasyon giriş verisini CSV olarak kaydeder."""
    out_path = os.path.join(DATA_DIR, "simulation_input.csv")
    df.to_csv(out_path, index=False, encoding="utf-8-sig")
    print(f"simulation_input.csv kaydedildi → {out_path}")
