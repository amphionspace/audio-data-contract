#!/usr/bin/env python3
"""Build and register hotword_bench <lang>-v1-20261203 for ru / ja / ko / id / th (CPU only).

The counterpart of es-v1 / pt-v1 / ar-v1 (``build_es.py``, ``build_pt.py``, ``build_ar.py``): same recipe layout,
list conditions (gold / k50 / k50_no_gold), per-split QC gates and registration; per language it sets how a
candidate is folded before comparison (``strip_accents``), which candidates are another form of the gold word
(``is_variant``: never a confusable) and the reading key the confusables are mined on (``reading_key``):

- ru: ё = е, stress marks dropped; a case / number ending on the same stem is a variant (Москва / Москве,
  Путин / Путина); the key devoices (б/п, в/ф, г/к, д/т, ж/ш, з/с), reduces unstressed-prone vowels (о→а, е/э/и/ы→и),
  drops ъ / ь, тся / ться → ца, and merges doubled letters.
- ja: NFKC (full / half width), katakana = hiragana; the key is the UniDic pronunciation (fugashi + unidic-lite, the
  katakana ``pron``: 東京 → トーキョー) with the long-vowel mark and small っ dropped and ヅ / ヂ / ヲ folded. The same
  reading in another script (東京 / とうきょう) or with the same kanji is a variant; another kanji spelling of the same
  reading (橋 / 箸) is a homophone and kept as a confusable (the error a Japanese ASR system actually makes).
- ko: spaces dropped (spacing varies: 서울 대학교 / 서울대학교); a trailing particle is a variant (서울 / 서울에서);
  the key is the jamo of each syllable with the plain / tense / aspirated series merged (ㄱㄲㅋ, ㄷㄸㅌ, ㅂㅃㅍ, ㅈㅉㅊ,
  ㅅㅆ), the silent initial ㅇ dropped, final consonants reduced to the seven sounds, ㅐ / ㅔ, ㅒ / ㅖ, ㅙ / ㅚ / ㅞ merged.
- id: accents dropped, old spelling folded (oe → u, dj → j, tj → c); an enclitic or particle (-nya, -lah, -kah,
  -pun, -ku, -mu) is a variant; the key merges f / v / p, z / j, q / k, kh / k, sy / s and doubled letters.
- th: NFKC (ำ = ํ + า), spaces and Thai digits folded; the key maps consonants to their initial sounds (ข ฃ ค ฅ ฆ → kh,
  ฐ ฑ ฒ ถ ท ธ → th, ซ ศ ษ ส → s, ร / ล / ฬ → l ...), drops tone marks, ็, a consonant silenced by ์ and the tone-only ห before a sonorant, and maps
  vowels to their quality (short = long, ใ = ไ).

ja / ko / th are compared without spaces, as substrings (common.CHARACTER_LANGUAGES), so a candidate holding the
gold word (大阪 / 大阪府) is a variant too.

    python scripts/hotword_bench/build_ml.py --language ja --workers 24
    python scripts/hotword_bench/build_ml.py --language ja --smoke 50 --out <scratch dir> --recipe <recipe>
"""

from __future__ import annotations

import re
import sys
import unicodedata
from functools import lru_cache
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_es
from build import cjk_join
from common import CHARACTER_LANGUAGES, normalize

