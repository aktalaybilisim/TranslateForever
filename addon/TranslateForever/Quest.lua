-- TranslateForever görev çevirisi: görev penceresine (NPC ile konuşurken) ve görev günlüğüne kendi dilimin
-- etiketiyle ([TR], [DE]...) küçük bir düğme koyar. Tıklayınca görevin başlığı, metni ve hedefi masaüstü
-- köprüsüne gönderilir; çeviri görev penceresindeki yazıların yerine yazılır (parşömen ve başlık yazı
-- tipi korunur). Yeniden tıklayınca özgün metin geri gelir.
--
-- Görev kütüphanesi: çeviriler görev numarasıyla TranslateForeverDB.quests içinde saklanır (hesap
-- geneli). Başka bir karakterle aynı görev açılınca çeviri köprüye sorulmadan, çevrimdışı gelir.
--
-- Oyunlar arasındaki farklar:
--   Görev penceresi (QuestFrame): üç oyunda da var; açık sayfa QUEST_DETAIL / QUEST_PROGRESS /
--     QUEST_COMPLETE / QUEST_GREETING olaylarından bilinir. Metin yazıları QuestInfo* (ayrıntı ve
--     ödül), QuestProgress* (ilerleme) ve GreetingText (karşılama).
--   Görev günlüğü: Classic Era'da QuestLogFrame (QuestLogQuest* yazıları); WoW Forever ve Retail'de
--     dünya haritasındaki QuestMapFrame.DetailsFrame (QuestInfo* yazıları).
--   Başka eklentilerin kendi görev sayfaları (Navigator Forever): dosyanın sonundaki TranslateForeverAPI.

local TF = _G.TranslateForever
local T = TF.T
local ui = TF.ui

local PANEL_WIDTH, PANEL_HEIGHT = 340, 420
local TEXT_SIZE = 14
local BLUE = { 0.37, 0.71, 0.84 }
local GOLD, WHITE, GREY = { 1, 0.82, 0 }, { 1, 1, 1 }, { 0.7, 0.7, 0.7 }
local CACHE_LIMIT = 60

-- Çeviri oyunun kendi görev yazı tipleriyle (metin: Friz Quadrata, başlık: Morpheus) yazılır. Bu yazı
-- tiplerinde yalnızca Batı Avrupa harfleri var: Türkçenin ş, ğ, ı, İ harfleri görünüşü en yakın harfle
-- (s, g, i, I) yazılır. Harfleri böyle yazılamayacak kadar çok eksik olan diller (Lehçe, Çekçe...) açık
-- lisanslı yazı tipleriyle yazılır (SIL Open Font License, Fonts/OFL.txt): metin Alegreya, başlık
-- Metamorphous (oyunun gotik başlıklarına yakın).
local BODY_FONT = "Interface\\AddOns\\TranslateForever\\Fonts\\Alegreya.ttf"
local TITLE_FONT = "Interface\\AddOns\\TranslateForever\\Fonts\\Metamorphous-Regular.ttf"
local BODY_GROW = 1              -- Alegreya aynı boyda Friz'den küçük görünür
-- Yazı tiplerinin harflerini içerdiği diller (kendi dilim). Diğerlerinde oyunun yazı tipi bırakılır:
-- onun alfabe yedekleri (Kiril, Çince...) yazı tipi değiştirilince kaybolur.
local NO_BODY = { ar = true, fa = true, he = true, hi = true, th = true, zh = true, ja = true, ko = true }
local TITLE_LANGS = { tr = true, en = true, de = true, fr = true, es = true, pt = true, it = true, pl = true,
                      nl = true, sv = true, da = true, no = true, fi = true, cs = true, hu = true, hr = true,
                      id = true, ro = true }
-- Başlık yazı tipinde olmayan ama görünüşü neredeyse aynı harfle yazılabilen harfler.
local TITLE_LETTERS = { ro = { ["ț"] = "ţ", ["Ț"] = "Ţ" } }
-- Oyunun yazı tipi kalan diller: bütün harfleri oyunun yazı tipinde olanlar (boş tablo) ve eksik harfleri
-- en yakın harfle yazılanlar.
local GAME_FONT_LETTERS = {
    tr = { ["ş"] = "s", ["Ş"] = "S", ["ğ"] = "g", ["Ğ"] = "G", ["ı"] = "i", ["İ"] = "I" },
    en = {}, de = {}, fr = {}, es = {}, pt = {}, it = {}, nl = {}, sv = {}, da = {}, no = {}, fi = {}, id = {},
}
local QuestLang                  -- görev çevirisinin dili ("tr", "da"...); aşağıda tanımlanır

local function Call(fn, ...)
    if type(fn) ~= "function" then return nil end
    local ok, a, b = pcall(fn, ...)
    if ok then return a, b end
    return nil
end

-- Oyun, eklentiyle gelen bir yazı tipini ilk kullanıldığı anda yükler; o ilk çizimde metin boş görünür.
-- Yazı tipi girişte ekran dışındaki görünmez bir yazıyla önceden yüklenir. Yüklenemezse (eklenti oyun
-- açıkken güncellendi, yeni dosyalar için oyun yeniden başlatılmalı) çeviri oyunun yazı tipiyle yazılır.
local loaded = {}
for i, file in ipairs({ BODY_FONT, TITLE_FONT }) do
    local preload = UIParent:CreateFontString(nil, "BACKGROUND", "GameFontNormal")
    preload:SetPoint("TOPLEFT", UIParent, "BOTTOMRIGHT", 50 * i, -50)
    local ok = Call(preload.SetFont, preload, file, 13, "")
    local now = Call(preload.GetFont, preload)
    if ok or (type(now) == "string" and now:lower():find("translateforever", 1, true)) then
        loaded[file] = true
        preload:SetText("Aa ŞşĞğİı ÇçÖöÜü")
    end
end

-- Rol için kullanılacak yazı tipi, büyütme ve harf değişimleri. Yazı tipi nil ise oyunun yazı tipi kalır
-- (harf değişimleri yine uygulanır).
local function FontFor(role)
    local lang = QuestLang()
    if GAME_FONT_LETTERS[lang] then return nil, 0, GAME_FONT_LETTERS[lang] end
    if role == "title" then
        if TITLE_LANGS[lang] and loaded[TITLE_FONT] then return TITLE_FONT, 0, TITLE_LETTERS[lang] end
    elseif not NO_BODY[lang] and loaded[BODY_FONT] then
        return BODY_FONT, BODY_GROW
    end
    return nil
end

local page = "detail"            -- görev penceresinde açık sayfa (olaylardan; paneller görünüyorsa onlardan)
local panel                      -- not paneli (hata ya da yerine yazılamayan çeviri)
local cache, cacheOrder = {}, {} -- numarasız metinler (karşılama) için oturum önbelleği: "dil|metin" -> çeviriler
local buttons = {}
local applied = {}               -- yerine çeviri yazılan yazı -> { orig, shown, file, size, flags }
local active = {}                -- çevirisi gösterilen kaynak ("dialog", "map", "log") -> anahtar
local partial = {}               -- kaynak -> true: sayfanın yalnızca bir bölümü çevrili (ötekinin çevirisi yok)
local asked = {}                 -- anahtar -> "auto" / "click": eksik bölüm köprüden istendi (bir kez)
local waiting                    -- köprüden beklenen isteğin anahtarı
local watchers = {}              -- kendi görev sayfasını çizen eklentilerin işlevleri (TranslateForeverAPI.OnQuestChange)

-- Kendi sayfasını çizen eklentilere haber: çeviri geldi, istek başladı ya da bitti, ayar değişti.
local function Changed()
    for _, fn in ipairs(watchers) do fn() end
end

local function Plain(s)
    if type(s) ~= "string" then return "" end
    s = s:gsub("|c%x%x%x%x%x%x%x%x", ""):gsub("|r", ""):gsub("|H.-|h(.-)|h", "%1"):gsub("|T.-|t", "")
    s = s:gsub("|A.-|a", ""):gsub("|K.-|k", "")       -- zindan/baskın simgesi gibi süsler çevrilmez
    s = s:gsub("|n", "\n"):gsub("\r", "")
    return (s:gsub("^%s+", ""):gsub("%s+$", ""))
