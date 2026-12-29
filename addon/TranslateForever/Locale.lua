-- TranslateForever arayüz dili.
--
-- Arayüz yazıları kaynak kodda Türkçedir. Dil İngilizce seçildiğinde (TranslateForeverDB.uiLanguage
-- == "en") her yazı bu tablodaki karşılığıyla gösterilir; tabloda olmayan yazı olduğu gibi kalır.
-- Anahtar, kaynaktaki Türkçe yazının birebir aynısı olmalıdır.

TranslateForeverLocale = { en = {} }
local EN = TranslateForeverLocale.en

-- Genel
EN["Çevir"] = "Translate"
EN["Ayarlar"] = "Settings"
EN["Sil"] = "Delete"
EN["Simge"] = "Icon"
EN["evet"] = "yes"
EN["hayır"] = "no"
EN[" bayt"] = " bytes"
EN["|cff66dd66açık|r"] = "|cff66dd66on|r"
EN["|cffdd6666kapalı|r"] = "|cffdd6666off|r"
EN["|cffdd6666Hata:|r "] = "|cffdd6666Error:|r "
EN["Arayüz dili:"] = "Interface language:"
EN["Arayüz dili değişiyor; arayüz yeniden yükleniyor."] = "Changing the interface language; reloading the interface."
EN["Kullanım: |cffffffff/tf lang tr|r ya da |cffffffff/tf lang en|r"] = "Usage: |cffffffff/tf lang tr|r or |cffffffff/tf lang en|r"

-- Çevirinin oyuna geri yazılması
EN["tuş gönderimi kapalı"] = "key sending is off"
EN["savaştasınız"] = "you are in combat"
EN["köprü az önce yanıt vermedi"] = "the bridge did not answer a moment ago"
EN["bir yazı kutusu açık"] = "a text box is open"
EN["alıcı odakta: "] = "receiver focused: "
EN[", alıcıdaki metin: "] = ", text in receiver: "
EN["Bu mesaj artık bellekte değil."] = "This message is no longer in memory."
EN["Bu mesaj "] = "This message is in "
EN[" dilinde. Karakteriniz bu dili bilmediği için oyun asıl yazıyı göstermiyor; çevrilemez."] =
    ". Your character does not know this language, so the game does not show the real text; it cannot be translated."
EN["Oyun şu an sohbet yazılarını eklentilerden gizliyor (battleground maçı ya da boss savaşı gibi). Bu sürede gelen mesajlarda "] =
    "The game is hiding chat text from addons right now (in a battleground match or a boss fight, for example). Messages that arrive meanwhile get no "
EN[" bağlantısı olmaz ve mesajlar çevrilemez; maç ya da savaş bitince yeniden çalışır."] =
    " link and cannot be translated; it works again once the match or fight is over."
EN["Çeviriden vazgeçildi."] = "Translation cancelled."
EN["Masaüstü programı çeviriyi sohbete yazamadı: çeviri çok uzun, geç geldi ya da o sırada bir tuşa basılıydı. Mesajınız sohbet kutusuna geri kondu; çeviri masaüstü penceresinde ve panoda (Ctrl+A, Ctrl+V)."] = "The desktop program could not type the translation into the chat: it is too long, came late, or a key was held down. Your message is back in the chat box; the translation is in the desktop window and on the clipboard (Ctrl+A, Ctrl+V)."
EN["Masaüstü programı mesajı sohbete yazamadı (o sırada bir tuşa basılı olabilir); mesaj sohbet kutusuna kondu, Enter ile gönderin."] = "The desktop program could not type the message into the chat (a key may have been held down); it is in the chat box, press Enter to send it."
EN["Masaüstü programı sohbete yazamadı ve şu mesaj gitmedi: "] = "The desktop program could not type into the chat, and this message was not sent: "
EN["Fısıltının alıcısı değişti; yanlış kişiye gitmesin diye şu çeviri gönderilmedi (panoda, Ctrl+V): "] = "The whisper's recipient changed, so this translation was not sent, to keep it from reaching the wrong person (it is on the clipboard, Ctrl+V): "
EN["Görev metni toplama (geliştirici için, tools/import_quest_captures.py)"] = "Collecting quest texts (for the developer, tools/import_quest_captures.py)"
EN["Çeviri oyuna ulaşmadı. Masaüstü köprüsü açık mı? (Çeviri orada görünüyor olabilir.)"] =
    "The translation did not reach the game. Is the desktop bridge running? (It may be showing there.)"
EN["Çeviri masaüstü penceresinde ("] = "The translation is in the desktop window ("
EN["Çeviri panoya geliyor: |cffffffffEnter|r, |cffffffffCtrl+V|r, |cffffffffEnter|r."] =
    "The translation is coming to the clipboard: |cffffffffEnter|r, |cffffffffCtrl+V|r, |cffffffffEnter|r."
EN["Bu istemci giden mesaj yakalamayı desteklemiyor; penceredeki yazı kutusunu kullanın."] =
    "This client does not support catching outgoing messages; use the text box in the window."
EN["[pencere] sen"] = "[window] you"

-- Çevrimdışı çeviri (eklentinin sözlüğü)
EN["çevrimdışı"] = "offline"
EN["çevrimdışı, sözcükler"] = "offline, words"
EN["Bu mesaj zaten sizin dilinizde görünüyor."] = "This message already seems to be in your language."
EN["Çevrimdışı sözlükte bu mesajın karşılığı yok."] = "The offline dictionary has no translation for this message."
EN["Masaüstü programı yanıt vermiyor; mesaj çevrimdışı çevrilip sohbet kutusuna kondu, kontrol edip Enter ile gönderin."] =
    "The desktop program is not answering; the message was translated offline and put in the chat box, check it and press Enter to send."
