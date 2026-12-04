<p align="center"><img src="docs/logo/translateforever-logo.png" width="200" alt="TranslateForever logosu"></p>

# TranslateForever

**World of Warcraft için oyun içi sohbet çevirisi: Forever, Classic Era ve Retail.** Kendi dilinizde yazın, mesajınız oyunun
diline çevrilip gönderilsin; gelen mesajlara tıklayın, çevirisi sohbete yazılsın.
Masaüstü programı oyun dışında da işe yarar: tarayıcıda, Discord'da, e-postada metni seçip
**Ctrl+Shift+Space**'e basın, çevirisi hemen açılsın.

*In-game chat translation for World of Warcraft Forever, Classic Era and Retail. Type in your own language and send it
translated; click any incoming message to read it in your language. 35 languages, Google Translate
out of the box, optional AI services (Groq, Gemini, Grok, local models) with your own API key.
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
- **Yazdığınızı çevirip gönderir.** Enter mesajı olduğu gibi gönderir, **Shift+Enter** çevirip
  gönderir. `/1`, `/p`, `/g`, fısıltı gibi kanallar korunur.
- **Hazır mesaj çarkı.** Oyunun kendi çark menüsünün görünümüyle, bir tuşa atanan çarktan tek
  hareketle "Hazırım", "Mana bekleyin", "Teşekkürler" gibi mesajlar gönderilir. Mesajların simgesi,
  yazısı ve metni düzenlenebilir.