end

-- Metni paragraflara ayırır (boş satırla ayrılmış bölümler).
local function Paragraphs(s)
    local out = {}
    s = s:gsub("\r", ""):gsub("\n[ \t]*\n%s*", "\1")
    for p in s:gmatch("[^\1]+") do
        p = p:gsub("^%s+", ""):gsub("%s+$", "")
        if p ~= "" then out[#out + 1] = p end
    end
    return out
end

local function Shown(frame)
    return frame and frame.IsShown and frame:IsShown() and true or false
end

local function Text(fs)
    if not fs then return nil end
    local rec = applied[fs]
    if rec then return rec.orig end
    local text = Call(fs.GetText, fs)
    return type(text) == "string" and text or nil
end

local function PlayerName()
    local name = Call(UnitName, "player")
    return type(name) == "string" and name or ""
end

local function PlayerClass()
    local name = Call(UnitClass, "player")
    return type(name) == "string" and name or ""
end

local function PlayerRace()
    local name = Call(UnitRace, "player")
    return type(name) == "string" and name or ""
end

local function PlayerSex()
    local sex = tonumber(Call(UnitSex, "player"))
    return sex == 3 and 3 or 2
end

-- Metindeki adı (bütün sözcük olarak) değiştirir: "Ana" adı "Anadolu"ya dokunmaz.
local function IsLetter(byte)
    return byte ~= nil and (byte >= 128 or string.char(byte):match("%w") ~= nil)
end

local function Swap(s, from, to)
    if type(from) ~= "string" or from == "" then return s end
    local out, pos = {}, 1
    while true do
        local a, b = s:find(from, pos, true)
        if not a then break end
        out[#out + 1] = s:sub(pos, a - 1)
        if IsLetter(s:byte(a - 1)) or IsLetter(s:byte(b + 1)) then
            out[#out + 1] = from
        else
            out[#out + 1] = to
        end
        pos = b + 1
    end
    out[#out + 1] = s:sub(pos)
    return table.concat(out)
end

-- Özgün metnin parmak izi (karakter adı ayıklanmış): kütüphanedeki çeviri yalnızca aynı metne yazılır.
local function Hash(s)
    s = Swap(s, PlayerName(), "$N")
    local h = 5381
    for i = 1, #s do h = (h * 33 + s:byte(i)) % 4294967296 end
    return h
end

--------------------------------------------------------------------------------------------
-- Kaynaklar: görev penceresi, harita ayrıntısı, Classic görev günlüğü
--------------------------------------------------------------------------------------------
local function FS(name)
    local fs = _G[name]
    if type(fs) == "table" and fs.GetText then return fs end
    return nil
end

local function DialogApi(role)
    if role == "title" then return Call(GetTitleText) end
    if role == "description" then return Call(GetQuestText) end
    if role == "objective" then return Call(GetObjectiveText) end
    if role == "progress" then return Call(GetProgressText) end
    if role == "reward" then return Call(GetRewardText) end
    if role == "greeting" then return Call(GetGreetingText) end
end

local function LogApi(role, id)
    if role == "title" then
        if id and C_QuestLog and C_QuestLog.GetTitleForQuestID then
            local title = Call(C_QuestLog.GetTitleForQuestID, id)
            if title then return title end
        end
        local index = tonumber(Call(GetQuestLogSelection))
        if index and index > 0 then return Call(GetQuestLogTitle, index) end
        return nil
    end
    local description, objective = Call(GetQuestLogQuestText)
    if role == "description" then return description end
    if role == "objective" then return objective end
end

-- Açık sayfa: oyun paneli olayımızdan önce gösterir, bu yüzden önce görünen panele bakılır.
local function CurrentPage()
    if Shown(_G.QuestFrameProgressPanel) then return "progress" end
    if Shown(_G.QuestFrameRewardPanel) then return "complete" end
    if Shown(_G.QuestFrameGreetingPanel) then return "greeting" end
    if Shown(_G.QuestFrameDetailPanel) then return "detail" end
    return page
end

local function DialogSource()
    local parts
    local page = CurrentPage()
    if page == "progress" then
        parts = { { "title", "QuestProgressTitleText" }, { "progress", "QuestProgressText" } }
    elseif page == "complete" then
        parts = { { "title", "QuestInfoTitleHeader" }, { "reward", "QuestInfoRewardText" } }
    elseif page == "greeting" then
        parts = { { "greeting", "GreetingText" } }
    else
        parts = { { "title", "QuestInfoTitleHeader" }, { "description", "QuestInfoDescriptionText" },
                  { "objective", "QuestInfoObjectivesText" } }
    end
    local id = page ~= "greeting" and tonumber(Call(GetQuestID)) or nil
    return { name = "dialog", anchor = QuestFrame, side = "right", id = id ~= 0 and id or nil, parts = parts,
             api = DialogApi }
end

local function MapSource()
    local details = QuestMapFrame and QuestMapFrame.DetailsFrame
    local id = details and tonumber(details.questID)
    if not id and C_QuestLog and C_QuestLog.GetSelectedQuest then id = tonumber(Call(C_QuestLog.GetSelectedQuest)) end
    return { name = "map", anchor = details, side = "map", id = id ~= 0 and id or nil,
             parts = { { "title", "QuestInfoTitleHeader" }, { "objective", "QuestInfoObjectivesText" },
                       { "description", "QuestInfoDescriptionText" } },
             api = function(role) return LogApi(role, id) end }
end

local function LogSource()
    local index = tonumber(Call(GetQuestLogSelection))
    local id
    if index and index > 0 and GetQuestLogTitle then
        local ok, _, _, _, _, _, _, _, questID = pcall(GetQuestLogTitle, index)
        id = ok and tonumber(questID) or nil
    end
    return { name = "log", anchor = QuestLogFrame, side = "right", id = id ~= 0 and id or nil,
             parts = { { "title", "QuestLogQuestTitle" }, { "objective", "QuestLogObjectivesText" },
                       { "description", "QuestLogQuestDescription" } },
             api = function(role) return LogApi(role, id) end }
end

local SOURCES = { dialog = DialogSource, map = MapSource, log = LogSource }

local function OpenSources()
    local list = {}
    if Shown(QuestFrame) then list[#list + 1] = "dialog" end
    if QuestMapFrame and Shown(QuestMapFrame.DetailsFrame) then list[#list + 1] = "map" end
    if Shown(QuestLogFrame) then list[#list + 1] = "log" end
    return list
end

-- Kaynağın çevrilecek parçaları: { rol, yazı, metin, paragraf sayısı }, gönderilecek metin ve anahtar.
-- inPlace: her parçanın oyunda bir yazısı var, çeviri yerine yazılabilir.
local function Collect(source)
    local items, texts, inPlace = {}, {}, true
    for _, part in ipairs(source.parts) do
        local fs = FS(part[2])
        local text = Plain(Text(fs))
        if text == "" then
            fs = nil
            text = Plain(source.api(part[1]))
        end
        if text ~= "" then
            if not fs then inPlace = false end
            items[#items + 1] = { role = part[1], fs = fs, text = text, count = math.max(1, #Paragraphs(text)) }
            texts[#texts + 1] = text
        end
    end
    local text = table.concat(texts, "\n\n")
    return items, text, (source.id or "") .. "|" .. text, inPlace
end

--------------------------------------------------------------------------------------------
-- Görev kütüphanesi (kalıcı) ve oturum önbelleği
--------------------------------------------------------------------------------------------
local function Library(create)
    local db = _G.TranslateForeverDB
    if type(db) ~= "table" then return nil end
    if create and type(db.quests) ~= "table" then db.quests = {} end
    local all = db.quests
    if type(all) ~= "table" then return nil end
    local lang = QuestLang()
    if create and type(all[lang]) ~= "table" then all[lang] = {} end
    return all[lang]
end

local function Remember(key, value)
    if not cache[key] then
        cacheOrder[#cacheOrder + 1] = key
        if #cacheOrder > CACHE_LIMIT then cache[table.remove(cacheOrder, 1)] = nil end
    end
    cache[key] = value
end

local QuestPack                  -- aşağıda tanımlanır
local On

-- Toplayıcı: çevrimdışı paketin bilmediği görev metinleri (çoğu ilerleme ve teslim metni; istemci bunları
-- önbelleğinde tutmaz, yalnızca NPC ile konuşulurken gelir) görüldükleri anda özgün hâlleriyle
-- TranslateForeverDB.questTexts[görev][rol] altına yazılır. Kayıt bilgisayarda kalır, hiçbir yere
-- gönderilmez; tools/import_quest_captures.py onu veri setine aktarır. Karakterin adı metinden ayıklanır
-- ($N); sınıf ve ırk adı aktarma aracının "elle bakılmalı" uyarısı içindir. Oyuncuya bir yararı yoktur ve
-- kayıt hep büyür: yalnızca geliştirici "/tf collect" ile açtıysa (DB.questCapture) toplanır.
local CAPTURE = { detail = { "title", "description", "objective" }, progress = { "title", "progress" },
                  complete = { "title", "reward" } }

local function Capture(pageName)
    local roles = CAPTURE[pageName]
    local db = _G.TranslateForeverDB
    if not roles or type(db) ~= "table" or not db.questCapture or not On() then return end
    local id = tonumber(Call(GetQuestID))
    if not id or id == 0 then return end
    local pack = QuestPack()                             -- görev çevirisi açık: paket zaten yüklenecekti
    if not pack then return end                          -- paket yok: neyin eksik olduğu bilinemez
    local packed = pack.Get(id)
    for _, role in ipairs(roles) do
        local known = type(packed) == "table" and packed[role]
        if type(known) ~= "string" or known == "" then
            local text = Swap(Plain(DialogApi(role)), PlayerName(), "$N")
            if text ~= "" then
                if type(db.questTexts) ~= "table" then db.questTexts = {} end
                local entry = db.questTexts[id]
                if type(entry) ~= "table" then
                    entry = {}
                    db.questTexts[id] = entry
                end
                if type(entry[role]) ~= "table" or entry[role].text ~= text then
                    local version, build = Call(GetBuildInfo)
                    entry[role] = { text = text, class = PlayerClass(), race = PlayerRace(),
                                    locale = Call(GetLocale), build = version and build and (version .. "." .. build) or nil }
                end
            end
        end
    end
end

-- Kütüphane kaydı: rol -> çeviri; src[rol] özgün metnin parmak izi; by[rol] çeviren karakter
-- (metinde karakterin adı geçebilir).
local function Store(source, items, text, translated)
    if source.id then
        local library = Library(true)
        local entry = library[source.id] or {}
        if type(entry.src) ~= "table" then entry.src = {} end
        if type(entry.by) ~= "table" then entry.by = {} end
        local me = PlayerName()
        for _, item in ipairs(items) do
            if translated[item.role] then
                entry[item.role] = translated[item.role]
                entry.src[item.role] = Hash(item.text)
                entry.by[item.role] = me
            end
        end
        entry.who = me
        library[source.id] = entry
    end
    Remember(QuestLang() .. "|" .. text, translated)
    Changed()
end

-- Çevrimdışı görev paketleri (isteğe bağlı LoadOnDemand alt eklentileri: TranslateForever_Quests_<dil>).
-- Retail'de (WOW_PROJECT_MAINLINE) eski görev numaraları Cataclysm sonrası değişmiş olabileceği için
-- Forever/Classic paketleri yalnızca uyumlu istemcilerde kullanılır.
local PACK_ADDONS = {
    tr = "TranslateForever_Quests_trTR", ["tr-tr"] = "TranslateForever_Quests_trTR",
    ["zh-cn"] = "TranslateForever_Quests_zhCN", zh = "TranslateForever_Quests_zhCN",
    sv = "TranslateForever_Quests_svSE", ["sv-se"] = "TranslateForever_Quests_svSE",
    it = "TranslateForever_Quests_itIT", ["it-it"] = "TranslateForever_Quests_itIT",
    da = "TranslateForever_Quests_daDK", ["da-dk"] = "TranslateForever_Quests_daDK",
    hr = "TranslateForever_Quests_hrHR", ["hr-hr"] = "TranslateForever_Quests_hrHR",
    lt = "TranslateForever_Quests_ltLT", ["lt-lt"] = "TranslateForever_Quests_ltLT",
    pl = "TranslateForever_Quests_plPL", ["pl-pl"] = "TranslateForever_Quests_plPL",
    ro = "TranslateForever_Quests_roRO", ["ro-ro"] = "TranslateForever_Quests_roRO",
    th = "TranslateForever_Quests_thTH", ["th-th"] = "TranslateForever_Quests_thTH",
    cs = "TranslateForever_Quests_csCZ", ["cs-cz"] = "TranslateForever_Quests_csCZ",
    uk = "TranslateForever_Quests_ukUA", ["uk-ua"] = "TranslateForever_Quests_ukUA",
}
local packTried = {}

local function IsRetailClient()
    return type(WOW_PROJECT_ID) == "number" and type(WOW_PROJECT_MAINLINE) == "number"
        and WOW_PROJECT_ID == WOW_PROJECT_MAINLINE
end

-- CurseForge'da ayrı eklenti olarak yayınlanan paketler (dil -> eklenti adındaki dil adı).
local PACK_NAMES = { tr = "Türkçe", da = "Dansk", sv = "Svenska", hr = "Hrvatski", pl = "Polski", ro = "Română" }

-- Kurulu (ve açık) görev paketlerinin dilleri; eklenti listesi oturum boyunca değişmez.
local installedPacks
local function InstalledPacks()
    if installedPacks then return installedPacks end
    installedPacks = {}
    local info = (C_AddOns and C_AddOns.GetAddOnInfo) or _G.GetAddOnInfo
    if type(info) ~= "function" then return installedPacks end
    for lang in pairs(PACK_NAMES) do
        local ok, name, _, _, _, reason = pcall(info, PACK_ADDONS[lang])
        if ok and name and reason ~= "MISSING" and reason ~= "DISABLED" then
            installedPacks[#installedPacks + 1] = lang
        end
    end
    table.sort(installedPacks)
    return installedPacks
end

-- Görev çevirisinin dili: masaüstü programında seçilen "kendi dilim"; yoksa kurulu tek görev paketinin
-- dili (masaüstü programı olmayan oyuncu, sözlükte olmayan Danca gibi bir dili de böyle kullanır);
-- yoksa çevrimdışı sözlük dili.
local function ActiveLangKey()
    local db = type(_G.TranslateForeverDB) == "table" and _G.TranslateForeverDB or {}
    local bridge = not db.offlineAlways and db.bridgeMy
    if type(bridge) == "string" and bridge ~= "" then return bridge:lower() end
    local installed = InstalledPacks()
    if #installed == 1 then return installed[1] end
    if type(db.offlineMy) == "string" and db.offlineMy ~= "" then return db.offlineMy:lower() end
    return TF.MyTag():lower()
end

QuestLang = function() return (ActiveLangKey():match("^%a+") or "tr"):lower() end

QuestPack = function(lang)
    local key = (type(lang) == "string" and lang ~= "" and lang:lower()) or ActiveLangKey()
    local short = key:match("^%a+") or key
    local packs = _G.TranslateForeverQuestPacks
    local pack = type(packs) == "table" and (packs[key] or packs[short]) or nil
    if not pack then
        local addon = PACK_ADDONS[key] or PACK_ADDONS[short]
        if addon and not packTried[addon] then
            packTried[addon] = true
            local loader = (C_AddOns and C_AddOns.LoadAddOn) or LoadAddOn
            if type(loader) == "function" then Call(loader, addon) end
            packs = _G.TranslateForeverQuestPacks
            pack = type(packs) == "table" and (packs[key] or packs[short]) or nil
        end
    end
    if type(pack) ~= "table" or type(pack.Get) ~= "function" then return nil end
    if IsRetailClient() and type(pack.flavors) == "table" and not pack.flavors.retail then return nil end
    return pack
end

-- Dilim için yayınlanmış bir görev paketi var ama kurulu değilse, kurulacak eklentinin adı.
local function MissingPack()
    local key = ActiveLangKey()
    local name = PACK_NAMES[key] or PACK_NAMES[key:match("^%a+") or key]
    if not name or IsRetailClient() or QuestPack() then return nil end
    return "TranslateQuest Forever " .. (key:match("^%a+") or key):upper()      -- CurseForge'daki adı
end

local packHinted = false
local function PackHint()
    local missing = MissingPack()
    if missing and not packHinted then
        packHinted = true
        TF.Print(T("Görevlerin çoğu masaüstü programı olmadan da çevrilebilir: CurseForge'dan \"%s\" eklentisini kurun."):format(missing))
    end
end

local function GsubSafe(s) return (s:gsub("%%", "%%%%")) end

-- Görev hedefi sayıları ($1oa, $2oa...: 1., 2. hedefin sayısı) paketlerde yoktur, yalnızca oyun bilir.
-- Oyunun gösterdiği özgün metinde bu sayılar yazılıdır: metindeki sırayla döner. Çeviride zaten yazan sabit
-- sayılar ("Hazine Malası 3000" gibi) atlanır. Kalan sayı adedi yer tutucu adedini tutmuyorsa hangisinin
-- hangisi olduğu bilinemez: nil (yanlış sayı göstermektense oyunun hedef listesine bakılır).
local function ShownAmounts(origText, template)
    if type(origText) ~= "string" then return nil end
    local rest, count = template:gsub("%$%d+oa", "")
    local fixed, amounts = {}, {}
    for num in rest:gmatch("%d+") do fixed[num] = (fixed[num] or 0) + 1 end
    for num in origText:gmatch("%d+") do
        if (fixed[num] or 0) > 0 then
            fixed[num] = fixed[num] - 1
        else
            amounts[#amounts + 1] = num
        end
    end
    return #amounts == count and amounts or nil
end

-- Aynı sayılar oyunun hedef listesinden, hedef numarasına göre: C_QuestLog.GetQuestObjectives, o yoksa ve
-- günlükte seçili görev buysa GetQuestLogLeaderBoard ("Ad: 0/10").
local function ObjectiveAmounts(questID)
    local amounts = {}
    if not questID then return amounts end
    if C_QuestLog and C_QuestLog.GetQuestObjectives then
        local objs = Call(C_QuestLog.GetQuestObjectives, questID)
        if type(objs) == "table" then
            for i, obj in ipairs(objs) do
                local n = type(obj) == "table" and tonumber(obj.numRequired)
                if n and n > 0 then amounts[i] = tostring(n) end
            end
        end
    end
    if not next(amounts) and GetQuestLogSelection and GetQuestLogTitle
        and GetNumQuestLeaderBoards and GetQuestLogLeaderBoard then
        local sel = tonumber(Call(GetQuestLogSelection))
        if sel and sel > 0 then
            local ok, _, _, _, _, _, _, _, logId = pcall(GetQuestLogTitle, sel)
            if ok and tonumber(logId) == questID then
                local count = tonumber(Call(GetNumQuestLeaderBoards)) or 0
                for i = 1, count do
                    local line = Call(GetQuestLogLeaderBoard, i)
                    if type(line) == "string" then
                        local _, need = line:match("(%d+)%s*/%s*(%d+)")
                        if need and tonumber(need) and tonumber(need) > 0 then amounts[i] = need end
                    end
                end
            end
        end
    end
    return amounts
end

-- Çevrimdışı görev metinlerindeki yer tutucuları ({name}, {class}, {race}, $N, $C, $R, $B, $G...;,
-- $1oa/$2oa...) doldurur. $N/$C/$R koşulsuz değiştirilir: Windows Türkçe yerel ayarında %a, UTF-8
-- tırnak ve Türkçe harf baytlarıyla (0xE2/0xC3...) eşleşip "$N”" gibi yer tutucuları atlayabiliyor.
local function ExpandTokens(value, questID, origText)
    if type(value) ~= "string" then return value end
    if not value:find("[{$]") then return value end
    local name, class, race = PlayerName(), PlayerClass(), PlayerRace()
    local sex = PlayerSex()
    if name ~= "" then
        local rep = GsubSafe(name)
        value = value:gsub("{name}", rep):gsub("%$[Nn]", rep)
    end
    if class ~= "" then
        local rep = GsubSafe(class)
        value = value:gsub("{class}", rep):gsub("%$[Cc]", rep)
    end
    if race ~= "" then
        local rep = GsubSafe(race)
        value = value:gsub("{race}", rep):gsub("%$[Rr]", rep)
    end
    value = value:gsub("%$[Bb]", "\n")
    value = value:gsub("%$[Gg]([^:;]+):([^;]+);", function(male, female)
        local word = sex == 3 and female or male
        return (word:gsub("^%s+", ""):gsub("%s+$", ""))   -- "$g efendim : hanımefendi;" boşluklu yazılmış olabilir
    end)
    if value:find("%$%d+oa") then
        -- Metindeki sayılar yazılış sırasıyla eşleşir, numarayla değil: 96992'de altı çevirinin hepsi "$2oa ... $1oa"
        -- sırasında (özgün metin de öyle olmalı), 94292'nin açıklamasında yalnızca $2oa var. Bilinmeyen sayı
        -- boşluğuyla birlikte atılır.
        local shown, nth = ShownAmounts(origText, value), 0
        local amounts = shown or ObjectiveAmounts(questID)
        value = value:gsub("%$(%d+)oa(%s*)", function(index, space)
            nth = nth + 1
            local num = amounts[shown and nth or tonumber(index)]
            if num then return num .. space end
            return ""
        end)
    end
    return value
end

-- Çeviri başka bir karakterle yapıldıysa metindeki adı bu karakterin adıyla değiştirir.
local function Rename(value, who)
    local me = PlayerName()
    if type(who) ~= "string" or who == "" or me == "" or who == me then return value end
    return Swap(value, who, me)
end

-- Çeviriler parça parça aranır: önce kütüphane (yalnızca aynı metne yazılmış çeviri), sonra çevrimdışı paket.
-- Paketlerde her görevin her metni yok (ilerleme metni görevlerin yarısında eksik): bulunan parçalar yine
-- döner, ikinci değer çevirisi bulunmayan parça sayısıdır (0 = sayfanın tamamı). Hiçbiri yoksa nil.
local function Lookup(source, items, text)
    local found = cache[QuestLang() .. "|" .. text]
    if found then return found, 0 end
    local out, missing = {}, 0
    local library = source.id and Library(false)
    local entry = library and library[source.id]
    if type(entry) == "table" then
        for _, item in ipairs(items) do
            local value = entry[item.role]
            local src = type(entry.src) == "table" and entry.src[item.role]
            if type(value) == "string" and not (src and src ~= Hash(item.text)) then
                local who = type(entry.by) == "table" and entry.by[item.role] or entry.who
                out[item.role] = Rename(value, who)
            end
        end
    end
    local packed                                         -- paket ancak kütüphanede eksik varsa yüklenir
    for _, item in ipairs(items) do
        if not out[item.role] then
            if packed == nil then
                local pack = source.id and QuestPack()
                packed = pack and pack.Get(source.id)
                if type(packed) ~= "table" then packed = false end
            end
            local value = packed and packed[item.role]
            if type(value) == "string" and value ~= "" then
                out[item.role] = ExpandTokens(value, source.id, item.text)
            else
                missing = missing + 1
            end
        end
    end
    if missing == #items then return nil end
    return out, missing
end

-- Gelen çeviriyi parçalara böler: paragraf sayısı tutmazsa nil.
local function Split(items, result)
    local chunks, total = Paragraphs(result), 0
    for _, item in ipairs(items) do total = total + item.count end
    if #chunks ~= total then return nil end
    local out, i = {}, 1
    for _, item in ipairs(items) do
        out[item.role] = table.concat(chunks, "\n\n", i, i + item.count - 1)
        i = i + item.count
    end
    return out
end

--------------------------------------------------------------------------------------------
-- Yerinde çeviri
--------------------------------------------------------------------------------------------
-- Metin uzayıp kısalınca kaydırma alanları yeniden ölçülür (yoksa metnin sonuna inilemez).
local SCROLLS = { "QuestLogDetailScrollFrame", "QuestDetailScrollFrame", "QuestRewardScrollFrame",
                  "QuestProgressScrollFrame", "QuestGreetingScrollFrame" }
local function Rescroll()
    for _, name in ipairs(SCROLLS) do
        local frame = _G[name]
        if type(frame) == "table" then Call(frame.UpdateScrollChildRect, frame) end
    end
    local details = QuestMapFrame and QuestMapFrame.DetailsFrame
    local scroll = type(details) == "table" and details.ScrollFrame
    if type(scroll) == "table" then Call(scroll.UpdateScrollChildRect, scroll) end
end

local function PutBack(fs, rec)
    if Call(fs.GetText, fs) == rec.shown then fs:SetText(rec.orig) end
    if not rec.swapped then return end
    if type(rec.object) == "table" then Call(fs.SetFontObject, fs, rec.object) end   -- alfabe yedekleriyle
    if type(rec.file) == "string" and tonumber(rec.size) then
        local file, size = Call(fs.GetFont, fs)
        if file ~= rec.file or size ~= rec.size then fs:SetFont(rec.file, rec.size, rec.flags or "") end
    end
    if rec.color then Call(fs.SetTextColor, fs, rec.color[1], rec.color[2], rec.color[3], rec.color[4]) end
end

-- Yazıları özgün metnine ve yazı tipine döndürür. Oyun yazıya bu arada yeni metin koyduysa metne
-- dokunulmaz, yalnızca yazı tipi geri alınır.
local function Restore(name)
    local changed = false
    for fs, rec in pairs(applied) do
        if not name or rec.source == name then
            PutBack(fs, rec)
            applied[fs] = nil
            changed = true
        end
    end
    for key in pairs(active) do
        if not name or key == name then active[key], partial[key] = nil, nil end
    end
    if changed then Rescroll() end
end

-- some: çevirisi olmayan parça var (o parça özgün metniyle kalır).
local function Apply(source, items, translated, key, some)
    Restore(source.name)
    for _, item in ipairs(items) do
        local fs, value = item.fs, translated[item.role]
        if fs and value then
            -- Harita ve görev penceresi aynı yazıları kullanır: öteki kaynağın çevirisi önce geri alınır,
            -- yoksa çeviri "özgün metin" diye saklanırdı.
            local other = applied[fs]
            if other then
                PutBack(fs, other)
                applied[fs] = nil
                active[other.source] = nil
            end
            local orig = Call(fs.GetText, fs)
            local rec = { source = source.name, orig = orig }
            local font, grow, letters = FontFor(item.role)
            local okFont, file, size, flags = pcall(fs.GetFont, fs)
            if font and not (okFont and type(file) == "string" and tonumber(size)) then font = nil end
            if letters then
                for from, to in pairs(letters) do value = value:gsub(from, to) end
            end
            if font then
                local okObject, object = pcall(fs.GetFontObject, fs)
                local okColor, r, g, b, a = pcall(fs.GetTextColor, fs)
                rec.file, rec.size, rec.flags, rec.swapped = file, size, flags, true
                rec.object = okObject and object or nil
                rec.color = okColor and tonumber(r) and { r, g, b, a } or nil
                fs:SetFont(font, size + grow, flags or "")
                if rec.color then Call(fs.SetTextColor, fs, r, g, b, a) end
            end
            if item.role == "title" and type(orig) == "string" then     -- zindan/baskın simgesi kalır
                local deco = orig:match("^(|H.-|h.-|h%s*)") or orig:match("^(|A.-|a%s*)")
                if deco and deco:find("|A", 1, true) then value = deco .. value end
            end
            fs:SetText(value)
            rec.shown = Call(fs.GetText, fs)
            applied[fs] = rec
        end
    end
    active[source.name] = key
    partial[source.name] = some and true or nil
    Rescroll()
    -- Yazı tipi bu anda yükleniyor olabilir: bir an sonra metin yeniden yazılır ki boş kalmasın.
    C_Timer.After(0.05, TF.Safe(function()
        for fs, rec in pairs(applied) do
            if rec.source == source.name and Call(fs.GetText, fs) == rec.shown then
                fs:SetText("")
                fs:SetText(rec.shown)
            end
        end
        Rescroll()
    end))
end

--------------------------------------------------------------------------------------------
-- Not paneli: hata iletileri ve yerine yazılamayan çeviriler
--------------------------------------------------------------------------------------------
local function Scroll(delta)
    local frame = panel.scroll
    local max = math.max(0, (tonumber(panel.text:GetStringHeight()) or 0) - (tonumber(frame:GetHeight()) or 0) + 8)
    local value = math.min(max, math.max(0, (tonumber(frame:GetVerticalScroll()) or 0) - delta * 40))
    frame:SetVerticalScroll(value)
end

local function BuildPanel()
    panel = ui.Panel(UIParent, 0.93)
    panel:SetSize(PANEL_WIDTH, PANEL_HEIGHT)
    panel:SetFrameStrata("DIALOG")                  -- dünya haritasının da üstünde
    panel:SetClampedToScreen(true)
    panel:EnableMouse(true)
    panel:Hide()

    panel.title = ui.Label(panel, "", 15, GOLD)
    panel.title:SetPoint("TOPLEFT", 12, -10)
    panel.title:SetPoint("RIGHT", panel, "RIGHT", -34, 0)

    local close = CreateFrame("Button", nil, panel, "UIPanelCloseButton")
    close:SetPoint("TOPRIGHT", 2, 2)
    close:SetScript("OnClick", function() panel:Hide() end)

    local scroll = CreateFrame("ScrollFrame", nil, panel)
    scroll:SetPoint("TOPLEFT", 12, -34)
    scroll:SetPoint("BOTTOMRIGHT", -12, 28)
    scroll:EnableMouseWheel(true)
    scroll:SetScript("OnMouseWheel", function(_, delta) Scroll(delta) end)
    local child = CreateFrame("Frame", nil, scroll)
    child:SetSize(PANEL_WIDTH - 24, 10)
    scroll:SetScrollChild(child)
    panel.scroll = scroll

    panel.text = ui.Label(child, "", TEXT_SIZE, WHITE)
    panel.text:SetPoint("TOPLEFT", 0, 0)
    panel.text:SetWidth(PANEL_WIDTH - 24)
    panel.text:SetJustifyV("TOP")
    panel.text:SetWordWrap(true)
    if panel.text.SetSpacing then panel.text:SetSpacing(2) end

    panel.hint = ui.Label(panel, "", 12, GREY)
    panel.hint:SetPoint("BOTTOMLEFT", 12, 9)
    panel.hint:SetPoint("RIGHT", panel, "RIGHT", -12, 0)
end

-- Bir kenarın konumu, UIParent ölçüsünde (pencerelerin ölçeği farklı olabilir).
local function Edge(frame, method)
    local value = tonumber(Call(frame[method], frame))
    if not value then return nil end
    local scale = tonumber(Call(frame.GetEffectiveScale, frame)) or 1
    local base = tonumber(Call(UIParent.GetEffectiveScale, UIParent)) or 1
    return value * scale / base
end

-- Paneli pencerenin dışına, ekranda yer olan tarafa yerleştirir: önce sağa, sığmazsa sola. side "map":
-- dünya haritasındaki görev ayrıntısı; panel haritanın tamamının dışına açılır, haritayı örtmez. Harita
-- ekranı kaplıyorsa (iki yanda yer yoksa) ayrıntının soluna, haritanın üstüne açılır.
local function Place(anchor, side)
    panel:ClearAllPoints()
    local outer = anchor
    if side == "map" and WorldMapFrame and Shown(WorldMapFrame) then outer = WorldMapFrame end
    local screen = tonumber(Call(UIParent.GetRight, UIParent)) or tonumber(Call(GetScreenWidth)) or 0
    local right, left = Edge(outer, "GetRight"), Edge(outer, "GetLeft")
    if right and right + PANEL_WIDTH + 4 <= screen then
        panel:SetPoint("TOPLEFT", outer, "TOPRIGHT", 2, 0)
    elseif left and left - PANEL_WIDTH - 4 >= 0 then
        panel:SetPoint("TOPRIGHT", outer, "TOPLEFT", -2, 0)
    elseif side == "map" then
        panel:SetPoint("TOPRIGHT", anchor, "TOPLEFT", -4, 0)
    else
        panel:SetPoint("TOPLEFT", anchor, "TOPRIGHT", 2, 0)
    end
end

local function Note(source, text, color, hint)
    if not panel then BuildPanel() end
    Place(source.anchor, source.side)
    panel.source = source.anchor
    panel.title:SetText(T("Görev çevirisi") .. "  |cff5fb4d6[" .. QuestLang():upper() .. "]|r")
    panel:Show()
    panel.text:SetText(text)
    local c = color or WHITE
    panel.text:SetTextColor(c[1], c[2], c[3])
    local height = tonumber(panel.text:GetStringHeight()) or 0
    panel.scroll:GetScrollChild():SetHeight(math.max(10, height))
    panel.scroll:SetVerticalScroll(0)
    local overflow = height > (tonumber(panel.scroll:GetHeight()) or PANEL_HEIGHT) - 4
    panel.hint:SetText(hint or (overflow and T("Fare tekerleğiyle kaydırın.") or ""))
end

local function HideNote()
    if panel then panel:Hide() end
end

--------------------------------------------------------------------------------------------
-- Düğmeler ve çeviri
--------------------------------------------------------------------------------------------
-- Görev çevirisi kendiliğinden açık: paketteki ve daha önce çevrilmiş görevler açılır açılmaz çevrili
-- gösterilir. Düğmeyle özgün metne dönülünce kapanır, yeniden tıklayınca açılır (DB.questAuto).
On = function()
    local db = _G.TranslateForeverDB
    return type(db) == "table" and db.questAuto ~= false
end

local function SetOn(value)
    local db = _G.TranslateForeverDB
    if type(db) ~= "table" then return end
    db.questOn = nil                                     -- önceki sürümün ayarı (varsayılan kapalıydı)
    if TF.SetSetting then TF.SetSetting("questAuto", value) else db.questAuto = value end
end

local function UpdateButtons()
    for _, button in ipairs(buttons) do
        if waiting and waiting.source == button.source then
            button.label:SetText("[...]")
        else
            button.label:SetText("[" .. QuestLang():upper() .. "]")
        end
        local c = active[button.source] and GOLD or BLUE
        button.label:SetTextColor(c[1], c[2], c[3])
    end
end

local Request                    -- aşağıda tanımlanır

-- Kütüphanede, önbellekte ya da pakette çevirisi varsa yerine yazar. Sayfanın bir bölümünün çevirisi yoksa
-- (pakette ilerleme metni olmayan görev) bulunanlar yazılır; köprü bu oturumda yanıt verdiyse eksik bölüm
-- ondan kendiliğinden istenir ve kütüphaneye girer (sayfa başına bir kez). Hiç çevirisi olmayan sayfa
-- kendiliğinden istenmez: o, düğmeye tıklanınca çevrilir.
local function FromLibrary(source)
    local items, text, key, inPlace = Collect(source)
    if text == "" or not inPlace then return false end
    local translated, missing = Lookup(source, items, text)
    if not translated then return false end
    Apply(source, items, translated, key, missing > 0)
    if missing > 0 and not asked[key] and not waiting and TF.QuietAllowed and TF.QuietAllowed()
        and not (TF.ChatPending and TF.ChatPending()) then
        asked[key] = "auto"
        Request(source, items, text, key, true, translated, true)
    end
    return true
end

-- Açık görev yazıları değişti (yeni görev, yeni sayfa): eski çeviri kalkar; görev çevirisi açıksa
-- kütüphanede bulunan görevler kendiliğinden çevrilir.
local function Refresh()
    Restore()
    if On() then
        for _, name in ipairs(OpenSources()) do FromLibrary(SOURCES[name]()) end
    end
    UpdateButtons()
end

local pending = false
local function RefreshSoon()
    if pending then return end
    pending = true
    C_Timer.After(0, TF.Safe(function()
        pending = false
        Refresh()
    end))
end

-- Köprü çeviremeyince yanıt olarak "(çeviri yapılamadı: neden)" yazar (İngilizce arayüzde "(translation
-- failed: ...)"). Bu bir çeviri değildir: görevin yerine yazılmaz, kütüphaneye de girmez.
local function Failed(result)
    return result:find("^%s*%(çeviri yapılamadı:") ~= nil or result:find("^%s*%(translation failed:") ~= nil
end

-- have: çevirisi zaten bulunan parçalar (rol -> çeviri); verilirse yalnızca öteki parçalar gönderilir.
-- quiet: kullanıcı tıklamadı (kendiliğinden istek): yanıt gelmezse not paneli açılmaz.
-- source.showing: sayfayı başka bir eklenti çiziyor (TranslateForeverAPI); çeviriyi o yazar, buradan yalnızca
-- haber verilir. İşlev, sayfanın hâlâ açık olup olmadığını söyler.
Request = function(source, items, text, key, inPlace, have, quiet)
    local need, sendText = items, text
    if have then
        need = {}
        local texts = {}
        for _, item in ipairs(items) do
            if not have[item.role] then
                need[#need + 1] = item
                texts[#texts + 1] = item.text
            end
        end
        sendText = table.concat(texts, "\n\n")
    end
    waiting = { key = key, source = source.name }
    if inPlace then
        HideNote()
    else
        Note(source, T("Çevriliyor..."), GREY, T("Masaüstü programı çeviriyor; birkaç saniye sürebilir."))
    end
    UpdateButtons()
    if source.showing then Changed() end
    local ok, reason, code = TF.Request("quest", T("[görev]"), sendText, function(result, why)
        local mine = waiting and waiting.key == key
        if mine then waiting = nil end
        if quiet and (why == "combat" or why == "closed") then asked[key] = nil end   -- sayfa yeniden açılınca yine istenir
        local translated
        if result and result ~= "" then
            local failed = Failed(result)
            result = TF.Escape(result):gsub("%s*<br>%s*", "\n")
            translated = not failed and Split(need, result) or nil
            if translated then
                for role, value in pairs(have or {}) do
                    if not translated[role] then translated[role] = value end
                end
                Store(source, need, text, translated)     -- gelen çeviri, başka sayfa açılmış olsa da saklanır
            end
        end
        if source.showing then
            Changed()
            if translated or not source.showing() then return end
        end
        if not mine then return end                      -- bu arada başka bir görev açıldı
        if source.showing and result and result ~= "" then
            Note(source, result)                         -- köprünün hatası ya da bölümlere ayrılamayan çeviri
        elseif result and result ~= "" then
            local now = SOURCES[source.name]()
            local nowItems, _, nowKey, nowInPlace = Collect(now)
            if translated and nowInPlace and nowKey == key and Shown(now.anchor) then
                HideNote()
                Apply(now, nowItems, translated, key)
            elseif nowKey == key and not quiet then
                Note(source, result)                     -- yerine yazılamadı: panelde göster
            end
        elseif quiet then
            -- kendiliğinden istek yanıtsız kaldı: sayfa olduğu gibi kalır, düğmeye tıklanınca yeniden denenir
        elseif why == "nobridge" then
            Note(source, T("Masaüstü programı yanıt vermedi. Görev çevirisi için bilgisayarda TranslateForever.exe (1.6.5 ya da daha yeni) çalışıyor olmalı ve penceresi oyunun sol üst köşesini örtmemeli."), GREY)
        else
            Note(source, T("Çeviri gelmedi. Yeniden denemek için görev penceresindeki dil düğmesine tıklayın."), GREY)
        end
        UpdateButtons()
    end, quiet)
    if not ok then
        waiting = nil
        if quiet then
            asked[key] = nil                              -- şu an gönderilemedi (savaş, açık yazı kutusu): sonra yine denenir
        elseif code == "down" then
            Note(source, T("Masaüstü programı az önce yanıt vermedi; biraz sonra yeniden deneyin. Görev çevirisi için TranslateForever.exe çalışıyor olmalı."), GREY)
        else
            Note(source, T("Şu an çevrilemiyor: ") .. tostring(reason) .. ".", GREY)
        end
        UpdateButtons()
        if source.showing then Changed() end
    end
end

-- Sayfanın yalnızca bir bölümü çevrili, eksik bölüm düğmeyle henüz istenmedi ve köprü bu oturumda yanıt
-- verdi: tıklama eksik bölümü ister. Köprüyü kullanmayan oyuncuda tıklama doğrudan özgün metne döner.
local function RestWanted(name)
    return partial[name] and asked[active[name]] ~= "click" and TF.BridgeAlive ~= nil and TF.BridgeAlive()
end

-- Düğme: çeviri gösteriliyorsa özgün metne döner; değilse kütüphaneden, paketten ya da köprüden çevirir.
-- Çevirinin eksik bölümü varsa ilk tıklama onu köprüden ister, sonraki özgün metne döner.
local function Toggle(name)
    local source = SOURCES[name]()
    if active[name] and not RestWanted(name) then
        SetOn(false)
        Restore(name)
        HideNote()
        UpdateButtons()
        return
    end
    local items, text, key, inPlace = Collect(source)
    if text == "" then
        Note(source, T("Çevrilecek görev metni bulunamadı. Görev penceresini ya da günlükte bir görevi açın."), GREY)
        return
    end
    SetOn(true)
    local translated, missing = Lookup(source, items, text)
    local whole = translated and missing == 0
    if whole and inPlace then
        HideNote()
        Apply(source, items, translated, key)
        UpdateButtons()
    elseif whole then
        local parts = {}
        for _, item in ipairs(items) do parts[#parts + 1] = translated[item.role] end
        Note(source, table.concat(parts, "\n\n"))
    elseif not (waiting and waiting.key == key) then
        if translated and inPlace then Apply(source, items, translated, key, true) end
        PackHint()                                       -- paket kurulu olsaydı köprüye gerek kalmazdı
        asked[key] = "click"
        Request(source, items, text, key, inPlace, translated)
    end
end

-- /tf görev: açık olan görev penceresini ya da günlükte seçili görevi çevirir (ya da özgün metne döner).
function TF.TranslateQuest()
    local name = OpenSources()[1]
    if name then
        Toggle(name)
    else
        TF.Print(T("Açık bir görev yok: önce bir NPC'nin görev penceresini ya da görev günlüğünü açın."))
    end
end

-- Düğmenin ipucu. shown: çeviri gösteriliyor; rest: eksik bölümü tıklamayla istenecek.
local function TipLines(shown, rest)
    if shown and rest then
        return { T("Eksik bölümü çevir"),
                 T("Bu sayfanın bir bölümünün hazır çevirisi yok. Tıklayınca o bölüm masaüstü programıyla çevrilir ve saklanır.") }
    end
    if shown then
        return { T("Özgün metin"), T("Görevin özgün metnine döner.") }
    end
    local tip = { T("Görevi çevir"), T("Görevin metnini kendi dilinize çevirip penceredeki yazının yerine koyar."),
                  T("Çevrilen görevler saklanır: başka karakterle aynı görev çevrimdışı çevrilir.") }
    local missing = MissingPack()
    if missing then
        tip[#tip + 1] = "|cff5fb4d6" .. T("Masaüstü programı olmadan çeviri için CurseForge'dan \"%s\" eklentisini kurun."):format(missing) .. "|r"
    end
    return tip
end

local function TagButton(parent, name)
    local button = CreateFrame("Button", nil, parent)
    button.source = name
    button:SetSize(40, 20)
    button:SetFrameLevel((tonumber(parent.GetFrameLevel and parent:GetFrameLevel()) or 1) + 10)
    button.label = ui.Label(button, "[TR]", 14, BLUE)
    button.label:SetPoint("CENTER", 0, 0)
    button:SetScript("OnShow", function() UpdateButtons() end)
    button:SetScript("OnEnter", function(self) self.label:SetTextColor(1, 1, 1) end)
    button:SetScript("OnLeave", function() UpdateButtons() end)
    button:SetScript("OnClick", TF.Safe(function() Toggle(name) end))
    ui.AddTip(button, function() return TipLines(active[name], RestWanted(name)) end)
    buttons[#buttons + 1] = button
    return button
end

-- Kaynak pencere kapanınca çeviri geri alınır ve not paneli kapanır.
local function FollowSource(frame, name)
    if frame and frame.HookScript then
        frame:HookScript("OnHide", function()
            Restore(name)
            if waiting and waiting.source == name then
                waiting = nil
                TF.CancelQuiet()                          -- kimsenin istemediği çeviri klavyeyi tutmasın
            end
            if panel and panel.source == frame then panel:Hide() end
            UpdateButtons()
        end)
    end
end

local function HookShow(frame)
    if frame and frame.HookScript then frame:HookScript("OnShow", function() RefreshSoon() end) end
end

local attached = {}
local function Attach()
    if QuestFrame and not attached.dialog then
        attached.dialog = true
        local button = TagButton(QuestFrame, "dialog")
        local close = QuestFrame.CloseButton or _G.QuestFrameCloseButton
        if close then
            button:SetPoint("RIGHT", close, "LEFT", -2, 0)
        else
            button:SetPoint("TOPRIGHT", QuestFrame, "TOPRIGHT", -40, -8)
        end
        FollowSource(QuestFrame, "dialog")
        for _, panelName in ipairs({ "QuestFrameDetailPanel", "QuestFrameProgressPanel", "QuestFrameRewardPanel",
                                     "QuestFrameGreetingPanel" }) do
            HookShow(_G[panelName])                       -- sayfa metni oyunca yazıldıktan sonra
        end
    end
    if QuestMapFrame and QuestMapFrame.DetailsFrame and not attached.map then
        attached.map = true
        local details = QuestMapFrame.DetailsFrame
        local button = TagButton(details, "map")
        if details.BackFrame then
            button:SetPoint("RIGHT", details.BackFrame, "RIGHT", -10, 4)
        else
            button:SetPoint("TOPRIGHT", details, "TOPRIGHT", -10, -10)
        end
        FollowSource(details, "map")
    end
    if QuestLogFrame and not attached.log then
        attached.log = true
        local button = TagButton(QuestLogFrame, "log")
        local close = QuestLogFrame.CloseButton or _G.QuestLogFrameCloseButton
        if close then
            button:SetPoint("RIGHT", close, "LEFT", -2, 0)
        else
            button:SetPoint("TOPRIGHT", QuestLogFrame, "TOPRIGHT", -40, -8)
        end
        FollowSource(QuestLogFrame, "log")
    end
end

-- Oyun görev yazılarını yeniden doldurunca (başka görev seçildi, sayfa yenilendi) çeviri tazelenir.
-- Yazılar oyunun kendi işleyişinin içinde değil, bir sonraki karede değiştirilir (taint ve aynı
-- tıklamada defalarca çalışma olmasın). Karşılama sayfası OnShow olmadan da yeniden doldurulur.
local function HookDisplay()
    for _, name in ipairs({ "QuestInfo_Display", "QuestLog_UpdateQuestDetails", "QuestMapFrame_ShowQuestDetails",
                            "QuestFrameGreetingPanel_OnShow" }) do
        if type(_G[name]) == "function" and not attached[name] then
            attached[name] = true
            hooksecurefunc(name, function()
                if panel and panel:IsShown() and panel.source ~= QuestFrame then panel:Hide() end
                RefreshSoon()
            end)
        end
    end
end

local PAGES = { QUEST_DETAIL = "detail", QUEST_PROGRESS = "progress", QUEST_COMPLETE = "complete",
                QUEST_GREETING = "greeting" }

local events = CreateFrame("Frame")
for _, event in ipairs({ "PLAYER_LOGIN", "ADDON_LOADED", "QUEST_DETAIL", "QUEST_PROGRESS", "QUEST_COMPLETE",
                         "QUEST_GREETING", "QUEST_FINISHED" }) do
    events:RegisterEvent(event)
end
events:SetScript("OnEvent", TF.Safe(function(_, event)
    if PAGES[event] then
        page = PAGES[event]
        Capture(page)
        if panel and panel.source == QuestFrame then panel:Hide() end   -- yeni sayfa: eski not kapanır
        if waiting and waiting.source == "dialog" then
            waiting = nil
            TF.CancelQuiet()                                 -- eski sayfanın çevirisi klavyeyi tutmasın
        end
        RefreshSoon()                                   -- oyun sayfanın metnini yazdıktan sonra
    elseif event == "QUEST_FINISHED" then
        Restore("dialog")
        if panel and panel.source == QuestFrame then panel:Hide() end
        UpdateButtons()
    else                                                 -- giriş ya da harita gibi sonradan yüklenen arayüz
        Attach()
        HookDisplay()
    end
end))

-- Ayarlar sayfasında "Görevleri kendiliğinden çevir" değişince açık görev hemen çevrilir ya da özgün
-- metnine döner.
local lastOn
TF.On("settings", function()
    local now = On()
    if now ~= lastOn then
        lastOn = now
        RefreshSoon()
    end
    Changed()                                            -- dil de değişmiş olabilir
end)

-- Ayarlar sayfasının "Görevler" bölümü için durum. load: kurulu paket henüz yüklenmediyse yüklenir
-- (görev açılınca zaten yüklenecek olan paket; sayısı ve sürümü ancak yüklenince bilinir).
function TF.QuestStatus(load)
    local db = type(_G.TranslateForeverDB) == "table" and _G.TranslateForeverDB or {}
    local key = ActiveLangKey()
    local lang = QuestLang()
    local status = { lang = lang, auto = On(), retail = IsRetailClient(), installed = InstalledPacks() }
    local bridge = not db.offlineAlways and db.bridgeMy
    if type(bridge) == "string" and bridge ~= "" then
        status.from = "bridge"
    elseif #status.installed == 1 then
        status.from = "pack"
    else
        status.from = "offline"
    end
    status.name = PACK_NAMES[lang] or TF.LanguageName(lang)
    if PACK_NAMES[lang] then status.packName = "TranslateQuest Forever " .. lang:upper() end
    for _, code in ipairs(status.installed) do
        if code == lang then status.packInstalled = true end
    end
    local packs = _G.TranslateForeverQuestPacks
    local pack = type(packs) == "table" and (packs[key] or packs[lang]) or nil
    if not pack and load and status.packInstalled then pack = QuestPack() end
    if type(pack) == "table" then
        status.count, status.build = tonumber(pack.count), pack.build
    end
    -- yazı tipi: oyunun kendisi (eksik harfler en yakın harfle) ya da açık lisanslı yazı tipi
    local letters = GAME_FONT_LETTERS[lang]
    if letters then
        status.font = next(letters) and "game-letters" or "game"
    elseif NO_BODY[lang] then
        status.font = "game"
    else
        status.font = "open"
    end
    local library = type(db.quests) == "table" and db.quests[lang]
    local count = 0
    if type(library) == "table" then
        for _ in pairs(library) do count = count + 1 end
    end
    status.library = count
    return status
end

-- Görev kütüphanesinden bu dildeki kayıtlı çevirileri siler (paketteki çeviriler kalır).
function TF.ClearQuestLibrary()
    local db = _G.TranslateForeverDB
    local removed = TF.QuestStatus().library
    if type(db) == "table" and type(db.quests) == "table" then db.quests[QuestLang()] = nil end
    for k in pairs(cache) do cache[k] = nil end
    for i = #cacheOrder, 1, -1 do cacheOrder[i] = nil end
    Refresh()
    Changed()
    return removed
end

--------------------------------------------------------------------------------------------
-- Başka eklentiler için: _G.TranslateForeverAPI
--------------------------------------------------------------------------------------------
-- Kendi görev sayfasını çizen eklenti (Navigator Forever) sayfanın özgün metinlerini verir, çevirilerini alır;
-- yazıları ve dil düğmesini kendisi çizer. Kütüphane, paket, köprü ve açık/kapalı ayarı oyunun kendi görev
-- pencereleriyle ortaktır. İşlev adları ve dönen değerler yayınlandıktan sonra değiştirilmez, yalnızca eklenir.
--   questID: görev numarası. texts: { title = , objective = , description = } özgün metinler (olmayan verilmez).
--   Quest(questID, texts) -> çeviriler (rol -> metin; oyunun yazı tipine uygun harflerle) ya da nil, ve durum:
--     "translated" tamamı çevrili, "partial" bir bölümünün çevirisi yok, "waiting" köprüden bekleniyor
--     (eldeki çeviriler yine döner), "none" çevirisi yok, "off" oyuncu özgün metni seçti.
--   ClickQuest(questID, texts, frame): dil düğmesine tıklandı; çevirir ya da özgün metne döner. frame: sayfanın
--     çerçevesi, bir sorun olursa not paneli onun yanında açılır.
--   QuestTag() -> "TR". QuestTip(questID, texts) -> düğmenin ipucu (satırlar; ilki başlık).
--   QuestFont() -> dilin harfleri oyunun yazı tipinde yoksa kullanılacak dosya ve büyütme, varsa nil.
--   OnQuestChange(fn): çeviri gelince ya da ayar değişince fn() çağrılır; açık sayfa yeniden çizilmelidir.
local API = { version = 1 }
_G.TranslateForeverAPI = API

local API_ROLES = { "title", "objective", "description" }
local apiKey                     -- en son çizilen sayfanın anahtarı
local apiFrames = {}

local function ApiPage(questID, texts)
    if TF.IsSecret(questID) or not tonumber(questID) or type(texts) ~= "table" then return nil end
    local own, parts = {}, {}
    for _, role in ipairs(API_ROLES) do
        local text = texts[role]
        if not TF.IsSecret(text) and type(text) == "string" then own[role] = text end
        parts[#parts + 1] = { role }
    end
    local source = { name = "api", id = tonumber(questID), parts = parts, side = "map",
                     api = function(role) return own[role] end }
    local items, text, key = Collect(source)
    if text == "" then return nil end
    return source, items, text, key
end

-- Sayfanın çevirisi, eksik bölüm sayısı ve eksik bölümün tıklamayla istenip istenmeyeceği (bkz. RestWanted).
local function ApiLookup(source, items, text, key)
    local translated, missing = Lookup(source, items, text)
    local rest = translated and missing > 0 and asked[key] ~= "click" and TF.BridgeAlive()
    return translated, missing, rest and true or false
end

function API.Quest(questID, texts)
    local source, items, text, key = ApiPage(questID, texts)
    apiKey = key
    if not source then return nil, "none" end
    if not On() then return nil, "off" end
    local translated, missing = ApiLookup(source, items, text, key)
    local busy = waiting and waiting.key == key and "waiting"
    if not translated then return nil, busy or "none" end
    local _, _, letters = FontFor("description")
    local out = {}
    for role, value in pairs(translated) do
        for from, to in pairs(letters or {}) do value = value:gsub(from, to) end
        out[role] = value
    end
    return out, busy or (missing > 0 and "partial" or "translated")
end

function API.ClickQuest(questID, texts, frame)
    local source, items, text, key = ApiPage(questID, texts)
    if not source then return end
    apiKey = key
    local translated, missing, rest = ApiLookup(source, items, text, key)
    if On() and translated and not rest then
        HideNote()
        SetOn(false)
        return
    end
    SetOn(true)
    if (translated and missing == 0) or (waiting and waiting.key == key) then return end
    source.anchor = type(frame) == "table" and frame or UIParent
    -- IsVisible: sayfa haritanın içindedir, harita kapanınca kendisi "gösteriliyor" kalır.
    source.showing = function() return apiKey == key and Call(source.anchor.IsVisible, source.anchor) and true or false end
    if not apiFrames[source.anchor] and source.anchor ~= UIParent and source.anchor.HookScript then
        apiFrames[source.anchor] = true
        source.anchor:HookScript("OnHide", function(self)
            if panel and panel.source == self then panel:Hide() end
        end)
    end
    PackHint()
    asked[key] = "click"
    Request(source, items, text, key, true, translated)
end

function API.QuestTag() return QuestLang():upper() end

function API.QuestTip(questID, texts)
    local source, items, text, key = ApiPage(questID, texts)
    if not source or not On() then return TipLines(false) end
    local translated, _, rest = ApiLookup(source, items, text, key)
    return TipLines(translated, rest)
end

function API.QuestFont()
    local font, grow = FontFor("description")
    if font then return font, grow end
end

function API.OnQuestChange(fn)
    if type(fn) == "function" then watchers[#watchers + 1] = TF.Safe(fn) end
end

TF.QuestPanel = function() return panel end              -- testler için
TF.QuestButtons = buttons
TF.QuestRefresh = Refresh
TF.QuestPack = QuestPack