EN["Çevrimdışı sözlükte karşılığı yok; mesajınız yazıldığı gibi gönderildi."] = "No match in the offline dictionary; your message was sent as typed."
EN["\"Her zaman çevrimdışı çevir\" açık, masaüstü programı kullanılmıyor. Kapatmak için: /tf offline"] = "\"Always translate offline\" is on, so the desktop program is not used. To turn it off: /tf offline"
EN["Çevrimdışı sözlükte karşılık bulunamadı; hazır mesaj eklenmedi."] = "No match in the offline dictionary; the ready message was not added."
EN["Çevrimdışı sözlükte karşılık bulunamadı."] = "No match in the offline dictionary."
EN["|cffdd6666Çevrimdışı sözlükte karşılık bulunamadı.|r"] = "|cffdd6666No match in the offline dictionary.|r"
EN["Çevrimdışı sözlük"] = "Offline dictionary"
EN["İfadeler"] = "Phrases"
EN["İsimler"] = "Nouns"
EN["Kalıplar"] = "Patterns"
EN["Kısaltmalar"] = "Abbreviations"
EN["Hazır ifadeler: yazdığınız ifade, karşılığıyla değiştirilir."] = "Ready phrases: what you type is replaced with its translation."
EN["İsimler kalıplardaki ... yerine gelir; ekli hâlleri de tanınır (zindana, gruba)."] =
    "Nouns fill the ... in patterns; Turkish and Russian forms with endings are recognized too."
EN["Kalıplarda ... yerine bir isim ya da ad gelir: ... lazım = need ..."] = "In patterns the ... is a noun or a name: need ... = ... lazım"
EN["Kısaltmalar her dilde aynı yazılır; çeviride olduğu gibi kalır."] = "Abbreviations are written the same in every language and kept as they are."
EN["Sözlükte bulunamadı: "] = "Not in the dictionary: "
EN["Masaüstü programı olmadan çeviren, eklentinin içindeki sözlük"] = "The dictionary inside the addon; it translates without the desktop program"
EN["Değiştir"] = "Swap"
EN["Listelenen iki dili yer değiştirir; çeviri dillerinize dokunmaz."] = "Swaps the two listed languages; your translation languages stay as they are."
EN["Listelenen diller"] = "Listed languages"
EN["Yalnızca bu pencerede, hangi dilden hangi dile listeleneceğini seçer. Çeviri dilleriniz TranslateForever penceresinin Ayarlar sekmesindedir."] =
    "Only in this window: which language is listed against which. Your translation languages are on the Settings tab of the TranslateForever window."
EN["Ara:"] = "Search:"
EN["Ara"] = "Search"
EN["Kendi dilinizde ya da oyun dilinde yazın: lazım, portal, bye..."] = "Type in your language or the game language: need, portal, bye..."
EN["Tık: sohbet kutusuna yaz"] = "Click: put it in the chat box"
EN["Kalıp: ... yerine bir isim yazın"] = "Pattern: write a noun in place of the ..."
EN["Önceki sayfa"] = "Previous page"
EN["Sonraki sayfa"] = "Next page"
EN["Tık: sohbet kutusuna yaz  ·  Tekerlek: kaydır"] = "Click: put it in the chat box  ·  Wheel: scroll"
EN["Sözlük"] = "Dictionary"
EN["Sözlüğün neleri çevirdiğini gösterir: ifadeler, isimler, kalıplar."] = "Shows what the dictionary translates: phrases, nouns, patterns."
EN["Diller: "] = "Languages: "
EN["Kullanım: |cffffffff/tf offline tr en|r  (benim dilim, oyun dili: tr, en, de, fr, es, it, pt, ru, pl, ja...)"] =
    "Usage: |cffffffff/tf offline en tr|r  (my language, game language: en, tr, de, fr, es, it, pt, ru, pl, ja...)"
EN["Her zaman çevrimdışı çevir"] = "Always translate offline"
EN["Görevleri kendiliğinden çevir"] = "Translate quests automatically"
EN["Açık: paketteki ve daha önce çevrilmiş görevler açılınca çevrili görünür. Kapalı: görevler özgün metniyle açılır; görev penceresindeki dil düğmesiyle istediğinizi çevirebilirsiniz."] =
    "On: quests in your quest pack and quests already translated open translated. Off: quests open with their original text; translate the ones you want with the language button in the quest window."
EN["Her zaman çevrimdışı çevir (masaüstü programı olmadan)"] = "Always translate offline (without the desktop program)"
EN["Açıkken çeviriyi eklentinin içindeki sözlük yapar (8 dil, oyun ifadeleri). Kapalıyken sözlük yalnızca masaüstü programı yanıt vermezse kullanılır."] =
    "When on, the dictionary built into the addon translates (8 languages, game phrases). When off, it is used only if the desktop program does not answer."
EN["Benim dilim: "] = "My language: "
EN["Oyun dili: "] = "Game language: "
EN["Diller"] = "Languages"
EN["Masaüstü programı da bunları kullanır"] = "The desktop program uses them too"
EN["Tıklayınca dil listesi açılır. Masaüstü programı da bu dilleri kullanır; çevrimdışı sözlük bunların sekizini bilir."] =
    "Click to choose from the language list. The desktop program uses these languages too; the offline dictionary knows eight of them."
EN["Gri diller çevrimdışı sözlükte yok: yalnızca masaüstü programıyla çevrilir."] =
    "Grey languages are not in the offline dictionary: only the desktop program translates them."
EN[" çevrimdışı sözlükte yok; gelen mesajlar yalnızca masaüstü programıyla çevrilir."] =
    " is not in the offline dictionary; incoming messages are translated only by the desktop program."
EN[" çevrimdışı sözlükte yok; mesajınız yazıldığı gibi gönderildi."] = " is not in the offline dictionary; your message was sent as you typed it."
EN["Diller masaüstü programından alındı: "] = "Languages taken from the desktop program: "
EN[". Artık oyunda seçilir: TranslateForever penceresi > Ayarlar."] = ". From now on they are chosen in game: TranslateForever window > Settings."
EN["Masaüstü programı eski sürüm: oyunda seçtiğiniz dilleri bilmiyor, kendi Ayarlar'ındakini kullanıyor. Güncelleyin: "] =
    "The desktop program is an old version: it does not know the languages you chose in game and uses the ones in its own Settings. Update it: "