HERE = Path(__file__).resolve().parent
NAMES = {"ru": "俄语", "ja": "日语", "ko": "韩语", "id": "印尼语", "th": "泰语"}
DESCRIPTIONS = {
    "cv_ru": "Common Voice 24.0 ru 测试集（众包朗读），俄语热词标注（Qwen3.8-27B 抽取 + 复核），按 sha256(id) 取前 N 条正例",
    "fleurs_ru": "FLEURS ru 测试集（朗读维基句子，同一句话有多个说话人），俄语热词标注，全部正例",
    "golos_ru": "Golos crowd 测试集（众包用户在手机上念语音助手指令，转写小写无标点），俄语热词标注，按 sha256(id) 取前 N 条正例",
    "cv_ja": "Common Voice 24.0 ja 测试集（众包朗读），日语热词标注（Qwen3.8-27B 抽取 + 复核），按 sha256(id) 取前 N 条正例",
    "fleurs_ja": "FLEURS ja 测试集（朗读维基句子，同一句话有多个说话人），日语热词标注，全部正例",
    "gsb_ja": "GigaSpeechBench JPN 测试集（真实视频与播客，人工转写）按 sha256(id) 抽 8,000 段标注，按 sha256(id) 取前 N 条正例",
    "cv_ko": "Common Voice 24.0 ko 测试集（众包朗读），韩语热词标注（Qwen3.8-27B 抽取 + 复核），全部正例",
    "fleurs_ko": "FLEURS ko 测试集（朗读维基句子，同一句话有多个说话人），韩语热词标注，全部正例",
    "zeroth_ko": "Zeroth-Korean 测试集（安静环境朗读新闻句子，10 人），韩语热词标注，全部正例",
    "gsb_ko": "GigaSpeechBench KOR 测试集（真实视频与播客，人工转写）按 sha256(id) 抽 8,000 段标注，按 sha256(id) 取前 N 条正例",
    "cv_id": "Common Voice 17.0 id 测试集（众包朗读），印尼语热词标注（Qwen3.8-27B 抽取 + 复核），按 sha256(id) 取前 N 条正例",
    "fleurs_id": "FLEURS id 测试集（朗读维基句子，同一句话有多个说话人），印尼语热词标注，全部正例",
    "gsb_id": "GigaSpeechBench IDN 测试集（真实视频与播客，人工转写）按 sha256(id) 抽 8,000 段标注，按 sha256(id) 取前 N 条正例",
    "cv_th": "Common Voice 17.0 th 测试集（众包朗读），泰语热词标注（Qwen3.8-27B 抽取 + 复核），按 sha256(id) 取前 N 条正例",
    "fleurs_th": "FLEURS th 测试集（朗读维基句子，同一句话有多个说话人），泰语热词标注，全部正例",
    "gsb_th": "GigaSpeechBench THA 测试集（真实视频与播客，人工转写）按 sha256(id) 抽 8,000 段标注，按 sha256(id) 取前 N 条正例",
    "quarantine": "不参与打分：时长越界的条目，保留原因",
}


# ------------------------------------------------------------------- ru ---

RU_ENDINGS = {"", "а", "я", "у", "ю", "ы", "и", "е", "о", "ь", "й", "ой", "ей", "ом", "ем", "ам", "ям", "ах", "ях", "ами",
              "ями", "ов", "ев", "ую", "юю", "ою", "ею", "ий", "ый", "ая", "яя", "ое", "ее", "ые", "ие", "ого", "его", "ому",
              "ему", "ым", "им", "ых", "их", "ыми", "ими", "ии", "ию", "ия", "ья", "ье", "ью", "ьи", "ьей"}
RU_READING = [("ться", "ца"), ("тся", "ца"), ("сч", "щ"), ("зч", "щ"), ("щ", "ш"), ("ъ", ""), ("ь", ""),
              ("б", "п"), ("в", "ф"), ("г", "к"), ("д", "т"), ("ж", "ш"), ("з", "с"),
              ("о", "а"), ("я", "а"), ("ё", "а"), ("э", "и"), ("е", "и"), ("ы", "и"), ("ю", "у"), ("й", "и")]


def strip_ru(text):
    text = "".join(c for c in unicodedata.normalize("NFD", text) if c not in "́̀")
    return " ".join(unicodedata.normalize("NFC", text).replace("ё", "е").replace("Ё", "Е").split())


def variant_ru(plain, other):
    a, b = plain.split(), other.split()
    if len(a) != len(b) or a == b:
        return False
    for x, y in zip(a, b):
        n = 0
        while n < min(len(x), len(y)) and x[n] == y[n]:
            n += 1
        if x != y and (n < 3 or x[n:] not in RU_ENDINGS or y[n:] not in RU_ENDINGS):
            return False
    return True


def key_ru(token):
    for old, new in RU_READING:
        token = token.replace(old, new)
    return token


# ------------------------------------------------------------------- ja ---

def _hiragana(text):
    return "".join(chr(ord(c) - 0x60) if "ァ" <= c <= "ヶ" else c for c in text)


def strip_ja(text):
    return _hiragana(unicodedata.normalize("NFKC", text)).replace(" ", "")


@lru_cache(maxsize=None)
def _tagger():
    import fugashi
    import unidic_lite

    return fugashi.Tagger(f"-d {unidic_lite.DICDIR}")


@lru_cache(maxsize=200_000)
def ja_reading(text):
    """Katakana pronunciation of a Japanese word (UniDic pron; the surface in katakana when unknown)."""
    out = []
    for m in _tagger()(unicodedata.normalize("NFKC", text)):
        pron = getattr(m.feature, "pron", None)
        if not pron or pron == "*":
            pron = "".join(chr(ord(c) + 0x60) if "ぁ" <= c <= "ゖ" else c for c in m.surface)
        out.append(pron)
    return "".join(out)


