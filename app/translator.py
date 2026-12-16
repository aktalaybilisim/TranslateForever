"""Çeviri sağlayıcıları: Google (anahtarsız, varsayılan) ve OpenAI uyumlu bir sohbet API'si (isteğe bağlı)."""
from __future__ import annotations

import json
import os
import urllib.parse
import urllib.request

from i18n import tr

TIMEOUT = 8
QUEST_TIMEOUT = 12                                   # görev metni uzun: servise biraz daha süre tanınır
# (kod, ayar penceresinde görünen ad, yapay zekâ yönergesindeki İngilizce ad)
LANGUAGES = [
    ("tr", "Türkçe", "Turkish"), ("en", "İngilizce", "English"), ("de", "Almanca", "German"),
    ("fr", "Fransızca", "French"), ("es", "İspanyolca", "Spanish"), ("pt", "Portekizce", "Portuguese"),
    ("it", "İtalyanca", "Italian"), ("ru", "Rusça", "Russian"), ("pl", "Lehçe", "Polish"),
    ("nl", "Felemenkçe", "Dutch"), ("sv", "İsveççe", "Swedish"), ("da", "Danca", "Danish"),
    ("no", "Norveççe", "Norwegian"), ("fi", "Fince", "Finnish"), ("cs", "Çekçe", "Czech"),
    ("hu", "Macarca", "Hungarian"), ("ro", "Rumence", "Romanian"), ("bg", "Bulgarca", "Bulgarian"),
    ("el", "Yunanca", "Greek"), ("uk", "Ukraynaca", "Ukrainian"), ("sr", "Sırpça", "Serbian"),
    ("hr", "Hırvatça", "Croatian"), ("az", "Azerice", "Azerbaijani"), ("kk", "Kazakça", "Kazakh"),
    ("ar", "Arapça", "Arabic"), ("fa", "Farsça", "Persian"), ("he", "İbranice", "Hebrew"),
    ("hi", "Hintçe", "Hindi"), ("id", "Endonezce", "Indonesian"), ("vi", "Vietnamca", "Vietnamese"),
    ("th", "Tayca", "Thai"), ("zh-CN", "Çince (Basitleştirilmiş)", "Simplified Chinese"),
    ("zh-TW", "Çince (Geleneksel)", "Traditional Chinese"), ("ja", "Japonca", "Japanese"), ("ko", "Korece", "Korean"),
]
LANGUAGE_NAMES = {code: english for code, _name, english in LANGUAGES}

# Hazır servis seçenekleri. Google dışındakiler OpenAI uyumlu sohbet API'si kullanır ve kişinin
# kendi anahtarını ister. extra: servise özel ek istek parametreleri.
SERVICES = [
    {"id": "google", "label": "Google Translate (anahtarsız)", "base_url": "", "model": "", "key_url": "", "extra": {}},
    {"id": "groq", "label": "Groq", "base_url": "https://api.groq.com/openai/v1", "model": "openai/gpt-oss-120b",
     "key_url": "https://console.groq.com/keys", "extra": {"reasoning_effort": "low", "include_reasoning": False}},
    {"id": "gemini", "label": "Google Gemini", "base_url": "https://generativelanguage.googleapis.com/v1beta/openai",
     "model": "gemini-3.5-flash-lite", "key_url": "https://aistudio.google.com/apikey", "extra": {}},
    {"id": "xai", "label": "xAI Grok", "base_url": "https://api.x.ai/v1", "model": "grok-4.20-0309-non-reasoning",
     "key_url": "https://console.x.ai", "extra": {}},
    {"id": "local", "label": "Bilgisayarımdaki model (Ollama)", "base_url": "http://localhost:11434/v1", "model": "",
     "key_url": "", "extra": {}},
    {"id": "custom", "label": "Başka bir servis (OpenAI uyumlu)", "base_url": "", "model": "", "key_url": "", "extra": {}},
]
SERVICE_BY_ID = {service["id"]: service for service in SERVICES}