-- Masaüstü programı çalışmıyorsa
EN["Masaüstü programı çalışmıyor, pencere açılamadı. TranslateForever.exe'yi başlatın; programın sağ tık menüsünden \"Windows açılınca başlat\"ı işaretlerseniz oyunla birlikte açılır."] =
    "The desktop program is not running, so its window could not be opened. Start TranslateForever.exe; tick \"Start with Windows\" in its right-click menu and it will open together with the game."
EN["|cffdd6666Masaüstü programı yanıt vermiyor.|r Çeviri ve hazır mesajlar için bilgisayarda TranslateForever.exe çalışıyor olmalı ve penceresi oyunun sol üst köşesini örtmemeli. İndirme: "] =
    "|cffdd6666The desktop program is not answering.|r TranslateForever.exe must be running on your computer for translations and ready messages, and its window must not cover the top-left corner of the game. Download: "
EN["Masaüstü programı yanıt vermiyor; çeviri yapılamadı."] = "The desktop program is not answering; nothing was translated."
EN["özgün"] = "original"
EN["Bilinen mesajları anında çevir"] = "Show known messages translated"
EN["Daha önce çevrilmiş mesajlar ve kısa sözlük cümleleri sohbette çevrilmiş olarak görünür. Masaüstü programı gerekmez."] = "Messages translated before and short dictionary phrases show up already translated in chat. The desktop program is not needed."
EN["Yeşil [>TR] etiketine tıklayınca mesajın özgünü görünür."] = "Click the green [>TR] tag to see the original message."
EN["Son mesajları çevir"] = "Translate recent messages"
EN["Toplu çeviri tuşu"] = "Key for translating recent messages"
EN["Sohbetteki çevrilmemiş son 10 mesajı masaüstü programıyla bir kerede çevirir. Çeviriler mesajların yerine yazılır; yeşil [>TR] etiketine tıklayınca özgünü görünür."] = "Translates the last 10 untranslated chat messages at once with the desktop program. The translations replace the messages; click the green [>TR] tag to see the original."
EN["Yeniden basınca daha eski mesajlara geçer. Yanındaki düğmeyle bir tuşa atayabilirsiniz."] = "Press it again for older messages. The button next to it assigns a key."
EN[" mesaj"] = " messages"
EN["Çevrilemeyen mesaj: "] = "Messages not translated: "
EN[". Yeniden deneyebilirsiniz."] = ". You can try again."
EN["Çevrilecek yeni mesaj yok."] = "There are no new messages to translate."
EN["Masaüstü programı eski sürüm: toplu çeviriyi bilmiyor. Güncelleyin: "] = "The desktop program is an old version that cannot translate several messages at once. Update it: "
EN["Son mesajlar sözlükte yok. Toplu çeviri için \"Her zaman çevrimdışı\" kapalı, masaüstü programı açık olmalı."] = "The recent messages are not in the dictionary. To translate them, turn off \"Always offline\" and run the desktop program."
EN["Toplu çeviri şu an yapılamıyor: "] = "Recent messages cannot be translated right now: "
EN["Toplu çeviri için gelen mesajlardaki dil bağlantısı açık olmalı: /tf etiket"] = "Translating recent messages needs the language link on incoming messages: /tf marker"
EN["Masaüstü programı yanıt vermiyor; mesajınız çevrilmeden sohbet kutusuna geri kondu."] =
    "The desktop program is not answering; your message was put back in the chat box untranslated."
EN["Çeviri sohbete yazılırken Enter'a basıldı ve mesaj gitmedi; mesajınız sohbet kutusuna geri kondu, yeniden gönderin. Çeviri yazılırken tuşlara basmayın."] =
    "Enter was pressed while the translation was being typed into chat, so the message was not sent; it is back in the chat box, send it again. Don't press keys while the translation is being typed."
EN["Çeviri sohbete yazılırken Enter'a basıldı ve şu mesaj gitmedi: "] =
    "Enter was pressed while the translation was being typed into chat, so this message was not sent: "
EN["Masaüstü programı yanıt vermiyor; mesaj sohbet kutusuna kondu, Enter ile gönderin."] =
    "The desktop program is not answering; the message is in the chat box, press Enter to send it."
EN["[hazır mesaj]"] = "[ready message]"

-- Hazır mesajlar
EN["Selam"] = "Hello"
EN["Hazırım"] = "Ready"
EN["Bir saniye"] = "One sec"
EN["Mana bekleyin"] = "Wait for mana"
EN["Summon lütfen"] = "Summon please"
EN["Teşekkürler"] = "Thanks"
EN["Özür dilerim"] = "Sorry"
EN["İyi oyundu"] = "GG"
EN["Yeni mesaj"] = "New message"
EN["En fazla "] = "At most "
EN[" hazır mesaj olabilir; önce birini silin (Shift+sağ tık)."] = " ready messages are allowed; delete one first (Shift+right-click)."
EN[" mesaj."] = " messages."
EN["Hazır mesaj eklendi: "] = "Ready message added: "
EN["Hazır mesaj silindi: "] = "Ready message deleted: "
EN["Bu mesajı az önce gönderdiniz. Aynı mesajı art arda göndermek oyunun spam korumasını tetikler."] =
    "You just sent this message. Repeating the same message triggers the game's spam protection."
EN["Çok hızlı: hazır mesajlar arasında birkaç saniye bekleyin."] = "Too fast: wait a few seconds between ready messages."
EN["Çeviri gelmedi; hazır mesaj eklenmedi."] = "No translation arrived; the ready message was not added."
EN["Şu an çeviri alınamıyor (savaş, açık yazı kutusu ya da tuş gönderimi kapalı)."] =
    "Translation is unavailable right now (combat, an open text box, or key sending is off)."
EN["Kullanım: |cffffffff/tf ekle mesaj|r  (kendi dilinizde yazın; oyun diline otomatik çevrilir)"] =
    "Usage: |cffffffff/tf add message|r  (write in your language; it is translated into the game language)"

