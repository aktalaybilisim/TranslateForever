<p align="center"><img src="docs/logo/translateforever-logo.png" width="200" alt="TranslateForever logosu"></p>

# TranslateForever

**World of Warcraft için oyun içi sohbet çevirisi: Forever, Classic Era ve Retail.** Kendi dilinizde yazın, mesajınız oyunun
diline çevrilip gönderilsin; gelen mesajlara tıklayın, çevirisi sohbete yazılsın.
Masaüstü programı oyun dışında da işe yarar: tarayıcıda, Discord'da, e-postada metni seçip
**Ctrl+Shift+Space**'e basın, çevirisi hemen açılsın.

*In-game chat translation for World of Warcraft Forever, Classic Era and Retail. Type in your own language and send it
translated; click any incoming message to read it in your language. 35 languages, Google Translate
out of the box, optional AI services (Cloudflare, Groq, Gemini, OpenRouter, Z.ai, Claude, Grok, local models) with your own API key.
The interface is available in English and Turkish. The desktop program also works outside
the game: select text in any Windows program and press Ctrl+Shift+Space to translate it.*

Sahibi ve geliştiren: **PlusWorks Studio**

## Günlük hayatta da çevirmen

Masaüstü programı oyun oynamadığınız zamanlarda da işe yarar. Açıkken (gizliyken de) herhangi bir
programda metni seçip **Ctrl+Shift+Space**'e basın; çevirisi imlecin yanında küçük bir pencerede
açılır. **Kopyala** ile alın ya da **Yerine yaz** ile seçili metnin yerine koyun.

<p align="center"><img src="docs/screenshots/07-oyun-disi-ceviri.png" width="640" alt="Tarayıcıda seçilen İngilizce paragrafın Türkçe çevirisi TranslateForever penceresinde; altında Kopyala, Yerine yaz ve Kapat düğmeleri"></p>

| Nerede | Ne için |
|---|---|
| Tarayıcı | Yabancı dildeki haberi, ürün sayfasını, yorumu okumak |
| Discord, WhatsApp Web, forumlar | Gelen yabancı dildeki mesajı anlamak |
| E-posta, mesaj | Türkçe yazıp **Yerine yaz** ile İngilizcesini koymak, sonra göndermek |
| Belge, PDF, başka oyunlar | Geçen cümleyi hemen çevirmek |

