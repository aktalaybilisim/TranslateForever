# World of Warcraft: Forever — Çevrimdışı Görev Veritabanı (Offline Quest Data)

World of Warcraft: Forever (istemci sürümü **`1.60.1.71309`**) için hazırlanmış çevrimdışı Horde / Alliance görev veritabanı ve MIT / izinli açık lisans filtresinden geçirilmiş çok dilli çeviri klasörleri.

*Offline quest dataset for World of Warcraft: Forever (client build `1.60.1.71309`), split by faction (`alliance`, `horde`, `both`, `unknown`) and organized into per-language folders under strict MIT / permissive + official Blizzard provenance filtering.*

## Özet

- **Toplam oynanabilir görev:** `6.898` (test, kullanılmayan, yer tutucu ve uygulanmamış 220 görev çıkarılmıştır)
- **Faction dağılımı** (AllTheThings MIT `Camelot` + `VanillaSOD` + `Vanilla` ve Blizzard `AreaTable.FactionGroupMask`):
  - **Alliance:** `2.147` görev (`factions/alliance.json`)
  - **Horde:** `1.844` görev (`factions/horde.json`)
  - **Both (Ortak / Tarafsız):** `2.317` görev (`factions/both.json`)
  - **Unknown (Yeni Forever / tartışmalı bölge, henüz ATT etiketsiz):** `590` görev (`factions/unknown.json`)
- **Hazır dil klasörleri (`locales/`):** `21` dil (her alan kaynak bazında denetlenmiş; GPL, CC BY-NC, CC BY-SA, All Rights Reserved ve ticari/özel site kaynakları tamamen dışlanmıştır).

## Klasör Yapısı

```text
data/quests/
├── README.md                   Bu belge
├── SOURCES_AND_LICENSES.md     Dahil edilen MIT/Blizzard kaynakları ve dışlanan lisanslar
├── LICENSES/                   Dahil edilen tüm MIT kaynaklarının özgün lisans dosyaları
├── manifest.json               Genel sürüm, faction ve dil kapsam istatistikleri
├── index.json                  Tüm 6.898 görevin ana dizini (faction, bölge, seviye, ırk, sınıf, ön koşul)
├── factions/                   İngilizce (en-US) ana görev metinleri + üstveri, faction bazlı:
│   ├── alliance.json           2.147 Alliance görevi
│   ├── horde.json              1.844 Horde görevi
│   ├── both.json               2.317 ortak/tarafsız görev
│   └── unknown.json              590 henüz faction etiketi atanmamış yeni Forever görevi
└── locales/                    Dil klasörleri (BCP-47):
    ├── en-US/                  İngilizce kaynak metinler (quests.json, meta.json)
    ├── tr-TR/                  Türkçe (%100 tamamlandı: quests.json, translateforever.json, meta.json, todo.json)
    ├── zh-CN/                  Basitleştirilmiş Çince (MIT WoWTranslator + Blizzard + Spoken)
    ├── it-IT/                  İtalyanca (ForeverRosettaStoneAI + MIT z4mbo + Blizzard + Spoken)
    ├── sv-SE/                  İsveççe (MIT Världen av Krigskraft + ForeverRosettaStoneAI)
    ├── da-DK/, hr-HR/, lt-LT/, ro-RO/, th-TH/, pl-PL/, cs-CZ/, uk-UA/
    └── de-DE/, es-ES/, es-MX/, fr-FR/, ko-KR/, pt-BR/, ru-RU/, zh-TW/
```

## Alan Şeması (JSON)

Her görev kaydı, `addon/TranslateForever/Quest.lua` eklentisinin kullandığı 5 metin rolüyle birebir uyumludur:

| Alan | Oyun Penceresi Karşılığı (`Quest.lua`) | Açıklama |
|---|---|---|
| `title` | `title` (`GetTitleText`) | Görev başlığı |
| `objective` | `objective` (`GetObjectiveText`) | Kısa görev hedefi özeti |
| `description` | `description` (`GetQuestText`) | Görev hikâye / açıklama metni |
| `progress` | `progress` (`GetProgressText`) | Görev devam ederken NPC'nin söylediği metin |
| `reward` | `reward` (`GetRewardText`) | Görev teslim edilirken NPC'nin söylediği metin |
| `faction` | — | `"alliance"`, `"horde"`, `"both"` veya `"unknown"` |
| `zone` | — | Bölge adı (`AreaTable` / `UiMap` `1.60.1.71309`) |
| `sources` | — | Her alanın hangi temiz kaynaktan alındığını gösterir |