-- Bağlantı testi ve komutlar
EN["|cff66dd66Bağlantı çalışıyor.|r Gelen çeviri: "] = "|cff66dd66The connection works.|r Translation received: "
EN["|cffdd6666Köprü yanıt vermedi|r ("] = "|cffdd6666The bridge did not answer|r ("
EN["). TranslateForever.exe çalışıyor mu?"] = "). Is TranslateForever.exe running?"
EN["Tek yönlü test: kare 5 saniye sol üst köşede; masaüstü penceresinde \"Oyun bağlantısı çalışıyor\" yazmalı."] =
    "One-way test: the frame stays in the top-left corner for 5 seconds; the desktop window should say \"Game connection works\"."
EN["Kayıtlı hata yok."] = "No errors recorded."
EN["Oyun savaşta ve maçta eklentinin çevirdiği mesajı göndermiyor; mesajınız yazıldığı gibi gönderildi."] =
    "In combat and in matches the game does not send a message an addon has translated; yours was sent as you typed it."
EN["Oyun savaşta ve maçta eklentinin sohbet kutusuna koyduğu mesajı göndermiyor. Kutuya konmayan mesajınız: "] =
    "In combat and in matches the game does not send a message an addon has put in the chat box. Your message, not put there: "
EN["Oyun, eklenti yüzünden mesajınızı göndermedi. /reload yazın, sonra mesajı yeniden gönderin."] =
    "The game did not send your message because of the addon. Type /reload, then send the message again."
EN[" hata kayıtlı; en yenisi: "] = " errors recorded; latest: "
EN["Her mesajı çevir (kapalıyken yalnızca Shift+Enter çevirir)"] = "Translate every message (when off, only Shift+Enter translates)"
EN["Tuş gönderimi (çeviriyi oyuna yaz / otomatik gönder)"] = "Key sending (type translations into the game / send automatically)"
EN["Mesajlardaki dil bağlantısı ([TR], [RU]...)"] = "Language link on messages ([EN], [RU]...)"
EN["Tanılama karesi 5 saniye sol üst köşede."] = "The diagnostic frame is in the top-left corner for 5 seconds."
EN["Çeviri servisinin ayarları masaüstünde açıldı (Alt+Tab): servis ve anahtar. Diller oyunda seçilir: /tf ayar."] =
    "Translation service settings opened on the desktop (Alt+Tab): service and key. Languages are chosen in game: /tf settings."
EN["Sohbet düğmeleri kilidi"] = "Chat buttons lock"
EN["Her mesajı çevir "] = "Translate every message "
EN[" (kapalıyken Shift+Enter çevirir), tuş gönderimi "] = " (when off, Shift+Enter translates), key sending "
EN[", dil bağlantısı "] = ", language link "
EN["|cffffffff/tf|r pencere  ·  |cffffffff/tf ayar|r ayarlar ve çark düzeni  ·  |cffffffff/tf cark|r hazır mesaj çarkı  ·  |cffffffff/tf ekle <mesaj>|r  ·  |cffffffff/tf auto|r  ·  |cffffffff/tf gonder|r  ·  |cffffffff/tf etiket|r  ·  |cffffffff/tf toplu|r son mesajları çevir  ·  |cffffffff/tf anında|r bilinenleri anında çevir  ·  |cffffffff/tf test|r  ·  |cffffffff/tf offline|r çevrimdışı  ·  |cffffffff/tf sözlük|r çevrimdışı sözlük  ·  |cffffffff/tf görev|r açık görevi çevir  ·  |cffffffff/tf uygulama|r masaüstü penceresi  ·  |cffffffff/tf minimap|r minimap düğmesi  ·  |cffffffff/tf lang en|r English"] =
    "|cffffffff/tf|r window  ·  |cffffffff/tf settings|r settings and wheel editor  ·  |cffffffff/tf wheel|r ready-message wheel  ·  |cffffffff/tf add <message>|r  ·  |cffffffff/tf auto|r  ·  |cffffffff/tf keys|r  ·  |cffffffff/tf marker|r  ·  |cffffffff/tf batch|r translate recent messages  ·  |cffffffff/tf instant|r show known ones translated  ·  |cffffffff/tf test|r  ·  |cffffffff/tf offline|r offline  ·  |cffffffff/tf dict|r offline dictionary  ·  |cffffffff/tf quest|r translate the open quest  ·  |cffffffff/tf app|r desktop window  ·  |cffffffff/tf minimap|r minimap button  ·  |cffffffff/tf lang tr|r Türkçe"

-- Tuş atama adları
EN["Hazır mesaj çarkı"] = "Ready-message wheel"
EN["Pencereyi aç/kapat"] = "Toggle window"

-- Çark
EN["Hazır mesaj yok. /tf ayar ile ekleyin."] = "No ready messages. Add some with /tf settings."

-- Pencere
EN["Atanmadı"] = "Not bound"
EN["Savaştayken tuş atanamaz."] = "Keys cannot be bound in combat."
EN["Bir tuşa basın..."] = "Press a key..."
EN["Pencereyi büyüt"] = "Make the window bigger"
EN["Pencereyi küçült"] = "Make the window smaller"
EN["Ayarlar ve çark düzeni"] = "Settings and wheel editor"
EN["Hazır mesajların simgesini, yazısını ve mesajını düzenleyin."] = "Edit the icon, label and text of your ready messages."
EN["Gelen mesaj"] = "Incoming message"
EN["Sohbette bir mesajın sonundaki dil bağlantısına ([TR], [RU]...) tıklayın."] = "Click the language link ([EN], [RU]...) at the end of a chat message."
EN["Çevirisi"] = "Translation"
EN["Yaz, oyun diline çevir  |cffaaaaaa(/1, /p, /w İsim öneki yazılabilir)|r"] =
    "Type, translate into the game language  |cffaaaaaa(a /1, /p or /w Name prefix works)|r"