Metin kendi dilinizdeyse oyun diline, başka bir dildeyse kendi dilinize çevrilir. 35 dil; anahtarsız
Google Translate ya da kendi anahtarınızla yapay zekâ servisleri. Ayrıntı:
[Oyun dışında çeviri](#oyun-dışında-çeviri).

*Also an everyday translator for Windows: while the desktop program runs, select text in any program
(browser, Discord, e-mail, documents) and press Ctrl+Shift+Space. The translation opens next to the
cursor; copy it or let it replace the selected text.*

## İndir

| Ne | Nereden | Ne işe yarar |
|---|---|---|
| **Masaüstü köprüsü** (Windows) | [Son sürüm](https://github.com/aktalaybilisim/TranslateForever/releases/latest) → `TranslateForever-setup-<sürüm>.exe` (kurulum) ya da `TranslateForever-windows-<sürüm>.zip` (kurulumsuz) | Çeviriyi bu program (`TranslateForever.exe`) yapar. |
| **Oyun eklentisi** | **[CurseForge](https://www.curseforge.com/wow/addons/translateforever)** (CurseForge uygulamasıyla kurulur ve kendiliğinden güncellenir) ya da [son sürüm](https://github.com/aktalaybilisim/TranslateForever/releases/latest) → `TranslateForever-addon-<sürüm>.zip` | Oyun içindeki pencere, `[TR]` bağlantıları, çark ve sohbet düğmeleri. |

İyi çeviri için ikisi de gerekir; masaüstü programı olmadan eklenti yalnızca sık geçen oyun
ifadelerini [çevrimdışı](#çevrimdışı-çeviri) çevirir. "Son sürüm" bağlantısı her zaman en yeni sürümün sayfasını açar; dosyalar
sayfanın altındaki **Assets** bölümündedir ve adlarında sürüm numarası yazar. Eski sürümler ve sürüm notları
[Releases](https://github.com/aktalaybilisim/TranslateForever/releases) sayfasındadır. Program, yukarıdaki
dosya listesinde görünmez; derlenmiş program olduğu için kaynak kodun yanında değil, sürüm dosyası
olarak yayınlanır. Kurulum adımları [aşağıda](#kurulum).

> TranslateForever bağımsız bir hayran projesidir. Blizzard Entertainment ile bir bağı yoktur;
> Blizzard tarafından onaylanmamış ve desteklenmemektedir.

## Neler yapar

- **Gelen mesajı sizin dilinize çevirir.** Her sohbet satırının sonunda, **kendi dilinizin kodunu**
  gösteren tıklanabilir bir bağlantı çıkar: Türk oyuncuda `[TR]`, Rus oyuncuda `[RU]`, Alman oyuncuda
  `[DE]`. Tıklayınca mesajın o dildeki çevirisi doğrudan sohbete yazılır. Kod, masaüstü programında
  seçtiğiniz "kendi dilim"dir (çevrimdışı çeviride eklentinin sözlük dili).
- **Son mesajları tek tuşla çevirir.** Bir tuşa ya da `/tf toplu` komutuna basınca çevrilmemiş son 10
  mesaj bir kerede çevrilir ve çeviriler mesajların yerine yazılır. Ayrıntı: [Kullanım](#kullanım).
- **Bilinen mesajları anında çevirir** (isteğe bağlı). Daha önce çevrilmiş mesajlar ve kısa sözlük
  cümleleri sohbete çevrilmiş olarak düşer; bunun için masaüstü programı gerekmez.
- **Yazdığınızı çevirip gönderir.** Enter mesajı olduğu gibi gönderir, **Shift+Enter** çevirip
  gönderir. `/1`, `/p`, `/g`, fısıltı gibi kanallar korunur.
- **Hazır mesaj çarkı.** Oyunun kendi çark menüsünün görünümüyle, bir tuşa atanan çarktan tek
  hareketle "Hazırım", "Mana bekleyin", "Teşekkürler" gibi mesajlar gönderilir. Mesajların simgesi,
  yazısı ve metni düzenlenebilir.
- **Görevleri çevirir.** Görev penceresinde ve görev günlüğünde kendi dilinizin düğmesi (`[TR]`)
  çıkar; tıklayınca görevin başlığı, metni ve hedefi görev penceresinin içinde, parşömenin üstünde
  kendi dilinizde yazılır. Türkçe, Danca, İsveççe, Hırvatça, Lehçe ve Rumencede ücretsiz görev
  paketiyle WoW Forever görevlerinin neredeyse hepsi masaüstü programı olmadan da çevrilir. Ayrıntı:
  [Görev çevirisi](#görev-çevirisi).
- **Oyun dışında da çevirir.** Herhangi bir programda (tarayıcı, Discord, Word...) metni seçip
  **Ctrl+Shift+Space**'e basın: çevirisi küçük bir pencerede açılır; kopyalayabilir ya da seçili metnin
  yerine yazdırabilirsiniz. Ayrıntı: [Oyun dışında çeviri](#oyun-dışında-çeviri).
- **35 dil.** Hangi dilden hangi dile çevrileceğini siz seçersiniz.
- **Türkçe ve İngilizce arayüz.** Eklentinin ve köprünün arayüz dili ayarlardan seçilir.
- **Çevrimdışı çeviri.** Masaüstü programı çalışmıyorsa eklenti, içindeki oyun sözlüğüyle 8 dilde
  (Türkçe, İngilizce, Almanca, Fransızca, İspanyolca, İtalyanca, Portekizce, Rusça) çeviri yapar.
- **Çeviri servisi seçimi.** Anahtar gerektirmeyen Google Translate ile hemen çalışır. Günlük oyun
  konuşması gibi çeviri için kendi anahtarınızla Cloudflare Workers AI, Groq, Google Gemini,
  OpenRouter, Z.ai, Claude, xAI Grok, bilgisayarınızdaki bir model (Ollama) ya da OpenAI uyumlu başka bir
  servis kullanılabilir; ilk beşinin ücretsiz kullanımı vardır.
- **Oyunla uyumlu arayüz.** Oyunun kendi pencere, düğme, sohbet sekmesi ve çark çizimlerini kullanır;
  Options > AddOns listesinde üç sekmeli bir ayar sayfası vardır: Sohbet, Görevler (görev paketinin
  durumu, kendiliğinden çeviri, görev kütüphanesi) ve Hazır mesajlar.

## Ekran görüntüleri

**Kendi dilinizde yazın, çevirisi gönderilsin.** Sohbet kutusuna Türkçe yazılan mesaj oyunun diline
çevrilip sohbete ve konuşma balonuna öyle düşer.

<img src="docs/screenshots/01-sohbet-kutusu.png" width="420" alt="Sohbet kutusuna Türkçe yazılmış bir mesaj; sohbet sekmelerinin yanında Çevir, Masaüstü ve Hazır düğmeleri">

<img src="docs/screenshots/02-ceviri-balonu.png" width="760" alt="Aynı mesajın İngilizce çevirisi sohbette ve karakterin konuşma balonunda">

**Oyun içi pencere ve masaüstü köprüsü.** Oyundaki pencere (`/tf`) dört sekmelidir: **Çeviri** (gelen
mesajın çevirisi, yazıp çevirme kutusu), **Mesajlar** (hazır mesajlar ve çark tuşu), **Görevler** (görev
çevirisi, görev paketi ve kütüphanesi) ve **Ayarlar**. Köprünün penceresi gönderilen mesajı ve çevirisini
gösterir.

<img src="docs/screenshots/10-window-quests-en.png" width="420" alt="Oyun içi pencerenin Görevler sekmesi: görevleri kendiliğinden çevirme, açık görevi çevir ve görev ayarları düğmeleri, kurulu görev paketi ve görev kütüphanesi"> <img src="docs/screenshots/11-window-settings-en.png" width="420" alt="Oyun içi pencerenin Ayarlar sekmesi: sohbet seçenekleri, masaüstü programı ve çevrimdışı sözlük düğmeleri">

<img src="docs/screenshots/04-masaustu-penceresi.png" width="760" alt="Solda masaüstü köprüsünün penceresi, sağda oyun içi pencere ve bir hazır mesajın ipucu">

**Ayar sayfası.** `/tf ayar` ya da Options > AddOns > TranslateForever: Sohbet, Görevler ve Hazır
mesajlar sekmeleri.

<img src="docs/screenshots/09-settings-chat-en.png" width="640" alt="Oyunun Options penceresinde TranslateForever ayar sayfasının Sohbet sekmesi: sohbet çevirisi, sohbet düğmeleri, çevrimdışı sözlük ve masaüstü programı bölümleri">

**Çeviri ayarları.** Diller oyunda seçilir (TranslateForever penceresi > **Ayarlar**); masaüstü programı
onlara uyar. Çeviri servisi ve kendi API anahtarınız köprünün ayar penceresinden seçilir.

<img src="docs/screenshots/05-ceviri-ayarlari.png" width="420" alt="Çeviri ayarları penceresi: diller, servis, model, adres ve API anahtarı"> <img src="docs/screenshots/06-dil-secimi.png" width="420" alt="Dil seçimi listesi açık hâlde ayar penceresi">

## Nasıl çalışır

World of Warcraft eklentileri internete çıkamaz, dışarıdaki bir programı başlatamaz ve sohbete
kendi başına mesaj gönderemez. Bu yüzden TranslateForever iki parçadır:

| Parça | Ne yapar |
|---|---|
| **Eklenti** (`addon/TranslateForever`) | Oyun içi pencere, `[TR]` bağlantıları, çark, sohbet düğmeleri. Çevrilecek metni oyun penceresinin sol üst köşesinde bir an görünen küçük bir renkli piksel karesine kodlar (256 x 64 piksel, oyundaki bütün pencerelerin üstünde). |
| **Köprü** (`TranslateForever.exe`) | O pikselleri ekrandan okur, metni çevirir ve sonucu panoya koyup oyuna `Ctrl+V` ve `Enter` yollayarak geri yazar. Oyun açıkken arka planda çalışmalıdır. |

Köprü oyunun belleğini okumaz ve oyun dosyalarına dokunmaz. Tuşları yalnızca oyun penceresi
öndeyken ve sizin başlattığınız bir işlem (bir `[TR]` tıklaması, toplu çeviri, Shift+Enter ya da bir hazır mesaj)
için yollar.

> **Önemli:** Oyuna bir program eliyle tuş göndermek Blizzard kurallarının gri alanındadır.
> Bunu kullanıp kullanmamak sizin kararınızdır. İstemezseniz oyunda `/tf gonder` yazarak tuş
> gönderimini kapatabilirsiniz; o zaman çeviriler panoda ve köprünün penceresinde kalır, oyuna siz
> yapıştırırsınız.

## Kurulum

1. Sayfanın başındaki **İndir** bölümünden iki dosyayı indirin:
   `TranslateForever-addon-<sürüm>.zip` ve `TranslateForever-setup-<sürüm>.exe`.
   Eklentiyi [CurseForge](https://www.curseforge.com/wow/addons/translateforever) uygulamasıyla kurarsanız 2. adımı atlayın.
2. Eklenti zip'inin içindeki `TranslateForever` klasörünü oyunun eklenti klasörüne çıkarın:
   `World of Warcraft/_forever_/Interface/AddOns/TranslateForever/` (Classic Era'da `_classic_era_`,
   Retail'de `_retail_`). Aynı eklenti ve aynı masaüstü programı üç oyunda da çalışır.
3. `TranslateForever-setup-<sürüm>.exe`'yi çalıştırın. **Tüm kullanıcılar için** seçerseniz program
   `Program Files` klasörüne kurulur (Windows yönetici izni ister); **Yalnızca benim için** seçerseniz
   izin istemeden kullanıcı klasörünüze (`AppData\Local\Programs`) kurulur. Başlat menüsüne ve
   isterseniz masaüstüne **TranslateForever** kısayolu konur. **Windows açılınca arka planda başlat**
   seçeneği (önerilen, işaretli gelir) köprüyü her açılışta gizli başlatır: oyun açılınca penceresi
   görünür, oyun kapanınca gizlenir; oyun dışında yalnızca Ctrl+Shift+Space ile açılan çeviri
   penceresi görünür. Kurulum imzasız olduğu için Windows
   SmartScreen "Windows bilgisayarınızı korudu" diyebilir: **Ek bilgi** > **Yine de çalıştır**.
   - **Ayarlar:** diller, çeviri servisi ve anahtar `%APPDATA%\TranslateForever\config.json`
     dosyasında durur. Daha önce zip'ten çıkarılmış bir kopya kullandıysanız (İndirilenler, Masaüstü
     ya da Belgeler'de) ilk açılışta onun ayarları alınır; anahtarı yeniden girmeniz gerekmez.
   - **Güncelleme:** yeni sürümün kurulumunu çalıştırmanız yeterli; ayarlar korunur. Program açıksa
     kurulum **Kur**'a basınca onu kendisi kapatır (yeni sürümler ayarlarını kaydedip kapanır).
     Yeni sürüm çıkınca köprünün penceresi bunu yazar; satıra tıklamak indirme sayfasını açar. Köprü
     kendiliğinden bir şey indirmez. Bu haberi istemezseniz sağ tık menüsündeki **Yeni sürüm çıkınca
     haber ver** işaretini kaldırın.
   - **Kaldırma:** Windows **Ayarlar > Uygulamalar** listesinden ya da Başlat menüsünden. Kaldırırken
     ayarların (ve API anahtarının) da silinip silinmeyeceği sorulur.
   - **Kurulumsuz kullanım:** `TranslateForever-windows-<sürüm>.zip`'in içindeki `TranslateForever`
     klasörünü bir yere çıkarıp `TranslateForever.exe`'yi çalıştırın. Exe'yi klasörün dışına taşımayın
     (yanındaki `_internal` gerekir). Bu kopya ayarlarını kendi klasörüne yazar ve ilk açılışta
     masaüstüne ve Başlat menüsüne kısayol koyar.

   Pencereye sağ tıklayınca açılan menüdeki **Windows açılınca başlat** seçeneğiyle bu sonradan da
   açılıp kapatılabilir (kurulumsuz kopyada da).
4. Oyunu açın, eklenti listesinde **TranslateForever** işaretli olsun. Oyunda `/tf test` yazın;
   "Bağlantı çalışıyor" bildirimi çıkmalı.

Oyun pencereli ya da "tam ekran (pencereli)" modda olmalıdır. Windows 10/11 gerekir.

Exe yerine kaynaktan çalıştırmak isterseniz: Python 3.10+ ile `Baslat.bat` (ek paket gerekmez).

## Kullanım

**Gelen mesaj:** satırın sonundaki dil bağlantısına (`[TR]`, `[RU]`...) tıklayın; çevirisi sohbete ve pencereye
yazılır. Savaşta ya da siz bir şey yazarken çeviri oyuna yazılmaz, köprünün penceresinde görünür; çeviri
beklenirken savaş başlarsa beklemeden vazgeçilir ve klavye hemen oyuna döner (programın da güncel olması
gerekir).

**Son mesajları birden çevirmek:** `/tf` penceresinin Çeviri sekmesindeki **Son mesajları çevir** düğmesine basın
ya da `/tf toplu` yazın. Yanındaki düğmeyle bir tuş atarsanız pencereyi açmanız gerekmez.

- Çevrilmemiş son 10 mesaj tek istekte çevrilir, çeviriler sohbette mesajların yerine yazılır. Yeniden
  basınca daha eski mesajlara geçilir.
- Çevrilmiş satırın sonunda yeşil `[>TR]` durur: tıklayınca mesajın özgünü, yeniden tıklayınca çevirisi görünür.
- Kendi dilinizdeki mesajlar atlanır; bellekte ya da sözlükte olanlar servise sorulmaz.
- Masaüstü programının da güncel olması gerekir. Eski program toplu çeviriyi bilmez, eklenti bunu söyler.

**Bilinen mesajları anında çevirmek:** Ayarlar sekmesindeki **Bilinen mesajları anında çevir** kutusunu
işaretleyin (ya da `/tf anında`). Başta kapalıdır.

- Daha önce çevrilmiş mesajlar (çeviri belleği) ve sözlüğün baştan sona tanıdığı kısa cümleler sohbete çevrilmiş
  olarak düşer, sonlarında yeşil `[>TR]` olur. Ötekiler olduğu gibi gelir ve `[TR]` ile çevrilir.
- Klavyeye dokunmaz, masaüstü programı kapalıyken de çalışır.
- Dil bağlantısını kapatmak (`/tf etiket`) bunu da kapatır: özgün metne o bağlantıyla dönülür.

Chattynator satırları kendi listesinde tuttuğu için orada satır yerinde değişmez: toplu çeviri ve özgün metin
sohbete yeni satır olarak yazılır.

**Giden mesaj:** sohbete yazın.

- **Enter** yazdığınızı olduğu gibi gönderir.
- **Shift+Enter** çevirip gönderir: yarım saniye kadar sonra köprü sohbet kutusunu açıp çeviriyi
  aynı kanala yazar.
- Sohbet sekmelerinin yanındaki **Çevir** düğmesi açılırsa tersine döner: Enter çevirir,
  Shift+Enter olduğu gibi gönderir.

**Köprünün penceresinden yazmak:** masaüstü penceresinin altındaki kutuya kendi dilinizde yazın.

- **Enter** çevirip kutunun solundaki düğmede yazan kanala gönderir (`Grup ▾`, `Fısıltı: Ad Soyad ▾`).
- Düğmeye tıklayıp kanalı seçin: Oyundaki kanal, Say, Grup, Raid, Instance, Lonca, Genel ya da
  **Fısıltı…**. Fısıltıda alıcının adını yazıp Enter'a basın; WoW Forever'ın iki kelimelik adları da
  olur. Seçim ve son beş alıcı hatırlanır, her mesajda `/p` ya da `/cw Ad Soyad` yazmanız gerekmez.
- Mesajın başına `/1`, `/p` ya da `/w Ad` yazarsanız yalnızca o mesaj oraya gider; seçim değişmez.

**Hazır mesajlar:** pencereden çarka bir tuş atayın. Tuşa basılı tutup fareyi mesaja doğru çekin ve
bırakın; ya da tuşa basıp bırakın, sonra tıklayın. Sağ tık ya da Esc vazgeçer. Mesajları
Options > AddOns > TranslateForever sayfasından düzenleyin: simge, çarkta görünen yazı, gönderilecek
mesaj ve sıra. Sekiz mesaja kadar oyunun kendi çark görünümü kullanılır.

**Sohbet düğmeleri:** sohbet sekmelerinin yanında üç küçük altın madalyon simge; ne oldukları
üzerine gelince yazar. Açık olan renkli, kapalı olan gridir.

| Simge | Düğme | Tık | Sağ tık |
|:---:|---|---|---|
| <img src="docs/logo/icon-translate.png" width="32" alt="Çevir simgesi: A ve 文"> | **Çevir** | Enter'ın çevirip çevirmeyeceğini açar/kapatır | Oyun içi pencere |
| <img src="docs/logo/icon-desktop.png" width="32" alt="Masaüstü simgesi: monitör"> | **Masaüstü** | Masaüstü çeviri penceresini gösterir/gizler | Oyun içi pencere |
| <img src="docs/logo/icon-quick.png" width="32" alt="Hazır simgesi: şimşekli konuşma balonu"> | **Hazır** | Hazır mesaj çarkını açar | Mesaj ekle / sil |

**Taşımak ve boyutlandırmak:** **Esc > Edit Mode** (Düzenleme Modu) açılınca düğmelerin üzerinde
TranslateForever adlı bir kutu çıkar. Kutuyu sürükleyin (Edit Mode'daki **Snap** kutusu açıksa
ızgaraya, ekranın ortasına ve yanındaki kutulara mıknatıs gibi yapışır); kutuya tıklayınca açılan
pencereden:

- **Boyut:** %50 ile %150 arası.
- **Ne zaman görünsün:** her zaman, savaş dışında, grupta ya da baskında, zindan ve baskınlarda.
  Düzenleme Modu açıkken düğmeler her zaman görünür.
- **Reset Position** düğmeleri sohbet sekmelerinin yanına döndürür; kutuyu sekmelerin yanına
  sürükleyip bırakmak da aynı işi yapar.

Yer ve boyut her Düzenleme Modu düzeni için ayrı saklanır. Eski yol da duruyor: fareyi simgelerin
üzerine getirince sağda kilit görünür; kilide tıklayıp açın, bir simgeden tutup sürükleyin, yeniden
tıklayıp kilitleyin (ya da `/tf kilit`). Bu kilit Düzenleme Modu'ndaki taşımayı engellemez.

**Pencere:** minimap düğmesi, minimap eklenti listesi ya da `/tf`.

**Minimap düğmesi:** sol tık pencereyi, sağ tık masaüstü penceresini açar; sürükleyince minimap'in çevresinde
taşınır. **Shift + sol tık** düğmeyi gizler. Geri getirmek için `/tf minimap` yazın ya da TranslateForever
penceresinin **Ayarlar** sekmesinde (veya `/tf ayar` sayfasında) **Minimap düğmesini göster** kutusunu işaretleyin.

**Arayüz dili:** eklenti ilk kurulumda dili sorar (English / Türkçe). Sonradan Options > AddOns >
TranslateForever sayfasından ya da `/tf lang en`, `/tf lang tr` ile değiştirilir; arayüz yeniden
yüklenir. İngilizce arayüzde komutların İngilizce adları da çalışır (`/tf settings`, `/tf wheel`,
`/tf add`, `/tf keys`, `/tf marker`, `/tf lock`, `/tf service`). Köprünün dili kendi **Ayarlar**
penceresinden seçilir; ilk açılışta Windows'un diline göre gelir.

### Komutlar

| Komut | Ne yapar |
|---|---|
| `/tf` | Pencereyi açar/kapatır |
| `/tf ayar` | Ayar sayfası ve çark düzenleyicisi |
| `/tf servis` | Köprünün çeviri servisi ayarları (servis, anahtar) |
| `/tf cark` | Hazır mesaj çarkı |
| `/tf ekle <mesaj>` | Mesajı çevirip hazır mesajlara ekler |
| `/tf auto` | Her mesajı çevir (Çevir düğmesi) |
| `/tf gonder` | Tuş gönderimini açar/kapatır |
| `/tf etiket` | `[TR]` bağlantısını açar/kapatır |
| `/tf toplu` ya da `/tf batch` | Çevrilmemiş son 10 mesajı çevirir |
| `/tf anında` ya da `/tf instant` | Bilinen mesajları anında çevirmeyi açar/kapatır |
| `/tf kilit` | Sohbet düğmelerinin kilidi |
| `/tf minimap` | Minimap düğmesini gösterir/gizler |
| `/tf test` | Bağlantıyı uçtan uca dener |
| `/tf hata` | Eklentinin kaydettiği son hata |
| `/tf lang en` / `/tf lang tr` | Arayüz dili: English / Türkçe |
| `/tf offline` | Her zaman çevrimdışı çevir (açar/kapatır) |
| `/tf offline tr en` | Diller: benim dilim, oyun dili (35 dilden; masaüstü programı da kullanır) |
| `/tf sözlük` ya da `/tf dict` | Çevrimdışı sözlük penceresini açar/kapatır |
| `/tf sözlük <sözcük>` | Sözlük penceresini o sözcüğün aramasıyla açar (`/tf dict portal`) |
| `/tf görev` ya da `/tf quest` | Açık görevi çevirir (görev penceresi ya da günlükte seçili görev) |

## Görev çevirisi

Görev metinlerini anlamayan oyuncular için: görevi kendi dilinizde okuyun.

<p align="center"><img src="docs/screenshots/12-quest-before-after.png" width="640" alt="Aynı görev dünya haritasındaki görev ayrıntısında: solda özgün İngilizce metin, sağda parşömenin üstünde Türkçe çevirisi"></p>

- **Nerede:** bir NPC ile konuşurken açılan **görev penceresinde** kapatma düğmesinin yanında, kendi
  dilinizin kodunu gösteren mavi bir düğme çıkar (`[TR]`, `[DE]`, `[RU]`...). Aynı düğme **görev
  günlüğünde** de vardır: Classic Era'da görev günlüğü penceresinde, WoW Forever ve Retail'de dünya
  haritasındaki görev ayrıntısında (Geri düğmesinin yanında).
- **Nasıl:** düğmeye tıklayın ya da `/tf görev` yazın. Çeviri, görev penceresindeki başlığın, metnin
  ve hedefin yerine yazılır; parşömen ve oyunun kendi yazı tipleri olduğu gibi kalır. Oyunun yazı
  tiplerinde ş, ğ, ı, İ harfleri olmadığı için bunlar s, g, i, I olarak yazılır (ç, ö, ü yerinde
  kalır; kütüphanede metin doğru harfleriyle saklanır). Harfleri oyunun yazı tiplerinde çok eksik
  olan diller (Lehçe, Çekçe, Macarca, Hırvatça, Romence) açık lisanslı (SIL OFL) Alegreya ve
  Metamorphous yazı tipleriyle yazılır. Görev çevirisi kendiliğinden açıktır: paketteki
  ve daha önce çevrilmiş görevler tıklamadan çevrili açılır. Dil düğmesine tıklayınca özgün metne dönülür ve kendiliğinden çeviri
  kapanır; yeniden tıklayınca açılır. Aynı seçenek ayarlar sayfasının Görevler sekmesinde (`/tf ayar`)
  "Görevleri kendiliğinden çevir" olarak da var: görevleri çevirmeden okumak isteyenler kapatabilir.
  Aynı sekme kurulu görev paketini (görev sayısı, sürüm) ve görev kütüphanesini gösterir; kütüphane
  oradan temizlenebilir.
- **Hangi sayfalar:** görevi alırken (metin ve hedef), görevi teslim ederken (ilerleme ve ödül metni)
  ve NPC'nin karşılama metni.
- **Görev kütüphanesi:** çevrilen her görev, görev numarasıyla bütün hesabınız için saklanır. Öteki
  karakterlerinizde aynı görev köprüye sorulmadan, çevrimdışı gelir. Oyun bunu çıkışta ya da
  `/reload` ile diske yazar.
- **Çeviri servisi:** köprünün **Ayarlar**'da seçtiğiniz servis kullanılır. Yapay zekâ servisleri
  (Groq, Gemini...) görev metnine özel bir yönergeyle çevirir: anlatının tonu korunur, karakter, yer ve
  eşya adları değiştirilmez. Yapay zekâ yanıt vermezse [yedekleri](#yedek-servisler), en son Google
  Translate devreye girer.

### Kaç görev, hangi dillerde

| Dil | Görev paketi (masaüstü programı gerekmez) | Paketteki görevler |
|---|---|---|
| **Türkçe** | TranslateQuest Forever TR | 6.898 görevden 6.886'sı (%99,8), görevin bütün metinleri |
| **Danca** | TranslateQuest Forever DA | 6.855 (%99,4) |
| **İsveççe** | TranslateQuest Forever SV | 6.855 (%99,4) |
| **Hırvatça** | TranslateQuest Forever HR | 6.855 (%99,4) |
| **Rumence** | TranslateQuest Forever RO | 6.853 (%99,3) |
| **Lehçe** | TranslateQuest Forever PL | 6.845 (%99,2); başlıkların yaklaşık onda biri eksik, o görevleri masaüstü programı çevirir |
| **Öteki 29 dil** | yok (oyunun kendisi Almanca, Fransızca, İspanyolca, Portekizce, Rusça, Korece, Çince ve İtalyanca çevrilmiştir) | masaüstü programı her görevi açtığınız anda çevirir |

- **Görev paketleri** ayrı, ücretsiz eklentilerdir: kendi dilinizinkini TranslateForever'ın yanına
  kurun (CurseForge uygulaması TranslateForever'ı da birlikte kurar). Elle kurulumda paketin zip'i
  (`TranslateForever-quests-<dil>-<sürüm>.zip`) GitHub sürümünde, eklentinin zip'inin yanındadır.
  Paket yalnızca diliniz o dilken ve bir görev açtığınızda yüklenir; öteki durumlarda belleğe hiç
  girmez. WoW Forever görevleri için hazırlanmıştır, Classic Era'da da yüklenir, Retail'de
  kullanılmaz. Dilinizin paketi varsa ama kurulu değilse görev düğmesinin ipucu hangi eklentiyi
  kuracağınızı söyler.
- Masaüstü programıyla kendi çevirdiğiniz görevler her zaman önce gelir. Karakter adı, sınıfı, ırkı ve
  cinsiyete göre değişen sözcükler (`$N`, `$C`, `$R`, `$G`) kendi karakterinize göre doldurulur.
- **Paketin dışındaki görevler ve paketi olmayan diller için** masaüstü programı **1.6.5 ya da daha
  yenisi** açık olmalı ve tuş gönderimi açık kalmalı (`/tf gonder`); çeviri, sohbet çevirisindeki gibi
  eklentinin gizli alıcı kutusuna geri yazılır. Savaş sırasında çeviri istenmez. Çevrimdışı sohbet
  sözlüğü görev metinlerini çeviremez.
- **Ne kadar sürer:** uzun bir görev metni oyunun sol üst köşesinde birkaç kare olarak (bir saniyeden az)
  gösterilir, sonra servisin yanıtı beklenir. Bu sürede klavye eklentinin gizli alıcı kutusundadır;
  Esc beklemeyi iptal eder, savaş başlayınca kendiliğinden iptal olur. Paketteki görevin eksik bölümü siz
  tıklamadan istendiğinde klavye yaklaşık 4 saniyeden uzun tutulmaz ve görev penceresi kapanınca hemen
  bırakılır (programın da güncel olması gerekir).
- **Yeni dil paketi üretmek:** `python tools/build_quest_packs.py --lang da-DK` paketi
  `data/quests/locales/<dil>/quests.json` dosyasından `addon/TranslateForever_Quests_<dil>/` altına
  yazar ve CurseForge ayarını (`.pkgmeta-quests-<dil>`) oluşturur. Büyük görev verisi depoda değildir:
  önce `python tools/build_quest_data.py` onu kaynaklardan `data/quests/` altına indirip üretir.

### Görev metinleri nereden geliyor

- **Forever Rosetta Stone:** metinlerin çoğu, Raphaël'in (`rphlmr`)
  [Forever Rosetta Stone](https://github.com/rphlmr/forever-rosetta-stone) projesinde MIT lisansıyla ve
  açık yeniden dağıtım izniyle paylaştığı yapay zekâ çevirileridir. İsveççe pakette Världen av
  Krigskraft (MIT) çevirileri de vardır.
- **PlusWorks Studio:** Türkçede geri kalan **1.122 görev** (1.049 açıklama, 72 başlık, 40 teslim, 1 ilerleme
  metni), başka hiçbir Türkçe çeviri kullanılmadan doğrudan İngilizce metinden, yapay zekâ destekli
  olarak Türkçeye çevrildi (MIT). Yer tutucular ve paragraf yapısı otomatik olarak doğrulandı.
- **İlerleme ve teslim metinlerinin özgün İngilizcesi** Forever Rosetta Stone'un
  [Spoken](https://github.com/rusty-key/spoken-wow) projesinden aktardığı metinlerdir. Bunlar MIT
  lisanslı içerik değil, Blizzard'ın oyun metnidir: Spoken'ın MIT lisansı yalnızca kendi kodunu kapsar
  ve projenin kendi beyanına göre metinler bir vmangos veritabanından çıkarılmıştır.
- **Başka lisanslı projelerden doğrudan metin alınmadı:** GPL (WoWLang, ClassicUA, CMaNGOS/VMaNGOS), CC BY-SA
  (ForeverTR), ticari olmayan kullanım lisansları (Czech Forever, Forever Translated Polish, QuestIT),
  tüm hakları saklı projeler (QuestieDB, MultiLanguage) ve Wowhead gibi sitelerden hiçbir metin
  alınmadı. Görevlerin taraf ve bölge bilgisi [AllTheThings](https://github.com/ATTWoWAddon/AllTheThings)
  projesinden (MIT) gelir.
- **Lisans metinleri:** kaynakların MIT lisans metinleri her paketin `LICENSES` klasöründedir. Ayrıntılı
  kaynak ve lisans dökümü: [data/quests/SOURCES_AND_LICENSES.md](data/quests/SOURCES_AND_LICENSES.md).
  Özgün World of Warcraft metinleri ve ticari markaları Blizzard Entertainment, Inc.'e aittir.

## Oyun dışında çeviri

Masaüstü programı yalnızca oyun için değil, günlük kullanım için de bir çeviri aracıdır. Açıkken
(gizliyken de) her programda çalışır. Örneğin:

- Yabancı bir sitede, haberde ya da ürün sayfasında anlamadığınız bir paragrafı seçip okumak,
- Discord'da, WhatsApp Web'de ya da forumda gelen yabancı dildeki mesajı anlamak,
- İngilizce bir e-posta ya da mesaj yazmak: Türkçe yazın, seçin, **Yerine yaz** ile İngilizcesini koyun,
- Bir belgede, PDF'te ya da oyun dışındaki başka bir oyunun sohbetinde geçen cümleyi çevirmek.

Nasıl kullanılır:


- **Seçili metin:** herhangi bir programda metni seçip **Ctrl+Shift+Space**'e basın. Çevirisi imlecin
  yanında küçük bir pencerede açılır.
  - **Kopyala** çeviriyi panoya koyar.
  - **Yerine yaz** seçili metni çevirisiyle değiştirir: kendi yazdığınız bir e-postayı ya da mesajı
    göndermeden önce çevirmek için.
  - **Esc** ya da başka bir yere tıklamak pencereyi kapatır.
- **Yön kendiliğinden seçilir:** metin kendi dilinizdeyse oyun diline (örneğin Türkçe → İngilizce),
  başka bir dildeyse kendi dilinize çevrilir. Diller ve servis oyundakiyle aynıdır. Oyun
  sohbeti tarzı burada uygulanmaz; çeviri metnin kendi tonunu korur.
- **Köprünün yazı kutusu:** yazıp **Ctrl+Enter**'a basarsanız oyuna gönderilmez; çevirisi pencerede
  görünür ve panoya kopyalanır.
- **Kısayol:** **Ayarlar > Her yerde çeviri kısayolu**'ndan Ctrl+Shift+Y ya da Ctrl+F12 seçilebilir
  ya da kapatılabilir. Kısayolu başka bir program kullanıyorsa köprünün penceresi bunu söyler.
  Ctrl+Alt kullanılmaz; Türkçe klavyede o AltGr'dir.
- Oyun penceresi öndeyken kısayol bir şey yapmaz; oyunun içinde eklenti çevirir.
- Her açılışta hazır olsun isterseniz kurulumdaki **Windows açılınca arka planda başlat** seçeneğini
  işaretli bırakın (ya da köprünün sağ tık menüsünden **Windows açılınca başlat**'ı seçin). Köprü
  gizli bekler; kısayol yine çalışır, yalnızca çeviri penceresi görünüp kaybolur.
- Seçili metni almak için program bir an Ctrl+C'ye basar, metni okuduktan sonra panodaki eski metni
  geri koyar. Seçilen metin yalnızca seçtiğiniz çeviri servisine gönderilir.

## Çevrimdışı çeviri

Eklentinin içinde 8 dilli bir oyun sözlüğü var: selamlaşma, grup ve LFG ifadeleri, roller ve
sınıflar, alım satım, şehir ve zindan adları, sık sorular. Masaüstü programı çalışmıyorsa çeviriyi
bu sözlük yapar; internet ve API anahtarı gerekmez. Türkçe ve Rusça ekleri tanır ("zindana",
"gruba"), uzatılmış yazımı ve kısaltmaları anlar ("invvv", "lf2m", "sm", "zg").

- **Ne zaman:** masaüstü programı yanıt vermediğinde kendiliğinden. Options > AddOns >
  TranslateForever sayfasında **Her zaman çevrimdışı çevir** işaretlenirse (ya da `/tf offline`)
  masaüstü programı hiç kullanılmaz.
- **Diller:** **Benim dilim** ve **Oyun dili** düğmeleri (TranslateForever penceresinin Ayarlar
  sekmesi ya da Options > AddOns > TranslateForever; tıklayınca dil listesi açılır) ya da
  `/tf offline tr en`. Masaüstü programı da bu dilleri kullanır (bkz. Çeviri ayarları). Sözlük 8
  dilin her ikilisinde çalışır (`/tf offline de en`: Almanca yazıp İngilizce gönderir); listede gri
  görünen diller sözlükte yoktur, onları yalnızca masaüstü programı çevirir.
- **Sözlük penceresi:** `/tf sözlük` (İngilizce arayüzde `/tf dict`) ya da ana penceredeki
  **Sözlük** düğmesi. Sol sütunda kendi dilinizdeki yazılış, sağda oyun dilindeki karşılığı;
  İfadeler, İsimler, Kalıplar ve Kısaltmalar bölümleri; iki dilde arama; listelenen dilleri
  değiştirme (yalnızca bu pencerede; çeviri dillerinize dokunmaz). Bir satıra tıklamak karşılığı
  sohbet kutusuna yazar.
- **Gelen mesaj:** `[TR]` bağlantısına tıklayınca mesajın dili tahmin edilir ve çevirisi sohbete
  `(çevrimdışı ES>TR)` notuyla yazılır. Cümlede sözlüğün bilmediği bir sözcük varsa (yer ve eşya
  adları sayılmaz: "where are the gnoll camps" → "gnoll kamp nerede") yanlış bir cümle yerine
  yalnızca tanınan sözcüklerin anlamları yazılır (`dead = ölü, quest = görev`).
- **Giden mesaj (Shift+Enter):** sözcüklerin en az %80'i sözlükteyse ve bilinmeyen sözcük yoksa
  mesaj çevirisiyle gider; değilse yazdığınız gibi gider (yarım yamalak bir karışım gönderilmez).
  Büyük harfle başlayan adlar sayılmaz.
- **Hazır mesajlar:** çevrimdışıyken sohbet kutusuna konur; Enter size kalır (eklentiler sohbete
  kendi başına mesaj gönderemez).
- **Masaüstü programı açıkken de, gelen mesajda:** sözlüğün baştan sona tanıdığı kısa cümleler
  ("selam", "need tank for sm", "ty") çeviri servisine sorulmadan sözlükle çevrilir: anında gelir,
  token harcamaz. Çevirinin yanında `(sözlük)` yazar. Sözcük sözcük dizilecek ya da sözlükte olmayan
  sözcük içeren mesajlar yine servise gider.
- **Giden mesajda da**, masaüstü programı oyunda seçtiğiniz dillere uyuyorsa (programın da güncel olması gerekir):
  sözlük cümleleri ve daha önce çevrilmiş mesajlar servise sorulmadan, anında oyun diline gider.
  Eski bir program kendi Ayarlar'ındaki oyun dilini kullanır; o zaman eklenti bir kez güncellemenizi
  söyler ve giden mesajı hep programa bırakır (yoksa "selam" programda Rusça seçiliyken İngilizce
  giderdi).
- **Çeviri belleği:** masaüstü programının çevirdiği kısa mesajlar (bağlantısız, 120 bayta kadar, en
  çok 600 tane) hesap genelinde saklanır. Aynı gelen mesaj başka bir satırda tıklanınca, aynı giden
  mesaj yeniden yazılınca servise sorulmadan bellekten gelir (`(bellek)`). Giden mesajda yalnızca programın
  sohbete kendisinin yazdığı çeviri saklanır; elle yapıştırılan saklanmaz. Giden çeviri oyun diliyle
  saklanır: oyun dilini değiştirince eski dildeki çeviri kullanılmaz. Kayıtlı çeviri sayısı, **Sözlüğe ekle** ve **Belleği
  temizle** düğmeleri oyun içi pencerenin Ayarlar sekmesindedir.

Sözlük kelime kelime değil ifade ifade çevirir ve "tank lazım" ↔ "need tank" gibi kalıplarla
sözcük sırasını düzeltir. Yine de yalnızca oyunda sık geçen cümleleri bilir; serbest konuşmada
masaüstü programı (Google ya da yapay zekâ) çok daha iyi çevirir.

## Çeviri ayarları: diller, servis, anahtar

- **Diller oyunda seçilir:** TranslateForever penceresinin **Ayarlar** sekmesinde (ya da Options >
  AddOns > TranslateForever) **Benim dilim** (gelen mesajlar buna çevrilir) ve **Oyun dili**
  (yazdıklarınız buna çevrilir); 35 dil. Eklenti dilleri masaüstü programına gönderir (girişte ve
  değiştirince); program kendi ayarını buna göre düzeltir ve bu oturumda kendi Ayarlar penceresindeki
  dil kutularını kilitler. Program dilleri bir an kaçırırsa eklenti yanıttaki dilden bunu anlar ve
  yeniden gönderir. Önceki sürümden geçerken diller bir kez programdan alınır.
- Servis ve anahtar için köprünün penceresinde **Ayarlar**'a tıklayın (ya da oyunda `/tf servis`).
- **Çeviri servisi:** Google Translate (anahtarsız, varsayılan), Cloudflare Workers AI, Groq, Google
  Gemini, OpenRouter, Z.ai, Claude, xAI Grok, bilgisayarınızdaki bir model (Ollama) ya da OpenAI uyumlu başka
  bir servis. Servis seçilince adres ve model hazır gelir. Her servisin anahtarı ayrı saklanır:
  servis değiştirip geri dönünce yeniden girmeniz gerekmez. Adım adım anlatım:
  [Servis rehberi](#servis-rehberi).
- **Konuşma tarzı** (yalnızca yapay zekâ servislerinde): **Günlük** oyuncu diliyle rahat ve kısa
  çevirir; **Sade** kısa ve basit cümleler kurar, anadili o dil olmayanlar için en anlaşılırıdır;
  **Kibar** nazik ve özenli yazar. Hiçbiri anlamı değiştirmez.
- **Her yerde çeviri kısayolu:** oyun dışında seçili metni çeviren kısayol (Ctrl+Shift+Space,
  Ctrl+Shift+Y, Ctrl+F12 ya da Kapalı). Bkz. [Oyun dışında çeviri](#oyun-dışında-çeviri).
- **API anahtarı:** kendi anahtarınız. Pencere, seçilen servisin anahtar sayfasının bağlantısını
  gösterir.
- **Dene:** kaydetmeden önce bir cümleyi seçili servisle çevirip sonucu gösterir.

Anahtar girilmezse çeviriyi Google Translate yapar; servis yanıt vermezse
[yedekleri](#yedek-servisler) ve en son yine Google denenir. Google kelime kelime
çevirir; yapay zekâ servisleri günlük oyun konuşması gibi çevirir.

### Ücretsiz yapay zekâ servisleri

Sınırlar servislerin kendi sayfalarından, Aralık 2026'da alındı ve sık değişir.

| Servis | Ücretsiz kullanım | Hazır gelen model |
|---|---|---|
| [Cloudflare Workers AI](https://developers.cloudflare.com/workers-ai/platform/pricing/) | günde 10.000 nöron (yaklaşık 2.500 kısa sohbet mesajı) | Gemma 4 26B |
| [Groq](https://console.groq.com/docs/rate-limits) | günde 100, dakikada 10 istek | GPT-OSS 120B |
| [Google Gemini](https://ai.google.dev/gemini-api/docs/rate-limits) | hesaba göre değişir, AI Studio'da yazar | Gemini 3.5 Flash-Lite |
| [OpenRouter](https://openrouter.ai/pricing) | günde 50, dakikada 20 istek | Gemma 4 31B (ücretsiz) |
| [Z.ai](https://docs.z.ai/guides/overview/pricing) | model ücretsiz; aynı anda az sayıda istek | GLM-4.7-Flash |

Çevrilen metin seçtiğiniz servise gönderilir; ücretsiz kullanımda bazı servisler (örneğin Gemini) bu
metni kendi ürünlerini geliştirmek için kullanabilir.

### Yedek servisler

Birden çok ücretsiz servisin anahtarını girerseniz (her birini seçip anahtarını yazın, en son asıl
kullanacağınızı seçip **Kaydet**'e basın) günlük sınırlar birbirini tamamlar:

- Seçili servis yanıt vermezse anahtarı girilmiş öteki ücretsiz servisler yukarıdaki tablonun
  sırasıyla, en son Google Translate denenir. Ayarlar penceresi sırayı gösterir.
- Yedekler beklemeyi uzatmaz: bütün sıra, tek bir servise tanınan süreyi paylaşır.
- Sınırı dolan ya da anahtarı kabul edilmeyen servis bir süre (1 ile 15 dakika arası, ya da servisin
  istediği kadar) denenmez.
- Claude ve xAI gibi ücretli servisler yedek olarak kullanılmaz; yalnızca siz seçerseniz çalışırlar.
- **Yanıt vermezse anahtarını girdiğim öteki ücretsiz servisleri dene** kutusuyla kapatılabilir.

### Servis rehberi

| İstediğiniz | Servis |
|---|---|
| Hiç uğraşmamak | Google Translate: hazır gelir, anahtar istemez |
| Ücretsiz ve bol kullanım | [Cloudflare](#ücretsiz-cloudflare-anahtarı-alma) |
| Ücretsiz birkaç yedek | [Groq](#ücretsiz-groq-anahtarı-alma), [Gemini](#ücretsiz-gemini-anahtarı-alma), [OpenRouter](#ücretsiz-openrouter-anahtarı-alma), [Z.ai](#ücretsiz-zai-anahtarı-alma) |
| Claude ile çeviri (ücretli) | [Claude](#claude-anahtarı-alma-ücretli) |
| Grok ile çeviri (ücretli) | [xAI](#xai-grok-anahtarı-alma-ücretli) |
| Metnin bilgisayarınızdan çıkmaması | [Ollama](#bilgisayarınızdaki-model-ollama) |

Hepsinde sıra aynıdır: servisin sitesinden anahtarı alın, köprünün penceresinde **Ayarlar**'a
tıklayın (oyunda `/tf servis`), servisi seçip anahtarı yapıştırın, **Dene** ile bir cümle çevirtin.
Sonuç servisin adıyla başlıyorsa **Kaydet**'e basın. Olmazsa: [Hata çıkarsa](#hata-çıkarsa).

### Ücretsiz Cloudflare anahtarı alma

Oyun sohbeti için en geniş ücretsiz kullanım budur. Cloudflare anahtarın yanında bir de hesap
kimliği ister; ikisi aynı sayfadadır.

1. [dash.cloudflare.com](https://dash.cloudflare.com/sign-up/workers-and-pages) adresinde ücretsiz
   hesap açın.
2. Panelde **Workers AI** sayfasına girip **Use REST API**'ye tıklayın. **Create a Workers AI API
   Token** ile anahtarı oluşturup kopyalayın; aynı sayfadaki **Account ID**'yi de kopyalayın.
3. Köprünün penceresinde **Ayarlar**'a tıklayın (oyunda `/tf servis`). **Servis** olarak
   **Cloudflare Workers AI**'yi seçin, iki değeri kutularına yapıştırın.
4. **Dene** ile bir cümleyi çevirtin; sonuç "Cloudflare Workers AI: ..." diye başlıyorsa çalışıyor.
   **Kaydet**'e basın.

### Ücretsiz Groq anahtarı alma

Groq çok hızlıdır ve günlük konuşma gibi çevirir; ücretsiz kullanımı günde 100 istekle sınırlıdır.

1. [console.groq.com](https://console.groq.com) adresinde Google, GitHub ya da e-postayla hesap açın.
2. Soldaki menüden **API Keys** sayfasına girin, **Create API Key** ile bir anahtar oluşturun
   (adı önemli değil, örneğin `TranslateForever`) ve kopyalayın. Anahtar yalnızca bir kez gösterilir;
   kaybederseniz yenisini oluşturursunuz.
3. Köprünün penceresinde **Ayarlar**'a tıklayın (oyunda `/tf servis`). **Servis** olarak **Groq**'u
   seçin; adres ve model kendiliğinden dolar. Anahtarı **API anahtarı** kutusuna yapıştırın.
4. **Dene** ile bir cümleyi çevirtin; sonuç "Groq: ..." diye başlıyorsa anahtar çalışıyor.
   **Kaydet**'e basın.

Bilmeniz gerekenler:

- Ücretsiz kullanımın dakika ve gün başına sınırları vardır; güncel sınırlar Groq hesabınızda
  **Limits** sayfasında yazar. Sınır aşılırsa ücret alınmaz, istek reddedilir; köprü o zaman
  çeviriyi yedek servislerle ya da Google Translate ile yapar.
- Anahtarınızı kimseyle paylaşmayın. TranslateForever onu yalnızca bilgisayarınızdaki `config.json`
  dosyasına yazar (kurulumla: `%APPDATA%\TranslateForever`; zip kopyasında exe'nin yanı).
- Groq kullanınca çevrilen sohbet metni Groq'a gönderilir.

### Ücretsiz Gemini anahtarı alma

1. [aistudio.google.com/apikey](https://aistudio.google.com/apikey) sayfasına Google hesabınızla girin
   ve koşulları kabul edin. Yeni kullanıcıya bir anahtar kendiliğinden açılır; yoksa **Create API
   key** ile oluşturun.
2. Ayarlar'da **Servis** olarak **Google Gemini**'yi seçin, anahtarı yapıştırın.
3. **Dene**'ye, sonra **Kaydet**'e basın. Yeni anahtarın çalışması bir dakikayı bulabilir.

### Ücretsiz OpenRouter anahtarı alma

1. [openrouter.ai](https://openrouter.ai) adresinde hesap açın,
   [anahtar sayfasında](https://openrouter.ai/settings/keys) yeni bir anahtar oluşturup kopyalayın.
2. Ayarlar'da **OpenRouter**'ı seçin, anahtarı yapıştırın, **Dene**'ye, sonra **Kaydet**'e basın.

Hazır gelen model ücretsizdir (adı `:free` ile biter). Modeli değiştirirseniz adında `:free`
olmayanlar kredinizden düşer. Ücretsiz modeller yanıt vermiyorsa OpenRouter'daki gizlilik
ayarlarınıza bakın: model eğitimi izni kapalıyken metni saklayan sağlayıcılar kullanılmaz.

### Ücretsiz Z.ai anahtarı alma

1. [z.ai](https://z.ai/model-api) adresinde hesap açın,
   [API Keys](https://z.ai/manage-apikey/apikey-list) sayfasında bir **Standard API Key** oluşturun.
2. Ayarlar'da **Z.ai (GLM)**'yi seçin, anahtarı yapıştırın, **Dene**'ye, sonra **Kaydet**'e basın.

Hazır gelen `glm-4.7-flash` ücretsizdir; başka modellerin çoğu ücretlidir.

### Claude anahtarı alma (ücretli)

Claude API'si kredi ile çalışır. claude.ai hesabınızla (Pro, Max ve ötekiler) programa giriş yapamazsınız:
Anthropic bunu başka programlara kapatmıştır, kendi API anahtarınız gerekir. Hazır gelen model en ucuzu
olan Claude Haiku 5.5'tir: bir milyon token girişte 0,10, çıkışta 0,50 dolar (Aralık 2026).
1.000 kısa sohbet mesajı kabaca 0,05 ile 0,20 dolar arasında tutar; bu bir tahmindir, gerçek
harcama Console'da yazar.

1. [platform.claude.com](https://platform.claude.com/) adresinde (Claude Console) hesap açın.
2. [Billing](https://platform.claude.com/spending/billing) sayfasından kredi alın. Claude Max, Ultra
   ya da Team aboneliğiniz varsa aylık API kredisi üyeliğe dahildir: claude.ai'de **Settings >
   Billing** altındaki **API credits** bölümünden Console hesabınıza bağlayın.
3. [API keys](https://platform.claude.com/keys/api-keys) sayfasında **Create key**'e basın (önce başka
   bağlantı yolları önerilirse **Somewhere else**). **Linked account** olarak kendinizi, **Scope**
   olarak tek bir çalışma alanını (workspace) seçin; **Organization** seçilen anahtar burada çalışmaz.
   Anahtar yalnızca bir kez gösterilir, kopyalayın.
4. Ayarlar'da **Servis** olarak **Claude (Anthropic)**'i seçin, anahtarı yapıştırın, **Dene**'ye, sonra
   **Kaydet**'e basın.

Claude başka bir servisin yedeği olarak kullanılmaz, yani siz seçmeden para harcanmaz. Claude seçiliyken
yanıt gelmezse anahtarını girdiğiniz ücretsiz servisler, en son Google Translate denenir.

### xAI Grok anahtarı alma (ücretli)

1. [console.x.ai](https://console.x.ai) adresinde hesap açıp kredi yükleyin ve **API Keys** sayfasında
   bir anahtar oluşturun.
2. Ayarlar'da **xAI Grok**'u seçin, anahtarı yapıştırın, **Dene**'ye, sonra **Kaydet**'e basın.

Hazır gelen model bir milyon token girişte 1,25, çıkışta 2,50 dolardır (Aralık 2026).

### Bilgisayarınızdaki model (Ollama)

Ücretsizdir, anahtar istemez ve metin bilgisayarınızdan çıkmaz. Buna karşılık güçlü bir ekran kartı
ister ve oyunla aynı kartı paylaşır.

1. [Ollama](https://ollama.com/download)'yı kurun (Windows 10 22H2 ya da yenisi).
2. PowerShell'de `ollama pull gemma4:e2b` yazın. Bu küçük model yaklaşık 7,2 GB iner ve 8 GB kadar
   ekran kartı belleği ister.
3. Ayarlar'da **Bilgisayarımdaki model (Ollama)**'yı seçin, **Model** kutusuna `gemma4:e2b` yazın,
   **Dene**'ye, sonra **Kaydet**'e basın. Model ilk mesajda belleğe yüklenir; bu uzun sürerse o mesajı
   yedekler ya da Google çevirir.

Yedekleriniz varsa Ollama yanıt vermediğinde metin onlara gider. Bunu istemiyorsanız yedek kutusunu
kapatın; Google Translate yine de son çare olarak kalır.

### Hata çıkarsa

| **Dene** ne yazıyor | Ne yapmalı |
|---|---|
| Google Translate (anahtar girilmedi) | Anahtar, model ya da adres kutusu boş |
| anahtar kabul edilmedi | Anahtar yanlış, silinmiş ya da süresi dolmuş: yeniden kopyalayın |
| anahtarı tek bir çalışma alanı için oluşturun | Claude: anahtarın kapsamı **Organization**; yenisini tek bir çalışma alanı için oluşturun |
| hesapta kredi kalmadı, 402 | Kredi yükleyin ya da ücretsiz bir servis seçin |
| 403 | Anahtarın bu model için izni yok |
| 404 | Model adı ya da adres yanlış: hazır gelen değerlere dönün |
| 429 | Sınır doldu ya da istekler çok sık: bekleyin ya da bir yedek servis ekleyin |

## Gizlilik

- Çevrilen sohbet metni ve görev çevirisinde görevin metni seçtiğiniz çeviri servisine gönderilir
  (varsayılan: Google Translate). O servis yanıt vermezse metin, anahtarını girdiğiniz öteki ücretsiz
  servislere (Ayarlar'dan kapatılabilir) ve Google Translate'e gönderilebilir. Başka hiçbir yere veri
  gönderilmez.
- Köprü günde bir kez GitHub'a son sürümün numarasını sorar; bu istekte ayar, dil ya da metin
  yoktur. Sağ tık menüsündeki **Yeni sürüm çıkınca haber ver** ile kapatılabilir.
- API anahtarınız yalnızca bilgisayarınızdaki `config.json` dosyasında durur.
- `bridge.log` yalnızca hangi tür karenin geldiğini ve sonucunu yazar; sohbet metnini yazmaz.
- Programı kaldırırken ayarların silinmesini seçerseniz anahtar da silinir.

## Exe'ye nasıl güvenebilirim?

`TranslateForever.exe` imzasız bir programdır ve ekranı okuyup oyuna tuş gönderdiği için bazı
antivirüsler onu şüpheli bulabilir. Exe'nin bu depodaki koddan başka bir şey olmadığını kendiniz
doğrulayabilirsiniz:

- **Herkesin gördüğü yerde derlenir.** Her sürümün exe'si, GitHub'ın Windows sunucusunda bu depodaki
  koddan derlenir ([Build iş akışı](.github/workflows/build.yml)); kimsenin kendi bilgisayarında
  derlenmez. Derleme kayıtları depo sayfasının **Actions** sekmesinde herkese açıktır.
- **Derleme kanıtı.** Her exe için GitHub imzalı bir kanıt tutar: "bu dosya şu commit'ten, bu iş
  akışıyla derlendi". [GitHub CLI](https://cli.github.com) ile doğrulanır:

  ```
  gh attestation verify TranslateForever-setup-1.10.0.exe -R aktalaybilisim/TranslateForever
  gh attestation verify TranslateForever-windows-1.10.0.zip -R aktalaybilisim/TranslateForever
  ```

- **Parmak izi.** Sürümdeki `SHA256SUMS.txt`, dosyaların SHA-256 değerini içerir. İndirdiğiniz
  dosyanınkini PowerShell'de `Get-FileHash TranslateForever-windows-1.10.0.zip` ile görüp karşılaştırın.
- **VirusTotal.** Sürüm notunun sonunda kurulumun ve zip'in VirusTotal sonuç bağlantıları bulunur (yaklaşık 70
  antivirüsün taraması). Birkaç antivirüsün uyarı vermesi, Python ile paketlenmiş ve ekran okuyup
  tuş gönderen programlarda sık görülen yanlış alarmdır; ayrıntı için kaynağa bakabilirsiniz.
- **Hiç exe kullanmadan.** Python 3.10+ kuruluysa `Baslat.bat` köprüyü doğrudan bu depodaki kaynak
  koddan çalıştırır; ek paket gerekmez.

Köprünün ne yaptığı ve ne yapmadığı [Nasıl çalışır](#nasıl-çalışır) bölümündedir: oyunun belleğini
okumaz, oyun dosyalarına dokunmaz, yalnızca sizin istediğiniz sohbet satırını yazar.

## Bilinen sınırlar

- Çevrimdışı çeviri yalnızca sözlükteki ifadeleri bilir; gelen mesajın dili kısa mesajlarda yanlış
  tahmin edilebilir.
- World of Warcraft **Forever** (1.60), **Classic Era** (1.15) ve **Retail** (12.x) istemcilerinde ve
  yalnızca Windows'ta çalışır. Aynı anda yalnızca bir oyun açık olmalı.
- Oyun penceresinin sol üst köşesi başka bir pencereyle (Discord gibi katmanlar da) kapatılmamalıdır. HDR açıkken renkler
  bozulabilir.
- Çeviri beklenirken (genelde yarım saniye, en çok 6,5 saniye; toplu çeviride birkaç saniye, en çok 8) klavye kısa süre eklentinin gizli
  alıcı kutusundadır; Esc ya da Enter beklemeyi iptal eder, savaş başlayınca ya da bir yazı kutusuna
  tıklayınca kendiliğinden iptal olur. Masaüstü programı isteği kaçırırsa istek 2,5 saniyede bir kez daha
  gösterilir. 1.7.2 ve daha eski program iptali bilmez ve çeviriyi yine yazar: onunla savaş başlasa da
  çevirinin gelmesi beklenir; Esc'ye basarsanız sohbet kutusu bir kez açılabilir (yeniden Esc kapatır).
- Köprünün sohbete yazması, oyunda sohbeti açan tuşun Enter olduğunu varsayar.
- Görev çevirisi, görev paketinde ya da görev kütüphanesinde olmayan görevlerde masaüstü
  programı gerektirir ve görev metninin ilk 2400 baytını gönderir (çok uzun metinlerin sonu kesilebilir).
- Çeviri oyuna yazılırken pano kısa süre kullanılır; panoda metin varsa geri konur, resim gibi başka
  içerik varsa kaybolur.
- Oyunun sohbeti eklentilerden gizlediği anlarda (Forever'da örneğin battleground maçı ve boss savaşı, Retail'de
  zindan, raid, Mythic+ ve PvP sırasında) gelen mesajlara dil bağlantısı eklenmez ve bu mesajlar
  çevrilemez: oyun mesajın yazısını eklentiye hiç vermez. Böyle ilk mesajda eklenti bunu bir kez söyler;
  maç ya da savaş bitince bağlantılar yeniden gelir.
- Forever ve Retail'de oyun, bir eklentinin değiştirdiği mesajı savaşta, savaş alanı maçında ve boss savaşında
  göndermez. Bu yüzden o sırada çeviriyi masaüstü programı yazar ve eklenti ona dokunmaz: mesajdaki eşya
  bağlantıları düz ad olarak gider; program kapalıysa mesajınız çevrilmeden, yazdığınız gibi gider. Aynı oturumda
  bir eklenti sohbet kutusunu açtıysa ("Sohbete yaz" gibi) oyun maçta mesajlarınızı yine engelleyebilir:
  maçtan önce `/reload` yazın.
- Oyun, kısa sürede art arda aynı mesajı spam sayar; bu yüzden hazır mesajlar seyreltilir (aynı
  mesaj 15 saniyede bir, iki mesaj arası en az 2 saniye).

## Sorun giderme

- `/tf test` "Köprü yanıt vermedi" diyorsa: `TranslateForever.exe` çalışıyor mu, oyun penceresi
  önde ve sol üst köşesi açık mı?
- "Masaüstü programı yanıt vermiyor" uyarısı: eklenti, köprünün çeviriyi ya da hazır mesajı
  yazmadığını fark etti. Bu sırada hazır mesajlar ve çevrilemeyen mesajlar kaybolmaz, sohbet
  kutusuna konur; Enter ile olduğu gibi gönderebilirsiniz. Eklenti köprüyü bir dakika sonra yeniden
  dener.
- "Masaüstü programı çeviriyi sohbete yazamadı" uyarısı: program çalışıyor ama satırı yazamadı. Çeviri
  oyunun 255 baytlık sınırından uzundur (Kiril ve Yunan harfleri ikişer bayttır), 5 saniyeden geç
  gelmiştir ya da o sırada Shift, Ctrl, Alt veya Enter basılıydı. Mesajınız sohbet kutusuna geri konur,
  çeviri panodadır: Ctrl+A, Ctrl+V, Enter.
- Köprü, gelen her kareyi ve sonucunu `bridge.log`, beklenmeyen hataları `app.log` dosyasına yazar.
- `/tf kare` yazıp 5 saniye içinde köprünün penceresine sağ tıklayın ve "Tanılama görüntüsü
  kaydet"i seçin; `tanilama.bmp` köprünün gördüğü köşeyi gösterir.

## Geliştirme

```
addon/TranslateForever/   oyun eklentisi (Lua)
app/                      masaüstü köprüsü (Python, yalnızca standart kütüphane)
tests/                    eklentiyi gerçek Lua 5.1'de sahte WoW API'siyle çalıştıran testler
```

- Testler: `pip install lupa`, sonra `python tests/test_addon.py`.
- Exe derleme: `Derle.bat` (PyInstaller kurar, `dist/TranslateForever-windows-<sürüm>.zip` üretir;
  [Inno Setup 6](https://jrsoftware.org/isinfo.php) kuruluysa `dist/TranslateForever-setup-<sürüm>.exe` de).
- CurseForge: GitHub'da bir sürüm yayınlanınca `.github/workflows/curseforge.yml` eklentiyi
  [BigWigs packager](https://github.com/BigWigsMods/packager) ile paketleyip CurseForge'a yükler
  (`CF_API_TOKEN` gizli değeri ve TOC'taki `X-Curse-Project-ID` gerekir). Ana eklenti her sürümde,
  görev paketleri yalnızca verileri önceki sürümden bu yana değiştiyse yüklenir
  (`tools/curseforge_targets.py`). Proje sayfasının metni `docs/curseforge.md` dosyasındadır.
- Eklentiyi değiştirdikten sonra klasörü oyunun `Interface/AddOns` klasörüne kopyalayıp `/reload`
  yazın; yeni dosya eklendiyse oyunu yeniden başlatın.

## Teşekkür

Sohbeti piksellerle oyunun dışına taşıma fikri [BianLingo](https://github.com/erensm1th/BianLingo)
projesinden esinlenmiştir. TranslateForever'ın kodu bağımsız olarak yazılmıştır.

Sohbet düğmelerinin Düzenleme Modu kutusu p3lim'in
[LibEditMode](https://github.com/p3lim-wow/LibEditMode) kütüphanesiyle yapılmıştır.

## Destek

TranslateForever ücretsizdir. İşinize yaradıysa geliştirmeye
[Buy Me a Coffee](https://buymeacoffee.com/plusworks) üzerinden destek olabilirsiniz.

## Lisans

[MIT](LICENSE) © 2026 PlusWorks Studio

MIT lisansı kodu kapsar: kodu kendi projenizde kullanabilir, değiştirebilir ve dağıtabilirsiniz;
telif satırını ve lisans metnini korumanız yeterlidir. **TranslateForever adı ve logosu** bu lisansın
kapsamında değildir, PlusWorks Studio'ya aittir. Değiştirilmiş kopyalar ve çatallar başka bir ad ve
logo kullanmalı, PlusWorks Studio'nun resmî sürümü gibi sunulmamalıdır.

Çevrimdışı görev veritabanı ve dil paketlerinin ayrıntılı kaynak, çeviri yöntemi ve MIT lisans kopyaları
[data/quests/SOURCES_AND_LICENSES.md](data/quests/SOURCES_AND_LICENSES.md) ile `data/quests/LICENSES/`
altındadır.

`addon/TranslateForever/libs/LibEditMode/` klasöründeki LibEditMode kütüphanesi MIT kapsamında
değildir; kendi lisansıyla, değiştirilmeden dağıtılır
([LICENSE.txt](addon/TranslateForever/libs/LibEditMode/LICENSE.txt)).

World of Warcraft ve Blizzard Entertainment, sahiplerinin ticari markalarıdır.
