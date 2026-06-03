"""
utils.py
--------
Proje genelinde kullanılan küçük yardımcı fonksiyonlar.
"""

import os
import pandas as pd


DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")


def save_csv(df: pd.DataFrame, filename: str) -> str:
    os.makedirs(DATA_DIR, exist_ok=True)
    path = os.path.join(DATA_DIR, filename)
    df.to_csv(path, index=False, encoding="utf-8-sig")
    return path


def load_csv(filename: str) -> pd.DataFrame:
    path = os.path.join(DATA_DIR, filename)
    if os.path.exists(path):
        return pd.read_csv(path)
    return pd.DataFrame()


def format_number(n: int | float) -> str:
    return f"{int(n):,}".replace(",", ".")


def odul_mesaji(puan: int) -> str:
    if puan >= 20:
        return f"Tebrikler! {puan // 20} ucretsiz gecis hakki olusstu."
    elif puan >= 10:
        return "%50 aktarma indirimi seviyesine ulasildi."
    elif puan >= 5:
        return "%20 aktarma indirimi seviyesine ulasildi."
    else:
        kalan = 5 - puan
        return f"Bir sonraki odul icin {kalan} puan daha kazanin."


def yogunluk_label(oran: float) -> str:
    if oran >= 95:
        return "Kapasite Asimi"
    elif oran >= 80:
        return "Cok Yogun"
    elif oran >= 60:
        return "Yogun"
    elif oran >= 30:
        return "Normal"
    else:
        return "Sakin"