EN["|cffaaaaaaçevriliyor...|r"] = "|cffaaaaaatranslating...|r"
EN["|cff999999çevriliyor...|r"] = "|cff999999translating...|r"
EN["|cffdd6666Çeviri gelmedi. Masaüstü köprüsü açık mı?|r"] = "|cffdd6666No translation arrived. Is the desktop bridge running?|r"
EN["|cffaaaaaaÇeviri panoya geliyor: sohbette Ctrl+V.|r"] = "|cffaaaaaaThe translation is coming to the clipboard: Ctrl+V in chat.|r"
EN["Hazır mesajlar"] = "Ready messages"
EN["Sohbete yaz"] = "Put in chat"
EN["Çeviriyi sohbet kutusuna koyar; Enter ile gönderirsiniz."] = "Puts the translation into the chat box; you send it with Enter."
EN["Hazır mesaja ekle"] = "Add to ready messages"
EN["Bu çeviriyi hazır mesajlara kaydeder (en fazla "] = "Saves this translation as a ready message (at most "
EN["Tık: sohbetin şu anki kanalına gönder"] = "Click: send to the current chat channel"
EN["Shift+tık: sohbet kutusuna yaz"] = "Shift+click: put in the chat box"
EN["Shift+sağ tık: sil"] = "Shift+right-click: delete"
EN["Çark tuşu:"] = "Wheel key:"
EN["Hazır mesaj çarkı tuşu"] = "Ready-message wheel key"
EN["Tık: yeni tuş ata, sonra tuşa basın (Esc: vazgeç)"] = "Click: bind a new key, then press it (Esc: cancel)"
EN["Sağ tık: atamayı kaldır"] = "Right-click: remove the binding"
EN["Oyunda: tuşa basılı tutup fareyi mesaja çekin ve bırakın"] = "In game: hold the key, move the mouse to a message, release"
EN["ya da tuşa basıp mesaja tıklayın."] = "or press the key and click a message."
EN["Çarkı aç"] = "Open wheel"
EN["Her mesajı çevir"] = "Translate every message"
EN["Kapalı: Enter olduğu gibi gönderir, Shift+Enter çevirip gönderir."] = "Off: Enter sends as typed, Shift+Enter translates and sends."
EN["Açık: Enter çevirir, Shift+Enter olduğu gibi gönderir."] = "On: Enter translates, Shift+Enter sends as typed."
EN["Dil bağlantısı"] = "Language link"
EN["Gelen mesajların sonuna kendi dilinizin kodunu ([TR], [RU]...) tıklanabilir olarak ekler."] = "Adds your own language code ([EN], [RU]...) as a clickable link to incoming messages."
EN["Tuş gönderimi"] = "Key sending"
EN["Köprü, çeviriyi oyuna Ctrl+V ve Enter yollayarak yazar."] = "The bridge types translations into the game by sending Ctrl+V and Enter."
EN["Kapalıyken çeviriler panoda ve masaüstü penceresinde kalır."] = "When off, translations stay on the clipboard and in the desktop window."
EN["Sohbet düğmeleri"] = "Chat buttons"
EN["Sohbet sekmelerinin yanında Çevir, Masaüstü ve Hazır düğmeleri."] = "The Translate, Desktop and Ready buttons next to the chat tabs."
EN["Bağlantıyı dene"] = "Test connection"
EN["Masaüstü penceresi"] = "Desktop window"
EN["Köprü: henüz denenmedi"] = "Bridge: not tested yet"
EN["Köprü: bağlı"] = "Bridge: connected"
EN["Köprü: uygulama yanıt vermiyor"] = "Bridge: the app is not answering"
EN["Gelen mesaj  |cff999999["] = "Incoming message  |cff999999["

-- Sohbet düğmeleri
EN["Düğmeler kilitli. Taşımak için soldaki kilit simgesine tıklayın."] = "The buttons are locked. Click the lock icon on the left to move them."
EN["Düğmeler sohbet sekmelerine yapıştı."] = "The buttons snapped to the chat tabs."
EN["Düğmeler |cffdd6666kilitlendi|r."] = "Buttons |cffdd6666locked|r."
EN["Düğmeler |cff66dd66kilitli değil|r: herhangi birinden tutup sürükleyin, sonra kilide tıklayıp sabitleyin."] =
    "Buttons |cff66dd66unlocked|r: drag any of them, then click the lock to fix them in place."
EN["Düğmeler kilitli"] = "Buttons locked"
EN["Tık: kilidi aç, sonra düğmeleri sürükleyip taşıyın"] = "Click: unlock, then drag the buttons to move them"
EN["Sağ tık: sohbet sekmelerinin yanına geri al"] = "Right-click: put back next to the chat tabs"
EN["Düğmeler kilitli değil"] = "Buttons unlocked"
EN["Düğmelerden birini tutup istediğiniz yere sürükleyin."] = "Drag any button to where you want it."
EN["Sohbet sekmelerine yaklaştırıp bırakırsanız oraya yapışır."] = "Drop them near the chat tabs and they snap there."
EN["Tık: kilitle"] = "Click: lock"
EN["Çevir |cff66dd66açık|r: Enter çevirip gönderir, Shift+Enter olduğu gibi gönderir."] =
    "Translate |cff66dd66on|r: Enter translates and sends, Shift+Enter sends as typed."
EN["Çevir |cffdd6666kapalı|r: Enter olduğu gibi gönderir, Shift+Enter çevirip gönderir."] =
    "Translate |cffdd6666off|r: Enter sends as typed, Shift+Enter translates and sends."
EN["Sağ tık: TranslateForever penceresi"] = "Right-click: TranslateForever window"
EN["Masaüstü"] = "Desktop"
EN["Seçiliyken masaüstü çeviri penceresi görünür;"] = "While selected, the desktop translation window is shown;"
EN["başka bir sohbet sekmesine geçince gizlenir."] = "it hides when you switch to another chat tab."
EN["Hazır"] = "Ready"
EN["Tık: mesaj çarkını aç, seçtiğiniz mesaj gönderilir."] = "Click: open the message wheel; the message you pick is sent."
EN["Sağ tık: mesaj ekle / sil (pencere)"] = "Right-click: add / delete messages (window)"
EN["Çevir: açık"] = "Translate: on"
EN["Çevir: kapalı"] = "Translate: off"

