# Sources, Attributions, and License Audit

All files in `data/quests/` were compiled with strict per-field license filtering so that only
**MIT / permissive-attribution** community works and **official Blizzard Entertainment game text**
are included. Every included MIT upstream license text is preserved verbatim in `LICENSES/`.

## 1. Included Sources

| Source | Repository / URL | License | What Is Used | Verbatim License Copy |
|---|---|---|---|---|
| **TranslateForever (PlusWorks Studio)** | <https://github.com/aktalaybilisim/TranslateForever> | **MIT License** (Copyright © 2026 PlusWorks Studio) | Original Turkish (`tr-TR`) quest translations for 1,122 quests (`locales/tr-TR/translateforever.json`: 1,049 descriptions, 72 titles, 40 rewards, 1 progress). | [`../../../LICENSE`](../../../LICENSE) |
| **AllTheThings** | <https://github.com/ATTWoWAddon/AllTheThings> | **MIT License** (Copyright © 2026 AllTheThings WoW Addon) | WoW Forever (`db/Camelot`), `db/VanillaSOD`, and `db/Vanilla` quest faction (`alliance` / `horde` / `both`), category, level, races, classes, prerequisites, and repeatable flags. | [`LICENSES/AllTheThings-MIT.txt`](LICENSES/AllTheThings-MIT.txt) |
| **Forever Rosetta Stone** | <https://github.com/rphlmr/forever-rosetta-stone> | **MIT License** (Copyright © 2026 Raphaël / rphlmr) + explicit permissive database grant in `README.md` (*"You may use, adapt, and redistribute my own database contributions for any purpose, provided you credit Raphaël (rphlmr), Forever Rosetta Stone, and the original data sources you use."*) | Strictly filtered to Raphaël's own `ForeverRosettaStoneAI` (`origin == "ai"`) translations, plus clean `blizzard` / `Spoken` / `varldenAvKrigskraft` fields. All non-MIT third-party fields bundled upstream were stripped per field. | [`LICENSES/ForeverRosettaStone-MIT.md`](LICENSES/ForeverRosettaStone-MIT.md) |
| **Spoken** | <https://github.com/rusty-key/spoken-wow> | **MIT License** (Copyright © 2026 Rusty Key; excludes Blizzard game text copyright) | In-game quest dialogue (`progress` and `reward` / completion) captures referenced via Forever Rosetta Stone (`source == "Spoken"`). | [`LICENSES/Spoken-MIT.txt`](LICENSES/Spoken-MIT.txt) |
| **WoWTranslator (WoWeuCN)** | <https://github.com/qqytqqyt/WoWTranslator> | **MIT License** (Copyright © 2019 qqytqqyt; *"Data is self-funded and scanned by qqytqqyt. Please note the source for any redistribution."*) | Simplified Chinese (`zh-CN`) WoW Forever quest texts (`WoWChinese/Forever/WoWeuCN_Quests/QuestData_cn.lua`: title, objective, description, progress, reward). | [`LICENSES/WoWTranslator-qqytqqyt-MIT.txt`](LICENSES/WoWTranslator-qqytqqyt-MIT.txt) |
| **Världen av Krigskraft** | <https://www.curseforge.com/wow/addons/varlden-av-krigskraft> | **MIT License** (Ninsew / Pontus; observed MIT declaration retained) | Swedish (`sv-SE`) quest translations (`source == "varldenAvKrigskraft"`). | [`LICENSES/VarldenAvKrigskraft-MIT.json`](LICENSES/VarldenAvKrigskraft-MIT.json) |
| **WOW Forver - Italiano** | <https://github.com/z4mbo/WOW-Forver-Italiano> | **MIT License** (Copyright © 2026 WOW Forver - Italiano contributors) | Italian (`it-IT`) fallback quest fields where missing in Forever Rosetta Stone. | [`LICENSES/WOWForverItaliano-MIT.txt`](LICENSES/WOWForverItaliano-MIT.txt) |
| **DonData (`ATT_Quests.lua` only)** | <https://github.com/WoW-Forever-Addons/dondata> | **MIT License** (derived from AllTheThings MIT; GPL-3.0 files in DonData were **not** used) | Fallback English titles for ATT Camelot quests absent from Forever Rosetta Stone. | [`LICENSES/AllTheThings-MIT.txt`](LICENSES/AllTheThings-MIT.txt) |
| **World of Warcraft Client Data (via Wago.tools)** | <https://wago.tools/db2> (build `1.60.1.71139`) | **© Blizzard Entertainment, Inc.** (official game data, no open license) | `QuestV2`, `AreaTable`, `UiMap`, `ChrRaces`, `ChrClasses`, plus official Blizzard localized quest titles/descriptions (`blizzard` / `wowClient` / `wago` original fields). | — |

