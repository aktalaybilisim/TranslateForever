# Sources, Attributions, and License Audit

All files in `data/quests/` were compiled with strict per-field license filtering so that only
**MIT / permissive-attribution** community works and **Blizzard Entertainment game text**
are included. Every included MIT upstream license text is preserved verbatim in `LICENSES/`.
Blizzard's game text is not under any open license, whichever project it was obtained through
(see the notice and the note on Spoken below).

## 1. Included Sources

| Source | Repository / URL | License | What Is Used | Verbatim License Copy |
|---|---|---|---|---|
| **TranslateForever (PlusWorks Studio)** | <https://github.com/aktalaybilisim/TranslateForever> | **MIT License** (Copyright © 2026 PlusWorks Studio) | Original Turkish (`tr-TR`) quest translations for 1,122 quests (`locales/tr-TR/translateforever.json`: 1,049 descriptions, 72 titles, 40 rewards, 1 progress). | [`../../../LICENSE`](../../../LICENSE) |
| **AllTheThings** | <https://github.com/ATTWoWAddon/AllTheThings> | **MIT License** (Copyright © 2026 AllTheThings WoW Addon) | WoW Forever (`db/Camelot`), `db/VanillaSOD`, and `db/Vanilla` quest faction (`alliance` / `horde` / `both`), category, level, races, classes, prerequisites, and repeatable flags. | [`LICENSES/AllTheThings-MIT.txt`](LICENSES/AllTheThings-MIT.txt) |
| **Forever Rosetta Stone** | <https://github.com/rphlmr/forever-rosetta-stone> | **MIT License** (Copyright © 2026 Raphaël / rphlmr) + explicit permissive database grant in `README.md` (*"You may use, adapt, and redistribute my own database contributions for any purpose, provided you credit Raphaël (rphlmr), Forever Rosetta Stone, and the original data sources you use."*) | Strictly filtered to Raphaël's own `ForeverRosettaStoneAI` (`origin == "ai"`) translations, plus clean `blizzard` / `Spoken` / `varldenAvKrigskraft` fields. All non-MIT third-party fields bundled upstream were stripped per field. | [`LICENSES/ForeverRosettaStone-MIT.md`](LICENSES/ForeverRosettaStone-MIT.md) |
| **Spoken** (quest dialogue corpus) | <https://github.com/rusty-key/spoken-wow> | **Game text: © Blizzard Entertainment, Inc. — not MIT.** Spoken's MIT License (Copyright © 2026 Rusty Key) covers its code only; its `THIRD_PARTY.md` states the grant does not reach the game text. | Blizzard's English quest dialogue (`progress` and `reward` / completion), taken as referenced via Forever Rosetta Stone (`source == "Spoken"`). This is every `progress` and `reward` text in `en-US`; see the note below for where Spoken obtained it. | [`LICENSES/Spoken-MIT.txt`](LICENSES/Spoken-MIT.txt) (code license and its own scope note) |
| **WoWTranslator (WoWeuCN)** | <https://github.com/qqytqqyt/WoWTranslator> | **MIT License** (Copyright © 2019 qqytqqyt; *"Data is self-funded and scanned by qqytqqyt. Please note the source for any redistribution."*) | Simplified Chinese (`zh-CN`) WoW Forever quest texts (`WoWChinese/Forever/WoWeuCN_Quests/QuestData_cn.lua`: title, objective, description, progress, reward). | [`LICENSES/WoWTranslator-qqytqqyt-MIT.txt`](LICENSES/WoWTranslator-qqytqqyt-MIT.txt) |
| **Världen av Krigskraft** | <https://www.curseforge.com/wow/addons/varlden-av-krigskraft> | **MIT License** (Ninsew / Pontus; observed MIT declaration retained) | Swedish (`sv-SE`) quest translations (`source == "varldenAvKrigskraft"`). | [`LICENSES/VarldenAvKrigskraft-MIT.json`](LICENSES/VarldenAvKrigskraft-MIT.json) |
| **WOW Forver - Italiano** | <https://github.com/z4mbo/WOW-Forver-Italiano> | **MIT License** (Copyright © 2026 WOW Forver - Italiano contributors) | Italian (`it-IT`) fallback quest fields where missing in Forever Rosetta Stone. | [`LICENSES/WOWForverItaliano-MIT.txt`](LICENSES/WOWForverItaliano-MIT.txt) |
| **DonData (`ATT_Quests.lua` only)** | <https://github.com/WoW-Forever-Addons/dondata> | **MIT License** (derived from AllTheThings MIT; GPL-3.0 files in DonData were **not** used) | Fallback English titles for ATT Camelot quests absent from Forever Rosetta Stone. | [`LICENSES/AllTheThings-MIT.txt`](LICENSES/AllTheThings-MIT.txt) |
| **World of Warcraft Client Data (via Wago.tools)** | <https://wago.tools/db2> (build `1.60.1.71309`) | **© Blizzard Entertainment, Inc.** (official game data, no open license) | `QuestV2`, `AreaTable`, `UiMap`, `ChrRaces`, `ChrClasses`, plus official Blizzard localized quest titles/descriptions (`blizzard` / `wowClient` / `wago` original fields). | — |