-- Minimap düğmesi
EN["Sol tık: pencere"] = "Left-click: window"
EN["Sağ tık: masaüstü penceresi"] = "Right-click: desktop window"
EN["Shift+sol tık: düğmeyi gizle"] = "Shift+left-click: hide the button"
EN["Sürükle: düğmeyi taşı"] = "Drag: move the button"
EN["Minimap düğmesi"] = "Minimap button"
EN["Minimap düğmesini göster"] = "Show the minimap button"
EN["Düğmenin üzerinde Shift+sol tık da gizler. Komut: /tf minimap"] = "Shift+left-click on the button hides it too. Command: /tf minimap"
EN["Minimap düğmesi gizlendi. Geri getirmek için: |cffffffff/tf minimap|r ya da Ayarlar > \"Minimap düğmesini göster\"."] =
    "The minimap button is hidden. To bring it back: |cffffffff/tf minimap|r or Settings > \"Show the minimap button\"."

-- Ayar sayfası
EN["Simge seçin"] = "Pick an icon"
EN["Tıklayıp çarkta görünecek simgeyi seçin."] = "Click to pick the icon shown on the wheel."
EN["Çeviri gelmedi; masaüstü köprüsü açık mı?"] = "No translation arrived; is the desktop bridge running?"
EN["Şu an çeviri alınamıyor ("] = "Translation is unavailable right now ("
EN["Soldaki yazıyı oyun diline çevirip mesaj kutusuna yazar."] = "Translates the label on the left into the game language and fills the message box."
EN["Yukarı taşı"] = "Move up"
EN["Aşağı taşı"] = "Move down"
EN["Pencere: /tf  ·  Çark: /tf cark  ·  Bu sayfa: /tf ayar"] = "Window: /tf  ·  Wheel: /tf wheel  ·  This page: /tf settings"
-- Ayar sayfasının sekmeleri ve bölümleri
EN["Sohbet"] = "Chat"
EN["Görevler"] = "Quests"
EN["Sohbet çevirisi"] = "Chat translation"
EN["Düğmeler ve yazı"] = "Buttons and text"
EN["Masaüstü programı"] = "Desktop program"
EN["Masaüstü programı (TranslateForever.exe) sohbeti ve paketlerde olmayan görevleri çevirir. Penceresi oyunun sol üst köşesini örtmemeli."] =
    "The desktop program (TranslateForever.exe) translates chat and quests that are not in a pack. Its window must not cover the top-left corner of the game."
EN["Açıkken paketteki ve daha önce çevrilmiş görevler, görev penceresi açılır açılmaz kendi dilinizde görünür. Görev penceresindeki mavi dil düğmesi açık görevi çevirir ya da özgün metne döndürür."] =
    "When on, quests in your pack and quests translated before show in your language as soon as the quest window opens. The blue language button on the quest window translates the open quest or shows its original text."
EN["Görev paketi"] = "Quest pack"
EN["Masaüstü programı olmadan çeviri"] = "Translation without the desktop program"
EN["Görev dili: "] = "Quest language: "
EN["masaüstü programındaki \"Benim dilim\""] = "\"My language\" in the desktop program"
EN["kurulu tek görev paketi"] = "the only quest pack installed"
EN["çevrimdışı sözlükteki \"Benim dilim\""] = "\"My language\" of the offline dictionary"
EN["Retail'de görev paketleri kullanılmaz; görevler masaüstü programıyla çevrilir."] =
    "Quest packs are not used on Retail; quests are translated by the desktop program."
EN["Kurulu: "] = "Installed: "
EN[" görev"] = " quests"
EN["Kurulu değil: CurseForge'dan \"%s\" eklentisini kurun; görevlerin çoğu masaüstü programı olmadan çevrilir."] =
    "Not installed: install the \"%s\" addon from CurseForge; most quests are then translated without the desktop program."
EN["Bu dil için görev paketi yok; görevler masaüstü programıyla çevrilir."] =
    "There is no quest pack for this language; quests are translated by the desktop program."
EN["Kurulu görev paketleri: "] = "Installed quest packs: "
EN["  (hangisinin kullanılacağını görev dili belirler)"] = "  (the quest language decides which one is used)"
EN["Yazı tipi: oyunun kendi yazı tipi; yazı tipinde olmayan harfler en yakın harfle yazılır (ş, ğ, ı: s, g, i)."] =
    "Font: the game's own font; letters the font does not have are written with the closest letter."
EN["Yazı tipi: oyunun kendi yazı tipi."] = "Font: the game's own font."
EN["Yazı tipi: dilin bütün harflerini içeren açık lisanslı yazı tipi (Alegreya, Metamorphous)."] =
    "Font: an open-licensed font with every letter of the language (Alegreya, Metamorphous)."
EN["Görev kütüphanesi"] = "Quest library"
EN["Görevleri çevir"] = "Translate quests"
EN["Açık: paketteki ve daha önce çevrilmiş görevler çevrili açılır."] = "On: quests in your pack and quests translated before open translated."
EN["Kapalı: görevler özgün metniyle açılır; görev penceresindeki dil düğmesi çevirir."] =
    "Off: quests open with their original text; the language button on the quest window translates them."
EN["Görev ayarları"] = "Quest settings"
EN["Görev paketinin durumu, yazı tipi ve görev kütüphanesi."] = "Your quest pack, the font and the quest library."
EN["Masaüstü programıyla çevrilen görevler burada saklanır (hesap geneli): aynı görev başka bir karakterle açılınca yeniden çevrilmez, hemen gelir."] =
    "Quests translated by the desktop program are kept here (account-wide): the same quest on another character is not translated again, it shows at once."