LLM_PROMPT = (
    "You translate World of Warcraft chat messages into {target}. Translate the meaning, not word "
    "by word, and never change what is said or asked. The message can be in any language. Keep game "
    "abbreviations and jargon (LFG, LFM, WTS, WTB, DPS, tank, heal, inv, summ, pst, gz), player "
    "names, and item, spell or place names in [brackets] as they are. Reply with the translation "
    "only, no quotes or notes. {style}"
)
# Konuşma tarzı (ayar penceresinde seçilir; yalnızca yapay zekâ servislerinde geçerli; Google tek tarzda çevirir).
# (kod, ayar penceresinde görünen ad, yapay zekâ yönergesine eklenen tarif)
STYLES = [
    ("everyday", "Günlük (oyuncu dili)",
     "Style: write what a native player would casually type in game chat: short and relaxed, with "
     "everyday contractions and common gamer phrasing, no formal or textbook wording. Example, "
     "Turkish into English: 'bana uyar bu durum tekrar yaparız' becomes 'works for me, we can run it "
     "again', not 'That suits me, we will do it again'. Casual must not change the meaning: 'nerede "
     "yaşıyorsun' is 'where do you live?', not 'where ya at?' (that asks where someone is right now). "
     "Many readers are not native speakers, so avoid heavy slang and dialect spellings like 'ya', "
     "'gonna' or 'wanna'."),
    ("plain", "Sade (kolay anlaşılır)",
     "Style: plain and clear, for readers who are not native speakers. Use short, simple sentences "
     "and common words; no slang, idioms or contractions. Example, Turkish into English: 'bana uyar, "
     "tekrar yaparız' becomes 'That is fine for me. We can do it again.'"),
    ("polite", "Kibar",
     "Style: polite and friendly, as when writing to a stranger or a guild officer. Use complete "
     "sentences and courteous wording, but keep it natural, not stiff. Example, Turkish into English: "
     "'bana uyar, tekrar yaparız' becomes 'That works for me, we would be happy to do it again.'"),
]
STYLE_PROMPTS = {code: prompt for code, _label, prompt in STYLES}
DEFAULT_STYLE = "everyday"


def system_prompt(target: str, style: str = DEFAULT_STYLE) -> str:
    return LLM_PROMPT.format(target=LANGUAGE_NAMES.get(target, target),
                             style=STYLE_PROMPTS.get(style, STYLE_PROMPTS[DEFAULT_STYLE]))


# Oyun dışı (günlük) çeviri: herhangi bir programda seçilen metin. Yön kendiliğinden seçilir:
# metin kendi dilimdeyse diğer dile, değilse kendi dilime. Oyun sohbeti tarzı burada uygulanmaz.
EVERYDAY_PROMPT = (
    "You translate text that the user selected on their computer. If the text is in {mine}, translate "
    "it into {other}; otherwise translate it into {mine}. Translate the meaning, not word by word, and "
    "never change what is said or asked. Keep the tone of the original: casual stays casual, formal "
    "stays formal. Keep names, numbers, links and code as they are. Reply with the translation only, "
    "no quotes or notes."
)


# Görev metni (eklentideki görev çevirisi): oyun sohbeti tarzı uygulanmaz, anlatının tonu korunur.
QUEST_PROMPT = (
    "You translate World of Warcraft quest texts into {target} for a player who does not understand "
    "the original. Translate the meaning faithfully and naturally, keeping the storytelling tone. Keep "
    "names of characters, places, creatures and items as they are. Keep the paragraph breaks exactly: "
    "paragraphs are separated by a blank line. Reply with the translation only, no notes."
)


def quest_prompt(target: str) -> str:
    return QUEST_PROMPT.format(target=LANGUAGE_NAMES.get(target, target))


def everyday_prompt(mine: str, other: str) -> str:
    return EVERYDAY_PROMPT.format(mine=LANGUAGE_NAMES.get(mine, mine), other=LANGUAGE_NAMES.get(other, other))


