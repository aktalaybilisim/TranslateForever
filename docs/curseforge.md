<!--
CurseForge proje sayfası için metinler. CurseForge'da yeni proje oluştururken:
  - Name:        TranslateForever
  - Summary:     aşağıdaki "Summary" satırı (CurseForge sınırı: kısa bir cümle)
  - Description: "Description" başlığının altındaki her şey (editörü Markdown kipine alıp yapıştırın)
  - Category:    Chat & Communication
  - License:     MIT
  - Source:      https://github.com/aktalaybilisim/TranslateForever
Kurallar gereği İngilizce metin önce gelir; Türkçe bölüm sondadır. Doğrudan dosya indirme bağlantısı
yoktur; masaüstü programı için en başta ve en altta GitHub deposunun (kaynak kodu ve sürümler) bağlantısı durur.
CurseForge'un önizlemesi tek satır sonlarını da satır sonu sayar; bu yüzden her paragraf ve madde
tek satırdır.
-->

# Summary

Translate World of Warcraft chat in both directions (Forever, Classic Era, Retail): 35 languages, Google Translate or your own AI service.

# Description

**TranslateForever** translates chat in World of Warcraft Forever, Classic Era and Retail. Type in your own language and send it in the language of your group; click any incoming message to read it in yours. The desktop program works outside the game too: select text in any Windows program and press **Ctrl+Shift+Space**.