EN["Bu dilde kayıtlı: "] = "Saved in this language: "
EN["Kütüphaneyi temizle"] = "Clear the library"
EN["Emin misiniz? Yine tıklayın"] = "Sure? Click again"
EN["Görev kütüphanesi temizlendi: "] = "Quest library cleared: "
EN[" görev silindi. Paketteki çeviriler duruyor."] = " quests removed. The translations in your quest pack stay."
EN["Bu dildeki kayıtlı görev çevirilerini siler."] = "Removes the saved quest translations in this language."
EN["Görev paketindeki çeviriler silinmez."] = "The translations in the quest pack are not removed."
EN["Silmek için iki kez tıklayın."] = "Click twice to remove."
EN["Kapalı: Enter olduğu gibi gönderir, Shift+Enter çevirir. Açık: tam tersi."] = "Off: Enter sends as typed, Shift+Enter translates. On: the other way round."
EN["Gelen mesajlara dil bağlantısı ekle"] = "Language link on incoming messages"
EN["Bağlantıya tıklayınca mesajın çevirisi sohbete yazılır."] = "Clicking the link writes the message's translation into chat."
EN["Tuş gönderimi (köprü oyuna yazar)"] = "Key sending (the bridge types into chat)"
EN["Sohbet düğmeleri (Çevir, Masaüstü, Hazır)"] = "Chat buttons (Translate, Desktop, Ready)"
EN["Sohbet sekmelerinin yanındaki düğmeleri gösterir. Yeri, boyutu ve ne zaman görüneceği Düzenleme Modu'ndan (Esc > Edit Mode) ayarlanır."] =
    "Shows the buttons next to the chat tabs. Their place, size and when they show are set in Edit Mode (Esc > Edit Mode)."
-- Sohbet düğmeleri Düzenleme Modu'nda (EditMode.lua)
EN["Yeri ve boyutu: Esc > Edit Mode."] = "Place and size: Esc > Edit Mode."
EN["Her zaman"] = "Always"
EN["Savaş dışında"] = "Out of combat"
EN["Grupta ya da baskında"] = "In a group or raid"
EN["Zindan ve baskınlarda"] = "In dungeons and raids"
EN["Ne zaman görünsün"] = "When to show"
EN["Düzenleme Modu'nda düğmeler her zaman görünür."] = "In Edit Mode the buttons always show."
EN["Boyut"] = "Size"
EN["TranslateForever ayarlarını aç"] = "Open TranslateForever settings"
EN["Sohbet düğmelerini kilitle"] = "Lock the chat buttons"
EN["Kilit açıkken düğmeler, başlarındaki kilit simgesinden sürüklenerek taşınır."] = "While unlocked, the buttons can be dragged to a new place."
EN["Türkçe harfleri düzelt (yazma kutusu, balonlar)"] = "Fix missing letters (edit box, chat bubbles)"
EN["Sohbet yazma kutusunun ya da konuşma balonlarının yazı tipinde ş, ğ gibi harfler yoksa (kutucuk çıkıyorsa) sohbetin yazı tipini kullanır."] =
    "If the chat edit box or the chat bubbles use a font that lacks some letters (they show as boxes), the chat font is used instead."
EN["Pencereyi aç"] = "Open window"
EN["Çeviri servisi"] = "Translation service"
EN["Masaüstü köprüsünün ayar penceresini açar:"] = "Opens the desktop bridge's settings window:"
EN["Diller burada, yukarıda seçilir."] = "Languages are chosen here, above."
EN["çeviri servisi (Google Translate ya da bir yapay zekâ) ve kendi API anahtarınız."] = "the translation service (Google Translate or an AI) and your own API key."
EN["Hazır mesajlar (çark)"] = "Ready messages (wheel)"
EN["Yazıp Enter'a basın; hemen kaydedilir ve çarka yansır."] = "Type and press Enter; it is saved at once and shows on the wheel."
EN["Çarkta görünen yazı"] = "Label on the wheel"
EN["Gönderilecek mesaj (oyun dilinde)"] = "Message to send (in the game language)"
EN["+ Yeni mesaj"] = "+ New message"
EN["Yazıyı kendi dilinizde girin, sonra satırdaki Çevir ile oyun dilindeki karşılığını doldurun."] =
    "Write the label in your language, then use Translate on the row to fill in the game-language text."
EN["Ayar sayfası: Esc > Options > AddOns > TranslateForever"] = "Settings page: Esc > Options > AddOns > TranslateForever"

-- Görev çevirisi (Quest.lua)
EN["Fare tekerleğiyle kaydırın."] = "Scroll with the mouse wheel."
EN["Görev çevirisi"] = "Quest translation"
EN["Çevrilecek görev metni bulunamadı. Görev penceresini ya da günlükte bir görevi açın."] =
    "No quest text found. Open a quest window or a quest in your quest log."
EN["Çevriliyor..."] = "Translating..."
EN["Masaüstü programı çeviriyor; birkaç saniye sürebilir."] = "The desktop program is translating; this can take a few seconds."
EN["[görev]"] = "[quest]"
EN["Masaüstü programı yanıt vermedi. Görev çevirisi için bilgisayarda TranslateForever.exe (1.6.5 ya da daha yeni) çalışıyor olmalı ve penceresi oyunun sol üst köşesini örtmemeli."] =
    "The desktop program did not answer. Quest translation needs TranslateForever.exe (1.6.5 or newer) running on your computer, and its window must not cover the top-left corner of the game."
EN["Çeviri gelmedi. Yeniden denemek için görev penceresindeki dil düğmesine tıklayın."] =
    "No translation came back. Click the language button on the quest window to try again."
EN["Masaüstü programı az önce yanıt vermedi; biraz sonra yeniden deneyin. Görev çevirisi için TranslateForever.exe çalışıyor olmalı."] =
    "The desktop program did not answer a moment ago; try again shortly. Quest translation needs TranslateForever.exe running."
EN["Şu an çevrilemiyor: "] = "Cannot translate right now: "
EN["Açık bir görev yok: önce bir NPC'nin görev penceresini ya da görev günlüğünü açın."] =
    "No open quest: open an NPC's quest window or your quest log first."
EN["Görevi çevir"] = "Translate the quest"
EN["Görevin metnini kendi dilinize çevirip penceredeki yazının yerine koyar."] = "Translates the quest text into your language and puts it in place of the text in the window."
EN["Çevrilen görevler saklanır: başka karakterle aynı görev çevrimdışı çevrilir."] = "Translated quests are kept: the same quest on another character is translated offline."
EN["Masaüstü programı olmadan çeviri için CurseForge'dan \"%s\" eklentisini kurun."] =
    "To translate without the desktop program, install the \"%s\" addon from CurseForge."
