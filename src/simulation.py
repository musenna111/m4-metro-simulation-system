"""
simulation.py
-------------
SimPy tabanlı ayrık olay simülasyon motoru.

Simüle edilen özellikler:
- Gerçek veriden türetilmiş istasyon yolcu havuzu
- Saatlik yoğunluk profili ile yolcu geliş oranı
- Sefer aralığı (kullanıcı seçimine göre 3/5/7/10 dk)
- Tren kapasitesi ve kapasite aşımı (GERÇEKÇİ)
- Arıza senaryosu — arıza = yolcu birikimi (kademeli etki)
- Alternatif rota davranışı
- İstanbulkart nezaket puanı sistemi

Kapasite Modeli (M4 - 4 Vagonlu Sistem):
  Oturan  :  200 yolcu
  Ayakta  :  900 yolcu
  Toplam  : 1100 yolcu
"""

import simpy
import numpy as np
import pandas as pd

from src.data_loader import SECILEN_ISTASYONLAR

# ── Sabitler ────────────────────────────────────────────────────────────────────

OTURAN_KAPASITE = 200
AYAKTA_KAPASITE = 900
TOPLAM_KAPASITE = 1100

# Gerçek yolcu sayısı simülasyona ölçeklenir
OLCEKLEME = 10_000

# Maks. bekleme süresi sınırı (gerçekçi tavan — dakika)
MAKS_BEKLEME_DK = 45

# İstasyona göre iniş oranı
INIS_ORANLARI = {
    "Kadıköy (Doğu)":   0.05,
    "Ayrılıkçeşme":     0.10,
    "Ünalan":           0.18,
    "Kozyatağı":        0.22,
    "Bostancı (Doğu)":  0.20,
    "Maltepe":          0.28,
    "Kartal (Batı)":    0.35,
}

# İstasyona göre ek öncelikli yolcu oranı
EK_ONCELIKLI_ORANLARI = {
    "Kadıköy (Doğu)":   0.08,
    "Ayrılıkçeşme":     0.08,
    "Ünalan":           0.07,
    "Kozyatağı":        0.06,
    "Bostancı (Doğu)":  0.07,
    "Maltepe":          0.08,
    "Kartal (Batı)":    0.09,
}

# İstanbulkart ödül sistemi
YER_VERME_PUAN  = 5
AYLIK_MAKS_PUAN = 100
ESIK_YUZDE20    = 5
ESIK_YUZDE50    = 10
ESIK_UCRETSIZ   = 20
TAM_UCRET       = 42
OGRENCI_UCRETI  = 20


# ── TrenDurumu ──────────────────────────────────────────────────────────────────

