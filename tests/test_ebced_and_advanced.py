"""
Fasl-ı Fuzûlî - Ebced-i Kebîr, Telmih, Mazmun, Cinas, İrsâl-i Mesel ve Muammâ Test Süiti v5.0
"""

import sys
from pathlib import Path

# Add project root to sys.path
sys.path.insert(0, str(Path(__file__).parent.parent))

import unittest
from araclar.api import FuzuliCorpus


class TestEbcedAndAdvancedPoetics(unittest.TestCase):
    def setUp(self):
        self.corpus = FuzuliCorpus()

    def test_ebced_hesabi_fuzuli(self):
        """Fuzûlî mahlasının ve kelimelerin ebced hesabını test eder."""
        res = self.corpus.ebced_hesapla("Ali")
        self.assertNotIn("hata", res)
        # Ayn(70) + Lam(30) + Ya(10) = 110 (Latin eşleşmesinde ~)
        self.assertTrue(res["toplam_ebced"] > 0)
        self.assertTrue(len(res["kelimeler"]) > 0)

    def test_ebced_tarih_eslesmesi(self):
        """Ebced hesabı tarihi eşleşmelerini test eder."""
        res = self.corpus.ebced_hesapla("Geçti Fuzûlî")
        self.assertNotIn("hata", res)
        self.assertIsInstance(res["tarih_eslesmeleri"], list)

    def test_ebced_bos_girdi(self):
        """Boş girdi durumunda hata yakalamayı test eder."""
        res = self.corpus.ebced_hesapla("")
        self.assertIn("hata", res)

    def test_telmih_analizi(self):
        """Mecnûn, Leylâ, Kerbelâ, Yûsuf ve Hızır telmihlerini test eder."""
        misra = "Mende Mecnûn'dan füzûn âşıklık isti'dâdı var"
        res = self.corpus.telmih_analiz(misra)
        self.assertTrue(res["telmih_sayisi"] >= 1)
        self.assertTrue(any("Mecnûn" in t["kissa"] for t in res["telmihler"]))

        beyit_kerbela = "Kerbelâ deştinde cân virmiş susuz ol gonca-fem"
        res_kerbela = self.corpus.telmih_analiz(beyit_kerbela)
        self.assertTrue(any("Kerbelâ" in t["kissa"] for t in res_kerbela["telmihler"]))

    def test_mazmun_analizi(self):
        """Serv-i revân, tîr-i gamze, kâkül mazmunlarını test eder."""
        beyit = "Kāmetin serv-i revândır kâkülün müşg-i Hoten / Kaşın kemânı âşıka tîr-i kazâ imiş"
        res = self.corpus.mazmun_analiz(beyit)
        self.assertTrue(res["mazmun_sayisi"] >= 2)
        mazmun_adlari = [m["mazmun"] for m in res["mazmunlar"]]
        self.assertTrue(any("Serv" in m or "Boy" in m for m in mazmun_adlari))
        self.assertTrue(any("Kemân" in m or "Kaş" in m for m in mazmun_adlari))

    def test_cinas_analizi(self):
        """Cinaslı ifadelerin tespitini test eder."""
        metin = "Gül yüzünde güller açmış gül ey bülbül gül"
        res = self.corpus.cinas_analiz(metin)
        self.assertTrue(res["cinas_var_mi"])
        self.assertTrue(len(res["bulunanlar"]) > 0)

    def test_irsal_i_mesel_analizi(self):
        """İrsâl-i Mesel (atasözü ve vecize) tespitini test eder."""
        metin = "Şi'r-i bî-ilm esâssız dîvâr olur ve esâssız dîvâr gâyetde bî-i'tibâr olur."
        res = self.corpus.irsal_i_mesel_analiz(metin)
        self.assertTrue(res["mesel_var_mi"])
        self.assertTrue(len(res["meseller"]) > 0)

    def test_aruz_kusurlari_ve_sanatlari(self):
        """Vasl (Ulama) ve Med fonetik tasarruflarını test eder."""
        misra = "Sâçma ey göz eşkden gönlümdeki odlara su"
        res = self.corpus.aruz_kusurlari_ve_sanatlari(misra)
        self.assertIn("tasarruflar", res)
        self.assertTrue(len(res["tasarruflar"]) > 0)

    def test_muammalar(self):
        """Muammâ kayıtlarını ve çözüm ipuçlarını test eder."""
        muammalar = self.corpus.muammalar
        self.assertEqual(len(muammalar), 5)

        m1 = self.corpus.muamma_getir(1)
        self.assertIsNotNone(m1)
        self.assertIn("Alî", m1["gizlenen_isim"])
        self.assertEqual(m1["ebced_degeri"], 110)


if __name__ == "__main__":
    unittest.main()
