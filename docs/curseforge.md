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

> **Offline quest translation:** install the free quest pack for your language next to this addon: **TranslateQuest Forever TR**, **DA** (Danish), **SV** (Swedish), **HR** (Croatian), **PL** (Polish) or **RO** (Romanian). See *How many quests, in which languages* below.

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

![The in-game window (/tf) has four tabs: Translate, Messages, Quests and Settings](https://raw.githubusercontent.com/aktalaybilisim/TranslateForever/main/docs/screenshots/10-window-quests-en.png) ![The Settings tab of the in-game window](https://raw.githubusercontent.com/aktalaybilisim/TranslateForever/main/docs/screenshots/11-window-settings-en.png)

- **Incoming messages, in your language:** every chat line gets a clickable tag with **your own language code**: `[EN]` for English players, `[RU]` for Russian, `[DE]` for German, `[TR]` for Turkish. Click it and the message is translated into that language and written into your chat.
- **Outgoing messages:** **Enter** sends what you typed as it is, **Shift+Enter** translates it and sends it to the same channel. `/1`, `/p`, `/g`, whispers and other channels are kept.
- **Ready-message wheel:** bind a key, hold it, flick toward a message and release: "Ready", "Wait for mana", "Thanks" and your own messages. Icons, labels and texts are editable in Options > AddOns. Up to eight messages use the game's own radial wheel art.
- **Quest translation:** the quest window and the quest log get a button with your language code (`[EN]`, `[TR]`, `[DE]`...). Click it and the quest title, text and objective are written in your language right in the quest window, on the parchment. In Turkish, Danish, Swedish, Croatian, Polish and Romanian almost every WoW Forever quest works offline with a free quest pack. See *Quest translation* below.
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
| **Addon** (this project) | In-game window, `[TR]` tags, wheel and chat buttons. When you ask for a translation it shows the text for a fraction of a second as a small block of colored pixels in the top-left corner of the game window (256 x 64 pixels, above every other window in the game). |
| **Desktop bridge** (Windows) | Reads those pixels, translates the text, and types the result back into the chat box using the clipboard (`Ctrl+V`, `Enter`). |

The bridge **does not read game memory, does not modify game files, and never plays the game.** It only types a chat line that **you** asked for (a `[TR]` click, Shift+Enter or a ready message), and only while the game window is in front. Key sending can be turned off with `/tf keys`; translations then stay on the clipboard and in the bridge window for you to paste.

If the bridge is not running, the addon tells you so, and ready messages or untranslated messages are put in the chat box instead of being lost.

## Quest translation

For players who do not understand the quest texts: read the quest in your own language.

![The same quest in the quest details on the world map: the original English text on the left, the Turkish translation on the parchment on the right](https://raw.githubusercontent.com/aktalaybilisim/TranslateForever/main/docs/screenshots/12-quest-before-after.png)

- **Where:** the NPC quest window gets a small blue button with your language code next to its close button. The quest log has one too: the quest log window on Classic Era, the quest details on the world map on WoW Forever and Retail (next to the Back button).
- **How:** click it or type `/tf quest`. The translation replaces the quest title, text and objective in the quest window itself: the parchment and the game's own fonts stay. The game fonts have no Turkish ş, ğ, ı or İ, so these are written as s, g, i and I (ç, ö and ü stay). Languages with many letters the game fonts lack (Polish, Czech, Hungarian, Croatian, Romanian) are written in Alegreya and Metamorphous, two open-licensed (SIL OFL) fonts. Quest translation is on by default: quests in your quest pack and quests already translated open translated without a click. Click the language button to go back to the original text and turn automatic translation off; click again to turn it on. The same option is on the Quests tab of the settings page (`/tf settings`) as "Translate quests automatically", for players who want to read quests untranslated. That tab also shows your quest pack (quest count, version) and the quest library, which can be cleared there.
- **Pages:** accepting a quest (text and objective), turning it in (progress and reward text) and the NPC's greeting.
- **Quest library:** every translated quest is kept by its quest ID for your whole account. Your other characters get the same quest translated instantly, offline. The game writes it to disk when you log out or `/reload`.
- **Service:** the one you chose in the bridge's **Settings**. AI services get a quest-specific instruction: they keep the storytelling tone and leave names of characters, places and items as they are. If the AI does not answer, Google Translate is used.

### How many quests, in which languages

| Language | Quest pack (no desktop program needed) | Quests in the pack |
|---|---|---|
| **Turkish** | TranslateQuest Forever TR | 6,886 of 6,898 (99.8%), every text the quest has |
| **Danish** | TranslateQuest Forever DA | 6,855 (99.4%) |
| **Swedish** | TranslateQuest Forever SV | 6,855 (99.4%) |
| **Croatian** | TranslateQuest Forever HR | 6,855 (99.4%) |
| **Romanian** | TranslateQuest Forever RO | 6,853 (99.3%) |
| **Polish** | TranslateQuest Forever PL | 6,845 (99.2%); about 1 in 10 titles is missing, those quests are translated by the desktop program |
| **29 other languages** | none (the game itself is translated into German, French, Spanish, Portuguese, Russian, Korean, Chinese and Italian) | the desktop program translates every quest when you open it |

- **Quest packs** are separate free addons. Install the one for your language next to TranslateForever (the CurseForge app installs TranslateForever with it). A pack loads only when your language is that language and you open a quest, so it costs nothing otherwise. The packs are made for WoW Forever quests and also load on Classic Era; they are not used on Retail. If your language has a pack and it is not installed, the quest button's tooltip tells you which one to get.
- Your own translations from the desktop program always come first. Character names, classes, races and gendered words (`$N`, `$C`, `$R`, `$G`) are filled in for your character.
- **Where the texts come from:** AI translations shared under the MIT license by Forever Rosetta Stone (Raphaël / rphlmr); Swedish also uses Världen av Krigskraft (MIT); and 1,122 Turkish quests were translated by PlusWorks Studio directly from the English text (MIT). No text was taken from projects with other licenses. The license texts are in each pack's `LICENSES` folder; the full source list is in the GitHub repository (`data/quests/SOURCES_AND_LICENSES.md`).
- **Other languages and quests outside a pack need** the desktop program **1.6.5 or newer**, with key sending on (`/tf keys`), because the translation is pasted back into the addon's hidden receiver just like chat translations. Not available in combat. The offline chat dictionary cannot translate quests.

## Offline translation

The addon contains a game dictionary in 8 languages (greetings, group and LFG phrases, roles and classes, trading, city and dungeon names, common questions). It understands Turkish and Russian word endings, stretched spelling and abbreviations ("invvv", "lf2m", "sm", "zg"). It translates when the desktop program does not answer, or always if you tick **Always translate offline** in Options > AddOns (or type `/tf offline`). Choose the languages with the **My language** and **Game language** buttons on the same page, or with `/tf offline tr en`.

- Click `[TR]` on an incoming message: its language is detected and the translation is written into chat, marked `(offline ES>EN)`. If a word is not in the dictionary (place and item names aside: "where are the gnoll camps" -> "gnoll kamp nerede"), you get the meanings of the known words instead of a broken sentence (`dead = tot, quest = Quest`).
- Shift+Enter: if at least 80% of the words are known and none is unknown, the message is sent translated. Otherwise it is sent as you typed it, so no half-translated mix goes out. Names do not count.
- The dictionary knows phrases, not every word, and fixes word order with patterns ("need tank" <-> "tank lazım"). For free conversation the desktop program (Google or AI) translates much better.
- **Fewer service calls:** even while the desktop program runs, short sentences the dictionary fully knows ("ty", "inv pls", "need tank for sm") are translated by the dictionary, instantly and without using your AI tokens; they are marked `(dictionary)`. Short messages the desktop program translated are kept in a **translation memory** for your whole account, so the same message is never sent to the service twice (`(memory)`). The memory can be cleared on the Settings tab of the TranslateForever window.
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

- Translated chat text, and the quest text when the desktop program translates a quest, is sent only to the translation service you choose (default: Google Translate). Quests from a quest pack or your quest library never leave the game. Nothing else leaves your computer.
- Once a day the bridge asks GitHub for the number of the latest version and tells you when a new one is out. Nothing is downloaded and nothing about you is sent; turn it off with **Tell me when a new version is out** in the bridge's right-click menu.
- Your API key is stored only in `config.json` next to the bridge on your computer.
- The bridge log records frame types and results, never chat text.

## Known limits

- Works on **World of Warcraft Forever** (1.60), **Classic Era** (1.15) and **Retail** (12.x), on **Windows** only. The same addon and desktop program work in all three; keep one game open at a time.
- The top-left corner of the game window must not be covered (overlays such as Discord's included). HDR may distort the colors.
- While the game hides chat from addons (on Forever for example during a battleground match or a boss fight; on Retail in dungeons, raids, Mythic+ and PvP), incoming messages get no language link and cannot be translated: the game does not give their text to addons at all. The addon says so once when it happens; links come back when the match or fight is over.
- The bridge assumes Enter opens the chat box.
- Repeated identical messages are throttled (same message at most every 15 s, 2 s between ready messages) so the chat server does not treat them as spam.

---

## Türkçe

> **Tam çeviri için masaüstü programı gerekir:** [GitHub'daki TranslateForever](https://github.com/aktalaybilisim/TranslateForever) sayfasından `TranslateForever-setup-<sürüm>.exe` kurulumunu indirip çalıştırın (Program Files'a kurar, Uygulamalar listesinden kaldırılır). Kurulumsuz kullanmak için `TranslateForever-windows-<sürüm>.zip` de var.

**TranslateForever**, World of Warcraft sohbetini (Forever, Classic Era, Retail) iki yönlü çevirir: kendi dilinizde yazın, **Shift+Enter** ile çevirip gönderin; gelen mesajın sonundaki kendi dilinizin bağlantısına (`[TR]`) tıklayın, çevirisi sohbete yazılsın. Bağlantı her oyuncuda kendi dilini gösterir: Rus oyuncuda `[RU]`, Alman oyuncuda `[DE]`. Hazır mesaj çarkı, 35 dil, anahtarsız Google Translate ya da kendi anahtarınızla Groq, Gemini, Grok, Ollama. Arayüz Türkçe ve İngilizce.

**Oyun dışında da çevirir:** masaüstü programı açıkken herhangi bir programda (tarayıcı, Discord, e-posta, belge) metni seçip **Ctrl+Shift+Space**'e basın; çevirisi küçük bir pencerede açılır. **Kopyala** ile alın ya da **Yerine yaz** ile seçili metnin yerine koyun: Türkçe yazıp İngilizcesini göndermek için. Metin kendi dilinizdeyse oyun diline, başka bir dildeyse kendi dilinize çevrilir.

**Görevleri çevirir:** görev penceresinde ve görev günlüğünde kendi dilinizin düğmesi (`[TR]`) çıkar. Tıklayınca (ya da `/tf görev`) görevin başlığı, metni ve hedefi görev penceresinin içinde, parşömenin üstünde kendi dilinizde yazılır; Türkçe harfler (ş, ğ, ı) açık lisanslı yazı tipleriyle doğru görünür. Çevrilen görevler hesabınızda görev numarasıyla saklanır; öteki karakterlerinizde aynı görev çevrimdışı gelir.

**Türkçe görevler masaüstü programı olmadan da:** bu eklentinin yanına ücretsiz **TranslateQuest Forever TR** eklentisini kurun (CurseForge uygulaması TranslateForever'ı da birlikte kurar). WoW Forever'ın 6.898 görevinden **6.886'sını (%99,8)** çevrimdışı çevirir: her görevin başlığı ve İngilizcede olan bütün açıklama, hedef, ilerleme ve teslim metinleri. Paket yalnızca diliniz Türkçeyken ve bir görev açtığınızda yüklenir. Metinler Forever Rosetta Stone'un (Raphaël / rphlmr) MIT lisanslı çevirileri ile PlusWorks Studio'nun İngilizce metinden yaptığı 1.122 görevlik MIT lisanslı çeviridir; lisans metinleri paketin `LICENSES` klasöründe. Paket kurulu değilse görev düğmesinin ipucu bunu hatırlatır. Paketin dışındaki görevlerde ve paketi olmayan dillerde çeviriyi masaüstü programı (1.6.5 ya da daha yeni) yapar.

Masaüstü programı çalışmıyorsa eklenti, içindeki 8 dilli oyun sözlüğüyle çevrimdışı çeviri yapar (`/tf offline`); neleri bildiğini `/tf sözlük` penceresinde görebilirsiniz. Daha iyi çeviri için **masaüstü köprüsü** (Windows) önerilir; kaynak kodu ve kurulum anlatımı GitHub deposundadır. Köprü oyunun belleğini okumaz, oyun dosyalarına dokunmaz; yalnızca sizin istediğiniz sohbet satırını, oyun penceresi öndeyken yazar.

Günlük konuşma gibi çeviri için console.groq.com adresinden ücretsiz bir Groq anahtarı alıp köprünün **Ayarlar** penceresinde **Groq** servisine yapıştırabilirsiniz; adım adım anlatım GitHub deposundaki README'de.

---

TranslateForever is an independent fan project by **PlusWorks Studio**, not affiliated with or endorsed by Blizzard Entertainment. The code is licensed under MIT; the TranslateForever name and logo are not covered by that license, so modified copies must use their own name and logo.

Source code and the desktop bridge: [github.com/aktalaybilisim/TranslateForever](https://github.com/aktalaybilisim/TranslateForever)