class TrenDurumu:
    """Bir trenin anlık doluluk durumunu yönetir."""

    def __init__(self):
        self.oturan_oncelikli = 0
        self.oturan_normal    = 0
        self.ayakta_oncelikli = 0
        self.ayakta_normal    = 0

    @property
    def toplam_oturan(self):
        return self.oturan_oncelikli + self.oturan_normal

    @property
    def toplam_ayakta(self):
        return self.ayakta_oncelikli + self.ayakta_normal

    @property
    def toplam_yolcu(self):
        return self.toplam_oturan + self.toplam_ayakta

    @property
    def bos_kapasite(self):
        return max(0, TOPLAM_KAPASITE - self.toplam_yolcu)

    @property
    def doluluk_orani(self):
        return round(self.toplam_yolcu / TOPLAM_KAPASITE * 100, 2)

    def bindir(self, oncelikli: int, normal: int, bekleme_havuzu: dict, istasyon: str):
        binen_oncelikli   = 0
        binen_normal      = 0
        bnemyen_oncelikli = 0
        bnemyen_normal    = 0

        bekleyen_onc  = bekleme_havuzu.get(istasyon + "_onc", 0)
        bekleyen_norm = bekleme_havuzu.get(istasyon + "_norm", 0)

        toplam_onc  = bekleyen_onc  + oncelikli
        toplam_norm = bekleyen_norm + normal

        # Önce normal yolcu akışı alınır; ardından öncelikli yolcu geldiğinde
        # koltuklar doluysa ayakta kalabilir ve nezaket modeli devreye girer.
        for _ in range(toplam_norm):
            if self.toplam_yolcu >= TOPLAM_KAPASITE:
                bnemyen_normal += 1
                continue
            if self.toplam_oturan < OTURAN_KAPASITE:
                self.oturan_normal += 1
            else:
                self.ayakta_normal += 1
            binen_normal += 1

        for _ in range(toplam_onc):
            if self.toplam_yolcu >= TOPLAM_KAPASITE:
                bnemyen_oncelikli += 1
                continue
            if self.toplam_oturan < OTURAN_KAPASITE:
                self.oturan_oncelikli += 1
            else:
                self.ayakta_oncelikli += 1
            binen_oncelikli += 1

        bekleme_havuzu[istasyon + "_onc"]  = bnemyen_oncelikli
        bekleme_havuzu[istasyon + "_norm"] = bnemyen_normal

        return binen_oncelikli, binen_normal, bnemyen_oncelikli, bnemyen_normal

    def indir(self, inen: int):
        kalan = inen
        for attr in ["ayakta_normal", "ayakta_oncelikli", "oturan_normal", "oturan_oncelikli"]:
            mevcut = getattr(self, attr)
            alinan = min(mevcut, kalan)
            setattr(self, attr, mevcut - alinan)
            kalan -= alinan
            if kalan == 0:
                break

    def yer_ver(self, oran: float) -> int:
        potansiyel = 0
        while self.ayakta_oncelikli > 0 and self.oturan_normal > 0:
            self.ayakta_oncelikli -= 1
            self.oturan_oncelikli += 1
            self.oturan_normal    -= 1
            self.ayakta_normal    += 1
            potansiyel += 1

        gerceklesen = int(potansiyel * oran)
        geri_al = potansiyel - gerceklesen
        if geri_al > 0:
            geri = min(geri_al, self.oturan_oncelikli, self.ayakta_normal)
            self.oturan_oncelikli -= geri
            self.ayakta_oncelikli += geri
            self.oturan_normal    += geri
            self.ayakta_normal    -= geri

        return gerceklesen


# ── SimPy Süreci ──────────────────────────────────────────────────────────────