def same_language(a: str, b: str) -> bool:
    """'tr' ile 'tr', 'zh-CN' ile 'zh-CN' aynı; 'zh-CN' ile 'zh-TW' aynı sayılmaz, 'pt' ile 'pt-PT' sayılır."""
    a, b = (a or "").lower(), (b or "").lower()
    if a == b:
        return True
    return a.split("-")[0] == b.split("-")[0] and not a.startswith("zh")


class TranslationError(Exception):
    pass


def _post(url: str, data: bytes, headers: dict[str, str], timeout: float = TIMEOUT):
    request = urllib.request.Request(url, data=data, headers={"User-Agent": "Mozilla/5.0", **headers})
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            return json.loads(response.read().decode("utf-8"))
    except Exception as exc:  # ağ, HTTP ve JSON hataları kullanıcıya tek tip gösterilir
        raise TranslationError(str(exc)) from exc


def google_detect(text: str, target: str, timeout: float = TIMEOUT) -> tuple[str, str]:
    """Google çevirisi ve Google'ın algıladığı kaynak dil (algılanamazsa boş)."""
    form = urllib.parse.urlencode({"client": "gtx", "sl": "auto", "tl": target, "dt": "t", "q": text})
    result = _post(
        "https://translate.googleapis.com/translate_a/single",
        form.encode("utf-8"),
        {"Content-Type": "application/x-www-form-urlencoded"},
        timeout,
    )
    try:
        translated = "".join(part[0] for part in result[0] if part[0]).strip()
    except (TypeError, IndexError) as exc:
        raise TranslationError(tr("Google beklenmeyen bir yanıt döndürdü")) from exc
    source = result[2] if len(result) > 2 and isinstance(result[2], str) else ""
    return translated, source


def google(text: str, target: str, timeout: float = TIMEOUT) -> str:
    return google_detect(text, target, timeout)[0]


def llm_ready(settings: dict) -> bool:
    """Yapay zekâ servisi kullanılabilir mi: adres ve model dolu, anahtar var (yerel servis anahtarsız olur)."""
    base_url = (settings.get("base_url") or "").strip()
    if not base_url or not (settings.get("model") or "").strip():
        return False
    host = urllib.parse.urlparse(base_url).hostname or ""
    local = host in ("localhost", "127.0.0.1", "::1")
    return local or bool((settings.get("api_key") or "").strip() or os.environ.get("TF_API_KEY"))


def openai_compatible(text: str, target: str, settings: dict, style: str = DEFAULT_STYLE,
                      prompt: str = "", timeout: float = TIMEOUT) -> str:
    """prompt verilirse oyun sohbeti yönergesinin yerine o kullanılır (target ve style yok sayılır)."""
    base_url = (settings.get("base_url") or "").rstrip("/")
    model = settings.get("model") or ""
    api_key = (settings.get("api_key") or "").strip() or os.environ.get("TF_API_KEY", "")
    if not base_url or not model:
        raise TranslationError(tr("Ayarlar'da adres ve model doldurulmalı"))
    body = {
        "model": model,
        "messages": [
            {"role": "system", "content": prompt or system_prompt(target, style)},
            {"role": "user", "content": text},
        ],
        **(settings.get("extra") or {}),                 # servise özel ek parametreler
    }
    headers = {"Content-Type": "application/json"}
    if api_key:
        headers["Authorization"] = "Bearer " + api_key
    result = _post(base_url + "/chat/completions", json.dumps(body).encode("utf-8"), headers, timeout)
    try:
        return result["choices"][0]["message"]["content"].strip()
    except (KeyError, IndexError, TypeError, AttributeError) as exc:
        raise TranslationError(tr("API beklenmeyen bir yanıt döndürdü")) from exc