> **Önemli not (`en-US` `objective` alanı hakkında):** Blizzard'ın resmî web API'si ve DB2 tabloları görevlerin kısa `objective` (hedef özeti) cümlesini dışarı vermez; kamuya açık İngilizce `objective` dökümleri ise QuestieDB (All Rights Reserved / GPLv3), CMaNGOS/ForeverDB (GPLv3) veya Warcraft Wiki (CC BY-SA 4.0) lisanslıdır. MIT lisans filtresi katı uygulandığı için bu kaynaklar `en-US` içine **bilinçli olarak alınmamıştır** (`en-US`'te `title`, `description`, `progress`, `reward` tamdır; `objective` alanı ileride doğrudan oyun istemcisinin kendi `questcache.wdb` dosyasından veya kullanıcı tercihine göre ayrı bir referans kaynaktan tamamlanabilir). Buna karşın `tr-TR`, `zh-CN`, `it-IT`, `sv-SE`, `da-DK`, `hr-HR`, `lt-LT`, `pl-PL`, `ro-RO`, `th-TH` gibi MIT/izinli dil klasörlerinde `objective` çevirileri hazır olarak (~5.500–5.988 görev) bulunmaktadır.

## Dil Kapsam Tablosu

| Dil Klasörü | Dil | Lisans Grubu | Görev | `title` | `objective` | `description` | `progress` | `reward` |
|---|---|---|---:|---:|---:|---:|---:|---:|
| `en-US` | English (US) | Blizzard resmî + MIT | 6.883 | 6.879 | 11 | 6.631 | 3.587 | 4.627 |
| `tr-TR` | Türkçe | %100 MIT/izinli (`ForeverRosettaStoneAI` + `TranslateForever` MIT) | 6.886 | 6.886 | 5.879 | 6.644 | 3.587 | 4.628 |
| `zh-CN` | Çince (Basitleştirilmiş) | MIT (`WoWTranslator`) + Blizzard + MIT | 6.886 | 6.886 | 5.892 | 6.662 | 4.346 | 5.257 |
| `sv-SE` | İsveççe | MIT (`Världen av Krigskraft`) + MIT/izinli | 6.855 | 6.855 | 5.988 | 6.644 | 3.586 | 4.588 |
| `it-IT` | İtalyanca | MIT/izinli + MIT (`z4mbo`) + Blizzard | 6.855 | 6.837 | 5.945 | 6.644 | 3.587 | 4.613 |
| `da-DK` | Danca | MIT/izinli (`ForeverRosettaStoneAI`) | 6.855 | 6.855 | 5.988 | 6.644 | 3.586 | 4.588 |
| `hr-HR` | Hırvatça | MIT/izinli (`ForeverRosettaStoneAI`) | 6.855 | 6.855 | 5.988 | 6.644 | 3.586 | 4.588 |
| `lt-LT` | Litvanca | MIT/izinli (`ForeverRosettaStoneAI`) | 6.854 | 6.854 | 5.983 | 6.621 | 3.587 | 4.629 |
| `ro-RO` | Rumence | MIT/izinli (`ForeverRosettaStoneAI`) | 6.853 | 6.853 | 5.983 | 6.623 | 3.587 | 4.629 |
| `th-TH` | Tayca | MIT/izinli (`ForeverRosettaStoneAI`) | 6.853 | 6.853 | 5.983 | 6.623 | 3.587 | 4.629 |
| `pl-PL` | Lehçe | MIT/izinli (CC-BY-NC-SA ve CC-BY hariç) | 6.845 | 6.134 | 5.526 | 6.374 | 3.586 | 4.588 |
| `cs-CZ` | Çekçe (kısmi) | MIT/izinli (CC-BY-NC hariç) | 6.248 | 728 | 1.089 | 3.907 | 3.586 | 4.588 |
| `uk-UA` | Ukraynaca (kısmi) | MIT/izinli (GPL-3.0 hariç) | 6.406 | 1.385 | 1.478 | 3.894 | 3.586 | 4.588 |
| `de-DE` | Almanca | Blizzard metni (Spoken üzerinden olanlar dâhil) + izinli | 6.855 | 6.855 | 12 | 6.633 | 3.587 | 4.626 |
| `es-ES` | İspanyolca (ES) | Blizzard metni (Spoken üzerinden olanlar dâhil) + izinli | 6.855 | 6.852 | 14 | 6.634 | 3.587 | 4.622 |
| `es-MX` | İspanyolca (MX) | Blizzard metni (Spoken üzerinden olanlar dâhil) + izinli | 6.855 | 6.838 | 16 | 6.634 | 3.587 | 4.620 |
| `fr-FR` | Fransızca | Blizzard metni (Spoken üzerinden olanlar dâhil) + izinli | 6.855 | 6.852 | 213 | 6.633 | 3.587 | 4.625 |
| `ko-KR` | Korece | Blizzard metni (Spoken üzerinden olanlar dâhil) + izinli | 6.855 | 6.855 | 14 | 6.639 | 3.587 | 4.599 |
| `pt-BR` | Portekizce (BR) | Blizzard metni (Spoken üzerinden olanlar dâhil) + izinli | 6.855 | 6.838 | 18 | 6.634 | 3.587 | 4.616 |
| `ru-RU` | Rusça | Blizzard metni (Spoken üzerinden olanlar dâhil) + izinli | 6.855 | 6.855 | 16 | 6.634 | 3.587 | 4.614 |
| `zh-TW` | Çince (Geleneksel) | Blizzard metni (Spoken üzerinden olanlar dâhil) + izinli | 6.855 | 6.854 | 17 | 6.634 | 3.587 | 4.596 |

## Türkçe (`tr-TR`) Durumu — %100 Tamamlandı (MIT)

`locales/tr-TR/` içinde **6.886 görev** eksiksizdir (`6.886` başlık, `5.879` hedef, `6.644` açıklama, `3.587` ilerleme, `4.628` teslim metni; `en-US`'e göre eksik görev sayısı: **0**).

- Lisans nedeniyle dışlanan CC BY-SA 4.0 kayıtları dâhil eksik kalan **1.122 görevin** (`1.049` açıklama, `72` başlık, `40` teslim metni, `1` ilerleme) tamamı PlusWorks Studio tarafından MIT lisansıyla çevrilmiş ve ayrı bir katman olarak **`locales/tr-TR/translateforever.json`** dosyasında saklanmıştır.
- `tools/build_quest_data.py` yeniden çalıştırıldığında `translateforever.json` katmanını otomatik koruyup yeniden uygular.

## Çeviri Yöntemi ve Kaynak İzlenebilirliği (Provenance)

Üçüncü parti telif veya lisans ihtilafı doğmaması için tüm veri seti **alan bazında beyaz liste (allowlist)** ve **sıfırdan bağımsız çeviri** ilkeleriyle oluşturulmuştur:

1. **Otomatik lisans filtresi (`tools/build_quest_data.py`):**
   - Her görevin her alanı (`title`, `objective`, `description`, `progress`, `reward`) kaynak ve köken (`source`, `origin`) etiketine göre tek tek denetlenir.
   - GPL (`WoWLang`, `ClassicUA`, `wow-forever-japanese`, `CMaNGOS`/`VMaNGOS`/`DonData` GPL dosyaları), CC BY-SA 4.0 (`ForeverTR`), CC BY-NC (`Czech Forever`, `Forever Translated Polish`), ticari-olmayan özel lisans (`QuestIT`/`WoWForeverIT`), All Rights Reserved (`QuestieDB`, `MultiLanguage`) ve ticari web siteleri (`Wowhead`, `Icy Veins`) **otomatik olarak reddedilir**.
   - Reddedilen alan sayıları her dilin `meta.json` dosyasındaki `excludedNonMitSources` bölümünde şeffaf biçimde raporlanır.
   - **Spoken hakkında not:** `Spoken` etiketli ilerleme ve teslim metinleri MIT lisanslı içerik değil, Blizzard'ın oyun metnidir. Spoken'ın MIT lisansı yalnızca kendi kodunu kapsar; projenin kendi beyanına göre bu metinler bir vmangos veritabanından çıkarılmıştır (az sayıda Forever görevi EG Link çıktısından, bir bölümü oyuncu katkılarından). VMaNGOS ve EG Link'ten doğrudan hiçbir dosya alınmaz, ama Spoken üzerinden gelen metnin onlardan bağımsız olduğu iddia edilmez. Ayrıntı: [SOURCES_AND_LICENSES.md](SOURCES_AND_LICENSES.md).
2. **1.122 Türkçe görevin sıfırdan çevirisi (`locales/tr-TR/translateforever.json` — MIT):**
   - Lisans nedeniyle dışlanan `ForeverTR` (CC BY-SA 4.0) kayıtları dâhil eksik kalan **1.122 görev** (`1.049` açıklama, `72` başlık, `40` teslim, `1` ilerleme) başka hiçbir Türkçe çeviri metni referans alınmadan, doğrudan özgün İngilizce (`en-US`) görev metinlerinden sıfırdan çevrilmiştir.
   - Çeviriler bölge ve faction bütünlüğü korunarak 31 partide yapay zekâ destekli RPG çeviri akışıyla üretilmiş; her kayıtta `{name}`, `{class}`, `{race}`, `$N`, `$n`, `$C`, `$c`, `$R`, `$r` yer tutucu eşitliği, paragraf kırılımı (`\n\n`) sayısı ve boş/çevrilmemiş alan kontrolü otomatik olarak doğrulanmıştır (`0` hata).
   - Bu çeviriler PlusWorks Studio'nun özgün **MIT lisanslı** katkısı olarak ayrı [locales/tr-TR/translateforever.json](locales/tr-TR/translateforever.json) dosyasında tutulur ve `quests.json` içinde alan bazında `"sources": { "...": "TranslateForever" }` etiketiyle izlenir.
3. **Diğer MIT / izinli alanlar:**
   - Geriye kalan Türkçe alanlar Raphaël (`rphlmr`) / Forever Rosetta Stone'un açık izinle dağıttığı `ForeverRosettaStoneAI` (`origin: "ai"`) çevirileridir; her görevdeki `"sources"` nesnesi hangi alanın `TranslateForever`, hangisinin `ForeverRosettaStoneAI` olduğunu tek tek gösterir.
   - Tüm MIT kaynaklarının özgün lisans dosyaları `LICENSES/` klasöründe, eksiksiz kaynak tablosu [SOURCES_AND_LICENSES.md](SOURCES_AND_LICENSES.md) dosyasındadır.

## Yeniden Oluşturma / Güncelleme

```powershell
python tools\build_quest_data.py --cache-dir <önbellek-klasörü>
```

Script tüm MIT ve Wago.tools (`1.60.1.71309`) kaynaklarını indirir/okur, lisans filtresini alan bazında uygular ve `data/quests/` klasörünü sıfırdan üretir.

## Oyundan Toplanan Metinler (`captures/en-US.json`)

İlerleme ve teslim metinleri istemcinin önbelleğinde tutulmaz; yalnızca NPC ile konuşulurken gelir. Eklenti, görev çevirisi açıkken çevrimdışı paketin bilmediği metinleri gördüğü anda `TranslateForeverDB.questTexts` altına yazar (karakter adı `$N` ile değiştirilir; kayıt bilgisayarda kalır, hiçbir yere gönderilmez).

```powershell
python tools\import_quest_captures.py --wow "<oyun klasörü>\_forever_"
```

Araç bu kaydı `captures/en-US.json` dosyasına ekler; `build_quest_data.py` dosyayı `clientCapture` kaynağıyla (oyunun özgün İngilizce metni) yalnızca boş alanları doldurmak için kullanır ve yeniden oluşturmada korur. Metinde yakalayan karakterin sınıf ya da ırk adı geçiyorsa alana `"review"` notu düşülür ve derleme o alanı atlar: metin oyuncuya sesleniyorsa sözcüğü `$C` / `$R` ile değiştirip notu silin, seslenmiyorsa yalnızca notu silin. Eklenen İngilizce metinler Türkçe için `locales/tr-TR/todo.json` listesine düşer.