EN["Görevlerin çoğu masaüstü programı olmadan da çevrilebilir: CurseForge'dan \"%s\" eklentisini kurun."] =
    "Most quests can be translated without the desktop program: install the \"%s\" addon from CurseForge."
EN["Özgün metin"] = "Original text"
EN["Görevin özgün metnine döner."] = "Shows the quest's original text again."
EN["Eksik bölümü çevir"] = "Translate the missing part"
EN["Bu sayfanın bir bölümünün hazır çevirisi yok. Tıklayınca o bölüm masaüstü programıyla çevrilir ve saklanır."] =
    "Part of this page has no ready translation. A click translates that part with the desktop program and keeps it."

-- Ana pencerenin sekmeleri (UI.lua)
EN["Çeviri"] = "Translate"
EN["Mesajlar"] = "Messages"
EN["Sohbetteki mesajlar Ayarlar sekmesindeki seçeneklere göre Enter ile ya da Shift+Enter ile çevrilip gönderilir."] =
    "Chat messages are translated and sent with Enter or Shift+Enter, depending on the options in the Settings tab."
EN["Tık: gönder  ·  Shift+tık: sohbet kutusuna  ·  Shift+sağ tık: sil"] = "Click: send  ·  Shift+click: to the chat box  ·  Shift+right click: delete"
EN["Mesajları düzenle"] = "Edit messages"
EN["Oyunda: tuşa basılı tutup fareyi mesaja çekin ve bırakın ya da tuşa basıp mesaja tıklayın. Sağ tık ya da Esc vazgeçer."] =
    "In game: hold the key, move the mouse to a message and let go, or press the key and click a message. Right click or Esc cancels."
EN["Görev penceresindeki mavi dil düğmesi ([TR]) açık görevi çevirir ya da özgün metne döndürür."] =
    "The blue language button ([TR]) in the quest window translates the open quest or shows the original text again."
EN["Açık görevi çevir"] = "Translate open quest"
EN["Her zaman çevrimdışı"] = "Always offline"
EN["Açık: çeviriyi eklentinin içindeki sözlük yapar."] = "On: the dictionary inside the addon translates."
EN["Kapalı: sözlük yalnızca masaüstü programı yanıt vermezse kullanılır."] = "Off: the dictionary is used only when the desktop program does not answer."
EN["Türkçe harfleri düzelt"] = "Fix missing letters"
EN["Sohbet yazma kutusunda ya da konuşma balonlarında harfler kutucuk çıkıyorsa"] = "If letters show as boxes in the chat box or in speech bubbles,"
EN["sohbetin yazı tipini kullanır."] = "uses the chat font."
EN["Tüm ayarlar"] = "All settings"
EN["Ayar sayfası: sohbet, görevler ve hazır mesajlar."] = "Settings page: chat, quests and ready messages."
EN["Yaz ve çevir"] = "Write and translate"
EN["/1, /p, /w İsim öneki yazılabilir"] = "a /1, /p or /w Name prefix works"

-- Sözlük cümlesi ve çeviri belleği (Core.lua, UI.lua)
EN["bellek"] = "memory"
EN["sözlük"] = "dictionary"
EN["Çeviri belleği"] = "Translation memory"
EN["Aynı mesaj servise yeniden sorulmaz"] = "The same message is not sent to the service again"
EN["Belleği temizle"] = "Clear memory"
EN["Masaüstü programının çevirdiği kısa mesajlar hesap genelinde saklanır; aynı mesaj başka bir satırda tıklanınca ya da yeniden yazılınca servise sorulmadan buradan gelir."] =
    "Short messages translated by the desktop program are kept for your whole account; when the same message is clicked on another line or typed again, the translation comes from here without asking the service."
EN["Kısa sözlük cümleleri de servise sorulmadan sözlükle çevrilir."] =
    "Short dictionary sentences are also translated by the dictionary, without asking the service."
EN["Giden mesajda ikisi de, masaüstü programı oyunda seçtiğiniz dillere uyuyorsa kullanılır (eski program kendi oyun dilini kullanır)."] =
    "For outgoing messages both are used when the desktop program follows the languages you chose in game (an old program uses its own game language)."
EN["Temizlemek, yanlış saklanan çevirileri siler. Sözlüğe eklenenler silinmez."] =
    "Clearing removes translations that were kept wrong. Entries added to the dictionary stay."
EN["Çeviri belleği zaten boş."] = "The translation memory is already empty."
EN["Çeviri belleğindeki "] = "Delete the "
EN[" çeviri silinsin mi?"] = " translations in the translation memory?"
EN["Sözlüğe eklenenler silinmez."] = "Entries added to the dictionary stay."
EN["Sözlüğe ekle"] = "Add to dictionary"
EN["Çeviri belleği boş: önce masaüstü programıyla birkaç mesaj çevirin."] =
    "The translation memory is empty: translate a few messages with the desktop program first."
EN[" çeviri sözlüğe eklendi. Masaüstü programı kapalıyken de çevrilir."] =
    " translations added to the dictionary. They are translated even when the desktop program is closed."
EN["Çeviriler sözlüğe ekleniyor; birkaç saniye sürebilir."] = "Adding the translations to the dictionary; this can take a few seconds."
EN["Bellekteki çevirilerin hepsi zaten sözlükte."] = "All translations in the memory are already in the dictionary."
EN["Bellekteki çeviriler kendi sözlüğünüze eklenir: masaüstü programı kapalıyken de çevrilir ve Sözlük penceresinde görünür."] =
    "The translations in the memory are added to your own dictionary: they are translated even when the desktop program is closed, and they show in the Dictionary window."
EN["Belleği temizleseniz de sözlükte kalır."] = "They stay in the dictionary even if you clear the memory."
EN["sözlükte: "] = "in dictionary: "
EN["Kayıtlı: "] = "Saved: "
EN[" çeviri"] = " translations"
