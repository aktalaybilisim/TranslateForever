"""Köprünün arayüz dili.

Arayüz yazıları kaynak kodda Türkçedir. Dil İngilizce seçildiğinde tr() bu sözlükteki karşılığı
döndürür; sözlükte olmayan yazı olduğu gibi kalır. Günlük (log) satırları çevrilmez.
"""
from __future__ import annotations

import ctypes

LANGUAGES = (("tr", "Türkçe"), ("en", "English"))
_language = "tr"

EN = {
    # ana pencere
    "Ayarlar": "Settings",
    "● oyun aranıyor": "● looking for the game",
    "● oyun bağlı": "● game connected",
    "Yazmak için tıkla · kendi dilinde yaz, Enter → soldaki kanala gider (ya da /p, /w İsim)":
        "Click to type · write in your language, Enter → goes to the channel on the left (or /p, /w Name)",
    # yazı kutusunun kanalı
    "Oyundaki kanal": "Game's channel",
    "Grup": "Party",
    "Lonca": "Guild",
    "Genel": "General",
    "Fısıltı…": "Whisper…",
    "Fısıltı: ": "Whisper: ",
    "Kime?": "To whom?",
    "Ad en çok iki kelime olabilir (Ad Soyad).": "A name can be at most two words (First Last).",
    "Ayarlar (diller, çeviri servisi, anahtar)...": "Settings (languages, translation service, key)...",
    "Temizle": "Clear",
    "Tanılama görüntüsü kaydet": "Save diagnostic image",
    "Ayar dosyasını aç": "Open the settings file",
    "Gizle (arka planda çalışır)": "Hide (keeps running in the background)",
    "Tamamen kapat": "Quit",
    "Windows açılınca başlat (oyun açılınca görünür)": "Start with Windows (shows up when the game starts)",
    "Windows açılınca başlayacak; oyun açılınca pencere görünür.":
        "It will start with Windows; the window shows up when the game starts.",
    "Windows açılışından kaldırıldı.": "Removed from Windows startup.",
    "Yeni sürüm çıkınca haber ver": "Tell me when a new version is out",
    "Pencere oyunun sol üst köşesini örtüyordu; eklentinin istekleri orada okunduğu için biraz aşağı alındı.":
        "The window was covering the top-left corner of the game, where the addon's requests are read, so it "
        "was moved down a little.",
    "Yeni sürüm çıkınca burada haber verilecek.": "A new version will be announced here.",
    "Yeni sürüm denetimi kapatıldı.": "New version check turned off.",
    "Yeni sürüm var: {} (sizdeki {}). Kurulumu indirip çalıştırın; köprüyü kapatmanız gerekmez, ayarlar korunur.":
        "New version available: {} (you have {}). Download and run the installer; no need to close the bridge, "
        "your settings are kept.",
    "İndirme sayfasını açmak için tıklayın": "Click to open the download page",
    "Windows başlangıç ayarı değiştirilemedi.": "Could not change the Windows startup setting.",
    "Masaüstüne ve Başlat menüsüne kısayol ekle": "Add shortcuts to the desktop and Start menu",
    "Kısayol oluşturulamadı.": "Could not create the shortcuts.",
    "Kısayol eklendi: masaüstünde ve Başlat menüsünde TranslateForever. Programı kapattıktan sonra oradan açabilirsiniz.":
        "Shortcuts added: TranslateForever on the desktop and in the Start menu. Open the program from there after closing it.",
    "Bu pencere arka planda açık kalmalı; çeviriler oyunun içinde görünür.\n"
    "✕ gizler, — küçültür. Oyunda sohbetteki Masaüstü düğmesi ya da minimap düğmesine sağ "
    "tık geri çağırır. Yazmak için alttaki kutuya tıklayın; Enter gönderir, Ctrl+Enter yalnızca "
    "çevirip panoya koyar, Esc vazgeçer.":
        "This window has to stay open in the background; translations show up inside the game.\n"
        "✕ hides it, — collapses it. The Desktop button in chat or a right-click on the minimap button "
        "brings it back. Click the box below to type; Enter sends, Ctrl+Enter only translates and copies, "
        "Esc cancels.",
    "Oyun penceresi bulunamadı.": "Game window not found.",
    "Ekran görüntüsü alınamadı.": "Could not capture the screen.",
    "Kaydedildi: {}": "Saved: {}",
    "Eski kopyanın ayarları alındı: {}": "Settings taken over from the old copy: {}",
    "Çeviri ({}): yapay zekâ ({}); yanıt vermezse {}.": "Translation ({}): AI ({}); if it does not answer: {}.",
    "Çeviri ({}): Google Translate. Yapay zekâ için Ayarlar'dan anahtar girin.":
        "Translation ({}): Google Translate. Enter a key in Settings to use an AI service.",
    "Çeviri ({}): Google Translate.": "Translation ({}): Google Translate.",
    "Ayarlar kaydedildi.": "Settings saved.",
    "Ayarlar kaydedilemedi (config.json yazılamadı).": "Could not save the settings (config.json is not writable).",
    "config.json okunamadı (yazım hatası olabilir); eski ayarlar kullanılıyor.":
        "Could not read config.json (it may contain a typo); keeping the previous settings.",
    "Ayarlar yeniden yüklendi.": "Settings reloaded.",
    "✔ Oyun bağlantısı çalışıyor.": "✔ Game connection works.",
    "Servis yanıt vermedi, yedeği çevirdi: ": "The service did not answer, its backup translated: ",
    "(çeviri yapılamadı: {})": "(translation failed: {})",
    "Köprü hatası: ": "Bridge error: ",
    "✔ gönderildi": "✔ sent",
    "Oyuna yazılamadı; panoda — oyunda Enter, Ctrl+V, Enter": "Could not type into the game; on the clipboard — Enter, Ctrl+V, Enter in game",
    "[hazır mesaj]": "[ready message]",
    "Çeviri yapılamadı: ": "Translation failed: ",
    "✔ oyuna yazıldı": "✔ written into the game",
    "oyunda vazgeçildi (savaş ya da Esc); oyuna yazılmadı": "cancelled in game (combat or Esc); not written into the game",
    "✔ panoda — oyunda Enter, Ctrl+V, Enter": "✔ on the clipboard — Enter, Ctrl+V, Enter in game",
    "  (uyarı: sohbet sınırı olan 255 karakterden uzun)": "  (warning: longer than the 255 character chat limit)",
    "Panoya kopyalanamadı; elle kopyalayın.": "Could not copy to the clipboard; copy it by hand.",
    "sen": "you",
    "[elle] sen": "[typed] you",
    "[elle {}] sen": "[typed {}] you",
    # ayar penceresi
    "TranslateForever ayarları": "TranslateForever settings",
    "Arayüz dili": "Interface language",
    "Diller": "Languages",
    "Diller (oyunda seçilir: TranslateForever penceresi > Ayarlar)":
        "Languages (chosen in game: TranslateForever window > Settings)",
    "Diller oyundaki eklentiden alındı.": "Languages taken from the game addon.",
    "Benim dilim (gelen mesajlar buna çevrilir)": "My language (incoming messages are translated into it)",
    "Oyunda yazılan dil (yazdıklarım buna çevrilir)": "Language used in game (what I type is translated into it)",
    "Çeviri servisi": "Translation service",
    "Servis": "Service",
    "Konuşma tarzı": "Speaking style",
    "Günlük (oyuncu dili)": "Everyday (gamer chat)",
    "Sade (kolay anlaşılır)": "Plain (easy to understand)",
    "Kibar": "Polite",
    "Konuşma tarzı yalnızca yapay zekâ servislerinde geçerlidir.": "The speaking style only applies to AI services.",
    "Model": "Model",
    "Adres": "Address",
    "göster": "show",
    "Hesap kimliği (Account ID)": "Account ID",
    "API anahtarı (kendi anahtarınız)": "API key (your own key)",
    "Anahtar al: ": "Get a key: ",
    "Google Translate anahtar istemez. Kelime kelime çevirir; günlük konuşma dili için "
    "bir yapay zekâ servisi seçin.":
        "Google Translate needs no key. It translates word for word; pick an AI service for casual chat language.",
    "Bilgisayarınızda çalışan bir model (Ollama gibi). Anahtar gerekmez; model adını siz yazın.":
        "A model running on your computer (such as Ollama). No key needed; type the model name yourself.",
    "Anahtar yalnızca bu bilgisayardaki config.json dosyasına yazılır; boşsa çeviriyi Google Translate yapar.":
        "The key is stored only in config.json on this computer; if it is empty, Google Translate does the translation.",
    "Yanıt vermezse anahtarını girdiğim öteki ücretsiz servisleri dene":
        "If it does not answer, try the other free services I entered a key for",
    "Yanıt vermezse Google Translate çevirir. Başka bir ücretsiz servisin de anahtarını girerseniz önce o denenir.":
        "If it does not answer, Google Translate translates. Enter a key for another free service and it is tried first.",
    "Sıra: ": "Order: ",
    "Bağlantıdaki sayfada \"Use REST API\"ye tıklayın: anahtar ve hesap kimliği orada.":
        "On the linked page click \"Use REST API\": the key and the account ID are there.",
    "Hesap kimliği eksik ya da yanlış: 32 karakterdir, rakamlardan ve a-f harflerinden oluşur.":
        "The account ID is missing or wrong: it has 32 characters, digits and the letters a-f.",
    # ücretsiz kullanım özetleri (translator.SERVICES)
    "Ücretsiz: günde 10.000 nöron, yaklaşık 2.500 kısa mesaj (Aralık 2026).":
        "Free: 10,000 neurons a day, about 2,500 short messages (December 2026).",
    "Ücretsiz: günde 100 istek (Aralık 2026).": "Free: 100 requests a day (December 2026).",
    "Ücretsiz kullanımı vardır; günlük sınırınız AI Studio'da yazar.":
        "Has a free tier; your daily limit is shown in AI Studio.",
    "Ücretsiz modeller: günde 50 istek (Aralık 2026).": "Free models: 50 requests a day (December 2026).",
    "glm-4.7-flash modeli ücretsizdir (Aralık 2026); aynı anda az sayıda istek kabul eder.":
        "The glm-4.7-flash model is free (December 2026); it accepts few requests at the same time.",
    # ücretli servis notları (translator.SERVICES)
    "Ücretli: Claude Console hesabınızdaki krediden düşer (Aralık 2026: 1.000 kısa mesaj yaklaşık "
    "0,05-0,20 dolar). claude.ai üyeliğiyle giriş yapılamaz; anahtarı tek bir çalışma alanı "
    "(workspace) için oluşturun.":
        "Paid: uses the credit in your Claude Console account (December 2026: about $0.05-0.20 for 1,000 short "
        "messages). You cannot sign in with a claude.ai plan; create the key for a single workspace.",
    "Ücretli: xAI hesabınızdaki krediden düşer.": "Paid: uses the credit in your xAI account.",
    "Deneme cümlesi": "Test sentence",
    "Dene": "Test",
    "deneniyor...": "testing...",
    " (anahtar girilmedi)": " (no key entered)",
    "Hata: ": "Error: ",
    "Kaydet": "Save",
    "Vazgeç": "Cancel",
    "Arayüz dili değişti.": "Interface language changed.",
    # çeviri servisleri
    "Google Translate (anahtarsız)": "Google Translate (no key)",
    "Bilgisayarımdaki model (Ollama)": "A model on my computer (Ollama)",
    "Başka bir servis (OpenAI uyumlu)": "Another service (OpenAI compatible)",
    "Google beklenmeyen bir yanıt döndürdü": "Google returned an unexpected response",
    "Ayarlar'da adres ve model doldurulmalı": "The address and the model must be filled in under Settings",
    "API beklenmeyen bir yanıt döndürdü": "The API returned an unexpected response",
    "Boş çeviri döndü": "The translation came back empty",
    "zaman aşımı": "timed out",
    "anahtar kabul edilmedi": "the key was not accepted",
    "servis ödeme istiyor": "the service asks for payment",
    "anahtarın bu servis ya da model için izni yok": "the key has no permission for this service or model",
    "adres ya da model bulunamadı": "the address or the model was not found",
    "kullanım sınırı doldu ya da istekler çok sık": "the usage limit is reached or requests are too frequent",
    "hesapta kredi kalmadı": "the account has no credit left",
    "anahtarı tek bir çalışma alanı (workspace) için oluşturun": "create the key for a single workspace",
    "servis çeviriyi tamamlamadı": "the service did not finish the translation",
    # oyun dışı çeviri
    "Her yerde çeviri kısayolu": "Translate-anywhere hotkey",
    "Kapalı": "Off",
    "Kapat": "Close",
    "Kopyala": "Copy",
    "Yerine yaz": "Replace",
    "✔ panoya kopyalandı (Ctrl+V ile yapıştırın)": "✔ copied (paste it with Ctrl+V)",
    "✔ panoda (Ctrl+V ile yapıştırın)": "✔ on the clipboard (paste it with Ctrl+V)",
    "[çeviri] sen": "[translate] you",
    "Önce bir metin seçin, sonra kısayola basın.": "Select some text first, then press the hotkey.",
    "Yerine yazılamadı; çeviri panoda, Ctrl+V ile yapıştırın.":
        "Could not replace the text; the translation is on the clipboard, paste it with Ctrl+V.",
    "{} kısayolu başka bir program tarafından kullanılıyor; Ayarlar'dan başka bir kısayol seçin.":
        "The {} hotkey is used by another program; choose another one in Settings.",
    "Oyun dışında da çevirir: herhangi bir programda metni seçip {} tuşlarına basın.":
        "Translates outside the game too: select text in any program and press {}.",
}


def system_language() -> str:
    """Windows arayüz dili Türkçeyse "tr", değilse "en"."""
    try:
        primary = ctypes.windll.kernel32.GetUserDefaultUILanguage() & 0x3FF
    except (AttributeError, OSError):
        return "en"
    return "tr" if primary == 0x1F else "en"


def set_language(code: str | None) -> str:
    """Arayüz dilini ayarlar; tanınmayan ya da boş değer için sistem dili kullanılır."""
    global _language
    _language = code if code in ("tr", "en") else system_language()
    return _language


def language() -> str:
    return _language


def tr(text: str) -> str:
    return EN.get(text, text) if _language == "en" else text