### Blizzard Entertainment Notice

World of Warcraft, Warcraft, and all underlying quest texts, NPC dialogues, and game names are
trademarks and copyrights of **Blizzard Entertainment, Inc.** MIT licenses above apply to the
respective community authors' code, compilations, and original translations, and do not relicense
Blizzard Entertainment's intellectual property.

## 2. Explicitly Excluded Sources (Non-MIT)

Every source below was audited and **strictly excluded** (zero fields retained) because its license
is not MIT / MIT-compatible permissive:

| Project / Source | Language / Scope | License | Reason Excluded |
|---|---|---|---|
| **ForeverTR** (Red Lion Labs) | Turkish (`tr-TR`) | CC BY-SA 4.0 | ShareAlike (not MIT); replaced by original MIT translations in `locales/tr-TR/translateforever.json` |
| **zyaga/wow-forever-japanese** | Japanese (`ja-JP`) | GPL-2.0 | Copyleft GPL (not MIT) |
| **DiNaSoR/WoWLang** (`WoWTR`, `WoWPL`, `WoWAR`, `WoWUA`, `WoWJP`, `WoWHU`) | Multi-language | GPL-3.0 | Copyleft GPL (not MIT) |
| **ClassicUA** (`greenya/ClassicUA`) | Ukrainian (`uk-UA`) | GPL-3.0 | Copyleft GPL (not MIT) |
| **Questie / QuestieDB** | Multi-language summaries | All Rights Reserved / GPL-3.0 | Not MIT |
| **DonData GPL files** (`Extra_Quests.lua`, `Quest_Texts.lua`, `Walks.lua`) | WoW Forever (from CMaNGOS / ForeverDB) | GPL-3.0 | Copyleft GPL (not MIT) |
| **VMaNGOS / CMaNGOS / TrinityCore** | Classic DB | GPL-2.0 / GPL-3.0 | Copyleft GPL (not MIT) |
| **Czech Forever** (Marek Lušovský) | Czech (`cs-CZ`) | CC BY-NC 3.0 | NonCommercial (not MIT) |
| **Forever Translated Polish** (Ceridian) | Polish (`pl-PL`) | CC BY-NC-SA 4.0 | NonCommercial ShareAlike (not MIT) |
| **PolishForever** (`JSlomian/PolishForever`) | Polish (`pl-PL`) | CC BY 4.0 | Not MIT |
| **WoWForeverIT / QuestIT** (`polletto/WoWForeverIT`, Drakanast) | Italian (`it-IT`) | Custom NonCommercial translation license | Translations are non-MIT (`LICENSE-traduzioni.txt`) |
| **EG Link** (`JIVESCORP/eg-link-output-wowf`) | Client cache compilation | CC BY 4.0 | Not MIT |
| **wow-completionist-data** (`danielalanbates`) | Quest routing / Warcraft Wiki | CC BY-SA 4.0 / PolyForm Noncommercial | Not MIT |
| **MultiLanguage** (`rubenzantingh/MultiLanguage`) | Multi-language | All Rights Reserved | Not open license |
| **questtranslator-vanilla-turkish**, **WoWita-quests**, **Daribon/QuestTranslator** | TR / IT | No license (All Rights Reserved) | Not licensed |
| **Wowhead**, **Icy Veins**, **WoW Forever GG** | Web databases | Proprietary site terms | Not open license |
| **ForeverRosettaStoneAI (`origin == "community"`)** | Multi-language | Potentially adapted from non-MIT community text | Excluded conservatively |

Each locale's `meta.json` records exact counts of both `includedSources` and `excludedNonMitSources`
for full reproducibility and verification.