JA_FOLD = str.maketrans({"ヅ": "ズ", "ヂ": "ジ", "ヲ": "オ", "ヮ": "ワ", "ー": None, "ッ": None})
KANJI = re.compile(r"[㐀-䶿一-鿿豈-﫿々〆]")


def key_ja(word):
    reading = ja_reading(word).translate(JA_FOLD)
    return "".join(c for c in reading if c.isalpha())


def variant_ja(plain, other):
    if plain in other or other in plain:
        return True
    if key_ja(plain) != key_ja(other):
        return False
    kanji_a, kanji_b = KANJI.findall(plain), KANJI.findall(other)
    return kanji_a == kanji_b or not kanji_a or not kanji_b  # okurigana / script variant; different kanji = homophone


# ------------------------------------------------------------------- ko ---

KO_PARTICLES = sorted(["은", "는", "이", "가", "을", "를", "의", "에", "에서", "에게", "께서", "한테", "로", "으로", "와", "과", "도",
                       "만", "부터", "까지", "처럼", "보다", "이다", "입니다", "이며", "이고", "랑", "이랑", "께", "에게서", "으로서", "로서"],
                      key=len, reverse=True)
KO_INITIAL = ["k", "k", "n", "t", "t", "l", "m", "p", "p", "s", "s", "", "c", "c", "c", "k", "t", "p", "h"]
KO_VOWEL = ["a", "E", "ya", "Y", "eo", "E", "yeo", "Y", "o", "wa", "W", "W", "yo", "u", "weo", "W", "wi", "yu", "eu", "i", "i"]
KO_FINAL = ["", "K", "K", "K", "N", "N", "N", "T", "L", "K", "M", "P", "L", "L", "P", "L", "M", "P", "P", "T", "T", "G", "T",
            "T", "K", "T", "P", "T"]


def strip_ko(text):
    return unicodedata.normalize("NFKC", text).replace(" ", "")


def _ko_stem(word):
    for p in KO_PARTICLES:
        if len(word) > len(p) + 1 and word.endswith(p):
            return word[: -len(p)]
    return word


def variant_ko(plain, other):
    return plain in other or other in plain or _ko_stem(plain) == _ko_stem(other)