# Yapay zekâ modelleri "half-done" gibi yerlerde dizgi karakteri yazabilir (bölünmez tire U+2011, dar
# boşluk U+202F...). Oyunun yazı tipi U+2011 yerine kutu gösterir. Bu türden karakterlerin yerine
# oyuna giden metinde klavyedeki karşılıkları kullanılır. Eklentideki GAME_CHARS ile aynıdır (test karşılaştırır).
GAME_CHARS = {
    **dict.fromkeys((0x2010, 0x2011, 0x2012, 0x2212), "-"),              # tireler ve eksi işareti
    **dict.fromkeys((*range(0x2002, 0x200B), 0x202F), " "),              # dar ve geniş boşluklar
    **dict.fromkeys((0x00AD, 0x200B, 0x2060, 0xFEFF), ""),               # görünmeyen karakterler
}


def game_text(text: str) -> str:
    return text.translate(GAME_CHARS).strip()


class Translator:
    def __init__(self, config: dict):
        self.config = config
        self.last_fallback = ""                          # yapay zekâ servisi yerine Google kullanıldıysa nedeni
        self._cache: dict[tuple[str, str], str] = {}

    def uses_llm(self) -> bool:
        return self.config.get("provider") == "openai" and llm_ready(self.config.get("openai") or {})

    def clear_cache(self) -> None:
        self._cache.clear()

    def translate(self, text: str, target: str) -> str:
        key = (text, target)
        if key not in self._cache:
            if self.uses_llm():
                try:
                    result = openai_compatible(text, target, self.config.get("openai") or {},
                                               self.config.get("style") or DEFAULT_STYLE)
                except TranslationError as exc:          # servis yanıt vermezse çeviri yine de gelsin
                    self.last_fallback = str(exc)
                    result = google(text, target)
                if not result:                           # yapay zekâ anlamsız sözcüğe boş yanıt verebilir
                    self.last_fallback = tr("Boş çeviri döndü")
                    result = google(text, target)
            else:
                result = google(text, target)
            result = game_text(result) or text           # çevrilecek bir şey yok: mesaj yazıldığı gibi gider
            if len(self._cache) > 500:
                self._cache.clear()
            self._cache[key] = result
        return self._cache[key]

    def translate_quest(self, text: str, target: str) -> str:
        """Görev metni: paragraflar korunur. Yapay zekâ servisi görev yönergesiyle, olmazsa Google çevirir."""
        key = ("quest:" + target, text)
        if key not in self._cache:
            result = ""
            if self.uses_llm():
                try:
                    result = openai_compatible(text, target, self.config.get("openai") or {},
                                               prompt=quest_prompt(target), timeout=QUEST_TIMEOUT)
                except TranslationError as exc:
                    self.last_fallback = str(exc)
                if not result and not self.last_fallback:
                    self.last_fallback = tr("Boş çeviri döndü")
            if not result:
                result = google(text, target, QUEST_TIMEOUT)
            if len(self._cache) > 500:
                self._cache.clear()
            self._cache[key] = game_text(result) or text
        return self._cache[key]

    def translate_either(self, text: str, mine: str, other: str) -> str:
        """Oyun dışı çeviri: metin kendi dilimdeyse other'a, değilse kendi dilime çevirir.
        Yapay zekâ servisi yönü kendisi seçer (tek istek); Google'da algılanan dile bakılır."""
        key = ("either:" + mine + ">" + other, text)
        if key not in self._cache:
            result = ""
            if self.uses_llm():
                try:
                    result = openai_compatible(text, mine, self.config.get("openai") or {},
                                               prompt=everyday_prompt(mine, other))
                except TranslationError as exc:
                    self.last_fallback = str(exc)
                if not result and not self.last_fallback:
                    self.last_fallback = tr("Boş çeviri döndü")
            if not result:
                result, source = google_detect(text, mine)
                if same_language(source, mine) or result.strip().lower() == text.strip().lower():
                    result = google(text, other)
            if len(self._cache) > 500:
                self._cache.clear()
            self._cache[key] = result or text
        return self._cache[key]