- **Görevleri çevirir.** Görev penceresinde ve görev günlüğünde kendi dilinizin düğmesi (`[TR]`)
  çıkar; tıklayınca görevin başlığı, metni ve hedefi kendi dilinize çevrilip pencerenin yanında açılır.
  Ayrıntı: [Görev çevirisi](#görev-çevirisi).
- **Oyun dışında da çevirir.** Herhangi bir programda (tarayıcı, Discord, Word...) metni seçip
  **Ctrl+Shift+Space**'e basın: çevirisi küçük bir pencerede açılır; kopyalayabilir ya da seçili metnin
  yerine yazdırabilirsiniz. Ayrıntı: [Oyun dışında çeviri](#oyun-dışında-çeviri).
- **35 dil.** Hangi dilden hangi dile çevrileceğini siz seçersiniz.
- **Türkçe ve İngilizce arayüz.** Eklentinin ve köprünün arayüz dili ayarlardan seçilir.
- **Çevrimdışı çeviri.** Masaüstü programı çalışmıyorsa eklenti, içindeki oyun sözlüğüyle 8 dilde
  (Türkçe, İngilizce, Almanca, Fransızca, İspanyolca, İtalyanca, Portekizce, Rusça) çeviri yapar.
- **Çeviri servisi seçimi.** Anahtar gerektirmeyen Google Translate ile hemen çalışır. Günlük oyun
  konuşması gibi çeviri için kendi anahtarınızla Groq, Google Gemini, xAI Grok, bilgisayarınızdaki
  bir model (Ollama) ya da OpenAI uyumlu başka bir servis kullanılabilir.
- **Oyunla uyumlu arayüz.** Oyunun kendi pencere, düğme, sohbet sekmesi ve çark çizimlerini kullanır;
  Options > AddOns listesinde ayar sayfası vardır.

## Ekran görüntüleri

**Kendi dilinizde yazın, çevirisi gönderilsin.** Sohbet kutusuna Türkçe yazılan mesaj oyunun diline
çevrilip sohbete ve konuşma balonuna öyle düşer.

<img src="docs/screenshots/01-sohbet-kutusu.png" width="420" alt="Sohbet kutusuna Türkçe yazılmış bir mesaj; sohbet sekmelerinin yanında Çevir, Masaüstü ve Hazır düğmeleri">

<img src="docs/screenshots/02-ceviri-balonu.png" width="760" alt="Aynı mesajın İngilizce çevirisi sohbette ve karakterin konuşma balonunda">

**Oyun içi pencere ve masaüstü köprüsü.** Oyundaki pencerede gelen mesajın çevirisi, yazıp çevirme
kutusu ve hazır mesajlar durur; köprünün penceresi gönderilen mesajı ve çevirisini gösterir.

<img src="docs/screenshots/03-oyun-penceresi.png" width="420" alt="TranslateForever oyun içi penceresi: gelen mesaj, çevirisi, hazır mesajlar ve ayar kutuları">

<img src="docs/screenshots/04-masaustu-penceresi.png" width="760" alt="Solda masaüstü köprüsünün penceresi, sağda oyun içi pencere ve bir hazır mesajın ipucu">

**Çeviri ayarları.** Diller, çeviri servisi ve kendi API anahtarınız köprünün ayar penceresinden
seçilir.

<img src="docs/screenshots/05-ceviri-ayarlari.png" width="420" alt="Çeviri ayarları penceresi: diller, servis, model, adres ve API anahtarı"> <img src="docs/screenshots/06-dil-secimi.png" width="420" alt="Dil seçimi listesi açık hâlde ayar penceresi">

## Nasıl çalışır

World of Warcraft eklentileri internete çıkamaz, dışarıdaki bir programı başlatamaz ve sohbete
kendi başına mesaj gönderemez. Bu yüzden TranslateForever iki parçadır:

| Parça | Ne yapar |
|---|---|
| **Eklenti** (`addon/TranslateForever`) | Oyun içi pencere, `[TR]` bağlantıları, çark, sohbet düğmeleri. Çevrilecek metni oyun penceresinin sol üst köşesinde yaklaşık 0,3 saniye görünen küçük renkli bir piksel karesine kodlar. |
| **Köprü** (`TranslateForever.exe`) | O kareyi ekrandan okur, metni çevirir ve sonucu panoya koyup oyuna `Ctrl+V` ve `Enter` yollayarak geri yazar. Oyun açıkken arka planda çalışmalıdır. |

Köprü oyunun belleğini okumaz ve oyun dosyalarına dokunmaz. Tuşları yalnızca oyun penceresi
öndeyken ve sizin başlattığınız bir işlem (bir `[TR]` tıklaması, Shift+Enter ya da bir hazır mesaj)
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
yazılır. Savaşta ya da siz bir şey yazarken çeviri oyuna yazılmaz, köprünün penceresinde görünür.

**Giden mesaj:** sohbete yazın.

- **Enter** yazdığınızı olduğu gibi gönderir.
- **Shift+Enter** çevirip gönderir: yarım saniye kadar sonra köprü sohbet kutusunu açıp çeviriyi
  aynı kanala yazar.
- Sohbet sekmelerinin yanındaki **Çevir** düğmesi açılırsa tersine döner: Enter çevirir,
  Shift+Enter olduğu gibi gönderir.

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

Taşımak için: fareyi simgelerin üzerine getirince sağda kilit görünür; kilide tıklayıp açın, bir
simgeden tutup sürükleyin, yeniden tıklayıp kilitleyin (ya da `/tf kilit`). Sohbet sekmelerine
yaklaştırıp bırakırsanız oraya yapışır.

**Pencere:** minimap düğmesi, minimap eklenti listesi ya da `/tf`.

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
| `/tf servis` | Köprünün çeviri ayarları (diller, servis, anahtar) |
| `/tf cark` | Hazır mesaj çarkı |
| `/tf ekle <mesaj>` | Mesajı çevirip hazır mesajlara ekler |
| `/tf auto` | Her mesajı çevir (Çevir düğmesi) |
| `/tf gonder` | Tuş gönderimini açar/kapatır |
| `/tf etiket` | `[TR]` bağlantısını açar/kapatır |
| `/tf kilit` | Sohbet düğmelerinin kilidi |
| `/tf test` | Bağlantıyı uçtan uca dener |
| `/tf hata` | Eklentinin kaydettiği son hata |
| `/tf lang en` / `/tf lang tr` | Arayüz dili: English / Türkçe |
| `/tf offline` | Her zaman çevrimdışı çevir (açar/kapatır) |
| `/tf offline tr en` | Çevrimdışı çeviri dilleri: benim dilim, oyun dili |
| `/tf sözlük` ya da `/tf dict` | Çevrimdışı sözlük penceresini açar/kapatır |
| `/tf sözlük <sözcük>` | Sözlük penceresini o sözcüğün aramasıyla açar (`/tf dict portal`) |
| `/tf görev` ya da `/tf quest` | Açık görevi çevirir (görev penceresi ya da günlükte seçili görev) |

## Görev çevirisi

Görev metinlerini anlamayan oyuncular için: görevi kendi dilinizde okuyun.

- **Nerede:** bir NPC ile konuşurken açılan **görev penceresinde** kapatma düğmesinin yanında, kendi
  dilinizin kodunu gösteren mavi bir düğme çıkar (`[TR]`, `[DE]`, `[RU]`...). Aynı düğme **görev
  günlüğünde** de vardır: Classic Era'da görev günlüğü penceresinde, WoW Forever ve Retail'de dünya
  haritasındaki görev ayrıntısında (Geri düğmesinin yanında).
- **Nasıl:** düğmeye tıklayın ya da `/tf görev` yazın. Görevin başlığı, metni ve hedefi masaüstü
  programına gönderilir; çeviri birkaç saniye içinde görev penceresinin yanındaki panelde açılır. Uzun
  metin fare tekerleğiyle kaydırılır. Görev penceresi kapanınca ya da başka bir görev seçilince panel de
  kapanır.
- **Hangi sayfalar:** görevi alırken (metin ve hedef), görevi teslim ederken (ilerleme ve ödül metni)
  ve NPC'nin karşılama metni.
- **Aynı görev yeniden sorulmaz:** oyun açık kaldıkça çevrilen görevler hatırlanır; ikinci tıklamada
  çeviri hemen gelir.
- **Gerekenler:** masaüstü programı **1.6.5 ya da daha yenisi** açık olmalı ve tuş gönderimi açık
  kalmalı (`/tf gonder`); çeviri, sohbet çevirisindeki gibi eklentinin gizli alıcı kutusuna geri
  yazılır. Savaş sırasında çeviri istenmez. Çevrimdışı sözlük görev metinlerini çeviremez.
- **Çeviri servisi:** köprünün **Ayarlar**'da seçtiğiniz servis kullanılır. Yapay zekâ servisleri
  (Groq, Gemini...) görev metnine özel bir yönergeyle çevirir: anlatının tonu korunur, karakter, yer ve
  eşya adları değiştirilmez. Yapay zekâ yanıt vermezse Google Translate devreye girer.
- **Ne kadar sürer:** uzun bir görev metni oyunun sol üst köşesinde birkaç renkli kare olarak (en
  çok 2 saniye kadar) gösterilir, sonra servisin yanıtı beklenir. Bu sürede klavye eklentinin gizli
  alıcı kutusundadır; Esc beklemeyi iptal eder.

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
  başka bir dildeyse kendi dilinize çevrilir. Diller ve servis oyundakiyle aynıdır (**Ayarlar**). Oyun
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
- **Diller:** aynı sayfadaki **Benim dilim** ve **Oyun dili** düğmeleri (tıklayınca dil listesi
  açılır) ya da `/tf offline tr en`. Bu diller yalnızca çevrimdışı çeviri içindir; masaüstü
  programının dilleri kendi Ayarlar penceresindedir. Sözlük 8 dilin her ikilisinde çalışır
  (`/tf offline de en`: Almanca yazıp İngilizce gönderir).
- **Sözlük penceresi:** `/tf sözlük` (İngilizce arayüzde `/tf dict`) ya da ana penceredeki
  **Sözlük** düğmesi. Sol sütunda kendi dilinizdeki yazılış, sağda oyun dilindeki karşılığı;
  İfadeler, İsimler, Kalıplar ve Kısaltmalar bölümleri; iki dilde arama; dilleri değiştirme.
  Bir satıra tıklamak karşılığı sohbet kutusuna yazar.
- **Gelen mesaj:** `[TR]` bağlantısına tıklayınca mesajın dili tahmin edilir ve çevirisi sohbete
  `(çevrimdışı ES>TR)` notuyla yazılır. Cümlede sözlüğün bilmediği bir sözcük varsa (yer ve eşya
  adları sayılmaz: "where are the gnoll camps" → "gnoll kamp nerede") yanlış bir cümle yerine
  yalnızca tanınan sözcüklerin anlamları yazılır (`dead = ölü, quest = görev`).
- **Giden mesaj (Shift+Enter):** sözcüklerin en az %80'i sözlükteyse ve bilinmeyen sözcük yoksa
  mesaj çevirisiyle gider; değilse yazdığınız gibi gider (yarım yamalak bir karışım gönderilmez).
  Büyük harfle başlayan adlar sayılmaz.
- **Hazır mesajlar:** çevrimdışıyken sohbet kutusuna konur; Enter size kalır (eklentiler sohbete
  kendi başına mesaj gönderemez).

Sözlük kelime kelime değil ifade ifade çevirir ve "tank lazım" ↔ "need tank" gibi kalıplarla
sözcük sırasını düzeltir. Yine de yalnızca oyunda sık geçen cümleleri bilir; serbest konuşmada
masaüstü programı (Google ya da yapay zekâ) çok daha iyi çevirir.

## Çeviri ayarları: diller, servis, anahtar

Köprünün penceresinde **Ayarlar**'a tıklayın (ya da oyunda `/tf servis`).

- **Diller:** kendi diliniz (gelen mesajlar buna çevrilir) ve oyunda yazılan dil (yazdıklarınız buna
  çevrilir).
- **Çeviri servisi:** Google Translate (anahtarsız, varsayılan), Groq, Google Gemini, xAI Grok,
  bilgisayarınızdaki bir model (Ollama) ya da OpenAI uyumlu başka bir servis. Servis seçilince adres
  ve model hazır gelir.
- **Konuşma tarzı** (yalnızca yapay zekâ servislerinde): **Günlük** oyuncu diliyle rahat ve kısa
  çevirir; **Sade** kısa ve basit cümleler kurar, anadili o dil olmayanlar için en anlaşılırıdır;
  **Kibar** nazik ve özenli yazar. Hiçbiri anlamı değiştirmez.
- **Her yerde çeviri kısayolu:** oyun dışında seçili metni çeviren kısayol (Ctrl+Shift+Space,
  Ctrl+Shift+Y, Ctrl+F12 ya da Kapalı). Bkz. [Oyun dışında çeviri](#oyun-dışında-çeviri).
- **API anahtarı:** kendi anahtarınız. Pencere, seçilen servisin anahtar sayfasının bağlantısını
  gösterir.
- **Dene:** kaydetmeden önce bir cümleyi seçili servisle çevirip sonucu gösterir.

Anahtar girilmezse ya da servis yanıt vermezse çeviriyi Google Translate yapar. Google kelime kelime
çevirir; yapay zekâ servisleri günlük oyun konuşması gibi çevirir.

### Ücretsiz Groq anahtarı alma

Groq'un ücretsiz kullanımı oyundaki sohbet için genelde yeter ve günlük konuşma gibi çevirir.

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
  çeviriyi Google Translate ile yapar.
- Anahtarınızı kimseyle paylaşmayın. TranslateForever onu yalnızca bilgisayarınızdaki `config.json`
  dosyasına yazar (kurulumla: `%APPDATA%\TranslateForever`; zip kopyasında exe'nin yanı).
- Groq kullanınca çevrilen sohbet metni Groq'a gönderilir.

## Gizlilik

- Çevrilen sohbet metni ve görev çevirisinde görevin metni seçtiğiniz çeviri servisine gönderilir
  (varsayılan: Google Translate). Başka hiçbir yere veri gönderilmez.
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
  gh attestation verify TranslateForever-setup-1.6.5.exe -R aktalaybilisim/TranslateForever
  gh attestation verify TranslateForever-windows-1.6.5.zip -R aktalaybilisim/TranslateForever
  ```

- **Parmak izi.** Sürümdeki `SHA256SUMS.txt`, dosyaların SHA-256 değerini içerir. İndirdiğiniz
  dosyanınkini PowerShell'de `Get-FileHash TranslateForever-windows-1.6.5.zip` ile görüp karşılaştırın.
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
- Oyun penceresinin sol üst köşesi başka bir pencereyle kapatılmamalıdır. HDR açıkken renkler
  bozulabilir.
- Çeviri beklenirken (genelde yarım saniye, en çok 4 saniye) klavye kısa süre eklentinin gizli
  alıcı kutusundadır; Esc ya da Enter beklemeyi iptal eder.
- Köprünün sohbete yazması, oyunda sohbeti açan tuşun Enter olduğunu varsayar.
- Görev çevirisi görev metninin ilk 2400 baytını gönderir (çok uzun metinlerin sonu kesilebilir) ve
  masaüstü programı gerektirir.
- Çeviri oyuna yazılırken pano kısa süre kullanılır; panoda metin varsa geri konur, resim gibi başka
  içerik varsa kaybolur.
- Oyunun sohbeti eklentilerden gizlediği anlarda (Retail'de zindan, raid, Mythic+ ve PvP sırasında)
  dil bağlantısı eklenmez.
- Oyun, kısa sürede art arda aynı mesajı spam sayar; bu yüzden hazır mesajlar seyreltilir (aynı
  mesaj 15 saniyede bir, iki mesaj arası en az 2 saniye).

## Sorun giderme

- `/tf test` "Köprü yanıt vermedi" diyorsa: `TranslateForever.exe` çalışıyor mu, oyun penceresi
  önde ve sol üst köşesi açık mı?
- "Masaüstü programı yanıt vermiyor" uyarısı: eklenti, köprünün çeviriyi ya da hazır mesajı
  yazmadığını fark etti. Bu sırada hazır mesajlar ve çevrilemeyen mesajlar kaybolmaz, sohbet
  kutusuna konur; Enter ile olduğu gibi gönderebilirsiniz. Eklenti köprüyü bir dakika sonra yeniden
  dener.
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
  (`CF_API_TOKEN` gizli değeri ve TOC'taki `X-Curse-Project-ID` gerekir). Proje sayfasının metni
  `docs/curseforge.md` dosyasındadır.
- Eklentiyi değiştirdikten sonra klasörü oyunun `Interface/AddOns` klasörüne kopyalayıp `/reload`
  yazın; yeni dosya eklendiyse oyunu yeniden başlatın.

## Teşekkür

Sohbeti piksellerle oyunun dışına taşıma fikri [BianLingo](https://github.com/erensm1th/BianLingo)
projesinden esinlenmiştir. TranslateForever'ın kodu bağımsız olarak yazılmıştır.

## Destek

TranslateForever ücretsizdir. İşinize yaradıysa geliştirmeye
[Buy Me a Coffee](https://buymeacoffee.com/plusworks) üzerinden destek olabilirsiniz.

## Lisans

[MIT](LICENSE) © 2026 PlusWorks Studio

World of Warcraft ve Blizzard Entertainment, sahiplerinin ticari markalarıdır.