def key_ko(token):
    out = []
    for c in token:
        code = ord(c) - 0xAC00
        if 0 <= code < 11172:
            out.append(KO_INITIAL[code // 588] + KO_VOWEL[(code % 588) // 28] + KO_FINAL[code % 28])
        elif c.isalnum():
            out.append(c)
    return "".join(out)


# ------------------------------------------------------------------- id ---

ID_CLITICS = ("nya", "lah", "kah", "pun", "ku", "mu")
ID_OLD = [("oe", "u"), ("dj", "j"), ("tj", "c")]
ID_READING = [("kh", "k"), ("sy", "s"), ("ph", "f"), ("th", "t"), ("dh", "d"), ("ny", "N"), ("ng", "G"), ("x", "ks"),
              ("q", "k"), ("f", "p"), ("v", "p"), ("z", "j"), ("w", "u")]


def strip_id(text):
    text = "".join(c for c in unicodedata.normalize("NFKD", text) if not unicodedata.combining(c))
    for old, new in ID_OLD:
        text = text.replace(old, new).replace(old.capitalize(), new.capitalize())
    return " ".join(text.split())


def variant_id(plain, other):
    a, b = plain.split(), other.split()
    if len(a) != len(b):
        return False
    for x, y in zip(a, b):
        if x == y:
            continue
        long, short = (x, y) if len(x) > len(y) else (y, x)
        if not (long.startswith(short) and long[len(short):] in ID_CLITICS):
            return False
    return True


def key_id(token):
    for old, new in ID_READING:
        token = token.replace(old, new)
    return token


# ------------------------------------------------------------------- th ---

TH_CONSONANT = {
    **dict.fromkeys("ก", "k"), **dict.fromkeys("ขฃคฅฆ", "K"), **dict.fromkeys("ง", "G"), **dict.fromkeys("จฉชฌ", "c"),
    **dict.fromkeys("ซศษส", "s"), **dict.fromkeys("ญย", "y"), **dict.fromkeys("ฎด", "d"), **dict.fromkeys("ฏต", "t"),
    **dict.fromkeys("ฐฑฒถทธ", "T"), **dict.fromkeys("ณน", "n"), **dict.fromkeys("บ", "b"), **dict.fromkeys("ป", "p"),
    **dict.fromkeys("ผพภ", "P"), **dict.fromkeys("ฝฟ", "f"), **dict.fromkeys("ม", "m"), **dict.fromkeys("รลฬ", "l"),
    **dict.fromkeys("ว", "w"), **dict.fromkeys("หฮ", "h"), **dict.fromkeys("อ", "?"),
}
TH_VOWEL = {"ะ": "a", "ั": "a", "า": "a", "ๅ": "a", "ิ": "i", "ี": "i", "ึ": "U", "ื": "U", "ุ": "u", "ู": "u", "เ": "e",
            "แ": "E", "โ": "o", "ใ": "I", "ไ": "I", "ํ": "m", "ฤ": "lU", "ฦ": "lU"}
TH_DROP = set("่้๊๋็ฯๆ")  # tone marks, maitaikhu, abbreviation and repetition marks


def strip_th(text):
    text = unicodedata.normalize("NFKC", text).replace("​", "")
    text = "".join(str(ord(c) - 0x0E50) if "๐" <= c <= "๙" else c for c in text)
    return text.replace(" ", "")


def key_th(token):
    token = re.sub(r".์", "", token)  # thanthakhat silences the letter before it
    token = re.sub(r"ห(?=[งญนมยรลว])", "", token)  # leading ห only sets the tone of a sonorant (หมู, หนู, หลาย)
    out = []
    for c in token:
        if c in TH_DROP:
            continue
        out.append(TH_CONSONANT.get(c) or TH_VOWEL.get(c) or (c if c.isalnum() else ""))
    return "".join(out)


# ---------------------------------------------------------------- wiring ---

def variant_th(plain, other):
    return plain in other or other in plain


RULES = {"ru": (strip_ru, variant_ru, key_ru), "ja": (strip_ja, variant_ja, key_ja), "ko": (strip_ko, variant_ko, key_ko),
         "id": (strip_id, variant_id, key_id), "th": (strip_th, variant_th, key_th)}
KEYS = {
    "ru": "去掉重音符号、ё 并入 е 后相同的词，以及同一词干换格尾（Москва / Москве）算同一个词；读音键清浊音合并（б/п、в/ф、г/к、д/т、ж/ш、з/с）、"
          "易弱化的元音合并（о→а，е/э/и/ы→и）、去掉 ъ/ь、тся/ться→ца、重复字母合并",
    "ja": "全角半角、平假名片假名统一后相同的词，同一读音换写法（東京 / とうきょう、送り仮名不同）以及互相包含的词（大阪 / 大阪府）算同一个词；"
          "读音键为 UniDic 的发音（fugashi + unidic-lite，東京→トーキョー），去长音符和促音、ヅ/ヂ/ヲ 并入 ズ/ジ/オ；读音相同而汉字不同的词（橋 / 箸）是同音词，留作近音词",
    "ko": "去掉空格后相同（서울 대학교 / 서울대학교）、只差词尾助词（서울 / 서울에서）或互相包含的词算同一个词；读音键把每个音节拆成字母，"
          "松音、紧音、送气音合并（ㄱㄲㅋ、ㄷㄸㅌ、ㅂㅃㅍ、ㅈㅉㅊ、ㅅㅆ），去掉不发音的初声 ㅇ，收音并成七个代表音，ㅐ/ㅔ、ㅒ/ㅖ、ㅙ/ㅚ/ㅞ 合并",
    "id": "去掉附加符号、旧拼写（oe→u、dj→j、tj→c）统一后相同的词，以及只差附着词尾（-nya、-lah、-kah、-pun、-ku、-mu）的词算同一个词；"
          "读音键合并 f/v/p、z/j、q/k、kh/k、sy/s 与重复字母",
    "th": "NFKC（ำ = ํ + า）、去空格、泰文数字转阿拉伯数字后相同的词，以及互相包含的词算同一个词；读音键把辅音换成初声音类"
          "（ข ฃ ค ฅ ฆ→kh、ฐ ฑ ฒ ถ ท ธ→th、ซ ศ ษ ส→s、ร/ล/ฬ 合并等），去掉声调符号、็ 与 ์ 及其不发音的字母、响音前只管声调的 ห（หมู、หนู），元音按音质（长短合并、ใ = ไ）",
}
LANGUAGE = None


def reading_key(word):
    """Approximate reading of a word or phrase in the build language (see the module docstring)."""
    strip, _, key = RULES[LANGUAGE]
    # Japanese is read from the written form (kanji and katakana as written), not the kana-folded one
    tokens = ["".join(normalize(word).split())] if LANGUAGE == "ja" else strip(normalize(word)).split()
    words = []
    for token in tokens:
        token = key("".join(c for c in token if c.isalnum() or unicodedata.category(c).startswith("M")))
        # doubled letters are one sound only in the alphabetic spellings (Анна / Ана, Allah / Alah); kana, jamo and
        # Thai keys keep them (ササキ is not サキ)
        if LANGUAGE in ("ru", "id"):
            token = "".join(c for i, c in enumerate(token) if i == 0 or c != token[i - 1])
        collapsed = token
        if collapsed:
            words.append(collapsed)
    return " ".join(words)


def strip_accents(text):
    return RULES[LANGUAGE][0](text)


def is_variant(plain, other):
    if LANGUAGE in CHARACTER_LANGUAGES and (plain.replace(" ", "") in other.replace(" ", "")
                                            or other.replace(" ", "") in plain.replace(" ", "")):
        return True
    return RULES[LANGUAGE][1](plain, other)


def declaration(recipe, by_split, index, version_dir, source, vocabulary_size, report):
    spec = ORIGINAL_DECLARATION(recipe, by_split, index, version_dir, source, vocabulary_size, report)
    version, name = recipe["version"], NAMES[LANGUAGE]
    splits = "、".join(s for s in recipe["sources"])
    spec["provenance"]["description"] = cjk_join(f"""{name}热词评测集，与西语 es-v1-20261111、葡语 pt-v1-20261117、阿拉伯语 ar-v1-20261127 同一做法，只用于评测，不进训练。
        {name}测试集（{splits}）里含热词的句子，热词由 Qwen3.8-27B 抽取 + 复核（label_hotwords.py，同一设置；原始标注 {recipe['labels']['path']}）。
        每条记录存好固定的热词列表（metadata.bias_lists，已打乱顺序），评测器另跑不给列表的 none 条件：gold；k50 = 正确词 + 每个正确词最多
        {recipe['confusables_per_word']} 个近音词 + 同 split 正确词池随机词，补到 {recipe['list_size']} 个；k50_no_gold 为同一批干扰词去掉正确词再补满。
        近音词是在 {vocabulary_size:,} 个{name}热词（测试集正确词 + 训练候选转写的热词标注）里按{name}读音键的编辑距离检索出的真实词（只用 CPU）。
        {KEYS[LANGUAGE]}。原始候选见 source/{version}/mined/confusables.jsonl。生成脚本 scripts/hotword_bench/build_ml.py，配方 recipe-{LANGUAGE}-v1.yaml。""")
    spec["provenance"]["sources"] = [*(s["dataset"] for s in recipe["sources"].values()),
                                     f"{recipe['labels']['path']} (Qwen3.8-27B hotword labels)",
                                     *(f"{p} (confusable vocabulary only)" for p in recipe["confusables"]["vocabulary"]),
                                     *(f"{p} (overlap check)" for p in recipe["overlap"]["supervisions"])]
    spec["provenance"]["limitations"] = cjk_join(f"""热词来自 LLM 抽取与复核，未经人工核对；没有中文 v3 的 hotword_types；没有{name}现网词库，不做 pool50；
        近音词按拼写推出的读音键检索，不是声学相似度，也不覆盖外来专名的原语读法；FLEURS 同一句话有多个说话人；
        {'日语、韩语、泰语按字比较（AmphionEval 须按字打分，见 ml-benchmarks-20261203 README）；' if LANGUAGE in CHARACTER_LANGUAGES else ''}
        GigaSpeechBench 只标注了按 sha256(id) 抽的 8,000 段。""")
    return spec


ORIGINAL_DECLARATION = build_es.declaration


def configure(language):
    global LANGUAGE
    LANGUAGE = language
    build_es.LANGUAGE = language
    build_es.DESCRIPTIONS = DESCRIPTIONS
    build_es.reading_key = reading_key
    build_es.strip_accents = strip_accents
    build_es.is_variant = is_variant
    build_es.declaration = declaration
    build_es.HERE = HERE


if __name__ == "__main__":
    if "--language" not in sys.argv:
        sys.exit("--language ru|ja|ko|id|th is required")
    at = sys.argv.index("--language")
    language = sys.argv[at + 1]
    del sys.argv[at: at + 2]
    configure(language)
    if not any(a.startswith("--recipe") for a in sys.argv[1:]):
        sys.argv[1:1] = ["--recipe", str(HERE / f"recipe-{language}-v1.yaml")]
    build_es.main()