> **For full translations, run the companion desktop program.** WoW addons cannot reach the internet, so Google or AI translation is done by a small open-source Windows program, the *TranslateForever bridge*. Without it, the addon still translates common game phrases offline with its built-in dictionary. Get it here: **[TranslateForever on GitHub](https://github.com/aktalaybilisim/TranslateForever)** (source code, download and setup). See **How it works** and **Offline translation** below.

## Also an everyday translator for Windows

Not only for the game: while the desktop program is running (even hidden), select text in any Windows program and press **Ctrl+Shift+Space**. The translation opens next to the cursor in 35 languages, with Google Translate (no key) or your own AI service.

![Select text in a browser, press Ctrl+Shift+Space: the translation opens in a small window with Copy and Replace](https://raw.githubusercontent.com/aktalaybilisim/TranslateForever/main/docs/screenshots/08-everyday-translation-en.png)

- Read a foreign web page, news article or product page.
- Understand a message on Discord, WhatsApp Web or a forum.
- Write an e-mail or message in another language: type it in yours, select it and click **Replace** to put the translation in its place.
- **Copy** puts the translation on the clipboard; **Esc** closes the window.
- The direction is chosen for you: text in your language goes into the game language (for example Turkish to English), anything else comes into your language. The same languages and translation service as in the game are used.
- In the bridge's own text box, **Ctrl+Enter** translates without sending anything to the game and copies the result.
- The hotkey can be changed or turned off in **Settings** (Ctrl+Shift+Space, Ctrl+Shift+Y or Ctrl+F12). It does nothing while the game window is in front. Leave **Start in the background with Windows** ticked in the installer (or tick **Start with Windows** in the bridge's right-click menu): the bridge then waits hidden, shows its window only with the game, and the hotkey still works everywhere.

## Features

- **Incoming messages, in your language:** every chat line gets a clickable tag with **your own language code**: `[EN]` for English players, `[RU]` for Russian, `[DE]` for German, `[TR]` for Turkish. Click it and the message is translated into that language and written into your chat.
- **Outgoing messages:** **Enter** sends what you typed as it is, **Shift+Enter** translates it and sends it to the same channel. `/1`, `/p`, `/g`, whispers and other channels are kept.
- **Ready-message wheel:** bind a key, hold it, flick toward a message and release: "Ready", "Wait for mana", "Thanks" and your own messages. Icons, labels and texts are editable in Options > AddOns. Up to eight messages use the game's own radial wheel art.
- **Quest translation:** the quest window and the quest log get a button with your language code (`[EN]`, `[TR]`, `[DE]`...). Click it and the quest title, text and objective are translated into your language and shown next to the window. See *Quest translation* below.
- **35 languages**, chosen separately for "my language" and "the language used in game".
- **Outside the game, too:** with the desktop program running, select text in any Windows program (browser, Discord, Word...) and press **Ctrl+Shift+Space**. The translation opens in a small window; copy it or let it replace the selected text.
- **Speaking style** for AI services: *Everyday* (casual gamer chat), *Plain* (short, simple sentences that non-native readers understand easily) or *Polite*. None of them changes the meaning.
- **Translation service of your choice:** Google Translate works without any key. For natural, casual gamer-style translations you can use your own key for Groq, Google Gemini, xAI Grok, a local model (Ollama) or any OpenAI-compatible service.
- **English and Turkish interface** (`/tf lang en`, `/tf lang tr`).
- **Offline translation:** if the desktop program is not running, a built-in game dictionary translates between English, Turkish, German, French, Spanish, Italian, Portuguese and Russian. No internet or key needed.
- **Native look:** uses the game's own window, button, chat tab and wheel art. Translate, Desktop and Quick messages are three small icons next to the chat tabs (hover for what they do); they can be unlocked, dragged, and snap back to the chat tabs.

## How it works

The addon cannot send chat or access the internet by itself, so TranslateForever has two parts:

| Part | What it does |
|---|---|
| **Addon** (this project) | In-game window, `[TR]` tags, wheel and chat buttons. When you ask for a translation it shows the text for about 0.3 seconds as a small block of colored pixels in the top-left corner of the game window. |
| **Desktop bridge** (Windows) | Reads that pixel block, translates the text, and types the result back into the chat box using the clipboard (`Ctrl+V`, `Enter`). |

The bridge **does not read game memory, does not modify game files, and never plays the game.** It only types a chat line that **you** asked for (a `[TR]` click, Shift+Enter or a ready message), and only while the game window is in front. Key sending can be turned off with `/tf keys`; translations then stay on the clipboard and in the bridge window for you to paste.

If the bridge is not running, the addon tells you so, and ready messages or untranslated messages are put in the chat box instead of being lost.

## Quest translation

For players who do not understand the quest texts: read the quest in your own language.

- **Where:** the NPC quest window gets a small blue button with your language code next to its close button. The quest log has one too: the quest log window on Classic Era, the quest details on the world map on WoW Forever and Retail (next to the Back button).
- **How:** click it or type `/tf quest`. The title, text and objective go to the desktop program, and the translation opens a few seconds later in a panel next to the quest window. Scroll long texts with the mouse wheel. The panel closes with the quest window or when you pick another quest.
- **Pages:** accepting a quest (text and objective), turning it in (progress and reward text) and the NPC's greeting.
- **Remembered:** quests you already translated come back instantly until you log out.
- **Needs:** the desktop program **1.6.5 or newer**, with key sending on (`/tf keys`), because the translation is pasted back into the addon's hidden receiver just like chat translations. Not available in combat. The offline dictionary cannot translate quests.
- **Service:** the one you chose in the bridge's **Settings**. AI services get a quest-specific instruction: they keep the storytelling tone and leave names of characters, places and items as they are. If the AI does not answer, Google Translate is used.

## Offline translation

The addon contains a game dictionary in 8 languages (greetings, group and LFG phrases, roles and classes, trading, city and dungeon names, common questions). It understands Turkish and Russian word endings, stretched spelling and abbreviations ("invvv", "lf2m", "sm", "zg"). It translates when the desktop program does not answer, or always if you tick **Always translate offline** in Options > AddOns (or type `/tf offline`). Choose the languages with the **My language** and **Game language** buttons on the same page, or with `/tf offline tr en`.

- Click `[TR]` on an incoming message: its language is detected and the translation is written into chat, marked `(offline ES>EN)`. If a word is not in the dictionary (place and item names aside: "where are the gnoll camps" -> "gnoll kamp nerede"), you get the meanings of the known words instead of a broken sentence (`dead = tot, quest = Quest`).
- Shift+Enter: if at least 80% of the words are known and none is unknown, the message is sent translated. Otherwise it is sent as you typed it, so no half-translated mix goes out. Names do not count.
- The dictionary knows phrases, not every word, and fixes word order with patterns ("need tank" <-> "tank lazım"). For free conversation the desktop program (Google or AI) translates much better.
- See everything it knows in the dictionary window: `/tf dict` or the **Dictionary** button in the TranslateForever window. Search in both languages, switch languages, click a row to put it in the chat box.

## Setup

1. Install this addon.
2. Download the TranslateForever bridge from [GitHub](https://github.com/aktalaybilisim/TranslateForever) (`TranslateForever-setup-<version>.exe` under Assets) and run it on Windows 10/11. It installs to Program Files (all users) or your own user folder (just me), adds Start menu and desktop shortcuts, and can be removed under Settings > Apps. Prefer no installer? Use `TranslateForever-windows-<version>.zip`, extract the folder and run `TranslateForever.exe`.
3. Play in windowed or fullscreen (windowed) mode and type `/tf test` in game. You should see "The connection works".

## Free AI translation with Groq

Google Translate works out of the box but translates word for word. For natural, casual chat translations you can use Groq's free plan:

1. Sign up at console.groq.com (Google, GitHub or e-mail).
2. Open **API Keys**, click **Create API Key** and copy the key. It is shown only once.
3. In the bridge window click **Settings** (or type `/tf service` in game), choose **Groq** as the service and paste the key into **API key**. The address and model are filled in for you.
4. Click **Test**: if the result starts with "Groq:", the key works. Click **Save**.

The free plan has per-minute and per-day limits; your current limits are on the **Limits** page of your Groq account. If a limit is reached you are not charged; the bridge simply translates with Google Translate instead. Your key is stored only in `config.json` on your computer. With Groq selected, translated chat text is sent to Groq.

## Commands

| Command | Action |
|---|---|
| `/tf` | Open/close the window |
| `/tf settings` | Options page and wheel editor |
| `/tf service` | Translation settings of the bridge (languages, service, key) |
| `/tf wheel` | Ready-message wheel |
| `/tf add <message>` | Translate a message and add it to the ready messages |
| `/tf auto` | Translate every message (Translate button) |
| `/tf keys` | Turn key sending on/off |
| `/tf marker` | Turn the language tag (`[EN]`, `[RU]`...) on/off |
| `/tf lock` | Lock/unlock the chat buttons |
| `/tf test` | End-to-end connection test |
| `/tf lang en` / `/tf lang tr` | Interface language |
| `/tf offline` | Always translate offline (on/off) |
| `/tf offline tr en` | Offline languages: my language, game language |
| `/tf dict` | Offline dictionary window (search, sections, languages) |
| `/tf dict <word>` | Open the dictionary window searching for a word |
| `/tf quest` | Translate the open quest (quest window or the quest selected in the log) |

## Privacy

- Translated chat text, and the quest text when you use quest translation, is sent only to the translation service you choose (default: Google Translate). Nothing else leaves your computer.
- Once a day the bridge asks GitHub for the number of the latest version and tells you when a new one is out. Nothing is downloaded and nothing about you is sent; turn it off with **Tell me when a new version is out** in the bridge's right-click menu.
- Your API key is stored only in `config.json` next to the bridge on your computer.
- The bridge log records frame types and results, never chat text.

## Known limits

- Works on **World of Warcraft Forever** (1.60), **Classic Era** (1.15) and **Retail** (12.x), on **Windows** only. The same addon and desktop program work in all three; keep one game open at a time.
- The top-left corner of the game window must not be covered. HDR may distort the colors.
- The bridge assumes Enter opens the chat box.
- Repeated identical messages are throttled (same message at most every 15 s, 2 s between ready messages) so the chat server does not treat them as spam.

---

## Türkçe

> **Tam çeviri için masaüstü programı gerekir:** [GitHub'daki TranslateForever](https://github.com/aktalaybilisim/TranslateForever) sayfasından `TranslateForever-setup-<sürüm>.exe` kurulumunu indirip çalıştırın (Program Files'a kurar, Uygulamalar listesinden kaldırılır). Kurulumsuz kullanmak için `TranslateForever-windows-<sürüm>.zip` de var.

**TranslateForever**, World of Warcraft sohbetini (Forever, Classic Era, Retail) iki yönlü çevirir: kendi dilinizde yazın, **Shift+Enter** ile çevirip gönderin; gelen mesajın sonundaki kendi dilinizin bağlantısına (`[TR]`) tıklayın, çevirisi sohbete yazılsın. Bağlantı her oyuncuda kendi dilini gösterir: Rus oyuncuda `[RU]`, Alman oyuncuda `[DE]`. Hazır mesaj çarkı, 35 dil, anahtarsız Google Translate ya da kendi anahtarınızla Groq, Gemini, Grok, Ollama. Arayüz Türkçe ve İngilizce.

**Oyun dışında da çevirir:** masaüstü programı açıkken herhangi bir programda (tarayıcı, Discord, e-posta, belge) metni seçip **Ctrl+Shift+Space**'e basın; çevirisi küçük bir pencerede açılır. **Kopyala** ile alın ya da **Yerine yaz** ile seçili metnin yerine koyun: Türkçe yazıp İngilizcesini göndermek için. Metin kendi dilinizdeyse oyun diline, başka bir dildeyse kendi dilinize çevrilir.

**Görevleri çevirir:** görev penceresinde ve görev günlüğünde kendi dilinizin düğmesi (`[TR]`) çıkar. Tıklayınca (ya da `/tf görev`) görevin başlığı, metni ve hedefi kendi dilinize çevrilip pencerenin yanındaki panelde açılır; yapay zekâ servisleri anlatının tonunu ve adları korur. Masaüstü programının 1.6.5 ya da daha yeni sürümü gerekir.

Masaüstü programı çalışmıyorsa eklenti, içindeki 8 dilli oyun sözlüğüyle çevrimdışı çeviri yapar (`/tf offline`); neleri bildiğini `/tf sözlük` penceresinde görebilirsiniz. Daha iyi çeviri için **masaüstü köprüsü** (Windows) önerilir; kaynak kodu ve kurulum anlatımı GitHub deposundadır. Köprü oyunun belleğini okumaz, oyun dosyalarına dokunmaz; yalnızca sizin istediğiniz sohbet satırını, oyun penceresi öndeyken yazar.

Günlük konuşma gibi çeviri için console.groq.com adresinden ücretsiz bir Groq anahtarı alıp köprünün **Ayarlar** penceresinde **Groq** servisine yapıştırabilirsiniz; adım adım anlatım GitHub deposundaki README'de.

---

TranslateForever is an independent fan project by **PlusWorks Studio**, not affiliated with or endorsed by Blizzard Entertainment. Licensed under MIT.

Source code and the desktop bridge: [github.com/aktalaybilisim/TranslateForever](https://github.com/aktalaybilisim/TranslateForever)
