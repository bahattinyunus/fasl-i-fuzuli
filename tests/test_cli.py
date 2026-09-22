"""
Fasl-ı Fuzûlî - Komut Satırı Arayüzü (CLI) Kapsamlı Test Süiti v5.0
"""

import sys
from pathlib import Path

# Add project root to sys.path
sys.path.insert(0, str(Path(__file__).parent.parent))

import unittest
from unittest.mock import patch
import io
from araclar.api import FuzuliCorpus
from araclar import fuzuli_cli


class TestCLICommands(unittest.TestCase):
    def setUp(self):
        self.corpus = FuzuliCorpus()

    def test_cmd_fal(self):
        """'fal' komutunu test eder."""
        captured = io.StringIO()
        with patch("sys.stdout", captured):
            fuzuli_cli.cmd_fal(self.corpus)
        output = captured.getvalue()
        self.assertIn("FÂL-I FUZÛLÎ", output)
        self.assertIn("Şerh", output)

    def test_cmd_gazel_liste(self):
        """'gazel' liste komutunu test eder."""
        captured = io.StringIO()
        with patch("sys.stdout", captured):
            fuzuli_cli.cmd_gazel(self.corpus)
        output = captured.getvalue()
        self.assertIn("MEVCUT GAZEL LİSTESİ", output)
        self.assertIn("beni-candan-usandirdi", output)

    def test_cmd_gazel_oku(self):
        """'gazel [id]' komutunu test eder."""
        captured = io.StringIO()
        with patch("sys.stdout", captured):
            fuzuli_cli.cmd_gazel(self.corpus, "beni-candan-usandirdi")
        output = captured.getvalue()
        self.assertIn("CANDAN USANDIRDI", output)
        self.assertIn("Vezin", output)

    def test_cmd_su_kasidesi(self):
        """'su-kasidesi' komutunu test eder."""
        captured = io.StringIO()
        with patch("sys.stdout", captured):
            fuzuli_cli.cmd_su_kasidesi(self.corpus)
        output = captured.getvalue()
        self.assertIn("Su Kasîdesi", output)

    def test_cmd_eser(self):
        """'eser' komutunu test eder."""
        captured = io.StringIO()
        with patch("sys.stdout", captured):
            fuzuli_cli.cmd_eser(self.corpus, "sikayetname")
        output = captured.getvalue()
        self.assertIn("Selâm verdim", output)

    def test_cmd_rubai(self):
        """'rubai' komutunu test eder."""
        captured = io.StringIO()
        with patch("sys.stdout", captured):
            fuzuli_cli.cmd_rubai(self.corpus, "1")
        output = captured.getvalue()
        self.assertIn("RÜBÂİLER", output)

    def test_cmd_aruz(self):
        """'aruz' komutunu test eder."""
        captured = io.StringIO()
        with patch("sys.stdout", captured):
            fuzuli_cli.cmd_aruz(self.corpus, "Beni cândan usandırdı cefâdan yâr usanmaz mı")
        output = captured.getvalue()
        self.assertIn("ARUZ VEZNİ", output)
        self.assertIn("Tahmin Edilen Kalıp", output)

    def test_cmd_takti(self):
        """'takti' komutunu test eder."""
        captured = io.StringIO()
        with patch("sys.stdout", captured):
            fuzuli_cli.cmd_takti(self.corpus, "Beni cândan usandırdı cefâdan yâr usanmaz mı")
        output = captured.getvalue()
        self.assertIn("ARUZ TAKTÎ'", output)

    def test_cmd_kafiye(self):
        """'kafiye' komutunu test eder."""
        captured = io.StringIO()
        with patch("sys.stdout", captured):
            fuzuli_cli.cmd_kafiye(self.corpus, "Beni cândan usandırdı / Felekler yandı âhımdan")
        output = captured.getvalue()
        self.assertIn("KAFİYE VE REDİF", output)

    def test_cmd_ebced(self):
        """'ebced' komutunu test eder."""
        captured = io.StringIO()
        with patch("sys.stdout", captured):
            fuzuli_cli.cmd_ebced(self.corpus, "Fuzûlî")
        output = captured.getvalue()
        self.assertIn("EBCED-İ KEBÎR", output)
        self.assertIn("Toplam Ebced", output)

    def test_cmd_telmih(self):
        """'telmih' komutunu test eder."""
        captured = io.StringIO()
        with patch("sys.stdout", captured):
            fuzuli_cli.cmd_telmih(self.corpus, "Mende Mecnûn'dan füzûn âşıklık isti'dâdı var")
        output = captured.getvalue()
        self.assertIn("TELMİH", output)

    def test_cmd_mazmun(self):
        """'mazmun' komutunu test eder."""
        captured = io.StringIO()
        with patch("sys.stdout", captured):
            fuzuli_cli.cmd_mazmun(self.corpus, "Kāmetin serv-i revândır")
        output = captured.getvalue()
        self.assertIn("MAZMUN", output)

    def test_cmd_cinas(self):
        """'cinas' komutunu test eder."""
        captured = io.StringIO()
        with patch("sys.stdout", captured):
            fuzuli_cli.cmd_cinas(self.corpus, "Gül yüzünde güller açmış gül ey bülbül gül")
        output = captured.getvalue()
        self.assertIn("CİNAS", output)

    def test_cmd_irsal(self):
        """'irsal' komutunu test eder."""
        captured = io.StringIO()
        with patch("sys.stdout", captured):
            fuzuli_cli.cmd_irsal(self.corpus, "Şi'r-i bî-ilm esâssız dîvâr olur")
        output = captured.getvalue()
        self.assertIn("İRSÂL-İ MESEL", output)

    def test_cmd_muamma(self):
        """'muamma' komutunu test eder."""
        captured = io.StringIO()
        with patch("sys.stdout", captured):
            fuzuli_cli.cmd_muamma(self.corpus, "1")
        output = captured.getvalue()
        self.assertIn("MUAMMÂ", output)

    def test_cmd_sanat(self):
        """'sanat' komutunu test eder."""
        captured = io.StringIO()
        with patch("sys.stdout", captured):
            fuzuli_cli.cmd_sanat(self.corpus, "Sâçma ey göz eşkden gönlümdeki odlara su")
        output = captured.getvalue()
        self.assertIn("EDEBÎ SANAT", output)

    def test_cmd_musammat(self):
        """'musammat' komutunu test eder."""
        captured = io.StringIO()
        with patch("sys.stdout", captured):
            fuzuli_cli.cmd_musammat(self.corpus, "Şeb-i hicrân yanar cânım döker kan çeşm-i giryânım")
        output = captured.getvalue()
        self.assertIn("MUSAMMAT GAZEL", output)

    def test_cmd_nazire(self):
        """'nazire' komutunu test eder."""
        captured = io.StringIO()
        with patch("sys.stdout", captured):
            fuzuli_cli.cmd_nazire(self.corpus, "Mef'ûlü / Mefâ'îlü / Mefâ'îlü / Fâ'ûlün")
        output = captured.getvalue()
        self.assertIn("NAZÎRE", output)

    def test_cmd_tezkire(self):
        """'tezkire' komutunu test eder."""
        captured = io.StringIO()
        with patch("sys.stdout", captured):
            fuzuli_cli.cmd_tezkire(self.corpus, "Ahdî")
        output = captured.getvalue()
        self.assertIn("TEZKİRELERİNDE", output)

    def test_cmd_kart(self):
        """'kart' komutunu test eder."""
        captured = io.StringIO()
        with patch("sys.stdout", captured):
            fuzuli_cli.cmd_kart(self.corpus)
        output = captured.getvalue()
        self.assertIn("FASL-I FUZÛLÎ", output)

    def test_cmd_istatistik(self):
        """'istatistik' komutunu test eder."""
        captured = io.StringIO()
        with patch("sys.stdout", captured):
            fuzuli_cli.cmd_istatistik(self.corpus)
        output = captured.getvalue()
        self.assertIn("İSTATİSTİKLERİ", output)

    def test_cmd_ara(self):
        """'ara' komutunu test eder."""
        captured = io.StringIO()
        with patch("sys.stdout", captured):
            fuzuli_cli.cmd_ara(self.corpus, "mecnun")
        output = captured.getvalue()
        self.assertIn("ARAMA SONUÇLARI", output)

    def test_cmd_lugat(self):
        """'lugat' komutunu test eder."""
        captured = io.StringIO()
        with patch("sys.stdout", captured):
            fuzuli_cli.cmd_lugat(self.corpus, "Rind")
        output = captured.getvalue()
        self.assertIn("KAVRAM: Rind", output)

    def test_cmd_export(self):
        """'export' komutunu test eder."""
        captured = io.StringIO()
        with patch("sys.stdout", captured):
            fuzuli_cli.cmd_export(self.corpus, "json")
        output = captured.getvalue()
        self.assertIn("Molla", output)

    def test_cmd_bilgi(self):
        """'bilgi' komutunu test eder."""
        captured = io.StringIO()
        with patch("sys.stdout", captured):
            fuzuli_cli.cmd_bilgi(self.corpus)
        output = captured.getvalue()
        self.assertIn("ŞÂİR VE KÜLLİYÂT HAKKINDA", output)


if __name__ == "__main__":
    unittest.main()