def tren_seferi(
    env,
    sim_input: pd.DataFrame,
    tren_no: int,
    tren_sayisi: int,
    sefer_araligi_dk: int,
    ariza_gecikme: int,
    ariza_istasyon: str,
    alt_rota_orani: float,
    yogunluk_carpan: float,
    nezaket_orani: float,
    sonuclar: list,
    aylik_puan_container: list,
    bekleme_havuzu: dict,
):
    if tren_no > 1:
        yield env.timeout(sefer_araligi_dk)

    tren = TrenDurumu()

    for istasyon in SECILEN_ISTASYONLAR:
        ist_data = sim_input[sim_input["station_name"] == istasyon]

        onc_gercek  = int(ist_data[ist_data["priority_type"] == "öncelikli"]["passanger_cnt"].sum() / OLCEKLEME)
        norm_gercek = int(ist_data[ist_data["priority_type"] == "normal"]["passanger_cnt"].sum()    / OLCEKLEME)

        ek_oran    = EK_ONCELIKLI_ORANLARI.get(istasyon, 0.07)
        ek_onc     = int(norm_gercek * ek_oran)
        oncelikli  = max(1, onc_gercek + ek_onc)
        normal     = max(1, norm_gercek - ek_onc)

        # Kapasiteye göre ölçeklenmiş talep modeli
        # 5 dk / 12 tren referans kabul edilir. Sefer aralığı uzadıkça aynı trene
        # daha fazla yolcu birikir; tren sayısı arttıkça tren başına düşen talep azalır.
        sefer_etkisi = sefer_araligi_dk / 5.0
        tren_etkisi = (12 / max(tren_sayisi, 1)) ** 1.55
        nezaket_etkisi = 1 - (0.12 * nezaket_orani)
        talep_katsayisi = yogunluk_carpan * sefer_etkisi * tren_etkisi * nezaket_etkisi

        oncelikli = max(1, int(oncelikli * talep_katsayisi))
        normal    = max(2, int(normal    * talep_katsayisi))

        # Alternatif rota: doluluk %60+ ise devreye girer (daha gerçekçi eşik)
        giden_onc  = 0
        giden_norm = 0
        if alt_rota_orani > 0 and tren.doluluk_orani > 60:
            # Doluluk arttıkça daha fazla kişi alternatif rota seçer
            etkinlik = min(1.0, (tren.doluluk_orani - 60) / 40.0)
            efektif_oran = alt_rota_orani * etkinlik
            giden_onc  = int(oncelikli * efektif_oran * 0.3)
            giden_norm = int(normal    * efektif_oran)
            oncelikli  = max(0, oncelikli - giden_onc)
            normal     = max(0, normal    - giden_norm)

        # Arıza: kademeli etki (arıza süresiyle orantılı birikim)
        gecikme = 0
        if ariza_istasyon == istasyon and ariza_gecikme > 0:
            gecikme = ariza_gecikme
            # Arıza süresince gelen yolcular birikir (0.15 katsayısı — daha gerçekçi)
            ariza_birikim_katsayi = 0.15
            ariza_ek_onc  = int(oncelikli  * ariza_gecikme * ariza_birikim_katsayi)
            ariza_ek_norm = int(normal     * ariza_gecikme * ariza_birikim_katsayi)
            oncelikli += ariza_ek_onc
            normal    += ariza_ek_norm
            yield env.timeout(ariza_gecikme)

        # İnen yolcular
        inis_oran  = INIS_ORANLARI.get(istasyon, 0.15)
        inen_yolcu = int(tren.toplam_yolcu * inis_oran)
        tren.indir(inen_yolcu)

        # Binen yolcular
        bn_onc, bn_norm, bnemyen_onc, bnemyen_norm = tren.bindir(
            oncelikli, normal, bekleme_havuzu, istasyon
        )

        # Yer verme mekanizması
        yer_verme = tren.yer_ver(nezaket_orani)

        # Puan güncelle
        kazanilan_puan = YER_VERME_PUAN if yer_verme >= 5 else 0
        aylik_puan_container[0] = min(
            aylik_puan_container[0] + kazanilan_puan, AYLIK_MAKS_PUAN
        )

        # Bekleme süresi hesabı — gerçekçi ve sınırlı
        toplam_bekleyen = (
            bekleme_havuzu.get(istasyon + "_onc", 0) +
            bekleme_havuzu.get(istasyon + "_norm", 0)
        )

        # Temel bekleme = sefer aralığı
        bekleme_suresi = float(sefer_araligi_dk)

        # Arıza etkisi (doğrudan eklenir, sınırlanır)
        if gecikme > 0:
            bekleme_suresi += min(gecikme * 0.8, 15.0)

        # Kapasite aşımı etkisi (kademeli)
        if toplam_bekleyen > 0 and tren.bos_kapasite < toplam_bekleyen:
            ek_tren = max(1, toplam_bekleyen // max(1, TOPLAM_KAPASITE // 4))
            extra_wait = ek_tren * sefer_araligi_dk * 0.7
            bekleme_suresi += min(extra_wait, 20.0)

        # Yoğunluk çarpanı etkisi (1.50+ baskı, 2.00 kriz)
        if yogunluk_carpan >= 2.0:
            bekleme_suresi *= 1.25
        elif yogunluk_carpan >= 1.5:
            bekleme_suresi *= 1.10
        elif yogunluk_carpan >= 1.2:
            bekleme_suresi *= 1.04

        # Gerçekçi tavan uygula
        bekleme_suresi = min(bekleme_suresi, MAKS_BEKLEME_DK)

        sonuclar.append({
            "tren_no":             tren_no,
            "zaman":               env.now,
            "istasyon":            istasyon,
            "inen_yolcu":          inen_yolcu,
            "binen_oncelikli":     bn_onc,
            "binen_normal":        bn_norm,
            "binemeyen_oncelikli": bnemyen_onc,
            "binemeyen_normal":    bnemyen_norm,
            "bekleyen_toplam":     toplam_bekleyen,
            "yer_verme_sayisi":    yer_verme,
            "kazanilan_puan":      kazanilan_puan,
            "aylik_puan":          aylik_puan_container[0],
            "toplam_yolcu":        tren.toplam_yolcu,
            "doluluk_orani":       tren.doluluk_orani,
            "oturan_oncelikli":    tren.oturan_oncelikli,
            "oturan_normal":       tren.oturan_normal,
            "ayakta_oncelikli":    tren.ayakta_oncelikli,
            "ayakta_normal":       tren.ayakta_normal,
            "bekleme_suresi":      round(bekleme_suresi, 2),
            "ariza_gecikme":       gecikme,
            "alt_rota_giden":      giden_onc + giden_norm,
        })

        yield env.timeout(1)


# ── Ana Simülasyon ──────────────────────────────────────────────────────────────

def run_simulation(
    sim_input: pd.DataFrame,
    sefer_araligi_dk: int       = 5,
    tren_sayisi: int             = 12,
    ariza_gecikme: int           = 0,
    ariza_istasyon: str          = "",
    alt_rota_orani: float        = 0.0,
    yogunluk_carpan: float       = 1.0,
    nezaket_orani: float         = 0.5,
) -> pd.DataFrame:
    env              = simpy.Environment()
    sonuclar         = []
    aylik_puan       = [0]
    bekleme_havuzu   = {}

    for tren_no in range(1, tren_sayisi + 1):
        env.process(
            tren_seferi(
                env                  = env,
                sim_input            = sim_input,
                tren_no              = tren_no,
                tren_sayisi          = tren_sayisi,
                sefer_araligi_dk     = sefer_araligi_dk,
                ariza_gecikme        = ariza_gecikme,
                ariza_istasyon       = ariza_istasyon,
                alt_rota_orani       = alt_rota_orani,
                yogunluk_carpan      = yogunluk_carpan,
                nezaket_orani        = nezaket_orani,
                sonuclar             = sonuclar,
                aylik_puan_container = aylik_puan,
                bekleme_havuzu       = bekleme_havuzu,
            )
        )

    env.run()
    return pd.DataFrame(sonuclar)


# ── Metrik Özeti ──────────────────────────────────────────────────────────────────

def compute_sim_metrics(sim_df: pd.DataFrame) -> dict:
    if sim_df.empty:
        return {}

    toplam_binen   = int(sim_df["binen_oncelikli"].sum() + sim_df["binen_normal"].sum())
    toplam_bnemyen = int(sim_df["binemeyen_oncelikli"].sum() + sim_df["binemeyen_normal"].sum())
    maks_doluluk   = float(sim_df["doluluk_orani"].max())
    ort_bekleme    = float(sim_df["bekleme_suresi"].mean())
    maks_puan      = int(sim_df["aylik_puan"].max())
    toplam_yer     = int(sim_df["yer_verme_sayisi"].sum())
    toplam_alt     = int(sim_df["alt_rota_giden"].sum())
    maks_ayakta_onc = int(sim_df["ayakta_oncelikli"].max())
    maks_ayakta = int((sim_df["ayakta_oncelikli"] + sim_df["ayakta_normal"]).max())

    indirim20  = maks_puan // ESIK_YUZDE20
    indirim50  = maks_puan // ESIK_YUZDE50
    ucretsiz   = maks_puan // ESIK_UCRETSIZ

    maliyet20  = round(indirim20 * TAM_UCRET * 0.20, 2)
    maliyet50  = round(indirim50 * TAM_UCRET * 0.50, 2)
    maliyet_fr = round(ucretsiz  * TAM_UCRET,        2)

    return {
        "toplam_binen":        toplam_binen,
        "toplam_binemeyen":    toplam_bnemyen,
        "binis_orani_pct":     round(toplam_binen / max(toplam_binen + toplam_bnemyen, 1) * 100, 1),
        "maks_doluluk_pct":    maks_doluluk,
        "ort_bekleme_dk":      round(ort_bekleme, 2),
        "aylik_puan":          maks_puan,
        "toplam_yer_verme":    toplam_yer,
        "toplam_alt_rota":     toplam_alt,
        "maks_ayakta_oncelikli": maks_ayakta_onc,
        "maks_ayakta":         maks_ayakta,
        "indirim20_adet":      indirim20,
        "indirim50_adet":      indirim50,
        "ucretsiz_adet":       ucretsiz,
        "maliyet20_tl":        maliyet20,
        "maliyet50_tl":        maliyet50,
        "maliyet_fr_tl":       maliyet_fr,
    }
