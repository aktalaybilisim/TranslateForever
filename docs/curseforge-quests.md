<!--
CurseForge'da her görev paketi için ayrı bir proje açılır. Her proje için:
  - Name:        aşağıdaki tablodaki ad
  - Summary:     tablodaki özet (kısa bir cümle)
  - Description: "Description" başlığının altındaki metin; {LANG}, {NATIVE}, {COUNT}, {PERCENT} ve
                 {NOTE} yerine tablodaki değerler yazılır (editörü Markdown kipine alıp yapıştırın)
  - Logo:        tablodaki dosya (docs/logo/make_pack_logos.py üretir)
  - Category:    Chat & Communication (ek olarak: Quests & Leveling)
  - License:     MIT
  - Source:      https://github.com/aktalaybilisim/TranslateForever
  - Relations:   TranslateForever (1844802) -> Required Dependency
Proje açılınca numarası addon/TranslateForever_Quests_<dil>/TranslateForever_Quests_<dil>.toc içine
"## X-Curse-Project-ID: <numara>" satırı olarak eklenir (tools/build_quest_packs.py bu satırı korur);
sonraki sürümlerde GitHub iş akışı paketi oraya kendisi yükler.
CurseForge'un önizlemesi tek satır sonlarını da satır sonu sayar; her paragraf tek satırdır.
-->

# Projects

| Folder | Name | Logo | Summary | {LANG} | {NATIVE} | {COUNT} | {PERCENT} | {NOTE} |
|---|---|---|---|---|---|---|---|---|
| TranslateForever_Quests_trTR | TranslateQuest Forever TR | docs/logo/quests/translatequest-forever-tr.png | Offline Turkish quest translations for TranslateForever: 6,886 WoW Forever quests, right in the quest window. | Turkish | Türkçe | 6,886 | 99.8 | Every text the quest has in English is included. 1,122 of the quests were translated by PlusWorks Studio directly from the English text. |
| TranslateForever_Quests_daDK | TranslateQuest Forever DA | docs/logo/quests/translatequest-forever-da.png | Offline Danish quest translations for TranslateForever: 6,855 WoW Forever quests, right in the quest window. | Danish | Dansk | 6,855 | 99.4 | |
| TranslateForever_Quests_svSE | TranslateQuest Forever SV | docs/logo/quests/translatequest-forever-sv.png | Offline Swedish quest translations for TranslateForever: 6,855 WoW Forever quests, right in the quest window. | Swedish | Svenska | 6,855 | 99.4 | Swedish texts also come from Världen av Krigskraft (Ninsew, MIT). |
| TranslateForever_Quests_hrHR | TranslateQuest Forever HR | docs/logo/quests/translatequest-forever-hr.png | Offline Croatian quest translations for TranslateForever: 6,855 WoW Forever quests, right in the quest window. | Croatian | Hrvatski | 6,855 | 99.4 | |
| TranslateForever_Quests_plPL | TranslateQuest Forever PL | docs/logo/quests/translatequest-forever-pl.png | Offline Polish quest translations for TranslateForever: 6,845 WoW Forever quests, right in the quest window. | Polish | Polski | 6,845 | 99.2 | About 1 in 10 quest titles is missing; those quests are translated by the TranslateForever desktop program. |
| TranslateForever_Quests_roRO | TranslateQuest Forever RO | docs/logo/quests/translatequest-forever-ro.png | Offline Romanian quest translations for TranslateForever: 6,853 WoW Forever quests, right in the quest window. | Romanian | Română | 6,853 | 99.3 | |

# Description

**TranslateQuest Forever** ({NATIVE}) is a free add-on for **[TranslateForever](https://www.curseforge.com/wow/addons/translateforever)**. It translates World of Warcraft Forever quests into **{LANG}** without the desktop program and without the internet: {COUNT} of 6,898 quests ({PERCENT}%). {NOTE}

**How to use:** install this pack (the CurseForge app installs TranslateForever with it). If it is the only quest pack you installed, quests are translated into {LANG}; no other setting is needed. (If you use the TranslateForever desktop program, its "My language" setting decides.) Open a quest: the quest title, text and objective are written in {LANG} right in the quest window, on the parchment, without a click. The blue language button next to the quest window's close button goes back to the original text and turns automatic translation off; click it again to turn it on. The same option is on the TranslateForever settings page as "Translate quests automatically".

- **Pages:** accepting a quest, its progress text and turning it in, in the NPC quest window and in the quest details on the world map.
- **Your character:** names, classes, races and gendered words are filled in for your character.
- **Light:** the pack loads only when your language is {LANG} and you open a quest. It costs nothing otherwise.
- **Games:** made for WoW Forever (1.60) quests; it also loads on Classic Era (1.15). It is not used on Retail.
- **Quests not in the pack** are translated by the TranslateForever desktop program (Windows), if it is running.

**Where the texts come from:** AI translations shared under the MIT license by [Forever Rosetta Stone](https://github.com/rphlmr/forever-rosetta-stone) (Raphaël / rphlmr). No text was taken from projects with other licenses. The license texts are in the pack's `LICENSES` folder; the full source list is on [GitHub](https://github.com/aktalaybilisim/TranslateForever/blob/main/data/quests/SOURCES_AND_LICENSES.md).

---

TranslateForever is an independent fan project by **PlusWorks Studio**, not affiliated with or endorsed by Blizzard Entertainment. World of Warcraft quest texts and names belong to Blizzard Entertainment. The pack is licensed under MIT; the TranslateForever name and logo are not covered by that license.
