"""
Fasl-ı Fuzûlî Külliyâtı - Veri Tabanı, Poetik Analiz ve Belâgat Motoru v5.0
"""

import json
import random
import re
from pathlib import Path
from typing import List, Dict, Any, Optional, Tuple, Set

CORPUS_PATH = Path(__file__).parent / "corpus.json"
WEB_DIR = Path(__file__).parent.parent / "web"


def norm_text(s: str) -> str:
    """Arama ve sorgularda şapkalı/aksanlı harfleri yumuşatarak eşleşmeyi artırır."""
    if not s:
        return ""
    trans = str.maketrans("âîûÂÎÛıİşŞçÇğĞöÖüÜ", "aiuaiuiissccggoouu")
    return s.lower().translate(trans)


def load_corpus() -> Dict[str, Any]:
    """Corpus JSON veri tabanını yükler."""
    with open(CORPUS_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def hecele(kelime: str) -> List[str]:
    """Türkçe ve Osmanlıca transkripsiyonlu kelimeleri hecelerine ayırır."""
    unluler = set("aeıioöuüAEIİOÖUÜâîûÂÎÛ")
    if not kelime:
        return []

    vowel_indices = [i for i, c in enumerate(kelime) if c in unluler]
    if not vowel_indices:
        return [kelime]

    heceler = []
    start = 0
    for idx in range(len(vowel_indices)):
        v_curr = vowel_indices[idx]
        if idx == len(vowel_indices) - 1:
            heceler.append(kelime[start:])
        else:
            v_next = vowel_indices[idx + 1]
            consonants_count = v_next - v_curr - 1
            if consonants_count <= 1:
                split_point = v_curr + 1
            else:
                split_point = v_next - 1
            heceler.append(kelime[start:split_point])
            start = split_point
    return heceler


# =========================================================================
# EBCED-İ KEBÎR (HİSÂB-I CÜMEL) TABLOSU VE TARİHİ EŞLEŞMELER
# =========================================================================

EBCED_TABLOSU: Dict[str, int] = {
    # Elif & Hemze
    "ا": 1, "a": 1, "e": 1, "â": 1, "á": 1, "é": 1, "i": 1, "ı": 1, "u": 1, "ü": 1, "o": 1, "ö": 1,
    # Be & Pe
    "ب": 2, "b": 2, "p": 2, "پ": 2,
    # Cim & Çim
    "ج": 3, "c": 3, "ç": 3, "چ": 3,
    # Dal
    "د": 4, "d": 4,
    # He
    "ه": 5, "h": 5, "ah": 5, "eh": 5,
    # Vav
    "و": 6, "v": 6, "w": 6, "û": 6,
    # Ze & Je
    "ز": 7, "z": 7, "j": 7, "ژ": 7,
    # Ha (Hıttî)
    "ح": 8, "ḥ": 8,
    # Tı (Tâyî)
    "ط": 9, "t": 9, "ṭ": 9,
    # Ye
    "ی": 10, "ي": 10, "y": 10, "î": 10,
    # Kef & Gef & Nef
    "ك": 20, "ک": 20, "k": 20, "g": 20, "g̃": 20, "ñ": 20, "گ": 20, "ڭ": 20,
    # Lam
    "ل": 30, "l": 30,
    # Mim
    "م": 40, "m": 40,
    # Nun
    "ن": 50, "n": 50,
    # Sin
    "س": 60, "s": 60,
    # Ayn
    "ع": 70, "'": 70, "`": 70, "‘": 70, "’": 70,
    # Fe
    "ف": 80, "f": 80,
    # Sad
    "ص": 90, "ṣ": 90,
    # Kaf
    "ق": 100, "q": 100,
    # Rı
    "ر": 200, "r": 200,
    # Şın
    "ش": 300, "ş": 300, "sh": 300,
    # Te
    "ت": 400, "te": 400,
    # Se (Pelteks)
    "ث": 500, "s̱": 500,
    # Hı (Noktalı)
    "خ": 600, "ḫ": 600, "kh": 600,
    # Zel
    "ذ": 700, "ẕ": 700,
    # Dad
    "ض": 800, "ż": 800,
    # Zı
    "ظ": 900, "ẓ": 900,
    # Gayn
    "غ": 1000, "ğ": 1000, "ġ": 1000, "gh": 1000
}

TARIH_ESLESMELERI: List[Dict[str, Any]] = [
    {"hicri": 941, "miladi": 1534, "olay": "Kânûnî Sultan Süleyman'ın Bağdat'ı Fethi ve Fuzûlî'nin Padişah'a Kasideler Sunması"},
    {"hicri": 944, "miladi": 1537, "olay": "Beng ü Bâde Mesnevisinin Şah İsmail'e Takdim Tarihi Çevresi"},
    {"hicri": 963, "miladi": 1556, "olay": "Şâir-i Âzam Molla Fuzûlî'nin Kerbelâ'da Vefâtı (Tarih düşürme: 'Geçti Fuzûlî')"},
    {"hicri": 900, "miladi": 1494, "olay": "Fuzûlî'nin Gençlik Yılları ve İlk Şiir Tahsili"},
    {"hicri": 940, "miladi": 1533, "olay": "Leylâ vü Mecnûn Mesnevisinin İkmal Edildiği Dönem"},
    {"hicri": 110, "miladi": 728, "olay": "İsm-i Alî (ع = 70, ل = 30, ی = 10 -> Toplam: 110)"},
    {"hicri": 92, "miladi": 710, "olay": "İsm-i Muhammed (م = 40, ح = 8, م = 40, د = 4 -> Toplam: 92)"}
]


# =========================================================================
# EDEBÎ SANATLAR, TELMİH, MAZMUN, TEZAT VE TENASÜP KÜMELERİ
# =========================================================================

TEZAT_CIFTLERI = [
    ({"can", "ten"}, "Can (ruh) ve ten (beden) zıtlığı"),
    ({"yâr", "ağyâr", "agyar"}, "Yâr (sevgili) ve ağyâr (yabancılar/düşmanlar) zıtlığı"),
    ({"vuslat", "hicran", "firkat"}, "Vuslat (kavuşma) ve hicran (ayrılık) zıtlığı"),
    ({"gece", "gündüz", "şeb", "ruz"}, "Gece ve gündüz zıtlığı"),
    ({"ağlamak", "gülmek", "giryan", "handan", "buka", "hande"}, "Ağlamak ve gülmek zıtlığı"),
    ({"zehir", "şeker", "zehr", "şehd"}, "Acı zehir ve tatlı şeker zıtlığı"),
    ({"ateş", "su", "od", "âb"}, "Ateş (od) ve su (âb) zıtlığı"),
    ({"gül", "har", "hâr", "diken"}, "Gül ve diken (hâr) zıtlığı"),
    ({"bimar", "bîmâr", "sıhhat", "derman", "şifa"}, "Hastalık ve sıhhat/derman zıtlığı"),
    ({"fakr", "devlet", "gına"}, "Fakirlik ve zenginlik/devlet zıtlığı"),
    ({"akıl", "akl", "cünun", "cinnet", "şeyda", "divane"}, "Akıl ve divanelik/çılgınlık zıtlığı"),
    ({"zâhid", "zahid", "rind"}, "Kaba sofu (zâhid) ve rind zıtlığı"),
    ({"gam", "safâ", "safa", "şâd"}, "Gam ve safâ/şâd (huzur/neşe) zıtlığı"),
    ({"yanmak", "usanmak"}, "Yanmak (hararet) ve usanmak (bıkıp soğumak) tezat ve tenasübü"),
    ({"uyanmak", "uyarmak", "halk", "karâ baht"}, "Uyanmak ve uyarmak zıtlığı"),
    ({"şâh", "kul", "hüsrevân", "esîr", "bende"}, "Şâh ve kul/esîr/bende zıtlığı"),
    ({"mukayyed", "âzâd"}, "Bağlı (esir) ve serbest (hür) zıtlığı"),
    ({"keder", "safâ"}, "Keder ve safâ zıtlığı")
]

TENASUP_KUMELERI = [
    ("Su ve Gözyaşı Kümesi", {"su", "eşk", "çeşm", "bahr", "derya", "deryâ", "gözyaşı", "seyl", "ırmak", "cûy", "bulanmak", "kûze"}),
    ("Ateş ve Hararet Kümesi", {"ateş", "âteş", "od", "şem'", "şem", "yanmak", "kül", "dûd", "şûle", "tâb", "harâret", "şeb-i hicrân", "ahker", "sûzân"}),
    ("Gül ve Gülistan Kümesi", {"gül", "bülbül", "diken", "hâr", "bâğ", "çemen", "bostân", "gonca", "gül-berg", "fasl-ı gül", "bağbân", "gülşen"}),
    ("Tabip ve Derman Kümesi", {"tabîb", "tabib", "hekim", "derd", "derdim", "devâ", "dermân", "derman", "bîmâr", "maraz", "şifâ", "helâk"}),
    ("Meyhane ve Rindlik Kümesi", {"mey", "bâde", "sâkî", "sâkıyâ", "câm", "kadeh", "hum", "harâbât", "mest", "sermest", "pîr-i mugân", "engûr"})
]

TELMIH_KUMELERI = [
    ("Leylâ vü Mecnûn Kıssası", ["mecnûn", "mecnun", "leylâ", "leyla", "kays", "necd"], "Aşkın çölünde aklını yitiren Mecnûn (Kays) ve Leylâ kıssasına telmih."),
    ("Yûsuf u Züleyhâ & Ken'ân", ["yûsuf", "yusuf", "züleyhâ", "zuleyha", "ken'ân", "kenan", "ya'kûb", "yakub", "çâh-ı ken'ân", "pîrehen"], "Hz. Yûsuf'un güzelliği, kuyuya atılması, Züleyhâ'nın aşkı ve Ya'kûb'un hüznüne telmih."),
    ("Ferhâd u Şîrîn & Bîsütûn", ["ferhâd", "ferhad", "şîrîn", "sirin", "bîsütûn", "bisutun", "külünk", "hüsrev"], "Aşkı uğruna Bîsütûn dağını delen Ferhâd ve Şîrîn aşkına telmih."),
    ("Kerbelâ & Şühedâ-yı Kerbelâ", ["kerbelâ", "kerbela", "hüseyin", "huseyin", "şehîd-i kerbelâ", "deşt-i kerbelâ", "furat", "fırat"], "Hz. Hüseyin ve Kerbelâ şehitlerinin susuzluk ve mazlumiyetine telmih."),
    ("Mansûr-ı Hallâc & Ene'l-Hakk", ["mansûr", "mansur", "ene'l-hakk", "dâr-ı fenâ", "enel-hak"], "Vahdet-i Vücûd sırrı uğruna dâra asılan Hallâc-ı Mansûr'a telmih."),
    ("Mûsâ & Tûr-ı Sînâ", ["mûsâ", "musa", "tûr", "tur-ı sîna", "kelîmullâh", "tecellî", "asâ"], "Hz. Mûsâ'nın Tûr dağındaki ilahi tecellisine ve asasına telmih."),
    ("Îsâ & Nefes / İhyâ", ["îsâ", "isa", "mesîh", "mesih", "nefes-i îsâ", "ihyâ", "meryem"], "Hz. Îsâ'nın ölüleri dirilten nefesi ve şifasına telmih."),
    ("Hızır & Âb-ı Hayât", ["hızır", "hizir", "âb-ı hayât", "ab-ı hayat", "zülümât", "zulümat", "ilyâs", "iskender"], "Karanlıklar ülkesinde ölümsüzlük suyunu (Âb-ı Hayât) bulan Hızır ve İskender kıssasına telmih."),
    ("Nemrûd & İbrâhîm (Gülşen)", ["nemrûd", "nemrud", "ibrâhîm", "ibrahim", "halîl", "halilullah", "nâr-ı nemrûd"], "Hz. İbrâhîm'in Nemrûd'un ateşine atılması ve ateşin gül bahçesine dönmesine telmih."),
    ("Süleymân & Mühr / Mûr", ["süleymân", "suleyman", "mühr-i süleymân", "belkıs", "mûr", "karınca", "âsaf"], "Hz. Süleyman'ın saltanatı, mührü, Belkıs ve karınca (mûr) ile konuşmasına telmih."),
    ("Cemşîd & Câm-ı Cem", ["cem", "cemşîd", "câm-ı cem", "kadeh-i cem"], "İçinde bütün alemin halleri görünen efsanevi Câm-ı Cem kadehine telmih.")
]

MAZMUN_KUMELERI = [
    ("Kaş ➔ Kemân / Hilâl / Mihrâb", ["kemân", "keman", "hilâl", "hilal", "mihrâb", "mihrab", "kaş"], "Sevgilinin kavisli kaşları kemana (yaya), hilale ve kıblegah mihrabına benzetilir."),
    ("Kirpik / Gamze ➔ Tîr / Hadeng / Sinân (Ok)", ["tîr", "tir", "hadeng", "gamze", "müjgân", "kirpik", "sinân"], "Sevgilinin can alıcı bakışları ve kirpikleri aşığın bağrını delen oklara benzetilir."),
    ("Dudak / Ağız ➔ Gonca / La'l / Âb-ı Hayât", ["gonca", "la'l", "lal", "şehd", "nokta", "hokka", "dudak", "fem"], "Sevgilinin dudağı ve ağzı açılmamış goncaya, kırmızı la'l taşına ve can veren Âb-ı Hayât'a teşbih edilir."),
    ("Boy / Kâmet ➔ Serv-i Revân / Tûbâ / Elif", ["serv-i revân", "serv", "servi", "tûbâ", "tuba", "kāmet", "elif"], "Sevgilinin düzgün, uzun ve salınan boyu serviye, cennetteki Tûbâ ağacına ve Elif harfine benzetilir."),
    ("Saç / Zülf ➔ Dâm (Tuzak) / Kemend / Şeb (Gece)", ["zülf", "zulf", "kâkül", "kakul", "dâm", "kemend", "selâsil", "müşg-i hoten"], "Sevgilinin siyah saçları aşığın gönül kuşunu avlayan tuzağa, kementlere ve Hoten miskine benzetilir."),
    ("Yanak / Ruhsâr ➔ Gül / Gülşen / Mushaf", ["ruhsâr", "ruhsar", "gül-i ruhsâr", "gül-berg", "izâr", "lâle"], "Sevgilinin yanağı gül yaprağına, laleye ve güzellik mushafına teşbih edilir."),
    ("Göz / Çeşm ➔ Nergis / Bîmâr / Câdû / Cellâd", ["çeşm", "cesm", "nergis", "şehlâ", "câdû", "bîmâr"], "Sevgilinin gözleri mahmur nergise, büyücüye (câdû) ve can alan cellada benzetilir."),
    ("Âşık ➔ Bülbül / Pervâne / Şem' Tek Yanan", ["bülbül", "bulbul", "pervâne", "pervane", "şem' tek", "şeydâ"], "Âşık, gül için feryat eden bülbüle ve mum alevinde can veren pervâneye teşbih edilir.")
]

IRSAL_I_MESEL_IPUCLARI = [
    ("esâssız dîvâr", "İlimsiz şiir temelsiz duvara benzer vecizesi."),
    ("cân terki sa'âdet", "Aşk yolunda candan vazgeçmenin en yüce saadet olduğu hikmeti."),
    ("kem söz", "Kötü sözün sahibine ait olduğu darb-ı meseli."),
    ("el elden üstündür", "Her kudretin üzerinde bir kudret bulunduğu meseli."),
    ("sabır ile", "Sabrın zafer getirdiği atasözü."),
    ("dost bî-vefâ", "Dünyanın vefasızlığı ve feleğin insafsızlığı hikmetli tespiti."),
    ("ağlatma beni", "Mazlumun ahının yerde kalmayacağı hikmeti.")
]

CINAS_IPUCLARI = [
    ("yâr", "Yâr (sevgili) ve yarmak (bölmek) / yâr (uçurum) cinası"),
    ("gül", "Gül (çiçek) ve gülmek eylemi cinası"),
    ("bâğ", "Bâğ (bahçe) ve bağ (düğüm/zincir) cinası"),
    ("kan", "Kan (kırmızı sıvı) ve kanmak (doymak) cinası"),
    ("yandı", "Yanmak (tutuşmak) ve yan (taraf) cinası"),
    ("ben", "Ben (nefis/şahıs) ve yüzde çıkan siyah leke (hâl/ben) cinası"),
    ("dil", "Dil (lisan) ve Dil (gönül/yürek) cinası")
]

ISTIFHAM_EDATLARI = ["mı", "mi", "mu", "mü", "nedür", "nedir", "kim", "kanda", "nice", "niçin", "hangi", "aceb"]
NIDA_EDATLARI = ["ey", "yâ", "ayâ", "heyhât", "yâ rab", "habîbim", "sâkıyâ", "efendim", "sultânım"]
MUBALAGA_KALIPLARI = ["felekler yandı", "taş deler", "âlem tutuştu", "kan döker", "halkı uyârır", "efgānım", "bî-hadd", "cân lebe", "nice bin belâ", "ömrlerdir muttasıl"]

HUSNI_TALIL_IPUCLARI = [
    ("odlara su", "Aşk ateşini söndürmek maksadıyla gözyaşı dökülmesi"),
    ("başını taştan taşa", "Ayağına yüz sürebilmek için suyun taştan taşa baş vurup akması"),
    ("hâk-i pây", "Sevgilinin bastığı toprağa erişme arzusu"),
    ("bulanmaz mı", "Akar suların sevgilinin gül yanağını görüp coşup bulanması"),
    ("ayağına yüz sürmek", "Suyun veya rüzgarın sevgilinin ayağına varmak istemesi"),
    ("felekler yandı âhımdan", "Âh ateşi sebebiyle feleklerin tutuşması"),
    ("yüzün görsün safâ bulsun", "Ayrılık ızdırabının sevgilinin cemaliyle dinmesi"),
    ("bağbân", "Bahçıvanın bir tek gül yaprağı için çukurlara su akıtması")
]

TESBIH_IPUCLARI = [
    (" tek ", "Gibi / benzeme edatı (şem' tek, mecnun tek)"),
    ("veş", "Gibi edatı (şem'-veş, gonca-veş)"),
    ("çü ", "Gibi / sanki benzetme edatı"),
    ("misâl", "Örnek / benzer edatı"),
    ("benzer", "Benzeme fiili"),
    ("mânend", "Benzer edatı"),
    ("serv-i", "Servi gibi uzun ve düzgün boy (Teşbih-i Belîğ)"),
    ("murg-ı dil", "Gönül kuşu (Teşbih-i Belîğ)"),
    ("meh-likā", "Ay yüzlü sevgili (Teşbih-i Belîğ)"),
    ("tîr-i gamze", "Gamze oku (Teşbih / İstiare)"),
    ("dâm-ı zülf", "Saç tuzağı (Teşbih-i Belîğ)"),
    ("perî-rû", "Peri yüzlü güzel (Teşbih-i Belîğ)"),
    ("gül-i ruhsâr", "Gül yanak (Teşbih-i Belîğ)"),
    ("müşg-i hoten", "Hoten miski gibi mis kokulu siyah saç (Teşbih-i Belîğ)"),
    ("selâsil-i zülf", "Saç zincirleri (Teşbih-i Belîğ)")
]

TESHIS_IPUCLARI = [
    ("su", ["gezer", "akar", "başını taştan", "ağlar", "usanmaz", "seyl", "durmaz", "yüz sür"], "Su unsuruna canlı gibi baş vurup gezme veya ağlama yüklenmiştir."),
    ("felek", ["yandı", "döner", "bî-rahm", "rehm kılmaz", "sitem", "bî-vefâ"], "Feleğe (kadere) acımasızlık ve can yakıcılık yüklenmiştir."),
    ("gönül", ["deli", "ey gönül", "ta'n eyleme", "divâne", "usanmaz", "bî-çâre", "yandı", "mukayyed", "esîr"], "Gönül bir insan gibi muhatap alınıp uyarılmış veya esir kılınmıştır."),
    ("baht", ["uyanmaz mı", "karâ baht", "uyur", "hâb"], "Bahta (talihe) uyuma ve uyanma özelliği atfedilmiştir."),
    ("sabâ", ["sorma", "ey sabâ", "esme", "peygâm", "ahvâl"], "Sabah rüzgarı haberci ve dert ortağı bir canlı olarak tasvir edilmiştir."),
    ("şem'", ["yanar", "ağlar", "erir", "şem' tek", "yanmaz mı"], "Mum bir aşık gibi ağlayan ve eriyen bir varlık kılınmıştır.")
]

TECAHULI_ARIF_IPUCLARI = [
    "usanmaz mı", "yanmaz mı", "uyanmaz mı", "bilmez mi", "sanmaz mı",
    "bilmem", "aceb", "olmaya kim", "utanmaz mı", "ayb kılman", "halkı bîmâr sanır",
    "görgeç utanmaz mı", "bî-vefâ yâra irişmez mi", "dünyâ nedür"
]

ISTIKAK_KUMELERI = [
    ({"aşk", "âşık", "ma'şûk", "ışk", "uşşâk"}, "Aşk / Âşık / Ma'şûk (Aynı kökten türeyiş)"),
    ({"derd", "dermân"}, "Derd / Dermân türevleri"),
    ({"gam", "gam-hâr", "gam-nâk", "gamgîn", "gumûm"}, "Gam kökünden türeyenler"),
    ({"vefâ", "bî-vefâ", "vefâdâr"}, "Vefâ ve türevleri"),
    ({"cefâ", "bî-cefâ", "cefâ-kâr", "cefa"}, "Cefâ ve türevleri"),
    ({"hüküm", "hâkim", "hikmet", "hakîm"}, "H-K-M kökünden türeyenler"),
    ({"şevk", "müştâk", "iştiyâk"}, "Şevk / Müştâk türevleri"),
    ({"nazar", "nâzır", "manzara"}, "Nazar / Nâzır türevleri"),
    ({"vasl", "vuslat"}, "Vasl / Vuslat türevleri"),
    ({"hicr", "hicrân"}, "Hicr / Hicrân türevleri"),
    ({"sevdâ", "sevdâ-zede"}, "Sevdâ türevleri"),
    ({"mürüvvet", "mürüvvetsiz"}, "Mürüvvet ve türevleri"),
    ({"melek", "melek-sîret"}, "Melek ve melek-sîret türevleri")
]

RUCU_IPUCLARI = ["ne dedim", "hâşâ", "yok yok", "estağfirullah", "galat ettim", "belki", "hâşâ kim"]


class FuzuliCorpus:
    """Fasl-ı Fuzûlî Külliyâtı sorgulama, Ebced, Poetik ve Belâgat Motoru v5.0."""

    def __init__(self, data: Optional[Dict[str, Any]] = None):
        self.data = data or load_corpus()

    @property
    def sair(self) -> Dict[str, Any]:
        return self.data.get("sair", {})

    @property
    def gazeller(self) -> List[Dict[str, Any]]:
        return self.data.get("gazeller", [])

    @property
    def su_kasidesi(self) -> Dict[str, Any]:
        return self.data.get("su_kasidesi", {})

    @property
    def mesneviler(self) -> List[Dict[str, Any]]:
        return self.data.get("mesneviler", [])

    @property
    def mensur_eserler(self) -> List[Dict[str, Any]]:
        return self.data.get("mensur_eserler", [])

    @property
    def rubailer(self) -> List[Dict[str, Any]]:
        return self.data.get("rubailer_ve_kitalar", [])

    @property
    def hikmetli_sozler(self) -> List[Dict[str, str]]:
        return self.data.get("hikmetli_sozler", [])

    @property
    def lugat(self) -> Dict[str, str]:
        return self.data.get("lugat", {})

    @property
    def aruz_kaliplari(self) -> List[Dict[str, str]]:
        return self.data.get("aruz_kaliplari", [])

    @property
    def quiz_sorulari(self) -> List[Dict[str, Any]]:
        return self.data.get("quiz_sorulari", [])

    @property
    def tezkireler(self) -> List[Dict[str, Any]]:
        return self.data.get("tezkireler", [])

    @property
    def muammalar(self) -> List[Dict[str, Any]]:
        return self.data.get("muammalar", [])

    def fal_cek(self) -> Dict[str, Any]:
        """
        Fâl-i Fuzûlî: Külliyattan rastgele hikmetli bir beyit, kıt'a veya pasaj döner.
        """
        havuz: List[Dict[str, Any]] = []

        # Gazellerden beyitler
        for gazel in self.gazeller:
            for beyit in gazel.get("beyitler", []):
                havuz.append({
                    "tur": "Gazel",
                    "kaynak": f"Gazel: {gazel['baslik']} (Beyit #{beyit['no']})",
                    "vezin": gazel.get("vezin", ""),
                    "metin": beyit["turkce"],
                    "sadelesmis": beyit["sadelesmis"],
                    "sanatlar": beyit.get("sanatlar", [])
                })

        # Su Kasidesinden tüm 32 beyit
        sk_vezin = self.su_kasidesi.get("vezin", "Fâ'ilâtün / Fâ'ilâtün / Fâ'ilâtün / Fâ'ilün")
        for beyit in self.su_kasidesi.get("beyitler", []):
            havuz.append({
                "tur": "Su Kasîdesi",
                "kaynak": f"Su Kasîdesi (Beyit #{beyit['no']})",
                "vezin": sk_vezin,
                "metin": beyit["metin"],
                "sadelesmis": beyit["anlam"],
                "sanatlar": beyit.get("sanatlar", ["Na't-ı Şerif"])
            })

        # Hikmetli Sözler
        for soz in self.hikmetli_sozler:
            havuz.append({
                "tur": "Hikmetli Söz",
                "kaynak": soz["kaynak"],
                "vezin": "Hikemî / İrşad",
                "metin": soz["soz"],
                "sadelesmis": soz["anlam"],
                "sanatlar": ["Hikmet", "İrşad"]
            })

        # Rübâi ve Kıt'alar
        for r in self.rubailer:
            havuz.append({
                "tur": r.get("tur", "Rübâi"),
                "kaynak": f"{r.get('tur', 'Rübâi')} #{r.get('no', 1)}",
                "vezin": r.get("vezin", ""),
                "metin": r.get("metin", ""),
                "sadelesmis": r.get("anlam", ""),
                "sanatlar": ["Hikmet", "Tasavvuf"]
            })

        # Mesnevilerden pasajlar
        for mesnevi in self.mesneviler:
            for pasaj in mesnevi.get("pasajlar", []):
                havuz.append({
                    "tur": "Mesnevî",
                    "kaynak": f"{mesnevi['baslik']} - {pasaj['baslik']}",
                    "vezin": mesnevi.get("vezin", ""),
                    "metin": pasaj["metin"],
                    "sadelesmis": pasaj["anlam"],
                    "sanatlar": ["Mesnevî", "Alegori"]
                })

        if not havuz:
            return {
                "tur": "Hikmet",
                "kaynak": "Dîbâce",
                "vezin": "Mensur",
                "metin": "Şi'r-i bî-ilm esâssız dîvâr olur...",
                "sadelesmis": "İlimsiz şiir temelsiz duvara benzer.",
                "sanatlar": ["Hikmet"]
            }

        return random.choice(havuz)

    def gazel_getir(self, gazel_id_or_index: Any) -> Optional[Dict[str, Any]]:
        """ID veya sıra numarasına göre gazel getirir."""
        if isinstance(gazel_id_or_index, int):
            if 0 <= gazel_id_or_index < len(self.gazeller):
                return self.gazeller[gazel_id_or_index]
            return None

        query = str(gazel_id_or_index).lower().strip()
        for gazel in self.gazeller:
            if gazel["id"] == query or query in gazel["baslik"].lower():
                return gazel
        return None

    def eser_getir(self, eser_id: str) -> Optional[Dict[str, Any]]:
        """Mesnevi veya Mensur eseri ID/başlık ile getirir."""
        query = str(eser_id).lower().strip()

        if "su" in query or "kaside" in query:
            return {"tur": "kaside", "veri": self.su_kasidesi}

        for m in self.mesneviler:
            if m["id"] == query or query in m["baslik"].lower():
                return {"tur": "mesnevi", "veri": m}

        for me in self.mensur_eserler:
            if me["id"] == query or query in me["baslik"].lower():
                return {"tur": "mensur", "veri": me}

        return None

    def tezkire_getir(self, query: Optional[str] = None) -> List[Dict[str, Any]]:
        """Şuara tezkirelerindeki Fuzûlî bahislerini döner."""
        if not query:
            return self.tezkireler

        q = norm_text(query.strip())
        return [
            t for t in self.tezkireler
            if q in norm_text(t.get("yazar", "")) or q in norm_text(t.get("eser", "")) or q in norm_text(t.get("metin", "")) or q in norm_text(t.get("onemi", ""))
        ]

    def muamma_getir(self, no: Optional[int] = None) -> Any:
        """Muamma ve lugaz kayıtlarını döner."""
        if no is None:
            return self.muammalar
        for m in self.muammalar:
            if m.get("no") == no:
                return m
        return None

    def ara(self, kelime: str) -> List[Dict[str, Any]]:
        """Külliyat genelinde arama yapar."""
        sonuclar: List[Dict[str, Any]] = []
        kelime_norm = norm_text(kelime.strip())
        if not kelime_norm:
            return sonuclar

        # Gazellerde ara
        for gazel in self.gazeller:
            for beyit in gazel.get("beyitler", []):
                if kelime_norm in norm_text(beyit["turkce"]) or kelime_norm in norm_text(beyit["sadelesmis"]):
                    sonuclar.append({
                        "tur": "Gazel Beyti",
                        "kaynak": f"{gazel['baslik']} (Beyit #{beyit['no']})",
                        "metin": beyit["turkce"],
                        "anlam": beyit["sadelesmis"]
                    })

        # Su Kasidesinde ara
        for beyit in self.su_kasidesi.get("beyitler", []):
            if kelime_norm in norm_text(beyit["metin"]) or kelime_norm in norm_text(beyit["anlam"]):
                sonuclar.append({
                    "tur": "Su Kasîdesi",
                    "kaynak": f"Su Kasîdesi #{beyit['no']}",
                    "metin": beyit["metin"],
                    "anlam": beyit["anlam"]
                })

        # Mesnevilerde ara
        for mesnevi in self.mesneviler:
            for pasaj in mesnevi.get("pasajlar", []):
                if kelime_norm in norm_text(pasaj["metin"]) or kelime_norm in norm_text(pasaj["anlam"]):
                    sonuclar.append({
                        "tur": "Mesnevî",
                        "kaynak": f"{mesnevi['baslik']} ({pasaj['baslik']})",
                        "metin": pasaj["metin"],
                        "anlam": pasaj["anlam"]
                    })

        # Mensur eserlerde ara
        for me in self.mensur_eserler:
            if kelime_norm in norm_text(me.get("metin", "")) or kelime_norm in norm_text(me.get("ozet", "")):
                sonuclar.append({
                    "tur": "Mensur / Kasîde",
                    "kaynak": me["baslik"],
                    "metin": me.get("metin", "")[:200] + "...",
                    "anlam": me.get("ozet", "")
                })

        # Rübâilerde ara
        for r in self.rubailer:
            if kelime_norm in norm_text(r.get("metin", "")) or kelime_norm in norm_text(r.get("anlam", "")):
                sonuclar.append({
                    "tur": r.get("tur", "Rübâi"),
                    "kaynak": f"{r.get('tur', 'Rübâi')} #{r.get('no', 1)}",
                    "metin": r.get("metin", ""),
                    "anlam": r.get("anlam", "")
                })

        # Tezkirelerde ara
        for t in self.tezkireler:
            if kelime_norm in norm_text(t.get("metin", "")) or kelime_norm in norm_text(t.get("yazar", "")):
                sonuclar.append({
                    "tur": "Tezkire Şerhi",
                    "kaynak": f"{t['yazar']} - {t['eser']}",
                    "metin": t["metin"],
                    "anlam": t.get("anahtar_tespit", "")
                })

        # Muammalarda ara
        for m in self.muammalar:
            if kelime_norm in norm_text(m.get("gizlenen_isim", "")) or kelime_norm in norm_text(m.get("beyit", "")) or kelime_norm in norm_text(m.get("cozum_ipucu", "")):
                sonuclar.append({
                    "tur": "Muammâ & Lugaz",
                    "kaynak": f"Muammâ #{m.get('no')} ({m.get('gizlenen_isim')})",
                    "metin": m.get("beyit", ""),
                    "anlam": m.get("cozum_ipucu", "")
                })

        # Lügatte ara
        for kavram, aciklama in self.lugat.items():
            if kelime_norm in norm_text(kavram) or kelime_norm in norm_text(aciklama):
                sonuclar.append({
                    "tur": "Lügat Kavramı",
                    "kaynak": f"Kavram: {kavram}",
                    "metin": kavram,
                    "anlam": aciklama
                })

        return sonuclar

    def lugat_sorgula(self, kavram: str) -> Optional[str]:
        """Sözlükten kavram anlamını döner."""
        k_norm = norm_text(kavram.strip())
        for k, v in self.lugat.items():
            if k_norm == norm_text(k) or k_norm in norm_text(k):
                return v
        return None

    def quiz_getir(self, adet: int = 5) -> List[Dict[str, Any]]:
        """Bilgi yarışması için rastgele soru seti döner."""
        sorular = list(self.quiz_sorulari)
        random.shuffle(sorular)
        return sorular[:adet]

    # =========================================================================
    # EBCED-İ KEBÎR HESAPLAMA MOTORU
    # =========================================================================
    def ebced_hesapla(self, metin: str) -> Dict[str, Any]:
        """
        Klasik Ebced-i Kebîr (Hisâb-ı Cümel) kaidelerine göre metnin sayısal değerini hesaplar.
        Harf harf döküm ve tarihi eşleşmeleri sunar.
        """
        if not metin or not metin.strip():
            return {"hata": "Ebced hesabı için metin boş olamaz."}

        temiz = metin.strip()
        kelimeler = temiz.split()

        kelime_dokumleri = []
        toplam_ebced = 0
        harf_sayisi = 0

        for kelime in kelimeler:
            k_ebced = 0
            k_harfler = []
            for char in kelime.lower():
                val = EBCED_TABLOSU.get(char, 0)
                if val > 0:
                    k_ebced += val
                    k_harfler.append({"harf": char, "deger": val})
                    harf_sayisi += 1
            if k_ebced > 0:
                kelime_dokumleri.append({
                    "kelime": kelime,
                    "ebced": k_ebced,
                    "harfler": k_harfler
                })
                toplam_ebced += k_ebced

        eslesen_olaylar = [
            t for t in TARIH_ESLESMELERI
            if t["hicri"] == toplam_ebced or t.get("miladi") == toplam_ebced
        ]

        return {
            "metin": metin,
            "toplam_ebced": toplam_ebced,
            "harf_sayisi": harf_sayisi,
            "kelime_sayisi": len(kelime_dokumleri),
            "kelimeler": kelime_dokumleri,
            "tarih_eslesmeleri": eslesen_olaylar
        }

    # =========================================================================
    # ARUZ, TAKTÎ' VE ARUZ KUSURLARI / SANATLARI MOTORU
    # =========================================================================
    def aruz_tahmin(self, misra: str) -> Dict[str, Any]:
        """
        Verilen bir mısranın hece yapısını (açık/kapalı) sezgisel olarak çözümler
        ve klasik aruz kalıplarıyla eşleştirir.
        """
        temiz = re.sub(r"[^\w\sâîûÂÎÛ']", "", misra.strip())
        kelimeler = temiz.split()
        if not kelimeler:
            return {"hata": "Mısra boş olamaz."}

        unluler = set("aeıioöuüAEIİOÖUÜâîûÂÎÛ")
        uzun_unluler = set("âîûÂÎÛ")

        hece_sembolleri: List[str] = []
        heceler_listesi: List[str] = []

        for k_idx, kelime in enumerate(kelimeler):
            word_heceler = hecele(kelime)
            for h_idx, hece in enumerate(word_heceler):
                is_last_in_line = (k_idx == len(kelimeler) - 1 and h_idx == len(word_heceler) - 1)
                if is_last_in_line:
                    hece_sembolleri.append("-")
                elif any(c in uzun_unluler for c in hece):
                    hece_sembolleri.append("-")
                elif hece[-1] in unluler:
                    hece_sembolleri.append(".")
                else:
                    hece_sembolleri.append("-")
                heceler_listesi.append(hece)

        cikarilan_kaliplar = " ".join(hece_sembolleri)

        en_iyi_eslesme = None
        en_yuksek_skor = -1.0

        for kalip in self.aruz_kaliplari:
            sembol_str = kalip["sembol"].replace(" / ", " ").replace(" ", "")
            hece_str = "".join(hece_sembolleri)

            min_len = min(len(sembol_str), len(hece_str))
            if min_len == 0:
                continue
            eslesen = sum(1 for a, b in zip(sembol_str[:min_len], hece_str[:min_len]) if a == b)
            skor = (eslesen / max(len(sembol_str), len(hece_str))) * 100

            if skor > en_yuksek_skor:
                en_yuksek_skor = skor
                en_iyi_eslesme = kalip

        return {
            "misra": misra,
            "heceler": heceler_listesi,
            "semboller": hece_sembolleri,
            "desen": cikarilan_kaliplar,
            "tahmin_edilen_kalip": en_iyi_eslesme["kalip"] if en_iyi_eslesme else "Bilinmiyor",
            "kalip_adi": en_iyi_eslesme["ad"] if en_iyi_eslesme else "Serbest",
            "benzerlik_orani": f"%{en_yuksek_skor:.1f}" if en_iyi_eslesme else "%0"
        }

    def takti_et(self, misra: str, kalip_str: Optional[str] = None) -> Dict[str, Any]:
        """
        Mısranın hecelerini ve açık/kapalı yapısını Aruz vezninin tef'ile (cüz)
        bölümlerine göre takti' eder (parçalara ayırır).
        """
        aruz_res = self.aruz_tahmin(misra)
        if "hata" in aruz_res:
            return aruz_res

        secilen_kalip = kalip_str or aruz_res["tahmin_edilen_kalip"]
        cuz_adlari = [c.strip() for c in secilen_kalip.split("/")]

        kalip_obj = next((k for k in self.aruz_kaliplari if k["kalip"] == secilen_kalip), None)
        if kalip_obj and "sembol" in kalip_obj:
            cuz_desenleri = [d.strip() for d in kalip_obj["sembol"].split("/")]
        else:
            cuz_desenleri = [". - - -"] * len(cuz_adlari)

        heceler = aruz_res["heceler"]
        semboller = aruz_res["semboller"]

        cuzler = []
        curr_h_idx = 0

        for i, cuz_ad in enumerate(cuz_adlari):
            desen = cuz_desenleri[i] if i < len(cuz_desenleri) else ""
            hece_adedi = len(desen.replace(" ", ""))
            cuz_heceler = heceler[curr_h_idx : curr_h_idx + hece_adedi]
            cuz_semboller = semboller[curr_h_idx : curr_h_idx + hece_adedi]
            curr_h_idx += hece_adedi

            cuzler.append({
                "tefile": cuz_ad,
                "hedef_desen": desen,
                "heceler": cuz_heceler,
                "metin": "-".join(cuz_heceler),
                "semboller": cuz_semboller
            })

        if curr_h_idx < len(heceler) and cuzler:
            kalan = heceler[curr_h_idx:]
            cuzler[-1]["heceler"].extend(kalan)
            cuzler[-1]["metin"] = "-".join(cuzler[-1]["heceler"])

        takti_metni = " / ".join(c["metin"] for c in cuzler if c["metin"])
        aruz_fonetik = self.aruz_kusurlari_ve_sanatlari(misra, secilen_kalip)

        return {
            "misra": misra,
            "kalip_adi": secilen_kalip,
            "bahr": aruz_res["kalip_adi"],
            "uyum_orani": aruz_res["benzerlik_orani"],
            "cuzler": cuzler,
            "takti_metni": takti_metni,
            "fonetik_tasarruflar": aruz_fonetik.get("tasarruflar", [])
        }

    def aruz_kusurlari_ve_sanatlari(self, misra: str, kalip_str: Optional[str] = None) -> Dict[str, Any]:
        """
        Mısra içinde İmâle, Zihâf, Med ve Vasl (Ulama) tasarruflarını tespit eder.
        """
        words = misra.strip().split()
        tasarruflar = []

        unluler = set("aeıioöuüAEIİOÖUÜâîûÂÎÛ")
        uzunlar = set("âîûÂÎÛ")

        for i in range(len(words) - 1):
            w1 = re.sub(r"[^\wâîûÂÎÛ]", "", words[i])
            w2 = re.sub(r"[^\wâîûÂÎÛ]", "", words[i + 1])
            if w1 and w2 and w1[-1] not in unluler and w2[0] in unluler:
                tasarruflar.append({
                    "tur": "Vasl (Ulama)",
                    "konum": f"'{w1}' ➔ '{w2}'",
                    "aciklama": f"'{w1}' kelimesinin sonundaki ünsüz harf, '{w2}' kelimesinin başındaki ünlüye bağlanarak hece açılmıştır."
                })

        for w in words:
            w_clean = re.sub(r"[^\wâîûÂÎÛ]", "", w)
            if any(c in uzunlar for c in w_clean) and len(hecele(w_clean)) == 1 and w_clean[-1] not in unluler:
                tasarruflar.append({
                    "tur": "Med (1.5 Hece Süresi)",
                    "konum": w_clean,
                    "aciklama": f"'{w_clean}' kelimesinde uzun ünlü ardına ünsüz geldiği için vezin gereği bir tam bir de yarım hece (1.5 hece) süresiyle çekilir."
                })

        for w in words:
            w_clean = re.sub(r"[^\wâîûÂÎÛ]", "", w)
            if any(c in uzunlar for c in w_clean):
                tasarruflar.append({
                    "tur": "Aslî Uzunluk (İmâle Gereksiz)",
                    "konum": w_clean,
                    "aciklama": f"'{w_clean}' kelimesinde tabii uzun ünlü mevcuttur."
                })

        return {
            "misra": misra,
            "tasarruflar": tasarruflar
        }

    # =========================================================================
    # KAFİYE, REDİF VE CİNAS MOTORU
    # =========================================================================
    def kafiye_redif_analiz(self, misra1: str, misra2: str) -> Dict[str, Any]:
        """
        Verilen iki mısra veya beyit arasında kafiye ve redif tahlili yapar.
        """
        t1 = re.sub(r"[^\w\sâîûÂÎÛ']", "", misra1.strip())
        t2 = re.sub(r"[^\w\sâîûÂÎÛ']", "", misra2.strip())
        k1 = t1.split()
        k2 = t2.split()
        if not k1 or not k2:
            return {"hata": "Her iki mısra da geçerli kelimeler içermelidir."}

        idx1 = len(k1) - 1
        idx2 = len(k2) - 1
        ortak_kelimeler = []
        while idx1 >= 0 and idx2 >= 0 and k1[idx1].lower() == k2[idx2].lower():
            ortak_kelimeler.insert(0, k1[idx1])
            idx1 -= 1
            idx2 -= 1

        word_redif = " ".join(ortak_kelimeler) if ortak_kelimeler else ""

        w1 = k1[idx1].lower() if idx1 >= 0 else ""
        w2 = k2[idx2].lower() if idx2 >= 0 else ""

        suffix = []
        p1 = len(w1) - 1
        p2 = len(w2) - 1
        while p1 >= 0 and p2 >= 0 and w1[p1] == w2[p2]:
            suffix.append(w1[p1])
            p1 -= 1
            p2 -= 1
        suffix_str = "".join(reversed(suffix))

        ek_redifler = [
            "ındadır", "indedir", "ımdadır", "imdedir", "ından", "inden", "ında", "inde",
            "mazmı", "mezmi", "sanmı", "senmi", "maz mı", "mez mi", "san mı", "sen mi",
            "durur", "dürür", "iken", "içün", "ler", "lar", "den", "dan", "ten", "tan",
            "tek", "dür", "dir", "dur", "dır", "mı", "mi", "mu", "mü", "maz", "mez", "ı", "i", "u", "ü"
        ]

        ek_redif = ""
        kafiye_sesi = suffix_str

        if suffix_str:
            for ek in sorted(ek_redifler, key=len, reverse=True):
                if suffix_str.endswith(ek) and len(suffix_str) > len(ek):
                    ek_redif = ek
                    kafiye_sesi = suffix_str[:-len(ek)]
                    break

        toplam_redif_parcalar = []
        if ek_redif:
            toplam_redif_parcalar.append(ek_redif)
        if word_redif:
            toplam_redif_parcalar.append(word_redif)

        toplam_redif = " ".join(toplam_redif_parcalar) if toplam_redif_parcalar else "Yok (Yalın Kafiye)"

        if word_redif and not kafiye_sesi:
            if w1 and w2 and (w1[-1] == w2[-1] or (w1[-1] in "aeıioöuü" and w2[-1] in "aeıioöuü")):
                kafiye_sesi = w1[-1] if w1[-1] == w2[-1] else w1[-1] + "/" + w2[-1]

        uzun_unluler = set("âîûÂÎÛ")
        revi = kafiye_sesi[-1] if kafiye_sesi and kafiye_sesi != "Bulunamadı" else "-"
        ses_puani = len(kafiye_sesi)
        if any(c in uzun_unluler for c in kafiye_sesi):
            ses_puani += 1

        if ses_puani <= 1:
            kafiye_turu = "Yarım Kafiye"
        elif ses_puani == 2:
            kafiye_turu = "Tam Kafiye"
        else:
            kafiye_turu = "Zengin Kafiye"

        return {
            "misra1": misra1,
            "misra2": misra2,
            "redif": toplam_redif,
            "kafiye": kafiye_sesi or "Bulunamadı",
            "kafiye_turu": kafiye_turu,
            "revi": revi
        }

    def cinas_analiz(self, metin: str) -> Dict[str, Any]:
        """
        Metin içindeki Cinas (sesteşlik ve kökteş kelime oyunları) sanatını çözümler.
        """
        metin_temiz = re.sub(r"[^\w\sâîûÂÎÛ']", " ", metin.lower())
        kelimeler = metin_temiz.split()
        bulunanlar = []

        for kok, aciklama in CINAS_IPUCLARI:
            adet = sum(1 for w in kelimeler if norm_text(w) == norm_text(kok) or norm_text(w).startswith(norm_text(kok)))
            if adet >= 2 or (kok in metin_temiz and any(w != kok and kok in w for w in kelimeler)):
                bulunanlar.append({
                    "kelime": kok,
                    "tekrar": adet,
                    "tur": "Cinas-ı Tâmm / Nâkıs",
                    "aciklama": aciklama
                })

        return {
            "metin": metin,
            "cinas_var_mi": len(bulunanlar) > 0,
            "bulunanlar": bulunanlar
        }

    def telmih_analiz(self, metin: str) -> Dict[str, Any]:
        """
        Metindeki tarihî, dinî, mitolojik ve edebî telmihleri tespit eder.
        """
        tam_metin_norm = norm_text(metin)
        bulunanlar = []

        for kume_adi, anahtar_kelimeler, aciklama in TELMIH_KUMELERI:
            matches = [k for k in anahtar_kelimeler if k in tam_metin_norm]
            if matches:
                bulunanlar.append({
                    "kissa": kume_adi,
                    "anahtarlar": matches,
                    "aciklama": aciklama
                })

        return {
            "metin": metin,
            "telmih_sayisi": len(bulunanlar),
            "telmihler": bulunanlar
        }

    def mazmun_analiz(self, metin: str) -> Dict[str, Any]:
        """
        Klasik Dîvân şiirindeki mazmunları tespit eder.
        """
        tam_metin_norm = norm_text(metin)
        bulunanlar = []

        for mazmun_adi, semboller, aciklama in MAZMUN_KUMELERI:
            matches = [s for s in semboller if s in tam_metin_norm]
            if matches:
                bulunanlar.append({
                    "mazmun": mazmun_adi,
                    "kelimeler": matches,
                    "aciklama": aciklama
                })

        return {
            "metin": metin,
            "mazmun_sayisi": len(bulunanlar),
            "mazmunlar": bulunanlar
        }

    def irsal_i_mesel_analiz(self, metin: str) -> Dict[str, Any]:
        """
        Metin içindeki atasözü, hikmetli darb-ı mesel ve vecizeleri tespit eder.
        """
        tam_metin_norm = norm_text(metin)
        bulunanlar = []

        for ipucu, aciklama in IRSAL_I_MESEL_IPUCLARI:
            if norm_text(ipucu) in tam_metin_norm:
                bulunanlar.append({
                    "ibare": ipucu,
                    "aciklama": aciklama
                })

        return {
            "metin": metin,
            "mesel_var_mi": len(bulunanlar) > 0,
            "meseller": bulunanlar
        }

    def edebi_sanat_analiz(self, metin: str) -> Dict[str, Any]:
        """
        Verilen bir mısra veya beyitteki tüm edebî sanatları otomatik teşhis eder.
        """
        metin_temiz = re.sub(r"[^\w\sâîûÂÎÛ']", " ", metin.lower())
        kelimeler = set(metin_temiz.split())
        tam_metin_lower = metin.lower()

        bulunanlar = []

        # 1. Tezat
        for cift, aciklama in TEZAT_CIFTLERI:
            matches = [t for t in cift if any(t == w or (len(t) >= 2 and w.startswith(t)) for w in kelimeler)]
            if len(matches) >= 2:
                bulunanlar.append({
                    "sanat": "Tezat",
                    "kelimeler": matches,
                    "aciklama": aciklama
                })

        # 2. Tenasüp
        for kume_adi, kume_sozcukler in TENASUP_KUMELERI:
            matches = [t for t in kume_sozcukler if any(t == w or (len(t) >= 2 and w.startswith(t)) for w in kelimeler)]
            if len(matches) >= 2:
                bulunanlar.append({
                    "sanat": "Tenasüp",
                    "kume": kume_adi,
                    "kelimeler": matches,
                    "aciklama": f"{kume_adi} bağlamında manaca uyumlu sözcükler kullanılmıştır."
                })

        # 3. İstifham
        bulunan_sorular = [s for s in ISTIFHAM_EDATLARI if f" {s} " in f" {metin_temiz} "]
        if "?" in metin or bulunan_sorular:
            bulunanlar.append({
                "sanat": "İstifham",
                "kelimeler": bulunan_sorular or ["Soru Cümlesi / Edatı"],
                "aciklama": "Cevap beklemeden şairane hayret veya sitemle soru sorma sanatı."
            })

        # 4. Nidâ
        bulunan_nidalar = [n for n in NIDA_EDATLARI if n in tam_metin_lower]
        if bulunan_nidalar:
            bulunanlar.append({
                "sanat": "Nidâ",
                "kelimeler": bulunan_nidalar,
                "aciklama": "Coşkulu sesleniş ve hitap sanatı."
            })

        # 5. Tecrid
        if "fuzûlî" in tam_metin_lower or "fuzuli" in tam_metin_lower:
            bulunanlar.append({
                "sanat": "Tecrid",
                "kelimeler": ["Fuzûlî"],
                "aciklama": "Şairin kendi benliğinden soyunarak mahlasına seslenmesi."
            })

        # 6. Mübalağa
        bulunan_mubalagalar = [m for m in MUBALAGA_KALIPLARI if m in tam_metin_lower]
        if bulunan_mubalagalar:
            bulunanlar.append({
                "sanat": "Mübalağa",
                "kelimeler": bulunan_mubalagalar,
                "aciklama": "Izdırap ve aşk coşkusunu akıl sınırlarını aşacak derecede büyütme sanatı."
            })

        # 7. Hüsn-i Ta'lîl
        for ipucu, aciklama in HUSNI_TALIL_IPUCLARI:
            if ipucu in tam_metin_lower:
                bulunanlar.append({
                    "sanat": "Hüsn-i Ta'lîl",
                    "kelimeler": [ipucu],
                    "aciklama": f"Olayı tabii nedeninin haricinde hayalî ve lirik bir sebebe bağlama ({aciklama})."
                })

        # 8. Teşbih / Teşbih-i Belîğ
        for edat, aciklama in TESBIH_IPUCLARI:
            if edat in tam_metin_lower:
                bulunanlar.append({
                    "sanat": "Teşbih / Teşbih-i Belîğ",
                    "kelimeler": [edat.strip()],
                    "aciklama": aciklama
                })

        # 9. Teşhis & İntak
        for unsur, eylemler, aciklama in TESHIS_IPUCLARI:
            if unsur in tam_metin_lower:
                eslesen_eylemler = [e for e in eylemler if e in tam_metin_lower]
                if eslesen_eylemler:
                    bulunanlar.append({
                        "sanat": "Teşhis",
                        "kelimeler": [unsur] + eslesen_eylemler,
                        "aciklama": aciklama
                    })

        # 10. Tecâhül-i Ârif
        bulunan_tecahul = [t for t in TECAHULI_ARIF_IPUCLARI if t in tam_metin_lower]
        if bulunan_tecahul:
            bulunanlar.append({
                "sanat": "Tecâhül-i Ârif",
                "kelimeler": bulunan_tecahul,
                "aciklama": "Bildiği bir gerçeği nükte ve lirik bir hayret yaratmak maksadıyla bilmezden gelme sanatı."
            })

        # 11. İştikak
        for grup, aciklama in ISTIKAK_KUMELERI:
            matches = [t for t in grup if any(norm_text(t) == norm_text(w) or (len(t) >= 3 and norm_text(w).startswith(norm_text(t))) for w in kelimeler)]
            if len(matches) >= 2:
                bulunanlar.append({
                    "sanat": "İştikak",
                    "kelimeler": matches,
                    "aciklama": f"{aciklama} - Aynı kökten türeyen ahenkli sözcükler."
                })

        # 12. Rücû'
        bulunan_rucu = [r for r in RUCU_IPUCLARI if r in tam_metin_lower]
        if bulunan_rucu:
            bulunanlar.append({
                "sanat": "Rücû'",
                "kelimeler": bulunan_rucu,
                "aciklama": "Söylenen sözden döner gibi yaparak manayı kuvvetlendirme sanatı."
            })

        # 13. Telmih
        telmih_res = self.telmih_analiz(metin)
        for t in telmih_res.get("telmihler", []):
            bulunanlar.append({
                "sanat": "Telmih",
                "kelimeler": t.get("anahtarlar", []),
                "aciklama": f"{t.get('kissa')}: {t.get('aciklama')}"
            })

        # 14. Mazmun / Temsil
        mazmun_res = self.mazmun_analiz(metin)
        for m in mazmun_res.get("mazmunlar", []):
            bulunanlar.append({
                "sanat": "Mazmun & Temsil",
                "kelimeler": m.get("kelimeler", []),
                "aciklama": f"{m.get('mazmun')}: {m.get('aciklama')}"
            })

        # 15. İrsâl-i Mesel
        mesel_res = self.irsal_i_mesel_analiz(metin)
        for me in mesel_res.get("meseller", []):
            bulunanlar.append({
                "sanat": "İrsâl-i Mesel",
                "kelimeler": [me.get("ibare")],
                "aciklama": me.get("aciklama")
            })

        # 16. Cinas
        cinas_res = self.cinas_analiz(metin)
        for c in cinas_res.get("bulunanlar", []):
            bulunanlar.append({
                "sanat": "Cinas",
                "kelimeler": [c.get("kelime")],
                "aciklama": c.get("aciklama")
            })

        return {
            "metin": metin,
            "tespit_sayisi": len(bulunanlar),
            "sanatlar": bulunanlar
        }

    def musammat_tahlil(self, misra1: str, misra2: Optional[str] = None) -> Dict[str, Any]:
        """
        Mısra veya beyit içinde iç kafiye yapısını tahlil eder.
        """
        m1_words = misra1.strip().split()
        if len(m1_words) < 4:
            return {"musammat_mi": False, "aciklama": "Mısra kelime sayısı iç kafiye tespiti için yetersiz."}

        mid1 = len(m1_words) // 2
        ilk_yari1 = " ".join(m1_words[:mid1])
        son_yari1 = " ".join(m1_words[mid1:])
        orta_kelime1 = re.sub(r"[^\wâîûÂÎÛ]", "", m1_words[mid1 - 1].lower())
        son_kelime1 = re.sub(r"[^\wâîûÂÎÛ]", "", m1_words[-1].lower())

        ic_kafiye_bulundu = False
        detay = {}

        if len(orta_kelime1) >= 2 and len(son_kelime1) >= 2:
            min_len = min(len(orta_kelime1), len(son_kelime1))
            ortak_ses = 0
            for i in range(1, min_len + 1):
                if orta_kelime1[-i] == son_kelime1[-i]:
                    ortak_ses += 1
                else:
                    break
            if ortak_ses >= 2:
                ic_kafiye_bulundu = True
                detay = {
                    "tip": "Mısra İçi Musammat",
                    "orta_kelime": orta_kelime1,
                    "son_kelime": son_kelime1,
                    "ortak_sesler": orta_kelime1[-ortak_ses:],
                    "ilk_yari": ilk_yari1,
                    "ikinci_yari": son_yari1
                }

        if misra2 and not ic_kafiye_bulundu:
            m2_words = misra2.strip().split()
            if len(m2_words) >= 4:
                mid2 = len(m2_words) // 2
                orta_kelime2 = re.sub(r"[^\wâîûÂÎÛ]", "", m2_words[mid2 - 1].lower())
                min_len = min(len(orta_kelime1), len(orta_kelime2))
                ortak_ses = 0
                for i in range(1, min_len + 1):
                    if orta_kelime1[-i] == orta_kelime2[-i]:
                        ortak_ses += 1
                    else:
                        break
                if ortak_ses >= 2:
                    ic_kafiye_bulundu = True
                    detay = {
                        "tip": "Beyit Ortası Musammat (Orta Durak Kafiyesi)",
                        "1_misra_orta": orta_kelime1,
                        "2_misra_orta": orta_kelime2,
                        "ortak_sesler": orta_kelime1[-ortak_ses:]
                    }

        return {
            "musammat_mi": ic_kafiye_bulundu,
            "detay": detay if ic_kafiye_bulundu else "İç kafiye bulunamadı.",
            "aciklama": "Musammat gazellerde mısra ortaları ve sonları birbirine kafiyeli olup ikiye bölündüğünde murabba (dörtlük) haline gelebilir."
        }

    def nazire_veya_akraba_beyitler(self, query_or_kalip: str, limit: int = 5) -> List[Dict[str, Any]]:
        """
        Verilen bir vezin, kafiye veya mısraya vezin/tema yönünden 'akraba' olan
        veya nazire olabilecek külliyat beyitlerini getirir.
        """
        q = norm_text(query_or_kalip.strip())
        sonuclar = []

        tahmin = self.aruz_tahmin(query_or_kalip)
        kalip_ad = tahmin.get("tahmin_edilen_kalip", "")

        for gazel in self.gazeller:
            vezin_uyumu = bool(kalip_ad and kalip_ad in gazel.get("vezin", ""))
            for b in gazel.get("beyitler", []):
                metin_norm = norm_text(b["turkce"])
                if vezin_uyumu or q in metin_norm or (len(q) > 4 and q[-4:] in metin_norm):
                    sonuclar.append({
                        "kaynak": f"{gazel['baslik']} #{b['no']}",
                        "vezin": gazel.get("vezin", ""),
                        "metin": b["turkce"],
                        "anlam": b["sadelesmis"],
                        "vezin_eslesmesi": vezin_uyumu
                    })
                    if len(sonuclar) >= limit:
                        return sonuclar

        return sonuclar

    def istatistikler(self) -> Dict[str, Any]:
        """Külliyat istatistiklerini hesaplar."""
        toplam_gazel_beyit = sum(len(g.get("beyitler", [])) for g in self.gazeller)
        toplam_sk_beyit = len(self.su_kasidesi.get("beyitler", []))
        toplam_mesnevi_pasaj = sum(len(m.get("pasajlar", [])) for m in self.mesneviler)
        toplam_rubai = len(self.rubailer)
        toplam_soz = len(self.hikmetli_sozler)
        toplam_kavram = len(self.lugat)
        toplam_quiz = len(self.quiz_sorulari)
        toplam_tezkire = len(self.tezkireler)
        toplam_aruz = len(self.aruz_kaliplari)
        toplam_muamma = len(self.muammalar)

        sanat_sayilari: Dict[str, int] = {}
        for g in self.gazeller:
            for b in g.get("beyitler", []):
                for s in b.get("sanatlar", []):
                    sanat_sayilari[s] = sanat_sayilari.get(s, 0) + 1
        for b in self.su_kasidesi.get("beyitler", []):
            for s in b.get("sanatlar", []):
                sanat_sayilari[s] = sanat_sayilari.get(s, 0) + 1

        top_sanatlar = sorted(sanat_sayilari.items(), key=lambda x: x[1], reverse=True)[:5]

        return {
            "sair": self.sair.get("ad"),
            "gazel_sayisi": len(self.gazeller),
            "gazel_beyit_toplami": toplam_gazel_beyit,
            "su_kasidesi_beyit_sayisi": toplam_sk_beyit,
            "mesnevi_sayisi": len(self.mesneviler),
            "mensur_eser_sayisi": len(self.mensur_eserler),
            "rubai_sayisi": toplam_rubai,
            "hikmetli_soz_sayisi": toplam_soz,
            "lugat_kavram_sayisi": toplam_kavram,
            "quiz_soru_sayisi": toplam_quiz,
            "tezkire_sayisi": toplam_tezkire,
            "muamma_sayisi": toplam_muamma,
            "aruz_kalip_sayisi": toplam_aruz,
            "en_cok_kullanilan_sanatlar": top_sanatlar
        }

    def disa_aktar(self, format_tipi: str = "json") -> str:
        """Külliyat verilerini dışa aktarır (json veya markdown)."""
        if format_tipi.lower() == "json":
            return json.dumps(self.data, ensure_ascii=False, indent=2)
        elif format_tipi.lower() in ("md", "markdown"):
            lines = [
                f"# {self.sair.get('ad', 'Fuzûlî')} Külliyâtı",
                f"> **Unvan:** {self.sair.get('unvan', '')}",
                f"> **Muhit:** {self.sair.get('muhit', '')}",
                "",
                "## Gazeller",
                ""
            ]
            for g in self.gazeller:
                lines.append(f"### {g['baslik']}")
                lines.append(f"- **Vezin:** {g.get('vezin')}")
                for b in g.get("beyitler", []):
                    lines.append(f"> **[{b['no']}]** {b['turkce']}")
                    lines.append(f"> *Anlamı:* {b['sadelesmis']}")
                lines.append("")
            lines.append("## Su Kasîdesi (Tam Metin 32 Beyit)")
            for b in self.su_kasidesi.get("beyitler", []):
                lines.append(f"> **[{b['no']}]** {b['metin']}")
                lines.append(f"> *Anlamı:* {b['anlam']}")
            lines.append("")
            lines.append("## Tarihî Tezkireler")
            for t in self.tezkireler:
                lines.append(f"### {t['yazar']} - {t['eser']}")
                lines.append(f"> {t['metin']}")
                lines.append(f"> *Anahtar Tespit:* {t.get('anahtar_tespit', '')}")
                lines.append("")
            lines.append("## Muammâ ve Lugazlar")
            for m in self.muammalar:
                lines.append(f"### Muammâ #{m.get('no')} - {m.get('gizlenen_isim')}")
                lines.append(f"> {m.get('beyit')}")
                lines.append(f"> *Ebced / İpucu:* {m.get('cozum_ipucu')}")
                lines.append("")
            return "\n".join(lines)
        return ""
