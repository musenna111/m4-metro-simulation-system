"""
scenarios.py
------------
Hazır senaryo konfigürasyonları.
"""

from dataclasses import dataclass
from typing import Dict, Any, List


@dataclass
class Scenario:
    name: str
    aciklama: str
    sefer_araligi_dk: int
    tren_sayisi: int
    yogunluk_carpan: float
    ariza_gecikme: int
    ariza_istasyon: str
    alt_rota_orani: float
    nezaket_orani: float
    gun: str = "Pazartesi"
    mevsim: str = "İlkbahar"

    def to_sim_kwargs(self) -> Dict[str, Any]:
        return {
            "sefer_araligi_dk":  self.sefer_araligi_dk,
            "tren_sayisi":       self.tren_sayisi,
            "yogunluk_carpan":   self.yogunluk_carpan,
            "ariza_gecikme":     self.ariza_gecikme,
            "ariza_istasyon":    self.ariza_istasyon,
            "alt_rota_orani":    self.alt_rota_orani,
            "nezaket_orani":     self.nezaket_orani,
        }


HAZIR_SENARYOLAR: List[Scenario] = [

    Scenario(
        name              = "1 – Pazartesi Sabah Piki",
        aciklama          = "Hafta başı sabah piki. 3 dk sefer, yüksek yoğunluk. Kapasite %85+ doluluk.",
        sefer_araligi_dk  = 3,
        tren_sayisi       = 15,
        yogunluk_carpan   = 1.4,
        ariza_gecikme     = 0,
        ariza_istasyon    = "",
        alt_rota_orani    = 0.0,
        nezaket_orani     = 0.5,
        gun               = "Pazartesi",
        mevsim            = "İlkbahar",
    ),

    Scenario(
        name              = "2 – Cuma İş Çıkışı Piki",
        aciklama          = "Haftanın en yoğun akşam piki. Kapasite aşımı ve binemeyen yolcu oluşur.",
        sefer_araligi_dk  = 3,
        tren_sayisi       = 15,
        yogunluk_carpan   = 1.6,
        ariza_gecikme     = 0,
        ariza_istasyon    = "",
        alt_rota_orani    = 0.0,
        nezaket_orani     = 0.5,
        gun               = "Cuma",
        mevsim            = "İlkbahar",
    ),

    Scenario(
        name              = "3 – En Düşük Yoğunluk (Yaz Pazar)",
        aciklama          = "Yaz tatili + Pazar birleşimi: en düşük yolcu yoğunluğu senaryosu.",
        sefer_araligi_dk  = 7,
        tren_sayisi       = 8,
        yogunluk_carpan   = 0.35,
        ariza_gecikme     = 0,
        ariza_istasyon    = "",
        alt_rota_orani    = 0.0,
        nezaket_orani     = 0.5,
        gun               = "Pazar",
        mevsim            = "Yaz",
    ),

    Scenario(
        name              = "4 – En Yüksek Yoğunluk (Sonbahar Cuma)",
        aciklama          = "Sonbahar + Cuma akşamı: en yüksek yolcu yoğunluğu senaryosu.",
        sefer_araligi_dk  = 3,
        tren_sayisi       = 20,
        yogunluk_carpan   = 1.68,
        ariza_gecikme     = 0,
        ariza_istasyon    = "",
        alt_rota_orani    = 0.0,
        nezaket_orani     = 0.5,
        gun               = "Cuma",
        mevsim            = "Sonbahar",
    ),

    Scenario(
        name              = "5 – Arıza Senaryosu (10 dk)",
        aciklama          = "Kozyatağı istasyonunda 10 dakikalık arıza. Ortalama bekleme 12–20 dk aralığında.",
        sefer_araligi_dk  = 5,
        tren_sayisi       = 12,
        yogunluk_carpan   = 1.2,
        ariza_gecikme     = 10,
        ariza_istasyon    = "Kozyatağı",
        alt_rota_orani    = 0.0,
        nezaket_orani     = 0.5,
        gun               = "Salı",
        mevsim            = "İlkbahar",
    ),

    Scenario(
        name              = "7A – Sefer Aralığı: 3 dk",
        aciklama          = "Sık sefer: bekleme minimumda, biniş oranı yüksek.",
        sefer_araligi_dk  = 3,
        tren_sayisi       = 20,
        yogunluk_carpan   = 1.3,
        ariza_gecikme     = 0,
        ariza_istasyon    = "",
        alt_rota_orani    = 0.0,
        nezaket_orani     = 0.5,
        gun               = "Pazartesi",
        mevsim            = "İlkbahar",
    ),

    Scenario(
        name              = "7B – Sefer Aralığı: 10 dk",
        aciklama          = "Seyrek sefer: bekleme artar, kapasite baskısı oluşur.",
        sefer_araligi_dk  = 10,
        tren_sayisi       = 6,
        yogunluk_carpan   = 1.3,
        ariza_gecikme     = 0,
        ariza_istasyon    = "",
        alt_rota_orani    = 0.0,
        nezaket_orani     = 0.5,
        gun               = "Pazartesi",
        mevsim            = "İlkbahar",
    ),

    Scenario(
        name              = "8 – Düşük Nezaket Oranı",
        aciklama          = "Yer verme oranı düşük (%10); öncelikli yolcular ayakta kalıyor.",
        sefer_araligi_dk  = 5,
        tren_sayisi       = 12,
        yogunluk_carpan   = 1.3,
        ariza_gecikme     = 0,
        ariza_istasyon    = "",
        alt_rota_orani    = 0.0,
        nezaket_orani     = 0.10,
        gun               = "Salı",
        mevsim            = "İlkbahar",
    ),

    Scenario(
        name              = "9 – Yüksek Nezaket Oranı",
        aciklama          = "İstanbulkart teşvikiyle yer verme yüksek (%90); öncelikli memnuniyeti artar.",
        sefer_araligi_dk  = 5,
        tren_sayisi       = 12,
        yogunluk_carpan   = 1.3,
        ariza_gecikme     = 0,
        ariza_istasyon    = "",
        alt_rota_orani    = 0.0,
        nezaket_orani     = 0.90,
        gun               = "Salı",
        mevsim            = "İlkbahar",
    ),
]

SENARYO_MAP: Dict[str, Scenario] = {s.name: s for s in HAZIR_SENARYOLAR}