### Blizzard Entertainment Notice

World of Warcraft, Warcraft, and all underlying quest texts, NPC dialogues, and game names are
trademarks and copyrights of **Blizzard Entertainment, Inc.** MIT licenses above apply to the
respective community authors' code, compilations, and original translations, and do not relicense
Blizzard Entertainment's intellectual property.

### Note on Spoken's Quest Dialogue Text

The `progress` and `reward` texts labelled `Spoken` are Blizzard's game text, not MIT-licensed
content, and earlier versions of this document described them inaccurately as MIT "in-game captures".
According to Spoken's own `THIRD_PARTY.md` (read at commit `0b92cdf`, 2026-12-09):

- the quest text is © Blizzard Entertainment and "the MIT grant does not reach it";
- it is extracted from a [vmangos](https://github.com/vmangos/core) world database, which Spoken
  describes as a community reconstruction of that content;
- text submitted by players through Spoken's contribution addon is game text on the same footing;
- the text of a few WoW Forever quests comes from EG Link output (CC BY 4.0).

This dataset therefore treats these fields like the other Blizzard game text it contains (titles and
descriptions): included as the original text the translations are made from, with no license granted
over it. It does not take any file directly from VMaNGOS or EG Link (section 2), but it does not claim
that text obtained through Spoken is independent of them. Text recorded by the TranslateForever addon
from the game client itself is kept separately (`captures/en-US.json`, source `clientCapture`).

## 2. Explicitly Excluded Sources (Non-MIT)

Every source below was audited and **excluded**: no file or field is taken from it directly, because
its license is not MIT / MIT-compatible permissive. Two of them (VMaNGOS, EG Link) are nevertheless an
upstream of Blizzard game text that reaches this dataset through Spoken; see the note in section 1.

| Project / Source | Language / Scope | License | Reason Excluded |
|---|---|---|---|
| **ForeverTR** (Red Lion Labs) | Turkish (`tr-TR`) | CC BY-SA 4.0 | ShareAlike (not MIT); replaced by original MIT translations in `locales/tr-TR/translateforever.json` |
| **zyaga/wow-forever-japanese** | Japanese (`ja-JP`) | GPL-2.0 | Copyleft GPL (not MIT) |
| **DiNaSoR/WoWLang** (`WoWTR`, `WoWPL`, `WoWAR`, `WoWUA`, `WoWJP`, `WoWHU`) | Multi-language | GPL-3.0 | Copyleft GPL (not MIT) |
| **ClassicUA** (`greenya/ClassicUA`) | Ukrainian (`uk-UA`) | GPL-3.0 | Copyleft GPL (not MIT) |
| **Questie / QuestieDB** | Multi-language summaries | All Rights Reserved / GPL-3.0 | Not MIT |
| **DonData GPL files** (`Extra_Quests.lua`, `Quest_Texts.lua`, `Walks.lua`) | WoW Forever (from CMaNGOS / ForeverDB) | GPL-3.0 | Copyleft GPL (not MIT) |
| **VMaNGOS / CMaNGOS / TrinityCore** | Classic DB | GPL-2.0 / GPL-3.0 | Copyleft GPL (not MIT); not used directly. Spoken's quest corpus is extracted from a vmangos database (note in section 1). |
| **Czech Forever** (Marek Lušovský) | Czech (`cs-CZ`) | CC BY-NC 3.0 | NonCommercial (not MIT) |
| **Forever Translated Polish** (Ceridian) | Polish (`pl-PL`) | CC BY-NC-SA 4.0 | NonCommercial ShareAlike (not MIT) |
| **PolishForever** (`JSlomian/PolishForever`) | Polish (`pl-PL`) | CC BY 4.0 | Not MIT |
| **WoWForeverIT / QuestIT** (`polletto/WoWForeverIT`, Drakanast) | Italian (`it-IT`) | Custom NonCommercial translation license | Translations are non-MIT (`LICENSE-traduzioni.txt`) |
| **EG Link** (`JIVESCORP/eg-link-output-wowf`) | Client cache compilation | CC BY 4.0 | Not MIT; not used directly. A few Forever quest texts in Spoken's corpus come from it (note in section 1). |
| **wow-completionist-data** (`danielalanbates`) | Quest routing / Warcraft Wiki | CC BY-SA 4.0 / PolyForm Noncommercial | Not MIT |
| **MultiLanguage** (`rubenzantingh/MultiLanguage`) | Multi-language | All Rights Reserved | Not open license |
| **questtranslator-vanilla-turkish**, **WoWita-quests**, **Daribon/QuestTranslator** | TR / IT | No license (All Rights Reserved) | Not licensed |
| **Wowhead**, **Icy Veins**, **WoW Forever GG** | Web databases | Proprietary site terms | Not open license |
| **ForeverRosettaStoneAI (`origin == "community"`)** | Multi-language | Potentially adapted from non-MIT community text | Excluded conservatively |

Each locale's `meta.json` records exact counts of both `includedSources` and `excludedNonMitSources`
for full reproducibility and verification.
