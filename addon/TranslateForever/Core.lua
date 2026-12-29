-- TranslateForever: sohbet çeviri köprüsü.
--
-- Eklentiler internete çıkamaz. Bu yüzden:
--   Oyun -> uygulama : çevrilecek metin, oyun penceresinin sol üst köşesinde kısa süre gösterilen
--                      renkli bir piksel karesine kodlanır; masaüstü uygulaması onu ekrandan okur.
--   Uygulama -> oyun : uygulama çeviriyi panoya koyup oyuna Ctrl+V ve Enter yollar; metin ya
--                      sohbet kutusuna (giden mesaj) ya da gizli alıcı kutusuna (gösterilecek
--                      çeviri) düşer. "Tuş gönderimi" kapalıysa çeviri panoda / masaüstü
--                      penceresinde kalır.

local ADDON_NAME = ...
local TF = {}
_G.TranslateForever = TF

local DB                                         -- kayıtlı ayarlar (ADDON_LOADED ile gelir)

-- Arayüz yazıları kaynakta Türkçedir; dil İngilizce seçiliyse Locale.lua'daki karşılığı gösterilir.
local EN = (TranslateForeverLocale and TranslateForeverLocale.en) or {}
local function T(text)
    if DB and DB.uiLanguage == "en" then return EN[text] or text end
    return text
end
TF.T = T

-- Sürüm numarası .toc dosyasındaki "## Version" satırından gelir (pencere başlığında ve ayar sayfasında görünür).
local GetMetadata = (C_AddOns and C_AddOns.GetAddOnMetadata) or GetAddOnMetadata
local okVersion, version = pcall(function() return GetMetadata and GetMetadata(ADDON_NAME, "Version") end)
TF.VERSION = okVersion and type(version) == "string" and version or ""

--------------------------------------------------------------------------------------------
-- Piksel protokolü (app/bridge.py ile birebir aynı olmalı)
--------------------------------------------------------------------------------------------
local COLS, MAX_ROWS, CELL = 64, 16, 4          -- hücre ızgarası; CELL = fiziksel piksel
local LOCATOR = { 7, 0, 4, 2, 1, 0, 7, 0 }      -- beyaz, siyah, kırmızı, yeşil, mavi, siyah, beyaz, siyah
local HEADER_BYTES, CRC_BYTES = 4, 2
local MAX_PAYLOAD = math.floor((COLS * MAX_ROWS - #LOCATOR) * 3 / 8) - HEADER_BYTES - CRC_BYTES
local HOLD = 0.30                               -- bir karenin ekranda kalma süresi (sn)
-- Kare her zaman oyun penceresinin sol üst köşesinde, oyundaki bütün çerçevelerin üstünde gösterilir.
-- (Önceki sürümlerdeki üst kenar şeridi bazen okunamıyordu; köprü onu eski eklentiler için hâlâ okur.)

local KIND_INCOMING = 1          -- "etiket\nyazan\nmetin": çevir, masaüstü penceresinde göster
local KIND_OUTGOING = 2          -- "etiket\nmetin": çevir, panoya koy
local KIND_PING = 3
local KIND_OUTGOING_AUTO = 4     -- "etiket\nönek\nmetin": çevir, sohbet kutusuna "önek çeviri" yazıp gönder
local KIND_REQUEST = 5           -- "no\nhedef\netiket\nmetin": çevir, "[[TF:no]]çeviri" olarak geri yapıştır
local KIND_APP_TOGGLE = 6        -- masaüstü penceresini göster/gizle
local KIND_TYPE = 7              -- "satır": köprü sohbet kutusunu açıp satırı yazar ve gönderir (çeviri yok)
local KIND_PART = 8              -- "no\nsıra\ntoplam\nparça": tek kareye sığmayan isteğin bir parçası;
                                 -- köprü parçaları birleştirip KIND_REQUEST gibi işler (görev çevirisi)
local KIND_LANGS = 9             -- "benim dilim\noyun dili": dilleri eklenti seçer, köprü kendi ayarını buna
                                 -- göre düzeltir (eski köprü bu türü tanımaz, kareyi okumadan atlar)
local KIND_CANCEL = 10           -- "no" (her satırda bir): bu isteklerden vazgeçildi, çeviriyi oyuna yazma
                                 -- (eski köprü bu türü de tanımaz ve yanıtı yine yazar)
-- İstek numarasının sonundaki işaretler ("12CL"); her köprü numarayı yanıtta olduğu gibi geri yazar.
-- "L": yanıtta iki dil de yazılsın, "[[TF:12CL:tr>ru]]". "C": eklenti isteği iptal edebilir; KIND_CANCEL'ı
-- bilen köprü yanıtın sonuna ":c" koyar ("[[TF:12CL:tr>ru:c]]").
local REQUEST_FLAGS = "CL"

local RETURN_MARK = "[[TF:"            -- "[[TF:no]]çeviri": alıcı kutusuna dönen yanıt
local RAW_MARK = "[[TF>]]"              -- "[[TF>]]metin": köprünün yazdığı hazır çeviri; işaret silinip olduğu gibi gönderilir
local TYPED_MARK = " [[TF>%d]]"         -- giden mesajın kanal önekine eklenir ("/p [[TF>7]]"): köprünün her sürümü satırı
                                        -- "önek çeviri" diye yazdığından işaret çevirinin başında geri gelir
local RETURN_WAIT = 6.5          -- geri dönüş en fazla bu kadar beklenir (sn); RETRY_AT'te yinelenen kareye
                                 -- köprünün yanıt süresi (3,3 sn) ve karenin görünme süresi kadar yer kalır
local LONG_WAIT = 15             -- uzun metin (görev) çevirisi, parçalar gösterildikten sonra en fazla bu kadar beklenir
local LONG_LIMIT = 2400          -- uzun istekte gönderilen en fazla bayt
local QUIET_WAIT = 4             -- kullanıcının tıklamadığı istek klavyeyi bu kadar tutar (sn), sonra iptal edilir
local ALIVE_FRESH = 120          -- köprü bu süre içinde yanıt verdiyse çalışıyor sayılır (sn)
local TYPE_WAIT = 7              -- köprünün sohbete yazması en fazla bu kadar beklenir (sn)
local RETRY_AT = 2.5             -- köprü bu sürede yanıt vermediyse giden mesajın ya da isteğin karesi bir kez daha gösterilir
local OUT_HOLD = 0.6             -- giden mesajın karesi daha uzun görünür: köprünün kaçırma olasılığı azalır
local RETRY_MARK = "\226\134\187 "    -- "↻ ": yinelenen karenin etiketinin başında
local PASTE_WAIT = 45            -- pano modunda çeviriyi elle yapıştırmak için tanınan süre (sn)
local APP_RETRY = 60             -- yanıt vermeyen uygulama bu süre boyunca yeniden denenmez (sn)

local band, bxor, lshift, rshift = bit.band, bit.bxor, bit.lshift, bit.rshift

-- CRC-16/CCITT-FALSE (Python: binascii.crc_hqx(data, 0xFFFF))
local function Crc16(s)
    local crc = 0xFFFF
    for i = 1, #s do
        crc = bxor(crc, lshift(s:byte(i), 8))
        for _ = 1, 8 do
            if band(crc, 0x8000) ~= 0 then
                crc = band(bxor(lshift(crc, 1), 0x1021), 0xFFFF)
            else
                crc = band(lshift(crc, 1), 0xFFFF)
            end
        end
    end
    return crc
end

-- Hücre değerleri dizisi döndürür: her hücre 0..7 (R=4, G=2, B=1).
local function Encode(kind, seq, payload)
    local body = string.char(kind, seq, rshift(#payload, 8), band(#payload, 255)) .. payload
    local crc = Crc16(body)
    body = body .. string.char(rshift(crc, 8), band(crc, 255))

    local cells = {}
    for i = 1, #LOCATOR do cells[i] = LOCATOR[i] end
    local acc, nbits = 0, 0
    for i = 1, #body do
        acc = acc * 256 + body:byte(i)
        nbits = nbits + 8
        while nbits >= 3 do
            nbits = nbits - 3
            local unit = 2 ^ nbits
            local sym = math.floor(acc / unit)
            cells[#cells + 1] = sym
            acc = acc - sym * unit
        end
    end
    if nbits > 0 then cells[#cells + 1] = acc * 2 ^ (3 - nbits) end
    return cells
end

-- Bir UTF-8 karakterini ortadan bölmeden en fazla n bayta kısaltır.
local function Utf8Cut(s, n)
    if #s <= n then return s end
    while n > 0 do
        local b = s:byte(n + 1)
        if b < 128 or b >= 192 then break end
        n = n - 1
    end
    return s:sub(1, n)
end

-- Renk kodlarını, bağlantıları ve simgeleri atıp düz metni bırakır.
local function Clean(s)
    s = s:gsub("|c%x%x%x%x%x%x%x%x", "")
    s = s:gsub("|cn[^:|]*:", "")
    s = s:gsub("|r", "")
    s = s:gsub("|H.-|h(.-)|h", "%1")
    s = s:gsub("|T.-|t", "")
    s = s:gsub("|A.-|a", "")
    s = s:gsub("|K.-|k", "")
    s = s:gsub("||", "|")
    s = s:gsub("%c", " ")
    return s
end

-- Eşya, görev, büyü... bağlantıları çevrilmez. Çeviriye yalnızca görünen adları ([Ad]) gider; çeviri
-- bu adları olduğu gibi bırakır, dönen metinde ad yeniden bağlantının kendisiyle değiştirilir.
-- Bağlantı, önündeki renk koduyla (|cffxxxxxx ya da |cnIQ3:) ve sonundaki |r ile birlikte alınır.
local function FindLinks(text)
    local links, pos = {}, 1
    while true do
        local s, e = text:find("|H.-|h.-|h", pos)
        if not s then break end
        local full, before = text:sub(s, e), text:sub(1, s - 1)
        local color = before:match("|c%x%x%x%x%x%x%x%x$") or before:match("|cn[^:|]*:$")
        if color and text:sub(e + 1, e + 2) == "|r" then full = color .. full .. "|r" end
        links[#links + 1] = { link = full, shown = full:match("|H.-|h(.-)|h") }
        pos = e + 1
    end
    return links
end

-- Mesaj bağlantılardan başka bir şey içermiyor mu (yalnızca boşluk ve noktalama)?
local function OnlyLinks(text)
    if not text:find("|H", 1, true) then return false end
    local rest = Clean((text:gsub("|H.-|h.-|h", "")))
    return not rest:find("[%w\128-\255]")
end

-- Çeviride görünen adları ([Speedsteel Rapier]) asıl mesajdaki bağlantılarla değiştirir. Servis tek bir adı
-- çevirdiyse ("[Başbüyücü Kemeri]") yeri köşeli ayraçtan bellidir. Birkaç adı çevirdiyse dokunulmaz: çeviride
-- sıraları değişmiş olabilir.
local function RestoreLinks(result, source)
    local BRACKETS = "%[[^%[%]]+%]"
    local links, saved, lost = FindLinks(source), {}, {}
    local _, before = Clean(source):gsub(BRACKETS, "")
    local _, after = result:gsub(BRACKETS, "")
    for i, item in ipairs(links) do
        saved[i] = item.link
        local s, e
        if item.shown and item.shown ~= "" then s, e = result:find(item.shown, 1, true) end
        if s then
            result = result:sub(1, s - 1) .. "\1" .. i .. "\1" .. result:sub(e + 1)
        else
            lost[#lost + 1] = i
        end
    end
    if #lost == 1 and before == #links and after == #links then    -- ayraçlı her yazı bir bağlantıydı
        local changed, count = result:gsub(BRACKETS, "\1" .. lost[1] .. "\1")
        if count == 1 then result = changed end
    end
    return (result:gsub("\1(%d+)\1", function(n) return saved[tonumber(n)] end))
end
TF.RestoreLinks = RestoreLinks

-- Dışarıdan gelen metni sohbette/pencerede güvenle göstermek için kaçış karakterini etkisizleştirir.
local function Escape(s)
    return (s:gsub("|", "||"))
end

-- Çeviri servisleri "half-done" gibi yerlerde dizgi karakteri yazabilir (bölünmez tire U+2011, dar
-- boşluk U+202F...). Oyunun yazı tipi U+2011 yerine kutu gösterir. Bu türden karakterlerin yerine
-- klavyedeki karşılıkları kullanılır. Programdaki GAME_CHARS ile aynıdır (app/translator.py; test karşılaştırır).
local GAME_CHARS = {
    ["\226\128\144"] = "-", ["\226\128\145"] = "-", ["\226\128\146"] = "-",   -- U+2010, U+2011, U+2012
    ["\226\136\146"] = "-",                                                    -- U+2212 eksi işareti
    ["\226\128\175"] = " ",                                                    -- U+202F dar boşluk
    ["\194\173"] = "", ["\226\128\139"] = "", ["\226\129\160"] = "", ["\239\187\191"] = "",   -- U+00AD, U+200B, U+2060, U+FEFF
}
for b = 130, 138 do GAME_CHARS["\226\128" .. string.char(b)] = " " end          -- U+2002-U+200A boşluklar

local function GameText(s)
    return (s:gsub("[\194\226\239][\128-\191]+", GAME_CHARS))
end

TF.Encode, TF.Clean, TF.Utf8Cut, TF.Escape, TF.MAX_PAYLOAD = Encode, Clean, Utf8Cut, Escape, MAX_PAYLOAD
TF.GameText = GameText
TF.LONG_LIMIT = LONG_LIMIT

--------------------------------------------------------------------------------------------
-- Piksel karesi
--------------------------------------------------------------------------------------------
local bridge = CreateFrame("Frame", "TranslateForeverBridge", UIParent)
bridge:SetFrameStrata("TOOLTIP")
bridge:SetFrameLevel(9000)                          -- başka eklentilerin ipucu ve pencereleri kareyi örtmesin
bridge:Hide()

local textures = {}
local queue = {}
local remaining = 0
local seq = 0

-- Kareyi, UI ölçeği ne olursa olsun 1 birim = 1 fiziksel piksel olacak şekilde yerleştirir.
local function Layout()
    local _, height = GetPhysicalScreenSize()
    if not height or height <= 0 then return end
    local scale = (768 / height) / UIParent:GetEffectiveScale()
    bridge:SetScale(scale)
    bridge:ClearAllPoints()
    bridge:SetPoint("TOPLEFT", UIParent, "TOPLEFT", 0, 0)
end

local function Texture(owner, list, i, cols, size, relayout)
    local tex = list[i]
    if not tex then
        tex = owner:CreateTexture(nil, "ARTWORK")
        if tex.SetSnapToPixelGrid then tex:SetSnapToPixelGrid(false) end
        if tex.SetTexelSnappingBias then tex:SetTexelSnappingBias(0) end
        tex:SetSize(size, size)
        list[i] = tex
        relayout = true
    end
    if relayout then
        tex:ClearAllPoints()
        tex:SetPoint("TOPLEFT", owner, "TOPLEFT", ((i - 1) % cols) * size, -math.floor((i - 1) / cols) * size)
    end
    return tex
end

local function Paint(owner, list, cells, cols, size)
    local rows = math.ceil(#cells / cols)
    local total = rows * cols
    local relayout = list.cols ~= cols          -- pencere genişliği değişti: hücreler yeniden dizilir
    list.cols = cols
    owner:SetSize(cols * size, rows * size)
    for i = 1, total do
        local v = cells[i] or 0
        local tex = Texture(owner, list, i, cols, size, relayout)
        tex:SetColorTexture(v >= 4 and 1 or 0, v % 4 >= 2 and 1 or 0, v % 2, 1)
        tex:Show()
    end
    for i = total + 1, #list do list[i]:Hide() end
end

local showing                                    -- ekrandaki karenin sahibi (istek no) ya da nil
local function ShowNext()
    local item = table.remove(queue, 1)
    showing = item and item.owner
    if not item then
        bridge:Hide()
        return
    end
    Paint(bridge, textures, item.cells, COLS, CELL)
    remaining = item.hold
    bridge:Show()
    bridge:Raise()
end

bridge:SetScript("OnUpdate", function(_, elapsed)
    remaining = remaining - elapsed
    if remaining <= 0 then ShowNext() end
end)

-- hold verilirse (tanılama karesi) kare o kadar, yoksa HOLD kadar ekranda kalır. owner: karenin ait
-- olduğu isteğin numarası (iptal edilirse gösterilmemiş kareleri atılır).
local function SendToApp(kind, payload, hold, owner)
    seq = seq % 255 + 1
    queue[#queue + 1] = { cells = Encode(kind, seq, Utf8Cut(payload, MAX_PAYLOAD)), hold = hold or HOLD, owner = owner }
    if not bridge:IsShown() then
        Layout()
        ShowNext()
    end
end

-- İptal edilen isteğin sıradaki kareleri atılır; ekrandaki karesi de süresini doldurmadan kalkar.
local function DropFrames(owner)
    for i = #queue, 1, -1 do
        if queue[i].owner == owner then table.remove(queue, i) end
    end
    if showing == owner then remaining = 0 end
end

-- Bir karenin en çok ne kadar ekranda kalacağı (istek bekleme süreleri için).
local function FrameTime()
    return HOLD
end

-- Tek kareye sığmayan isteği UTF-8 karakterlerini bölmeden parçalara ayırıp sırayla gösterir.
-- Her parça "no\nsıra\ntoplam\nparça" biçimindedir; parça sayısını döndürür.
local function SendLong(id, payload)
    local size = MAX_PAYLOAD - 16                    -- "no\nsıra\ntoplam\n" başlığına yer kalsın
    local parts, i = {}, 1
    while i <= #payload do
        local piece = Utf8Cut(payload:sub(i), size)
        if piece == "" then break end
        parts[#parts + 1] = piece
        i = i + #piece
    end
    for n, piece in ipairs(parts) do
        SendToApp(KIND_PART, id .. "\n" .. n .. "\n" .. #parts .. "\n" .. piece, nil, id)
    end
    return #parts
end

--------------------------------------------------------------------------------------------
-- Yardımcılar
--------------------------------------------------------------------------------------------
local playerGUID

-- Arayüz (UI.lua) bu olayları dinler: "original", "translation", "bridge", "settings", "replies", "notify".
local listeners = {}
function TF.On(event, fn)
    listeners[event] = listeners[event] or {}
    table.insert(listeners[event], fn)
end
local function Fire(event, ...)
    for _, fn in ipairs(listeners[event] or {}) do fn(...) end
end

local function PrintChat(msg)
    DEFAULT_CHAT_FRAME:AddMessage("|cff5fb4d6TranslateForever:|r " .. msg)
end

-- Bilgi ve uyarılar sohbeti kaydırmasın diye ekranın üstünde kısa süre görünen bildirimle verilir.
local function Print(msg)
    if listeners.notify then Fire("notify", msg) else PrintChat(msg) end
end
TF.Print = Print
TF.PrintChat = PrintChat

-- Eklentinin kendi hataları oyunda görünmez; yakalanıp kaydedilir (TranslateForeverDB.errors) ve
-- bildirimle gösterilir. fallback: hata olursa döndürülecek değer.
local function Remember(message)
    if not DB then return end
    DB.errors = DB.errors or {}
    table.insert(DB.errors, 1, (date and date("%H:%M:%S ") or "") .. message)
    DB.errors[21] = nil
end

local function Safe(fn, fallback)
    return function(...)
        local results = { pcall(fn, ...) }
        if results[1] then return unpack(results, 2) end
        local message = tostring(results[2])
        if TF.rethrow then error(message, 0) end          -- testlerde hata gizlenmez
        Remember(message)
        Print(T("|cffdd6666Hata:|r ") .. message:gsub("|", "||"))
        return fallback
    end
end
TF.Safe = Safe

local function IsSecret(v)
    return type(issecretvalue) == "function" and issecretvalue(v)
end
TF.IsSecret = IsSecret

local function CharCount(s)
    return strlenutf8 and strlenutf8(s) or #s
end

local LABELS = {
    SAY = "Say", YELL = "Yell", EMOTE = "Emote", WHISPER = "Whisper", BN_WHISPER = "BNet",
    PARTY = "Party", PARTY_LEADER = "Party", RAID = "Raid", RAID_LEADER = "Raid",
    RAID_WARNING = "Raid Warning", INSTANCE_CHAT = "Instance", INSTANCE_CHAT_LEADER = "Instance",
    GUILD = "Guild", OFFICER = "Officer", CHANNEL = "Channel",
}

--------------------------------------------------------------------------------------------
-- Geri dönüş kanalı: uygulama çeviriyi gizli alıcı kutusuna yapıştırır
--------------------------------------------------------------------------------------------
local receiver = CreateFrame("EditBox", "TranslateForeverReceiver", UIParent)
receiver:SetSize(10, 10)
receiver:SetPoint("TOPLEFT", UIParent, "TOPLEFT", 0, 0)
receiver:SetAlpha(0)
receiver:SetAutoFocus(false)
receiver:EnableMouse(false)
receiver:SetFontObject(ChatFontNormal)
receiver:SetMaxLetters(0)
receiver:Hide()

local pending, pendingCount, lastRequest = {}, 0, 0
local appDownAt             -- uygulamanın yanıt vermediği an; APP_RETRY boyunca yeniden denenmez

-- Masaüstü köprüsü (TranslateForever.exe) çalışmıyorsa eklenti çeviri yapamaz ve sohbete yazamaz.
-- Bunu kullanıcıya açıkça söyleriz: ilk seferde (ve NOTICE_GAP'te bir) indirme adresiyle birlikte.
local DOWNLOAD_URL = "github.com/aktalaybilisim/TranslateForever"
local NOTICE_GAP = 300
local noticeAt

local function BridgeKnownDown()
    return appDownAt ~= nil and GetTime() - appDownAt < APP_RETRY
end
TF.BridgeKnownDown = function() return BridgeKnownDown() end

local aliveAt                     -- köprünün en son yanıt verdiği an; yanıt vermediği görülünce silinir
local quietFailed = false         -- kendiliğinden gönderilen son istek yanıtsız kaldı

local function BridgeDown()
    appDownAt = GetTime()
    aliveAt = nil                 -- yeniden yanıt verene kadar kendiliğinden istek gönderilmez (TF.BridgeAlive)
    Fire("bridge", false)
end

local function BridgeUp()
    appDownAt = nil
    aliveAt = GetTime()
    quietFailed = false
    Fire("bridge", true)
end

-- short: uzun uyarı yakın zamanda gösterildiyse onun yerine verilecek kısa bildirim.
local function BridgeNotice(short)
    local now = GetTime()
    if not noticeAt or now - noticeAt > NOTICE_GAP then
        noticeAt = now
        Print(T("|cffdd6666Masaüstü programı yanıt vermiyor.|r Çeviri ve hazır mesajlar için bilgisayarda TranslateForever.exe çalışıyor olmalı ve penceresi oyunun sol üst köşesini örtmemeli. İndirme: ")
            .. DOWNLOAD_URL)
    elseif short then
        Print(short)
    end
end

-- Çevrimdışı çeviri (Offline.lua, eklentinin içindeki sözlük): "her zaman çevrimdışı" seçiliyse ya da
-- köprü yanıt vermiyorsa kullanılır. Diller DB.offlineMy (benim dilim) ve DB.offlineGame (oyun dili).
local function OfflineAlways() return DB and DB.offlineAlways and true or false end
local function UseOffline() return OfflineAlways() or BridgeKnownDown() end
TF.UseOffline = UseOffline

-- Köprü bu oturumda yanıt verdi ve şu an kapalı bilinmiyor. Kullanıcının tıklamadığı (kendiliğinden) istekler
-- yalnızca o zaman gönderilir: programı kullanmayan oyuncu boşuna bekletilmez, uyarı da görmez.
function TF.BridgeAlive()
    return aliveAt ~= nil and not UseOffline()
end

-- Kendiliğinden istek gönderilebilir mi: biri yanıtsız kaldıysa, köprü yeniden yanıt verene kadar hayır.
function TF.QuietAllowed()
    return TF.BridgeAlive() and not quietFailed
end

-- Köprü az önce yanıt verdi: sohbete yazılamayan bir satır onun kapalı olduğunu göstermez.
local function BridgeFresh()
    return aliveAt ~= nil and GetTime() - aliveAt < ALIVE_FRESH
end

-- Benim dilimden oyun diline: çeviri ve kapsama (0-1); sözlükte hiçbir şey yoksa nil.
-- Gelen çeviri cümle olarak kullanılabilir mi, Offline.Whole söyler; kullanılamazsa yalnızca tanınan
-- sözcüklerin anlamları gösterilir. Giden mesajda ayrıca sözcüklerin en az OUTGOING_FULL'u tanınmalıdır:
-- kendi mesajınızdaki bilinmeyen sözcük çoğunlukla bir ad değil, sözlükte olmayan bir sözcüktür
-- ("kılıç satan var mı" -> "anyone selling kılıç" gönderilmez, mesaj yazıldığı gibi gider).
local OUTGOING_FULL = 0.8
local function OfflineToGame(text)
    if not (TF.Offline and DB) then return nil, 0 end
    return TF.Offline.Translate(text, DB.offlineMy, DB.offlineGame)
end
TF.OfflineToGame = OfflineToGame

-- Köprü açıkken de servise sorulmayan iki yol (anında gelir, çeviri servisi ve token harcanmaz):
--   1. Sözlük cümlesi: sözlüğün baştan sona tanıdığı kısa mesaj ("selam", "need tank for sm", "ty"),
--      Offline.Translate'in son dönüşü. Dil sözlükte yoksa bu yol kullanılmaz.
--   2. Çeviri belleği: köprünün yaptığı kısa çeviriler hesap genelinde saklanır (DB.memory); aynı mesaj
--      yeniden yazılınca ya da başka satırda tıklanınca buradan gelir. Bağlantı içeren ya da uzun mesaj
--      saklanmaz.
-- Gelen mesajın hedefi köprünün bildirdiği "kendi dilim"dir (DB.bridgeMy). Giden mesajda ikisi yalnızca
-- ProgramFollows() iken kullanılır: diller eklentide seçildi ve köprü onlara uyuyor, yani oyun dili
-- bilinir. Önceden oyun dilini yalnızca köprü biliyordu; programda Rusça seçiliyken sözlük "selam"ı
-- eklentinin dilinde, İngilizce gönderiyordu.
local function ProgramFollows()
    return DB ~= nil and DB.languagesSet == true and DB.bridgeFollows == true
end

local function MyLanguage()
    if not (TF.Offline and DB) then return nil end
    local my = DB.bridgeMy or DB.offlineMy
    return TF.Offline.IS_LANG[my] and my or nil
end

local function PhraseToMine(text)
    local my = MyLanguage()
    if not my or TF.Offline.TooLong(text) then return nil end   -- uzun mesajda sözlük boşuna taranırdı (oyun takılır)
    local result, _, _, _, _, _, phrase = TF.Offline.Incoming(text, my)
    if result and phrase and result:find("%S") then return result end   -- karşılığı boş olan sözcükler de var ("the")
    return nil
end

-- Köprü çeviremeyince yanıt olarak "(çeviri yapılamadı: neden)" yazar (İngilizce arayüzde "(translation
-- failed: ...)"). Bu bir çeviri değildir: saklanmaz, metnin yerine de yazılmaz.
local function Failed(result)
    return result:find("^%s*%(çeviri yapılamadı:") ~= nil or result:find("^%s*%(translation failed:") ~= nil
end
TF.Failed = Failed

local MEMORY_MAX, MEMORY_TEXT = 600, 120     -- en fazla bu kadar çeviri; en fazla bu kadar baytlık mesaj

-- Yalnızca A-Z küçültülür: string.lower sistemin diline göre UTF-8 baytlarını bozabilir ("ı" -> geçersiz)
local function LowerAscii(text)
    return (text:gsub("[A-Z]", string.lower))
end

-- Büyük/küçük harf ve boşluk farkı olmadan karşılaştırmak için
local function Plain(text)
    return LowerAscii(text:gsub("^%s+", ""):gsub("%s+$", ""):gsub("%s+", " "))
end

local function MemoryKey(direction, text)
    if not DB or type(text) ~= "string" or #text > MEMORY_TEXT or text:find("|", 1, true) then return nil end
    local plain = Plain(text)
    if plain == "" then return nil end
    -- Giden çevirinin dili, köprü eklentinin dillerine uyuyorsa bilinir: anahtarda iki dil de durur
    -- ("out:tr>ru:selam"). Yoksa yalnızca kendi dilim (dili bilinmeyen eski kayıtlar gibi).
    local langs = DB.bridgeMy or ""
    if direction == "out" and ProgramFollows() then langs = DB.offlineMy .. ">" .. DB.offlineGame end
    return direction .. ":" .. langs .. ":" .. plain
end

local function MemoryGet(direction, text)
    local key = MemoryKey(direction, text)
    local memory = DB and DB.memory
    if not key or type(memory) ~= "table" or type(memory.entries) ~= "table" then return nil end
    local known = memory.entries[key]
    if known and Failed(known) then return nil end         -- önceki sürümler hata yazısını da saklıyordu
    return known
end

-- direction: "in" (gelen mesaj, kendi dilime) ya da "out" (giden mesaj, oyun diline)
local function MemoryPut(direction, text, result)
    local key = MemoryKey(direction, text)
    if not key or type(result) ~= "string" or not result:find("%S") or #result > 255 or Failed(result) then return end
    local memory = DB.memory
    if type(memory) ~= "table" or type(memory.entries) ~= "table" or type(memory.order) ~= "table" then
        memory = { entries = {}, order = {} }
        DB.memory = memory
    end
    if memory.entries[key] == nil then
        memory.order[#memory.order + 1] = key
        while #memory.order > MEMORY_MAX do                -- en eskisi çıkar
            memory.entries[table.remove(memory.order, 1)] = nil
        end
        memory.entries[key] = result
        Fire("memory")
        return
    end
    memory.entries[key] = result
end

-- Giden mesajın servise sorulmadan çevirisi (bellekten ya da sözlük cümlesi); yoksa nil.
local function OutgoingShortcut(text)
    if not (TF.Offline and ProgramFollows()) then return nil end
    local known = MemoryGet("out", text)
    if known then return known end
    if DB.offlineMy == DB.offlineGame or TF.Offline.TooLong(text) then return nil end
    local result, _, _, _, _, phrase = TF.Offline.Translate(text, DB.offlineMy, DB.offlineGame)   -- sözlükte yoksa nil
    if result and phrase then return result end
    return nil
end

-- Önceki sürümlerin kaydettiği çevirilerde oyunun gösteremediği karakterler kalmış olabilir.
local function CleanSaved()
    local entries = type(DB.memory) == "table" and DB.memory.entries
    if type(entries) == "table" then
        for key, text in pairs(entries) do
            if type(text) == "string" then entries[key] = GameText(text) end
        end
    end
    for _, item in ipairs(type(DB.userPhrases) == "table" and DB.userPhrases or {}) do
        for lang, text in pairs(item) do
            if type(text) == "string" then item[lang] = GameText(text) end
        end
    end
end

function TF.MemoryCount()
    local memory = DB and DB.memory
    return (type(memory) == "table" and type(memory.order) == "table") and #memory.order or 0
end

function TF.ClearMemory()
    local removed = TF.MemoryCount()
    if DB then DB.memory = nil end
    Fire("settings")
    return removed
end

-- Bellekteki çeviriler kendi sözlüğüne eklenir (DB.userPhrases): masaüstü programı kapalıyken de
-- çevrilir, Sözlük penceresinde görünür, bellek temizlense de kalır. Dil: giden mesajda kaynak benim
-- dilim, çevirinin dili tahmin edilir (bulunamazsa sözlüğün oyun dili); gelen mesajda tersi.
-- Dil tahmini yavaştır (metin sözlüğün bütün dillerinde aranır): sözlükte olan kayıtlara hiç yapılmaz,
-- ötekilerde oyun takılmasın diye karede en çok DETECT_STEP kez yapılır. Bitince done(yeni eklenen sayısı)
-- çağrılır. Döner: iş hemen bittiyse true, sonraki karelerde sürecekse (ya da zaten sürüyorsa) false.
local DETECT_STEP = 2
local adding = false
function TF.AddMemoryToDictionary(done)
    if adding then return false end
    local Offline = TF.Offline
    local memory = DB and DB.memory
    if not Offline or type(memory) ~= "table" or type(memory.entries) ~= "table" then
        if done then done(0) end
        return true
    end
    if type(DB.userPhrases) ~= "table" then DB.userPhrases = {} end
    local list, have = DB.userPhrases, {}
    for _, item in ipairs(list) do
        for lang, text in pairs(item) do
            if type(text) == "string" then have[lang .. ":" .. LowerAscii(text)] = true end
        end
    end
    local game, added, detected = DB.offlineGame, 0, 0
    local function Detect(text)
        detected = detected + 1
        return Offline.Detect(text, game) or game
    end
    local function Known(source)                     -- gelen mesajın dili henüz bilinmez: hepsine bakılır
        for _, lang in ipairs(Offline.LANGS) do
            if have[lang .. ":" .. source] then return true end
        end
        return false
    end
    local function Add(key)
        local direction, langs, source = key:match("^(%a+):([^:]*):(.*)$")
        local mine, theirs = (langs or ""):match("^([^>]*)>?(.*)$")   -- "tr" ya da "tr>ru" (oyun dili biliniyordu)
        local result = memory.entries[key]
        if mine == "" then mine = DB.offlineMy end     -- köprünün dili bilinmiyordu: eklentinin "benim dilim"i
        local from, to
        if not Offline.IS_LANG[mine] or type(result) ~= "string" then   -- köprünün dili sözlükte yok: eklenmez
            return
        elseif direction == "out" and not have[mine .. ":" .. source] then
            from, to = mine, (theirs ~= "" and theirs) or Detect(result)
            if to == from then to = game end
        elseif direction == "in" and not Known(source) then
            from, to = Detect(source), mine
            if from == to then from = game end
        end
        local usable = from and to and from ~= to and Offline.IS_LANG[from] and Offline.IS_LANG[to]
            and not (source .. result):find("[%%|]")
        if usable and not have[from .. ":" .. source] then
            have[from .. ":" .. source] = true
            list[#list + 1] = { [from] = source, [to] = result }
            added = added + 1
        end
    end
    local keys, at = {}, 0                            -- iş sürerken bellek değişebilir: sıranın kopyasıyla çalışılır
    for i, key in ipairs(memory.order or {}) do keys[i] = key end
    local Step
    Step = Safe(function()
        adding = false                                -- bir hata işi yarıda keserse düğme yeniden çalışsın
        detected = 0
        while at < #keys and detected < DETECT_STEP do
            at = at + 1
            Add(keys[at])
        end
        if at < #keys then
            adding = true
            C_Timer.After(0, Step)
            return
        end
        if added > 0 then
            Offline.SetUserPhrases(list)
            Fire("settings")
        end
        if done then done(added) end
    end)
    Step()
    return not adding
end

function TF.UserPhraseCount()
    return (DB and type(DB.userPhrases) == "table") and #DB.userPhrases or 0
end

-- Çeviri dilleri: masaüstü programındakilerin aynısı, aynı sırada (app/translator.py LANGUAGES; test
-- karşılaştırır). { kod, Türkçe adı, İngilizce adı }. Çevrimdışı sözlük bunların sekizini bilir
-- (Offline.LANGS); ötekiler yalnızca masaüstü programıyla çevrilir.
local LANGUAGES = {
    { "tr", "Türkçe", "Turkish" }, { "en", "İngilizce", "English" }, { "de", "Almanca", "German" },
    { "fr", "Fransızca", "French" }, { "es", "İspanyolca", "Spanish" }, { "pt", "Portekizce", "Portuguese" },
    { "it", "İtalyanca", "Italian" }, { "ru", "Rusça", "Russian" }, { "pl", "Lehçe", "Polish" },
    { "nl", "Felemenkçe", "Dutch" }, { "sv", "İsveççe", "Swedish" }, { "da", "Danca", "Danish" },
    { "no", "Norveççe", "Norwegian" }, { "fi", "Fince", "Finnish" }, { "cs", "Çekçe", "Czech" },
    { "hu", "Macarca", "Hungarian" }, { "ro", "Rumence", "Romanian" }, { "bg", "Bulgarca", "Bulgarian" },
    { "el", "Yunanca", "Greek" }, { "uk", "Ukraynaca", "Ukrainian" }, { "sr", "Sırpça", "Serbian" },
    { "hr", "Hırvatça", "Croatian" }, { "az", "Azerice", "Azerbaijani" }, { "kk", "Kazakça", "Kazakh" },
    { "ar", "Arapça", "Arabic" }, { "fa", "Farsça", "Persian" }, { "he", "İbranice", "Hebrew" },
    { "hi", "Hintçe", "Hindi" }, { "id", "Endonezce", "Indonesian" }, { "vi", "Vietnamca", "Vietnamese" },
    { "th", "Tayca", "Thai" }, { "zh-CN", "Çince (Basitleştirilmiş)", "Simplified Chinese" },
    { "zh-TW", "Çince (Geleneksel)", "Traditional Chinese" }, { "ja", "Japonca", "Japanese" },
    { "ko", "Korece", "Korean" },
}
TF.LANGUAGES = {}                                -- kodlar, sırayla (dil listesi düğmeleri)
local LANGUAGE_BY_CODE = {}
for _, language in ipairs(LANGUAGES) do
    TF.LANGUAGES[#TF.LANGUAGES + 1] = language[1]
    LANGUAGE_BY_CODE[language[1]] = language
end

function TF.IsLanguage(code) return LANGUAGE_BY_CODE[code] ~= nil end

function TF.LanguageName(code)
    local language = LANGUAGE_BY_CODE[code]
    if not language then return tostring(code) end
    return (DB and DB.uiLanguage == "en") and language[3] or language[2]
end

-- Yazılan dil kodunu tanır, büyük/küçük harf fark etmez ("zh-cn" -> "zh-CN"). Bilinmiyorsa nil.
function TF.LanguageCode(text)
    if type(text) ~= "string" then return nil end
    local wanted = LowerAscii(text)
    for _, code in ipairs(TF.LANGUAGES) do
        if LowerAscii(code) == wanted then return code end
    end
    return nil
end

--------------------------------------------------------------------------------------------
-- Diller eklentide seçilir; masaüstü programı onlara uyar
--------------------------------------------------------------------------------------------
-- DB.offlineMy (benim dilim) ve DB.offlineGame (oyun dili), programın 35 dilinden biridir. (Adları
-- eskidir: önceden yalnızca çevrimdışı sözlüğün diliydiler, programın dilleri kendi Ayarlar'ındaydı.)
-- DB.languagesSet: diller eklentide seçildi ya da ilk kez programdan alındı. O zamandan sonra eklenti
--   onları programa gönderir (KIND_LANGS: girişte, değişince, program yanlış bildirince) ve program
--   kendi ayarını buna göre düzeltir.
-- DB.bridgeFollows: son yanıtı dilleri yazan yeni program verdi. Eski program gönderilen dilleri
--   bilmez, kendi Ayarlar'ındakini kullanır.
local languagesAgainAt, languagesResentAt, oldProgramNoted

local function LanguagesPayload() return DB.offlineMy .. "\n" .. DB.offlineGame end

-- again: kare kaçırılmasın diye RETRY_AT sonra bir kez daha (o anki dillerle) gösterilir.
local function SendLanguages(again)
    if not (DB and DB.languagesSet) then return end
    SendToApp(KIND_LANGS, LanguagesPayload(), OUT_HOLD)
    if not again then return end
    local at = GetTime()
    languagesAgainAt = at
    C_Timer.After(RETRY_AT, function()
        if languagesAgainAt == at then SendToApp(KIND_LANGS, LanguagesPayload(), OUT_HOLD) end
    end)
end

-- Benim dilim ve oyun dilini seçer (nil olan değişmez). Döner: true ya da (dil tanınmadıysa) false.
function TF.SetLanguages(my, game)
    if not DB then return false end
    my, game = my or DB.offlineMy, game or DB.offlineGame
    if not (TF.IsLanguage(my) and TF.IsLanguage(game)) then return false end
    DB.offlineMy, DB.offlineGame, DB.languagesSet = my, game, true
    -- Program yeni dile geçer: sohbet etiketi ([BG]), görev dili ve bellek de hemen. Program eskiyse
    -- (dilleri bilmiyorsa) ilk yanıtı kendi dilini bildirir ve bu yeniden düzelir.
    DB.bridgeMy = my
    SendLanguages(true)
    Fire("settings")
    return true
end

-- Yanıttaki diller: "[[TF:12L:tr>ru]]" (game boşsa yanıtı eski program verdi ya da dil yazılmadı).
local function ProgramLanguages(my, game)
    if game == "" then
        if my == "" then return end                     -- dil yazılmayan yanıt: bilgi yok
        DB.bridgeFollows = false
        if DB.languagesSet and not oldProgramNoted then
            oldProgramNoted = true
            Print(T("Masaüstü programı eski sürüm: oyunda seçtiğiniz dilleri bilmiyor, kendi Ayarlar'ındakini kullanıyor. Güncelleyin: ")
                .. DOWNLOAD_URL)
        end
        return
    end
    DB.bridgeFollows = true
    if not DB.languagesSet then
        -- Önceki sürümlerde diller masaüstü programında seçiliyordu: ilk yanıtta oradakiler alınır.
        if TF.IsLanguage(my) and TF.IsLanguage(game) then
            DB.offlineMy, DB.offlineGame, DB.languagesSet = my, game, true
            Print(T("Diller masaüstü programından alındı: ") .. TF.LanguageName(my) .. " > " .. TF.LanguageName(game)
                .. T(". Artık oyunda seçilir: TranslateForever penceresi > Ayarlar."))
            Fire("settings")
        end
        return
    end
    if my ~= DB.offlineMy or game ~= DB.offlineGame then
        -- Program gönderilen kareyi kaçırdı ya da dil kendi penceresinden değiştirildi: oyundaki seçim geçerlidir.
        local now = GetTime()
        if not languagesResentAt or now - languagesResentAt > 10 then
            languagesResentAt = now
            SendLanguages()
        end
    end
end

local LOCALES = { trTR = "tr", deDE = "de", frFR = "fr", esES = "es", esMX = "es", itIT = "it", ptBR = "pt",
                  ptPT = "pt", ruRU = "ru", koKR = "ko", zhCN = "zh-CN", zhTW = "zh-TW" }
local function LocaleLanguage()
    local locale = type(GetLocale) == "function" and GetLocale() or ""
    return LOCALES[locale] or "en"
end

local function ReleaseReceiver()
    if pendingCount > 0 then return end
    receiver:SetText("")
    receiver:ClearFocus()
    receiver:Hide()
end

local quietRequest                -- bekleyen kendiliğinden isteğin numarası

-- why: yanıt gelmediyse nedeni; "nobridge" = köprü hiç yanıt vermedi (kullanıcıya zaten söylendi),
-- iptal edildiyse TF.CancelNote'un bildiği nedenlerden biri.
local function Resolve(id, result, why)
    local callback = pending[id]
    if not callback then return false end
    pending[id] = nil
    if quietRequest == id then quietRequest = nil end
    pendingCount = pendingCount - 1
    ReleaseReceiver()
    if why then callback(result, why) else callback(result) end
    return true
end

-- "[[TF:12]]çeviri", "[[TF:12:ru]]çeviri" ya da "[[TF:12CL:tr>ru:c]]çeviri" biçimindeki yanıtı bekleyen isteğe
-- teslim eder ("L": eklenti iki dili de istedi; yeni köprü "kendi dilim>oyun dili" yazar, eskisi yalnızca
-- kendi dilimi; sondaki "c": köprü iptal karesini biliyor). Kendi dilim gelen mesajlardaki etikette
-- görünür ([RU] gibi).
-- Artık beklenmeyen bir isteğin yanıtı (yinelenen kareyi eski bir köprü ikinci kez çevirdiyse) yok
-- sayılır: yanıt olduğu için true döner, bekleyen başka istekler iptal edilmez.
local function HandleReturn(text)
    local id, lang, game, flags, result = text:match("%[%[TF:(%d+)%u*:?([%a%-]*)>?([%a%-]*):?(%l*)%]%](.*)$")
    if not id then return false end
    if DB then DB.appCancels = flags:find("c", 1, true) ~= nil end   -- saklanır: sonraki girişte ilk istekten önce bilinsin
    if lang ~= "" and DB then DB.bridgeMy = lang end
    if DB then ProgramLanguages(lang, game) end
    BridgeUp()
    Resolve(tonumber(id), GameText(result))
    return true
end

-- Bekleyen isteklerden (ids) vazgeçer: klavye hemen oyuna döner ve köprüye haber verilir. Haber
-- verilmezse köprü çeviriyi yine yazar; Ctrl+A, Ctrl+V ve Enter'ı alıcı kutusu yerine oyunun kendisi ya
-- da oyuncunun o sırada yazdığı mesaj alır.
local function Cancel(ids, why)
    if #ids == 0 then return end
    for _, id in ipairs(ids) do DropFrames(id) end
    SendToApp(KIND_CANCEL, table.concat(ids, "\n"), OUT_HOLD)
    for _, id in ipairs(ids) do Resolve(id, nil, why) end
end

local function CancelAll(why)
    local ids = {}
    for id in pairs(pending) do ids[#ids + 1] = id end
    Cancel(ids, why)
end

-- Oyuncunun istemediği iptaller. İptali bilmeyen eski köprü (son yanıtında ":c" yoktu) yanıtı yine yazar:
-- alıcı kutusu beklemezse onun Enter'ı sohbet kutusunu açar ve savaşın ortasında tuşlar, Esc'ye basılana
-- kadar sohbete yazılırdı. Onunla beklemek daha kısa sürer. Henüz yanıt vermemiş köprü yeni sayılır.
local function CancelUnasked(why)
    if DB and DB.appCancels ~= false then CancelAll(why) end
end

-- Kendiliğinden istek, sayfası kapanınca iptal edilir (bunu da eski köprüde yapmaz).
function TF.CancelQuiet()
    if quietRequest and DB.appCancels then Cancel({ quietRequest }, "closed") end
end

-- İptal edilen isteğin kullanıcıya söylenecek açıklaması; yanıt başka bir nedenle gelmediyse nil.
function TF.CancelNote(why)
    if why == "escape" or why == "closed" or why == "slow" then return T("Çeviriden vazgeçildi.") end
    local reason = (why == "combat" and T("savaştasınız")) or (why == "focus" and T("bir yazı kutusu açık"))
    return reason and T("Çeviri masaüstü penceresinde (") .. reason .. ")." or nil
end

receiver:SetScript("OnEnterPressed", Safe(function(self)
    local text = self:GetText()
    self:SetText("")
    if not HandleReturn(text) then CancelAll("escape") end   -- kullanıcı Enter'a bastı: beklemeyi bırak
end))
receiver:SetScript("OnEscapePressed", function() CancelAll("escape") end)
-- Odak başka bir yere geçtiyse (oyuncu bir yazı kutusuna tıkladı) yanıt alıcıya yazılamaz; köprü yazmaya
-- kalkarsa Ctrl+A, Ctrl+V oyuncunun yazdığının yerine geçer. Bir sonraki karede bakılır: odak dönmüş olabilir.
receiver:SetScript("OnEditFocusLost", function()
    C_Timer.After(0, function()
        if pendingCount > 0 and not receiver:HasFocus() then CancelUnasked("focus") end
    end)
end)
receiver:SetScript("OnTextChanged", function(self, userInput)
    if not userInput then return end                    -- klavyeden yazılan tek harfler yutulur
    local text = self:GetText()
    if text ~= "" and CharCount(text) <= 1 then self:SetText("") end
end)

-- Çeviriyi oyuna geri almak şu an mümkün mü? (Klavye odağını kısa süre alıcı kutusu tutar.)
-- Olmuyorsa ikinci değer nedenini söyler; köprü az önce yanıt vermediyse üçüncü değer "down" olur.
local function CanReturn()
    if not (DB and DB.autosend) then return false, T("tuş gönderimi kapalı") end
    if InCombatLockdown and InCombatLockdown() then return false, T("savaştasınız") end   -- savaşta tuşları kilitleme
    if BridgeKnownDown() then return false, T("köprü az önce yanıt vermedi"), "down" end
    local focus = GetCurrentKeyBoardFocus and GetCurrentKeyBoardFocus()
    if IsSecret(focus) or (focus ~= nil and focus ~= receiver) then return false, T("bir yazı kutusu açık") end
    return true
end

-- Metni uygulamaya çevirtir; callback(çeviri) ya da zaman aşımında callback(nil) çağrılır.
-- target: "my" (kendi dilim), "game" (oyun dili), "quest" (görev metni: kendi dilime; satır
-- sonları "<br>" olarak korunur, metin birkaç kareye bölünerek gönderilir) ya da "lines" (birbirinden
-- ayrı mesajlar, her satırda biri: çevirileri aynı sırayla, aralarında "<br>" ile döner). Kanal kullanılamıyorsa
-- false, neden ve (köprü az önce yanıt vermediyse) "down" döner. İstek beklerken klavye alıcı kutusundadır:
-- savaş başlayınca iptal edilir (CancelUnasked). quiet: kullanıcı tıklamadı; klavye en çok QUIET_WAIT tutulur.
function TF.Request(target, meta, text, callback, quiet)
    local ok, reason, code = CanReturn()
    if not ok then return false, reason, code end
    lastRequest = lastRequest % 9999 + 1
    local id = lastRequest
    pending[id] = callback
    pendingCount = pendingCount + 1
    local wait = RETURN_WAIT
    local wid = id .. REQUEST_FLAGS
    local short = quiet and DB.appCancels            -- iptali bilmeyen köprü geç yanıtı yine yazardı: ona süre tanınır
    if quiet then quietRequest = id end
    if target == "quest" or target == "lines" then
        local parts = SendLong(id, wid .. "\n" .. target .. "\n" .. Utf8Cut(meta, 90) .. "\n" .. Utf8Cut(text, LONG_LIMIT))
        wait = (target == "lines" and RETURN_WAIT or short and QUIET_WAIT or LONG_WAIT) + parts * FrameTime()
    else
        -- "my:lang": eski köprü bunu "my" gibi okur; yenisi yanıtta dilin kodunu da yazar.
        local wire = target == "my" and "my:lang" or target
        local rest = "\n" .. Utf8Cut(text, 255)
        meta = Utf8Cut(meta, 90)
        SendToApp(KIND_REQUEST, wid .. "\n" .. wire .. "\n" .. meta .. rest, OUT_HOLD, id)
        -- Köprü kareyi kaçırdıysa (o an ekranın sol üstünü bir şey örttüyse) bir kez daha gösterilir:
        -- tek kaçan kare köprüyü bir dakikalığına "kapalı" saydırmasın. Köprü çeviriyi yapıştırmaya
        -- başladıysa (alıcıda yazı var) ya da alıcı odağı kaybettiyse yinelenmez. İşaretli kareyi
        -- köprü, ilkini zaten aldıysa atlar.
        C_Timer.After(RETRY_AT, function()
            if pending[id] ~= callback or not receiver:HasFocus() or receiver:GetText() ~= "" then return end
            SendToApp(KIND_REQUEST, wid .. "\n" .. wire .. "\n" .. RETRY_MARK .. meta .. rest, OUT_HOLD, id)
        end)
    end
    receiver:Show()
    receiver:SetText("")
    receiver:SetFocus()
    C_Timer.After(wait, function()
        if pending[id] and short then                -- köprü kapanmış ya da yavaş olabilir: sessizce vazgeçilir
            quietFailed = true
            Cancel({ id }, "slow")
        elseif pending[id] then
            -- Yanıt neden gelmedi? Alıcı kutusu odağı kaybettiyse ya da içinde yarım metin kaldıysa belli olur.
            local text = receiver:GetText()
            local focused = receiver:HasFocus()
            TF.returnDiag = T("alıcı odakta: ") .. (focused and T("evet") or T("hayır"))
                .. T(", alıcıdaki metin: ") .. (type(text) == "string" and #text or "?") .. T(" bayt")
            BridgeDown()
            -- Alıcı kutusu odaktaydı ve boş kaldıysa köprü hiç yapıştırmadı: büyük olasılıkla çalışmıyor.
            local nobridge = focused and text == ""
            if nobridge then BridgeNotice() end
            Resolve(id, nil, nobridge and "nobridge" or nil)
        end
    end)
    return true
end

--------------------------------------------------------------------------------------------
-- Gelen mesajlar: kendi dilimin kodunu gösteren bağlantı ([TR], [RU]...)
--------------------------------------------------------------------------------------------
-- Lua bir dosyada aynı anda en çok 200 yerel ad tanır: bölümün adları do ... end içinde kalır (girinti
-- eklenmedi), dışarıya yalnızca SetupIncoming çıkar.
local SetupIncoming
do
local LINK_TYPE = "tforever"
-- Bağlantı "tforever:<oturum>:<satır>" biçimindedir. Satır numaraları her oturumda baştan başlar; sohbet
-- geçmişini saklayan istemci ya da eklentiler eski satırları yeniden gösterince eski bağlantı yeni bir
-- mesajla karışmasın diye oturum numarası da yazılır. Başka oturumun satırı bellekte değildir: metni
-- sohbet penceresindeki satırın kendisinden okunur.
local SESSION = tostring(math.floor((type(time) == "function" and time() or 0) % 1000000))
local MARKER = " |cff5fb4d6|H" .. LINK_TYPE .. ":" .. SESSION .. ":%d|h[%s]|h|r"
-- Çevirisiyle duran satırın etiketi: [>TR], yeşil. Tıklayınca mesajın özgünü görünür.
local SHOWN_MARKER = " |cff66dd66|H" .. LINK_TYPE .. ":" .. SESSION .. ":%d|h[>%s]|h|r"
TF.LinkSession = SESSION

-- Etikette görünen dil: çevirinin yapılacağı "kendi dilim" ([TR], [RU], [DE]...). Köprü kullanılıyorsa
-- köprünün dili (oyunda seçilen ya da köprünün son yanıtta bildirdiği); çevrimdışı çeviride "benim dilim".
-- Sohbette önceden yazılmış satırların etiketi değişmez: etiket satır gelirken metne eklenir.
local function MyTag()
    local code = DB and ((not OfflineAlways() and DB.bridgeMy) or DB.offlineMy) or "tr"
    return (code:match("^%a+") or "tr"):upper()
end
TF.MyTag = MyTag
local STORE_LIMIT = 300

local store, order = {}, {}

local function Remember(lineID, event, msg, author, channelName, foreign)
    local kind = event:sub(10)                       -- "CHAT_MSG_" sonrası
    local label = LABELS[kind] or kind
    if kind == "CHANNEL" and type(channelName) == "string" and channelName ~= "" then
        label = channelName
    end
    local text = Clean(msg)
    -- raw: mesajın bağlantılarıyla özgünü. cut: metin kısaltıldı, çevirisi özgünün yerine geçemez.
    -- Sonradan eklenenler: known (çevirisi), line (sohbette duran yazı: mesaj ve etiketi),
    -- translated (satır şu an çevirisiyle duruyor), mine (mesaj zaten kendi dilimde).
    local m = {
        id = lineID,
        label = Utf8Cut(Clean(label), 40),
        author = Utf8Cut(Clean(type(author) == "string" and author or ""), 40),
        text = Utf8Cut(text, 255),
        raw = msg,
        cut = #text > 255,
        line = msg .. MARKER:format(lineID, MyTag()),
        foreign = foreign,
    }
    if not store[lineID] then order[#order + 1] = lineID end
    store[lineID] = m
    if #order > STORE_LIMIT then store[table.remove(order, 1)] = nil end
    return m
end

-- Mesajın servise sorulmadan bilinen çevirisi: bellekten ya da sözlük cümlesi (yalnızca baştan sona
-- tanınan kısa mesaj; sözcük sözcük çeviri kullanılmaz). Döner: çeviri ya da nil; ikinci değer "same" ise
-- mesaj zaten kendi dilimde.
local function KnownToMine(text)
    local my = OfflineAlways() and DB.offlineMy or DB.bridgeMy or DB.offlineMy
    if my == (DB.bridgeMy or my) then
        local known = MemoryGet("in", text)
        if known and Plain(known) == Plain(text) then return nil, "same" end
        if known then return known end
    end
    local Offline = TF.Offline
    if not (Offline and Offline.IS_LANG[my]) or Offline.TooLong(text) then return nil end
    local result, from, _, why, _, loose, phrase = Offline.Incoming(text, my, true)
    -- "wts portal from uc": wts Türkçede de geçer, başka sözcük tanınmadı; mesaj Türkçe sayılmaz.
    if why == "same" then return nil, (loose or 0) == 0 and "same" or nil end
    if not (result and phrase and result:find("%S")) then return nil end
    if Plain(result) == Plain(text) then return nil, "same" end
    -- Kısa tek sözcük birçok dilde vardır ("on": Türkçe 10, Fransızca "biz"): yalnızca oyun dilindeyse çevrilir.
    local word = text:match("^%W*(%a+)%W*$")
    if word and #word < 5 and from ~= DB.offlineGame then return nil end
    return result
end

-- Çevirinin sohbet satırında duracak hâli: mesajdaki eşya, görev... bağlantıları yerlerine konur. Bağlantılardan
-- biri çeviride bulunamazsa ya da mesajın metni kısaltıldıysa nil: satırın yerine yazılırsa bilgi kaybolurdu.
local function LineText(m, result)
    if m.cut then return nil end
    local text, links = Escape(result), #FindLinks(m.raw)
    if links == 0 then return text end
    text = RestoreLinks(text, m.raw)
    return #FindLinks(text) == links and text or nil
end

-- Mesaj karakterin bilmediği bir oyun dilinde mi (karşı fraksiyonun Common ya da Orcish dili gibi)?
-- Öyleyse asıl sözcükler oyuna hiç gelmez, oyun yerine o dilin uydurma sözcüklerini gösterir
-- ("Aesire tiras majis..."); hiçbir servis bunu çeviremez. Döner: dilin adı ya da nil. Karakterin
-- bildiği diller, oyunun sohbet menüsündeki dil listesidir; liste henüz yoksa karar verilmez.
-- 0 numaralı dil (Universal) herkesçe anlaşılır.
local function UnknownLanguage(name, id)
    if type(name) ~= "string" or IsSecret(name) or name == "" then return nil end
    if IsSecret(id) or id == 0 or not (GetNumLanguages and GetLanguageByIndex) then return nil end
    local count = GetNumLanguages()
    if type(count) ~= "number" or count < 1 then return nil end
    for i = 1, count do
        local known, knownID = GetLanguageByIndex(i)
        if known == name or (type(id) == "number" and id > 0 and knownID == id) then return nil end
    end
    return name
end

-- Blizzard bu filtreyi yalnızca mesaj içeriği eklentilere açıkken çağırır.
local function MessageFilter(_, event, msg, author, ...)
    if not (DB and DB.marker) then return false end
    if type(msg) ~= "string" or msg == "" then return false end
    local language, channelName, languageID = select(1, ...), select(2, ...), select(8, ...)
    local lineID, guid = select(9, ...), select(10, ...)
    if type(lineID) ~= "number" or lineID <= 0 then return false end
    if guid ~= nil and guid == playerGUID then return false end
    if OnlyLinks(msg) then return false end           -- yalnızca bağlantı: çevrilecek metin yok
    -- Geçmişi yeniden gösteren eklentiler eski satır numarasını kullanır: aynı numarada başka mesaj olabilir.
    local m = store[lineID]
    if not m or m.raw ~= msg then
        m = Remember(lineID, event, msg, author, channelName, UnknownLanguage(language, languageID))
        if DB.instant and not m.foreign then             -- bilinen mesaj çevrilmiş olarak görünür
            local known, why = KnownToMine(m.text)
            local text = known and LineText(m, known)
            m.mine = why == "same" or nil
            if text then
                m.known, m.translated, m.line = known, true, text .. SHOWN_MARKER:format(lineID, MyTag())
            end
        end
    end
    return false, m.translated and m.line or msg .. MARKER:format(lineID, MyTag()), author, ...
end

-- Çevirinin yazılacağı pencere: bağlantıya tıklanan sohbet penceresi. Chattynator tıklamaları saydam bir
-- pencereden geçirir, oraya yazılan görünmez; ana pencereye yazılanı ise kendi pencerelerinde gösterir.
local function OutputFrame(chatFrame)
    if type(chatFrame) == "table" and chatFrame.AddMessage and chatFrame ~= _G.ChattynatorHyperlinkHandler then
        return chatFrame
    end
    return DEFAULT_CHAT_FRAME
end

-- Oyunun sohbet pencereleri; first (tıklanan pencere) başta. Ayrılmış fısıltı pencereleri CHAT_FRAMES'tedir.
local function ChatFrames(first)
    local frames, seen = {}, {}
    local function Add(f)
        if type(f) == "table" and not seen[f] then
            seen[f] = true
            frames[#frames + 1] = f
        end
    end
    Add(first)
    for i = 1, NUM_CHAT_WINDOWS or 10 do Add(_G["ChatFrame" .. i]) end
    for _, name in pairs(type(CHAT_FRAMES) == "table" and CHAT_FRAMES or {}) do Add(_G[name]) end
    return frames
end

-- Mesajların (list) sohbette duran satırlarını yerinde değiştirir: translated ise çevirisi, değilse özgünü
-- yazılır. Döner: satırı değişmeyenler (chatFrame verildiyse o pencerede değişmeyenler); çağıran onları yeni
-- satır olarak yazar. Chattynator satırları kendi listesinde tutar ve oyunun pencerelerini gizler: orada
-- hiçbiri yerinde değişmez. Bütün satırlara bir kez bakılır (pencere başına yüzlerce satır vardır).
local LINE_ID = "|H" .. LINK_TYPE .. ":" .. SESSION .. ":(%d+)|h"

-- Filtreden çıkan yazının sohbet satırında alabileceği biçimler. Oyun {star}, {rt1} gibi yazıları simgeye
-- (oyuncu kapattıysa olduğu gibi bırakır), bazı kanallarda grup kısaltmalarını adlara çevirir; beş ve daha çok
-- boşluğu dörde indirir. İkincisi (varsa) simgeli biçimdir.
local function LineForms(text)
    local forms = { (text:gsub("     +", "    ")) }
    local replace = C_ChatInfo and C_ChatInfo.ReplaceIconAndGroupExpressions
    if replace and text:find("{", 1, true) then
        forms[2], forms[3] = replace(forms[1], false, true), replace(forms[1], false, false)
    end
    return forms
end

-- Sohbete kendimizin yazdığı metin: simgeleri oyun değil biz koyarız.
local function WithIcons(text)
    local forms = LineForms(text)
    return forms[2] or forms[1]
end

local function ChangeLines(list, translated, chatFrame)
    local changes, done, left = {}, {}, {}
    if not _G.ChattynatorHyperlinkHandler then
        for _, m in ipairs(list) do
            local text
            if translated then text = LineText(m, m.known) else text = m.raw end
            if text then
                changes[m.id] = { old = LineForms(m.line),
                                  new = WithIcons(text) .. (translated and SHOWN_MARKER or MARKER):format(m.id, MyTag()) }
            end
        end
    end
    local function Find(line)
        if IsSecret(line) or type(line) ~= "string" then return nil end
        local change = changes[tonumber(line:match(LINE_ID))]
        for _, old in ipairs(change and change.old or {}) do
            local start, stop = line:find(old, 1, true)
            if start then return change, start, stop end
        end
    end
    for _, f in ipairs(next(changes) and ChatFrames(chatFrame) or {}) do
        if type(f.TransformMessages) == "function" then
            pcall(f.TransformMessages, f, function(line)
                local _, start = Find(line)
                return start ~= nil
            end, function(line, ...)
                local change, start, stop = Find(line)
                change[f] = true
                done[change] = true
                return line:sub(1, start - 1) .. change.new .. line:sub(stop + 1), ...
            end)
        end
    end
    for _, m in ipairs(list) do
        local change = changes[m.id]
        if change and done[change] then m.line, m.translated = change.new, translated end
        if not (change and done[change]) or (chatFrame and not change[chatFrame]) then left[#left + 1] = m end
    end
    return left
end

-- Yeni satır olarak yazılan çeviri. text kaçışlıdır (Escape ya da LineText).
local function ResultLine(m, text, note)
    return "|cff5fb4d6[" .. MyTag() .. "]|r |cffffd100" .. Escape(m.author) .. ":|r " .. WithIcons(text)
        .. (note and (" |cff999999(" .. note .. ")|r") or "")
end

-- Çevirisi bilinen satırın etiketine tıklandı: çevirisi duruyorsa özgünü, özgünü duruyorsa çevirisi gösterilir.
-- Satır yerinde değiştirilemezse (Chattynator, silinmiş satır) yeni satır olarak yazılır.
local function ToggleLine(m, chatFrame)
    local translated = not m.translated
    Fire("translation", m, Escape(m.known))
    if #ChangeLines({ m }, translated, chatFrame) == 0 then return end
    OutputFrame(chatFrame):AddMessage(translated and ResultLine(m, LineText(m, m.known) or Escape(m.known))
        or ResultLine(m, m.raw, T("özgün")))
end

-- Gelen mesajın çevrimdışı çevirisini sohbete yazar.
local function ShowOffline(m, chatFrame)
    if not TF.Offline then return end
    local my = DB.offlineMy
    if not TF.Offline.IS_LANG[my] then
        Print(TF.LanguageName(my) .. T(" çevrimdışı sözlükte yok; gelen mesajlar yalnızca masaüstü programıyla çevrilir."))
        return
    end
    local result, from, _, why, glosses, loose = TF.Offline.Incoming(m.text, my)
    local note = T("çevrimdışı")
    if result and not TF.Offline.Whole(loose) then
        -- Yarım çeviri yanlış anlaşılır: cümle yerine tanınan sözcüklerin anlamları gösterilir.
        local list = {}
        for _, pair in ipairs(glosses or {}) do list[#list + 1] = pair[1] .. " = " .. pair[2] end
        result = #list > 0 and table.concat(list, ", ") or nil
        note = T("çevrimdışı, sözcükler")
    end
    if not result then
        Print(why == "same" and T("Bu mesaj zaten sizin dilinizde görünüyor.")
            or T("Çevrimdışı sözlükte bu mesajın karşılığı yok."))
        return
    end
    result = Escape(result)
    Fire("translation", m, result)
    OutputFrame(chatFrame):AddMessage("|cff5fb4d6[" .. my:upper() .. "]|r |cffffd100" .. Escape(m.author) .. ":|r " .. result
        .. " |cff999999(" .. note .. " " .. from:upper() .. ">" .. my:upper() .. ")|r")
end

-- Gelen mesajın (köprünün, bellekteki ya da sözlükteki) çevirisini sohbete yazar. note: "bellek",
-- "sözlük" gibi kısa not (gri, parantez içinde).
local function ShowResult(m, result, chatFrame, note)
    result = Escape(result)
    Fire("translation", m, result)
    OutputFrame(chatFrame):AddMessage(ResultLine(m, result, note))
end

-- Sohbet satırından mesaj: yazanın adı oyuncu bağlantısından, metin ondan sonraki ": " işaretinden
-- sonrası (sondaki dil bağlantısı çıkarılır). Kanal türü oyuncu bağlantısında yazar.
local function ParseChatLine(line)
    if line:find("|H" .. LINK_TYPE .. ":[%d:]+|h%[>") then return nil end   -- çevirisiyle duran satır: özgünü yok
    line = line:gsub("%s*|c%x%x%x%x%x%x%x%x|H" .. LINK_TYPE .. ":[%d:]+|h.-|h|r", "")
    local _, stop, data, shown = line:find("|H%a*player:([^|]*)|h(.-)|h")
    local body = line:sub((stop or 0) + 1):match("^.-:%s(.*)$")
    if not body or not body:find("%S") then return nil end
    local kind = data and data:match("^[^:]*:[^:]*:([%u_]+)")
    local author = shown and Clean(shown):gsub("^%[(.*)%]$", "%1") or ""
    return {
        label = Utf8Cut(LABELS[kind] or T("Sohbet"), 40),
        author = Utf8Cut(author, 40),
        text = Utf8Cut(Clean(body), 255),
    }
end

local function FromChatLine(chatFrame, needle)
    for _, f in ipairs(ChatFrames(chatFrame)) do
        if type(f.GetNumMessages) == "function" and type(f.GetMessageInfo) == "function" then
            local ok, count = pcall(f.GetNumMessages, f)
            for i = (ok and tonumber(count) or 0), 1, -1 do
                local found, line = pcall(f.GetMessageInfo, f, i)
                if found and type(line) == "string" and not IsSecret(line) and line:find(needle, 1, true) then
                    return ParseChatLine(line)
                end
            end
        end
    end
end

local function OnLinkClicked(link, chatFrame)
    link = tostring(link)
    local session, lineID = link:match("^" .. LINK_TYPE .. ":(%d+):(%d+)")
    if not session then lineID = link:match("^" .. LINK_TYPE .. ":(%d+)") end   -- önceki sürümün bağlantısı
    lineID = tonumber(lineID)
    if not lineID then return false end
    local m = (session == nil or session == SESSION) and store[lineID] or nil
    if not m then m = FromChatLine(chatFrame, "|H" .. link .. "|h") end
    if not m then
        Print(T("Bu mesaj artık bellekte değil."))
        return true
    end
    if m.foreign then                                -- bilinmeyen oyun dili: çevrilecek asıl yazı yok
        Print(T("Bu mesaj ") .. Escape(m.foreign)
            .. T(" dilinde. Karakteriniz bu dili bilmediği için oyun asıl yazıyı göstermiyor; çevrilemez."))
        return true
    end
    Fire("original", m)
    if m.known then                                  -- çevirisi satırın yerinde duruyor ya da durmuştu
        ToggleLine(m, chatFrame)
        return true
    end
    if OfflineAlways() then
        ShowOffline(m, chatFrame)
        return true
    end
    -- Daha önce çevrilmiş mesaj ya da sözlük cümlesi: servise sorulmaz
    local known = MemoryGet("in", m.text)
    if known then
        ShowResult(m, known, chatFrame, T("bellek"))
        return true
    end
    known = PhraseToMine(m.text)
    if known then
        ShowResult(m, known, chatFrame, T("sözlük"))
        return true
    end

    local sent, reason, code = TF.Request("my", "[" .. m.label .. "] " .. m.author, m.text, function(result, why)
        if not result then
            if why == "nobridge" then        -- köprü hiç yok (bu söylendi): sözlükle çevrilir
                ShowOffline(m, chatFrame)
            else
                Print(TF.CancelNote(why)
                    or T("Çeviri oyuna ulaşmadı. Masaüstü köprüsü açık mı? (Çeviri orada görünüyor olabilir.)"))
            end
            return
        end
        MemoryPut("in", m.text, result)
        ShowResult(m, result, chatFrame)
    end)
    if not sent then
        -- Geri dönüş kanalı şu an kullanılamıyor: çeviri masaüstü penceresinde gösterilir.
        SendToApp(KIND_INCOMING, m.label .. "\n" .. m.author .. "\n" .. m.text)
        if code == "down" then                   -- köprü az önce yanıt vermedi: sözlükle çevrilir
            ShowOffline(m, chatFrame)
            BridgeNotice()
        else
            Print(T("Çeviri masaüstü penceresinde (") .. reason .. ").")
        end
    end
    return true
end

-- Toplu çeviri (tuş, /tf toplu, penceredeki düğme): çevrilmemiş son mesajlar tek istekte çevrilir, klavye
-- bir kez tutulur. Bellekte ya da sözlükte olanlar sorulmaz, kendi dilimdekiler atlanır. Yeniden basınca
-- sıradaki eski mesajlara geçilir. Dile bakmak uzun mesajda 10 ms'yi bulur: BATCH_SLICE dolunca iş sonraki
-- kareye kalır, oyun takılmaz.
local BATCH_MAX, BATCH_BYTES, BATCH_LOOK, BATCH_SLICE = 10, 1500, 30, 8
local BATCH_LINES = 200                              -- her pencerenin son bu kadar satırına bakılır
local batching = false

-- Uzun mesaj kendi dilimde mi? Yalnızca ilk sekiz sözcüğüne bakılır. Sözcükler oyun diline de uyuyorsa
-- (yalnızca kısaltma varsa) hayır: mesaj çevrilmeden atlanmasın.
local function LongAndMine(text)
    local my = OfflineAlways() and DB.offlineMy or DB.bridgeMy or DB.offlineMy
    if not (TF.Offline and TF.Offline.IS_LANG[my] and TF.Offline.TooLong(text)) then return false end
    local words = {}
    for word in text:gmatch("%S+") do
        words[#words + 1] = word
        if #words == 8 then break end
    end
    return my ~= DB.offlineGame and TF.Offline.Detect(table.concat(words, " "), DB.offlineGame, true) == my
end

-- Çevirileri (m.known) satırların yerine yazar; yerinde değişmeyenler ana pencereye yeni satır olur.
local function ShowKnown(list)
    if #list == 0 then return end
    for _, m in ipairs(ChangeLines(list, true)) do
        DEFAULT_CHAT_FRAME:AddMessage(ResultLine(m, LineText(m, m.known) or Escape(m.known)))
    end
end

-- Köprünün yanıtı: çeviriler ask ile aynı sırada, aralarında "<br>". Boş olan çevrilemedi. Sayı tutmuyorsa
-- program eskidir: bu isteği bilmez, satırları tek mesaj gibi çevirir.
local function ShowBatch(ask, result, nothingYet)
    if Failed(result) then
        Print(Escape(result))
        return
    end
    local parts = {}
    for part in (result .. "<br>"):gmatch("(.-)<br>") do parts[#parts + 1] = part:match("^%s*(.-)%s*$") end
    if #parts ~= #ask then
        Print(T("Masaüstü programı eski sürüm: toplu çeviriyi bilmiyor. Güncelleyin: ") .. DOWNLOAD_URL)
        return
    end
    local list, failed = {}, 0
    for i, m in ipairs(ask) do
        if parts[i] == "" then
            failed = failed + 1
        elseif Plain(parts[i]) == Plain(m.text) then
            m.mine = true                            -- çevrilecek bir şey yok: yeniden sorulmaz
        else
            MemoryPut("in", m.text, parts[i])
            m.known = parts[i]
            list[#list + 1] = m
        end
    end
    ShowKnown(list)
    if failed > 0 then
        Print(T("Çevrilemeyen mesaj: ") .. failed .. T(". Yeniden deneyebilirsiniz."))
    elseif #list == 0 and nothingYet then
        Print(T("Çevrilecek yeni mesaj yok."))
    end
end

local function AskBatch(known, ask)
    ShowKnown(known)
    if #ask == 0 then
        if #known == 0 then Print(T("Çevrilecek yeni mesaj yok.")) end
        return
    end
    if OfflineAlways() then
        if #known == 0 then
            Print(T("Son mesajlar sözlükte yok. Toplu çeviri için \"Her zaman çevrimdışı\" kapalı, masaüstü programı açık olmalı."))
        end
        return
    end
    local texts = {}
    for i, m in ipairs(ask) do texts[i] = m.text end
    batching = true
    local sent, reason = TF.Request("lines", "[" .. #ask .. T(" mesaj") .. "]", table.concat(texts, "\n"), Safe(function(result, why)
        batching = false
        if result then
            ShowBatch(ask, result, #known == 0)
        elseif why ~= "nobridge" then                -- "nobridge": köprünün kapalı olduğu söylendi
            Print(TF.CancelNote(why)
                or T("Çeviri oyuna ulaşmadı. Masaüstü köprüsü açık mı? (Çeviri orada görünüyor olabilir.)"))
        end
    end))
    if not sent then
        batching = false
        Print(T("Toplu çeviri şu an yapılamıyor: ") .. reason .. ".")
    end
end

-- Sohbet pencerelerinde duran mesajların satır numaraları. Oyun mesajı filtreye kanal o pencerede gösterilmese
-- de verir: görünmeyen kanalların mesajları store'da vardır ama çevrilmemeli. Chattynator satırları kendi
-- listesinde tuttuğu için orada bilinmez: nil.
local function ShownLines()
    if _G.ChattynatorHyperlinkHandler then return nil end
    local shown = {}
    for _, f in ipairs(ChatFrames()) do
        if type(f.GetNumMessages) == "function" and type(f.GetMessageInfo) == "function" then
            local ok, count = pcall(f.GetNumMessages, f)
            count = ok and tonumber(count) or 0
            for i = count, math.max(1, count - BATCH_LINES + 1), -1 do
                local found, line = pcall(f.GetMessageInfo, f, i)
                local id = found and not IsSecret(line) and type(line) == "string" and line:match(LINE_ID)
                if id then shown[tonumber(id)] = true end
            end
        end
    end
    return shown
end

function TF.TranslateRecent()
    if batching or not DB then return end
    if not DB.marker then
        Print(T("Toplu çeviri için gelen mesajlardaki dil bağlantısı açık olmalı: /tf etiket"))
        return
    end
    local list, shown = {}, ShownLines()             -- yeniden eskiye
    for i = #order, 1, -1 do
        local m = store[order[i]]
        if m and not (m.foreign or m.known or m.mine) and (not shown or shown[m.id]) then list[#list + 1] = m end
        if #list == BATCH_LOOK then break end
    end
    local clock = debugprofilestop or function() return 0 end
    local known, ask, bytes, at = {}, {}, 0, 0
    batching = true
    local Step
    Step = Safe(function()
        batching = false                             -- aşağıda hata olursa tuş kilitli kalmasın
        local started = clock()
        while at < #list and #ask < BATCH_MAX and clock() - started < BATCH_SLICE do
            at = at + 1
            local m = list[at]
            local result, why = KnownToMine(m.text)
            if result then
                m.known = result
                table.insert(known, 1, m)            -- sohbetteki sırayla: eskiden yeniye
            elseif why == "same" or LongAndMine(m.text) then
                m.mine = true
            elseif bytes + #m.text > BATCH_BYTES then
                at = #list
            else
                bytes = bytes + #m.text
                table.insert(ask, 1, m)
            end
        end
        if at < #list and #ask < BATCH_MAX then
            batching = true
            C_Timer.After(0, Step)
        else
            AskBatch(known, ask)
        end
    end)
    Step()
end

local FILTER_EVENTS = {
    "SAY", "YELL", "EMOTE", "WHISPER", "BN_WHISPER", "PARTY", "PARTY_LEADER", "RAID", "RAID_LEADER",
    "RAID_WARNING", "INSTANCE_CHAT", "INSTANCE_CHAT_LEADER", "GUILD", "OFFICER", "CHANNEL",
}

-- Battleground maçında, boss savaşında ve Mythic+ zindanında oyun sohbet mesajlarını eklentilerden
-- gizler (C_ChatInfo.InChatMessagingLockdown: mesajın yazısı "gizli değer" olur). Blizzard o sürede
-- eklentinin sohbet filtresini hiç çağırmaz; gelen mesajlarda dil bağlantısı olmaz, mesaj okunamaz ve
-- çevrilemez. Oyuncu eklentinin bozulduğunu sanmasın diye böyle ilk mesaj geldiğinde oturumda bir kez
-- açıklanır. Olay yalnızca mesajın geldiğini bildirmek için dinlenir; gizli yazıya dokunulmaz.
local function WatchHiddenChat()
    local told = false
    local watch = CreateFrame("Frame")
    for _, name in ipairs(FILTER_EVENTS) do watch:RegisterEvent("CHAT_MSG_" .. name) end
    watch:SetScript("OnEvent", Safe(function(self, _, msg)
        if told or not IsSecret(msg) or not (DB and DB.marker) then return end
        told = true
        self:UnregisterAllEvents()
        Print(T("Oyun şu an sohbet yazılarını eklentilerden gizliyor (battleground maçı ya da boss savaşı gibi). Bu sürede gelen mesajlarda ")
            .. "[" .. MyTag() .. "]" .. T(" bağlantısı olmaz ve mesajlar çevrilemez; maç ya da savaş bitince yeniden çalışır."))
    end))
end

function SetupIncoming()
    local addFilter = (ChatFrameUtil and ChatFrameUtil.AddMessageEventFilter) or ChatFrame_AddMessageEventFilter
    if addFilter then
        local filter = Safe(MessageFilter, false)
        for _, name in ipairs(FILTER_EVENTS) do addFilter("CHAT_MSG_" .. name, filter) end
    end
    if type(issecretvalue) == "function" then WatchHiddenChat() end     -- Classic Era'da bu kısıtlama yok

    if LinkUtil and LinkUtil.RegisterLinkHandler then
        if not LinkUtil.IsLinkHandlerRegistered(LINK_TYPE) then
            LinkUtil.RegisterLinkHandler(LINK_TYPE, Safe(function(link, _, _, context)
                OnLinkClicked(link, type(context) == "table" and context.frame or nil)
            end))
        end
    elseif hooksecurefunc then
        hooksecurefunc("SetItemRef", function(link, _, _, chatFrame) OnLinkClicked(link, chatFrame) end)
    end
end
end

--------------------------------------------------------------------------------------------
-- Giden mesajlar: gönderilmeden yakala
--------------------------------------------------------------------------------------------
-- Eklentiler sohbete kendileri mesaj gönderemez (C_ChatInfo.AreOutgoingAddonChatMessagesRestricted).
-- Bu yüzden çeviriyi köprü yazar: Enter ile sohbet kutusunu açar, "/1 Hello" gibi kanal önekiyle
-- yapıştırır ve Enter'a basar. Kanalı oyunun kendi komut ayrıştırıcısı seçer.
local TRANSLATABLE = {
    SAY = true, YELL = true, EMOTE = true, WHISPER = true, BN_WHISPER = true, PARTY = true, RAID = true,
    RAID_WARNING = true, INSTANCE_CHAT = true, GUILD = true, OFFICER = true, CHANNEL = true,
}
local SLASH = {
    SAY = "/s", YELL = "/y", EMOTE = "/e", PARTY = "/p", RAID = "/raid", RAID_WARNING = "/rw",
    INSTANCE_CHAT = "/i", GUILD = "/g", OFFICER = "/o",
}

local passUntil         -- bu ana kadar gönderilen ilk mesaj beklenen çeviridir: dokunulmaz
local passSource        -- köprüye çevirmesi için gönderilen mesaj
-- Kısa mesajın çevirisi numaralı işaretiyle (TYPED_MARK) geri gelir: hangi mesajın çevirisi olduğu kesindir
-- ve belleğe yalnızca o yazılır. İşaretsiz gönderilen mesaj oyuncunun kendi mesajı ya da elle
-- yapıştırdığı bir çeviri olabilir; ikisi ayırt edilemediğinden saklanmaz.
local typedSource, lastTyped = {}, 0   -- no -> köprüye gönderilen mesaj; numaralar 1-99 arasında döner
local passNo                           -- beklenen çevirinin numarası; nil: mesaj işaretsiz gönderildi
local passText, passTextUntil   -- köprünün yazacağı hazır mesaj: birebir eşleşirse dokunulmaz
local pasteBox          -- "Sohbete yaz" ile doldurulan kutu: içindeki mesaj dokunulmadan gider
local hintShown

-- Köprünün sohbete yazacağı bir çeviri ya da hazır mesaj bekleniyor. O sırada kendiliğinden istek gönderilmez:
-- alıcı kutusu klavye odağını alırsa köprünün Enter'ı sohbet yerine ona gider.
function TF.ChatPending()
    return passUntil ~= nil or passText ~= nil
end
-- Köprü çeviriyi yazarken (Enter, yapıştır, Enter) kullanıcı da Enter'a basarsa kutu erken kapanır ve
-- çeviri gitmez. Bekleme sırasında kutu açılıp kapandıysa (gönderimden sonraki ilk kapanış sayılmaz)
-- köprü çalışıyordur: "yanıt vermiyor" denmez, mesaj kutuya geri konur.
local passSentAt, passTouched
local TOUCH_AFTER = 0.2         -- gönderimin kendi kapanışından sonraki kapanışlar sayılır (sn)

-- Kutunun kanalını seçen komut: "/p", "/1", "/w İsim". Bilinmiyorsa nil.
local function ChannelPrefix(box, chatType)
    if SLASH[chatType] then return SLASH[chatType] end
    if chatType == "WHISPER" then
        local name = box:GetAttribute("tellTarget")
        if IsSecret(name) or type(name) ~= "string" or name == "" then return nil end
        return (name:find(" ", 1, true) and "/cw " or "/w ") .. name     -- Forever'da iki kelimelik adlar /cw ister
    elseif chatType == "CHANNEL" then
        local id = GetChannelName(box:GetAttribute("channelTarget") or 0)
        if type(id) == "number" and id > 0 then return "/" .. id end
    end
    return nil
end

-- Battle.net fısıltısının ve adı eklentilerden gizlenen fısıltının komutu yazılamaz (ChannelPrefix nil).
-- Oyun fısıltıyı kutuda seçili bırakır: köprünün Enter'ı aynı kişiye açar ve satır komutsuz yazılır. Alıcı
-- o arada değiştiyse çeviri gönderilmez (SameWhisper). Gizli ad karşılaştırılamaz: kutunun alıcısının
-- yeniden seçilip seçilmediğine bakılır.
local typedWhisper = {}         -- no -> { box, chatType, target, at }
local targetSetAt = {}          -- kutu -> alıcısının en son seçildiği an

local function WhisperOf(box, chatType)
    if chatType ~= "WHISPER" and chatType ~= "BN_WHISPER" then return nil end
    if not hooksecurefunc or type(box.SetTellTarget) ~= "function" then return nil end
    local target = box:GetAttribute("tellTarget")
    if not IsSecret(target) and (type(target) ~= "string" or target == "") then return nil end
    if targetSetAt[box] == nil then
        targetSetAt[box] = -1
        hooksecurefunc(box, "SetTellTarget", function() targetSetAt[box] = GetTime() end)
    end
    return { box = box, chatType = chatType, target = target, at = GetTime() }
end

local function SameWhisper(whisper, box)
    local chatType = box:GetChatType()
    if box ~= whisper.box or IsSecret(chatType) or chatType ~= whisper.chatType then return false end
    if targetSetAt[box] <= whisper.at then return true end      -- gönderimin kendisi aynı anda seçebilir
    local target = box:GetAttribute("tellTarget")
    return not IsSecret(target) and not IsSecret(whisper.target) and target == whisper.target
end

-- Alıcı değiştiyse satırı göndermez ve bunu söyler; o zaman true döner.
local function WrongPerson(whisper, box, line)
    if not whisper or SameWhisper(whisper, box) then return false end
    box:SetText("")                                   -- özel mesaj başka birine ya da kanala gitmesin
    Print(T("Fısıltının alıcısı değişti; yanlış kişiye gitmesin diye şu çeviri gönderilmedi (panoda, Ctrl+V): ") .. Escape(line))
    return true
end

-- Forever ve Retail, bir eklentinin kutuya koyduğu metni savaşta, savaş alanı maçında ve boss savaşında
-- göndermez ("Interface action failed because of an AddOn"); mesaj kaybolur. O sürede gidecek metne
-- dokunulmaz: çeviriyi köprü işaretsiz yazar. (Kutuyu boşaltıp mesajı tutmak serbesttir.) Kutu eklentiden de
-- açılmaz: açılırsa oyun /reload'a kadar oyuncunun kendi yazdığı mesajları da engeller.
local function ChatLocked()
    local restricted = C_RestrictedActions and C_RestrictedActions.IsAddOnRestrictionActive
    if not restricted then return false end
    -- Classic Era'da da bu işlev var ama savaşın mesajları engellediği görülmedi: orada yalnızca oyunun
    -- bildirdiği kısıtlamaya bakılır, yoksa her savaşta mesajlar çevrilmeden giderdi.
    if InCombatLockdown() and WOW_PROJECT_ID ~= (WOW_PROJECT_CLASSIC or 2) then return true end
    local kinds = Enum and Enum.AddOnRestrictionType
    return (kinds and kinds.Chat and restricted(kinds.Chat)) and true or false
end

-- Kilitliyken kutudaki satırı değiştirmenin yolu: kutu boşaltılır, yeni satırı köprü yazar. Köprü yoksa ya da
-- metinde bağlantı varsa (panodan geçmez) kutuya dokunulmaz ve false döner.
local function Retype(box, text)
    local chatType = box:GetChatType()
    local prefix = not IsSecret(chatType) and ChannelPrefix(box, chatType)
    if not prefix or not DB.autosend or BridgeKnownDown() or text:find("|", 1, true) then return false end
    box:SetText("")
    TF.TypeLine(text, prefix)
    return true
end

-- Kilitliyken kutudaki metni eklenti değiştirdiyse oyun onu göndermez: köprü yeniden yazar. Yazamıyorsa
-- (adı gizli kişiye fısıltı gibi) mesaj kutuda engellenip kaybolmasın: gönderilmez, oyuncuya gösterilir.
local function RetypeOrShow(box, text)
    if not ChatLocked() or Retype(box, text) then return end
    box:SetText("")
    TF.PutInChat(text)
end

-- Blizzard bu bildirimi, komutlar işlendikten sonra ve metin okunmadan hemen önce yollar;
-- kutuyu boşaltmak gönderimi iptal eder.
-- Çevrimdışı gönderim beklemesizdir: çeviri cümle olarak kullanılabiliyorsa (Offline.Whole) mesaj
-- çevirisiyle, değilse yazıldığı gibi gider (yarım yamalak bir karışım gönderilmez).
local function OfflineSendable(text)
    local result, coverage, _, _, loose = OfflineToGame(text)
    if result and coverage >= OUTGOING_FULL and TF.Offline.Whole(loose) then return result end
    return nil
end

-- Çevrilemeyen mesaj yazıldığı gibi gider ve bildirilir ki kendi dilinizde gittiği fark edilsin.
-- Tanınmayan sözcüğü olmayan (yalnızca ad, sayı, bağlantı) ya da zaten oyun dilinde yazılmış
-- mesaj bildirilmez.
local alwaysHintShown              -- "her zaman çevrimdışı" hatırlatması oturumda bir kez
local function OfflineSend(box, text)
    local IS_LANG = TF.Offline.IS_LANG
    local missing = (not IS_LANG[DB.offlineMy] and DB.offlineMy) or (not IS_LANG[DB.offlineGame] and DB.offlineGame)
    if missing then                                   -- sözlük o dili bilmiyor: yazıldığı gibi gider
        Print(TF.LanguageName(missing) .. T(" çevrimdışı sözlükte yok; mesajınız yazıldığı gibi gönderildi."))
        return
    end
    local result, coverage, _, unknown, loose = OfflineToGame(text)
    if result and coverage >= OUTGOING_FULL and TF.Offline.Whole(loose) then
        if not ChatLocked() then
            box:SetText(result)                       -- oyun kutudakini gönderir
        elseif result ~= text then
            Print(T("Oyun savaşta ve maçta eklentinin çevirdiği mesajı göndermiyor; mesajınız yazıldığı gibi gönderildi."))
        end
    elseif (unknown or 0) > 0 and TF.Offline.Detect(text, DB.offlineMy) ~= DB.offlineGame then
        Print(T("Çevrimdışı sözlükte karşılığı yok; mesajınız yazıldığı gibi gönderildi."))
        if OfflineAlways() and not alwaysHintShown then  -- masaüstü programı açıkken neden kullanılmadığı
            alwaysHintShown = true
            Print(T("\"Her zaman çevrimdışı çevir\" açık, masaüstü programı kullanılmıyor. Kapatmak için: /tf offline"))
        end
    end
end

-- Açık ve boş sohbet kutusunu kapatır: köprü yazmaya Enter ile kutuyu açarak başlar, kutu açıksa o
-- Enter onu kapatırdı. Kutuda yazı varsa false döner (kullanıcı yeni bir mesaj yazıyordur). Kilitliyken kutu
-- eklentiden kapatılmaz, o da oyuncunun sonraki mesajlarını engelletebilir: açık kutuda yine false döner.
local function CloseEmptyChatBox()
    local active = (ChatFrameUtil and ChatFrameUtil.GetActiveWindow and ChatFrameUtil.GetActiveWindow())
        or (ChatEdit_GetActiveWindow and ChatEdit_GetActiveWindow())
    if type(active) ~= "table" then return true end
    local ok, typed = pcall(active.GetText, active)
    if not ok or IsSecret(typed) or (type(typed) == "string" and typed:find("%S")) then return false end
    if ChatLocked() then return false end
    local deactivate = (ChatFrameUtil and ChatFrameUtil.DeactivateChat) or ChatEdit_DeactivateChat
    if deactivate then pcall(deactivate, active) end
    return true
end

-- Giden mesajı köprüye yollar ve köprünün çeviriyi sohbete yazmasını bekler. again: köprü yazarken
-- araya Enter girip mesaj gitmezse bir kez kendiliğinden yeniden yollanır. whisper: komutu yazılamayan
-- fısıltı (WhisperOf); prefix o zaman boştur.
local function SendAuto(text, label, prefix, again, whisper)
    local plain = Clean(text)
    local head = Utf8Cut(prefix, 60)
    passNo = nil
    -- Uzun mesajda işaret, çevirinin 255 baytlık yerini daraltırdı; komutsuz fısıltıda alıcı onunla denetlenir.
    -- Kilitliyken işaret konmaz: onu silmek metne dokunmaktır. Fısıltının alıcısı o zaman 0'da durur.
    local locked = ChatLocked()
    typedWhisper[0] = locked and whisper or nil
    if not locked and (#plain <= MEMORY_TEXT or whisper) then
        lastTyped = lastTyped % 99 + 1
        passNo = lastTyped
        typedWhisper[passNo] = whisper
        typedSource[passNo] = text
        head = head .. TYPED_MARK:format(passNo)
    end
    local body = head .. "\n" .. plain
    SendToApp(KIND_OUTGOING_AUTO, Utf8Cut(label, 60) .. "\n" .. body, OUT_HOLD)
    local deadline = GetTime() + TYPE_WAIT
    passUntil, passSource = deadline, text
    passSentAt, passTouched = GetTime(), false
    -- Köprü kareyi kaçırdıysa (o an ekranın sol üstünü bir şey örttüyse) bir kez daha gösterilir.
    -- İşaretli kareyi köprü, ilkini zaten aldıysa atlar.
    C_Timer.After(RETRY_AT, function()
        if passUntil ~= deadline then return end
        SendToApp(KIND_OUTGOING_AUTO, RETRY_MARK .. Utf8Cut(label, 60) .. "\n" .. body, OUT_HOLD)
    end)
    C_Timer.After(TYPE_WAIT, function()
        if passUntil ~= deadline then return end      -- çeviri geldi ya da yeni bir mesaj yazıldı
        passUntil, passNo = nil, nil
        if passTouched then                           -- köprü yazarken Enter'a basıldı: köprü çalışıyor
            passTouched = nil
            local free = CloseEmptyChatBox()
            if again and free then                    -- köprü bir kez daha yazar
                SendAuto(text, label, prefix, false, whisper)
                return
            end
            if free then
                if TF.PutInChat(text, true) then      -- özgün mesaj; gönderilirken yine çevrilir
                    Print(T("Çeviri sohbete yazılırken Enter'a basıldı ve mesaj gitmedi; mesajınız sohbet kutusuna geri kondu, yeniden gönderin. Çeviri yazılırken tuşlara basmayın."))
                end
            else                                      -- kutuda yeni bir yazı var: üstüne yazılmaz
                Print(T("Çeviri sohbete yazılırken Enter'a basıldı ve şu mesaj gitmedi: ") .. Escape(text))
            end
            return
        end
        if BridgeFresh() then                         -- köprü çalışıyor ama satırı yazamadı: çeviri panoda kaldı
            aliveAt = nil                             -- arada yanıt gelmeden yine olursa köprü kapanmıştır
            if not CloseEmptyChatBox() then           -- kutuda yeni bir yazı var: üstüne yazılmaz
                Print(T("Masaüstü programı sohbete yazamadı ve şu mesaj gitmedi: ") .. Escape(text))
                return
            end
            if TF.PutInChat(text) then
                Print(T("Masaüstü programı çeviriyi sohbete yazamadı: çeviri çok uzun, geç geldi ya da o sırada bir tuşa basılıydı. Mesajınız sohbet kutusuna geri kondu; çeviri masaüstü penceresinde ve panoda (Ctrl+A, Ctrl+V)."))
            end
            return
        end
        BridgeDown()
        local result = OfflineSendable(text)          -- kaybolmasın: çevrimdışı çevrilip kutuya konur
        local put = TF.PutInChat(result or text)
        BridgeNotice(put and (result
            and T("Masaüstü programı yanıt vermiyor; mesaj çevrimdışı çevrilip sohbet kutusuna kondu, kontrol edip Enter ile gönderin.")
            or T("Masaüstü programı yanıt vermiyor; mesajınız çevrilmeden sohbet kutusuna geri kondu.")) or nil)
    end)
end

local function OnPreSendText(_, box)
    if not (DB and box) then return end
    local text = box:GetText()
    if IsSecret(text) or type(text) ~= "string" or not text:find("%S") then return end

    -- Alıcı kutusu için gelen yanıt yanlışlıkla sohbet kutusuna düştüyse asla sohbete gitmesin.
    local mark = text:find(RETURN_MARK, 1, true)
    if mark then
        local draft = text:sub(1, mark - 1)
        box:SetText("")
        HandleReturn(text:sub(mark))
        if draft:find("%S") then
            C_Timer.After(0, function() TF.PutInChat(draft, true) end)     -- yarım kalan taslak geri konur
        end
        return
    end

    if text:sub(1, #RAW_MARK) == RAW_MARK then        -- masaüstü penceresinden yazılıp çevrilmiş mesaj
        box:SetText(GameText(text:sub(#RAW_MARK + 1)))
        RetypeOrShow(box, box:GetText())
        if not passNo then passUntil = nil end        -- numarası beklenen çeviri yine beklenir
        pasteBox = nil
        BridgeUp()
        return
    end
    local no, typed = text:match("^%s*%[%[TF>(%d+)%]%]%s*(.*)$")
    if no then                                        -- köprünün yazdığı çeviri: hangi mesajın olduğu kesin
        local final = GameText(typed)
        box:SetText(final)                            -- önce işaret silinir: aşağıda bir hata olsa da sohbete gitmesin
        no = tonumber(no)
        local source, whisper = typedSource[no], typedWhisper[no]
        typedSource[no], typedWhisper[no] = nil, nil
        if no == passNo then passUntil, passSource, passNo = nil, nil, nil end
        pasteBox = nil
        BridgeUp()
        if source then
            if source:find("|H", 1, true) then        -- düz ad olarak dönen bağlantılar
                final = RestoreLinks(final, source)
                box:SetText(final)
            end
            if final ~= source then MemoryPut("out", source, final) end
        end
        -- Çeviri beklenirken savaş ya da maç başladıysa işareti silinmiş satır gitmezdi: köprü yeniden yazar.
        if not WrongPerson(whisper, box, final) then RetypeOrShow(box, GameText(typed)) end
        return
    end
    local chatType = box:GetChatType()
    if IsSecret(chatType) then return end
    if passText and text == passText then             -- köprünün yazdığı hazır mesaj
        local onTime = GetTime() < passTextUntil
        passText = nil
        if onTime then
            BridgeUp()
            return
        end
    end

    -- Zaten çevrilmiş mesajlar (Shift hâlâ basılı olsa bile yeniden çevrilmez):
    if pasteBox == box then                           -- "Sohbete yaz" ile konan hazır çeviri
        pasteBox = nil
        return
    end
    if passUntil then
        -- İşaretli çeviri beklenirken gelen bu mesajı köprü yazmadı: aşağıda her mesaj gibi işlenir. Bekleme
        -- yine de biter: çeviriyi oyuncu elle yapıştırdıysa mesaj ikinci kez yazdırılmasın. (Köprünün
        -- yazacağı satır numarasından tanınır.) İşaretsiz beklemede ilk mesaj çeviri sayılır.
        local onTime = GetTime() < passUntil and not passNo
        local source = passSource
        passUntil, passSource, passNo = nil, nil, nil
        if onTime then
            BridgeUp()
            local whisper = typedWhisper[0]
            typedWhisper[0] = nil
            if WrongPerson(whisper, box, text) or ChatLocked() then return end
            local final = GameText(text)
            if source and source:find("|H", 1, true) then   -- çeviride düz ad olarak dönen bağlantılar
                final = RestoreLinks(final, source)
            end
            if final ~= text then box:SetText(final) end
            return                                    -- saklanmaz: oyuncunun kendi mesajı da olabilir
        end
    end

    -- Çevrilsin mi? "Çevir" kapalıyken (varsayılan) Enter olduğu gibi gönderir, Shift+Enter çevirir.
    -- "Çevir" açıkken tersi: Enter çevirir, Shift+Enter olduğu gibi gönderir.
    if not TRANSLATABLE[chatType] then return end
    local shift = (IsShiftKeyDown and IsShiftKeyDown()) and true or false
    if (DB.auto and true or false) == shift then return end
    if text:sub(1, 1) == "!" then                     -- "!" ile başlayan mesaj hiçbir zaman çevrilmez
        local plain = text:sub(2)
        if not ChatLocked() then box:SetText(plain) else Retype(box, plain) end   -- köprü yoksa "!" ile gider
        return
    end
    if OnlyLinks(text) then return end                -- yalnızca eşya/görev bağlantısı: çevrilecek metin yok

    local prefix = ChannelPrefix(box, chatType)
    local whisper = not prefix and WhisperOf(box, chatType) or nil
    local label = LABELS[chatType] or chatType
    if chatType == "WHISPER" and prefix then label = label .. " > " .. Clean(prefix:match("^%S+%s+(.*)$") or "") end

    if UseOffline() then                              -- köprü yok ya da çevrimdışı seçili: sözlükle
        if not OfflineAlways() then BridgeNotice() end
        OfflineSend(box, text)
        return
    end
    local known = not ChatLocked() and OutgoingShortcut(text)
    if known then                                     -- daha önce çevrildi ya da sözlük cümlesi: hemen gider
        box:SetText(known)
        return
    end
    box:SetText("")
    passSource = text
    if DB.autosend and (prefix or whisper) then
        SendAuto(text, label, prefix or "", true, whisper)
    else
        SendToApp(KIND_OUTGOING, Utf8Cut(label, 80) .. "\n" .. Clean(text))
        passUntil, passNo = GetTime() + PASTE_WAIT, nil
        typedWhisper[0] = nil
        if not hintShown then
            hintShown = true
            Print(T("Çeviri panoya geliyor: |cffffffffEnter|r, |cffffffffCtrl+V|r, |cffffffffEnter|r."))
        end
    end
end

local function OnFocusLost(_, box)
    if pasteBox == box then pasteBox = nil end
    if passUntil and passSentAt and GetTime() - passSentAt > TOUCH_AFTER then passTouched = true end
end

local function SetupOutgoing()
    if not (EventRegistry and EventRegistry.RegisterCallback) then
        Print(T("Bu istemci giden mesaj yakalamayı desteklemiyor; penceredeki yazı kutusunu kullanın."))
        return
    end
    EventRegistry:RegisterCallback("ChatFrame.OnEditBoxPreSendText", Safe(OnPreSendText), TF)
    EventRegistry:RegisterCallback("ChatFrame.OnEditBoxFocusLost", Safe(OnFocusLost), TF)
end

--------------------------------------------------------------------------------------------
-- Sohbet yazma kutusunun ve konuşma balonlarının yazı tipi
--------------------------------------------------------------------------------------------
-- Oyunun arayüz yazı tipinde (Friz Quadrata) ve süslü yazı tiplerinde ş, ğ gibi harfler yoktur;
-- yerlerine kutucuk çizilir. Konuşma balonları oyunun kendi ayarıyla bu yazı tipini kullanır
-- (ChatBubbleFont); arayüz eklentileri de (ör. FlareUI, varsayılan ayarıyla) sohbet yazma kutusuna
-- onu verir. Kutunun (ve başındaki "Say:" yazısının) ya da balonların yazı tipi bunlardan biriyse
-- sohbetin kendi yazı tipiyle değiştirilir; boyut ve kenarlık aynı kalır. Kullanıcının seçtiği
-- başka yazı tiplerine dokunulmaz.
local NO_TURKISH = {
    ["fonts\\frizqt__.ttf"] = true, ["fonts\\frizqt___cyr.ttf"] = true,
    ["fonts\\morpheus.ttf"] = true, ["fonts\\morpheus_cyr.ttf"] = true,
    ["fonts\\skurri.ttf"] = true, ["fonts\\skurri_cyr.ttf"] = true,
}
local FALLBACK_FONT = "Fonts\\ARIALN.TTF"
local fontHooked, fontSwapped, fontFixing = {}, {}, false    -- nesne -> true / özgün dosya

local function LacksTurkish(file)
    return type(file) == "string" and NO_TURKISH[file:lower():gsub("/", "\\")] == true
end

local function FixFont(target)
    if fontFixing or type(target) ~= "table" or not (DB and DB.fixFont) then return end
    local ok, file, size, flags = pcall(target.GetFont, target)
    if not ok or type(size) ~= "number" or not LacksTurkish(file) then return end
    local good = ChatFontNormal:GetFont()
    if type(good) ~= "string" or LacksTurkish(good) then good = FALLBACK_FONT end
    fontFixing = true
    local set = pcall(target.SetFont, target, good, size, type(flags) == "string" and flags or "")
    fontFixing = false
    if set then fontSwapped[target] = file end
end

local function WatchFont(target)
    if type(target) ~= "table" or not (target.GetFont and target.SetFont) or fontHooked[target] then return end
    fontHooked[target] = true
    -- başka bir eklenti yazı tipini sonradan yeniden verirse düzeltme yinelenir
    hooksecurefunc(target, "SetFont", Safe(FixFont))
    if target.SetFontObject then hooksecurefunc(target, "SetFontObject", Safe(FixFont)) end
end

-- Konuşma balonlarının yazı tipi bir ailedir: Latin harfli (Türkçe dahil) metni "roman" üyesi çizer.
local function BubbleFonts()
    local family = _G.ChatBubbleFont
    if type(family) ~= "table" then return {} end
    local fonts = { family }
    if family.GetFontObjectForAlphabet then
        local ok, member = pcall(family.GetFontObjectForAlphabet, family, "roman")
        if ok and type(member) == "table" and member ~= family then fonts[2] = member end
    end
    return fonts
end

-- Bütün sohbet pencerelerinin yazma kutularını ve konuşma balonlarını düzeltir; ayar kapalıysa
-- özgün yazı tipini geri verir.
local function FixChatFonts()
    if not DB then return end
    if not DB.fixFont then
        for target, file in pairs(fontSwapped) do
            local ok, _, size, flags = pcall(target.GetFont, target)
            if ok and type(size) == "number" then pcall(target.SetFont, target, file, size, flags or "") end
        end
        fontSwapped = {}
        return
    end
    for _, target in ipairs(BubbleFonts()) do
        WatchFont(target)
        FixFont(target)
    end
    local count = (Constants and Constants.ChatFrameConstants and Constants.ChatFrameConstants.MaxChatWindows)
        or NUM_CHAT_WINDOWS or 10
    for i = 1, count do
        local chatFrame = _G["ChatFrame" .. i]
        local box = _G["ChatFrame" .. i .. "EditBox"] or (type(chatFrame) == "table" and chatFrame.editBox) or nil
        if type(box) == "table" then
            for _, target in ipairs({ box, box.header }) do
                WatchFont(target)
                FixFont(target)
            end
        end
    end
end

--------------------------------------------------------------------------------------------
-- Pencerenin kullandığı işlemler
--------------------------------------------------------------------------------------------
-- Metni sohbet kutusuna koyar (Enter size kalır). keepTranslating verilmezse metin hazır çeviri
-- sayılır ve gönderirken yeniden çevrilmez. Kutuya konduysa true döner; konamadıysa nedenini kendisi yazar.
function TF.PutInChat(text, keepTranslating)
    local open = (ChatFrameUtil and ChatFrameUtil.OpenChat) or ChatFrame_OpenChat
    if not open then return false end
    if ChatLocked() then
        Print(T("Oyun savaşta ve maçta eklentinin sohbet kutusuna koyduğu mesajı göndermiyor. Kutuya konmayan mesajınız: ") .. Escape(text))
        return false
    end
    local box = open(text)
    if not box then
        box = (ChatFrameUtil and ChatFrameUtil.GetActiveWindow and ChatFrameUtil.GetActiveWindow())
            or (ChatEdit_GetActiveWindow and ChatEdit_GetActiveWindow())
    end
    if not keepTranslating then pasteBox = box end
    return true
end

-- Metni oyun diline çevirir: köprüyle; köprü yoksa ya da çevrimdışı seçiliyse eklentinin sözlüğüyle.
-- callback(çeviri, nasıl): nasıl = "offline" ise sözlükle ya da bellekten geldi (çeviri nil olabilir).
-- Döner: "offline", true (köprüye gitti) ya da false ve neden.
function TF.TranslateToGame(text, meta, callback)
    if UseOffline() then
        callback((OfflineToGame(text)), "offline")
        return "offline"
    end
    local known = OutgoingShortcut(text)
    if known then
        callback(known, "offline")
        return "offline"
    end
    return TF.Request("game", meta, text, function(result, why)
        if result then MemoryPut("out", text, result) end
        if not result and why == "nobridge" then
            callback((OfflineToGame(text)), "offline")
        elseif why then
            callback(result, why)
        else
            callback(result)
        end
    end)
end

-- Pencereden yazılan metni oyun diline çevirir. Geri dönüş kanalı yoksa çeviri panoya gelir.
function TF.TranslateOutgoing(text, callback)
    local how = TF.TranslateToGame(text, T("[pencere] sen"), callback)
    if how == "offline" then return "offline" end
    if how then return "request" end
    SendToApp(KIND_OUTGOING, "Pencere\n" .. Clean(text))
    return "clipboard"
end

-- Masaüstü penceresi açılmak istendiğinde köprü çalışıyor mu? Yakın zamanda yanıt vermediyse kısa bir
-- "[ping]" sorulur (köprü çevirmeden hemen yanıtlar). Yanıt yoksa programın kapalı olduğu söylenir.
local PING_GAP = 30
local pingAt

local function AppNotRunning()
    Print(T("Masaüstü programı çalışmıyor, pencere açılamadı. TranslateForever.exe'yi başlatın; programın sağ tık menüsünden \"Windows açılınca başlat\"ı işaretlerseniz oyunla birlikte açılır."))
end

local function CheckAppRunning()
    if BridgeKnownDown() then
        AppNotRunning()
        return
    end
    local now = GetTime()
    if BridgeFresh() or (pingAt and now - pingAt < PING_GAP) then return end
    pingAt = now
    TF.Request("my", "[ping]", "ok", function(result, why)       -- savaşta ya da yazarken sorulmaz
        if not result and why == "nobridge" then AppNotRunning() end
    end)
end

-- Masaüstü penceresini gösterir/gizler. state: "show" · "hide" · "settings" · nil (değiştir)
function TF.ToggleApp(state)
    SendToApp(KIND_APP_TOGGLE, state or "toggle")
    if state ~= "hide" then CheckAppRunning() end
end

-- "/1 merhaba" -> "/1", "merhaba";  "/w Jaina selam" -> "/w Jaina", "selam";  önek yoksa nil, metin
local NAME_WORDS = { ["/w"] = 1, ["/whisper"] = 1, ["/t"] = 1, ["/tell"] = 1, ["/cw"] = 2 }
function TF.SplitCommand(text)
    text = text:match("^%s*(.-)%s*$")
    local command = text:match("^(/%S+)%s")
    if not command then return nil, text end
    local prefix, rest = command, text:sub(#command + 1):match("^%s*(.*)$")
    for _ = 1, NAME_WORDS[command:lower()] or 0 do
        local word, tail = rest:match("^(%S+)%s+(.*)$")
        if not word then return nil, text end
        prefix, rest = prefix .. " " .. word, tail
    end
    if rest == "" then return nil, text end
    return prefix, rest
end

--------------------------------------------------------------------------------------------
-- Hazır mesajlar
--------------------------------------------------------------------------------------------
local MAX_REPLIES = 10
local DEFAULT_REPLIES = {       -- Türkçe etiket · gönderilecek İngilizce
    { T("Selam"), "Hello!" }, { T("Hazırım"), "Ready!" }, { T("Bir saniye"), "One sec, brb" },
    { T("Mana bekleyin"), "Wait for mana please" }, { T("Summon lütfen"), "Summon please" },
    { T("Teşekkürler"), "Thanks!" }, { T("Özür dilerim"), "My bad, sorry" }, { T("İyi oyundu"), "Thanks, GG!" },
}
TF.MAX_REPLIES = MAX_REPLIES

-- Seçilebilir simgeler; ilk onu yeni mesajlara sırayla atanır.
local ICON_NAMES = {
    "Spell_Holy_WordFortitude", "Ability_Warrior_BattleShout", "INV_Misc_PocketWatch_01", "INV_Drink_07",
    "Spell_Shadow_Twilight", "INV_Misc_Gift_01", "Ability_Rogue_FeignDeath", "Spell_Holy_GreaterBlessingofKings",
    "INV_Misc_Note_01", "INV_Misc_QuestionMark",
    "Spell_Holy_Heal", "Spell_Holy_Resurrection", "Spell_Holy_PowerWordShield", "Spell_Nature_HealingTouch",
    "Spell_Nature_Bloodlust", "Ability_Defend", "Ability_Warrior_Charge", "Ability_Stealth",
    "INV_Sword_04", "Ability_Hunter_SniperShot", "Spell_Fire_FlameBolt", "Spell_Frost_FrostBolt02",
    "Spell_Frost_FrostNova", "Spell_Nature_Lightning", "Spell_Shadow_ShadowBolt", "Spell_Nature_Polymorph",
    "Spell_Arcane_Blink", "Spell_Arcane_PortalOrgrimmar", "INV_Misc_Rune_01", "Ability_Mount_RidingHorse",
    "INV_Misc_Food_15", "INV_Potion_54", "INV_Potion_76", "INV_Misc_Bag_08",
    "INV_Misc_Coin_01", "INV_Misc_Key_03", "INV_Misc_Map_01", "INV_Misc_Bone_HumanSkull_01",
    "Spell_Holy_SealOfMight", "INV_Misc_Head_Dragon_01",
}
TF.ICONS = {}
for i, name in ipairs(ICON_NAMES) do TF.ICONS[i] = "Interface\\Icons\\" .. name end
for i = 1, 8 do TF.ICONS[#TF.ICONS + 1] = "Interface\\TargetingFrame\\UI-RaidTargetingIcon_" .. i end   -- oyunun işaret simgeleri

function TF.ReplyIcon(index)
    local reply = DB and DB.replies[index]
    return (reply and reply.icon) or TF.ICONS[(index - 1) % 10 + 1]
end

function TF.GetReplies() return DB and DB.replies or {} end

function TF.AddReply(label, text)
    if #DB.replies >= MAX_REPLIES then
        Print(T("En fazla ") .. MAX_REPLIES .. T(" hazır mesaj olabilir; önce birini silin (Shift+sağ tık)."))
        return false
    end
    DB.replies[#DB.replies + 1] = { label = Utf8Cut(label, 60), text = Utf8Cut(text, 255), icon = TF.ICONS[#DB.replies % 10 + 1] }
    Fire("replies")
    Print(T("Hazır mesaj eklendi: ") .. Escape(label) .. " |cff999999->|r " .. Escape(text))
    return true
end

-- field: "label" (çarkta görünen yazı) · "text" (gönderilecek mesaj) · "icon" (doku yolu)
function TF.UpdateReply(index, field, value)
    local reply = DB.replies[index]
    if not reply or type(value) ~= "string" or value == "" then return end
    if field == "label" then value = Utf8Cut(value, 60) elseif field == "text" then value = Utf8Cut(value, 255) end
    if reply[field] == value then return end
    reply[field] = value
    Fire("replies")
end

function TF.MoveReply(index, delta)
    local other = index + delta
    if not (DB.replies[index] and DB.replies[other]) then return end
    DB.replies[index], DB.replies[other] = DB.replies[other], DB.replies[index]
    Fire("replies")
end

function TF.RemoveReply(index)
    local removed = table.remove(DB.replies, index)
    if removed then
        Fire("replies")
        Print(T("Hazır mesaj silindi: ") .. Escape(removed.label))
    end
end

-- Hazır mesajı sohbetin o anki kanalına gönderir. Eklentiler sohbete mesaj gönderemediği için
-- satırı köprü yazar; tuş gönderimi kapalıysa ya da bir yazı kutusu açıksa mesaj sohbet kutusuna
-- konur ve Enter size kalır. Köprüye verildiyse true döner.
--
-- Oyun, kısa sürede çok sayıda ya da art arda aynı mesajı spam sayar ve sohbet sunucusundan
-- düşürür ("disconnected from the Chat Server"). Bu yüzden hazır mesajlar seyreltilir.
local READY_GAP, READY_REPEAT_GAP = 2, 15        -- iki mesaj arası / aynı mesajın tekrarı arası (sn)
local lastReadyAt, lastReadyText = -1000, nil

local function NotTyped(text)                         -- satırı yazacak köprü yok: Enter size kalır
    BridgeNotice(TF.PutInChat(text)
        and T("Masaüstü programı yanıt vermiyor; mesaj sohbet kutusuna kondu, Enter ile gönderin.") or nil)
end

-- Satırı çevirmeden köprüye yazdırır; prefix nil ise oyundaki son kanala gider.
function TF.TypeLine(text, prefix)
    local deadline = GetTime() + TYPE_WAIT
    passText, passTextUntil = text, deadline
    SendToApp(KIND_TYPE, (prefix and prefix .. " " or "") .. text)
    C_Timer.After(TYPE_WAIT, function()               -- köprü yazmadıysa mesaj sohbet kutusuna konur
        if passText ~= text or passTextUntil ~= deadline then return end
        passText = nil
        if BridgeFresh() then                         -- köprü çalışıyor ama satırı yazamadı
            aliveAt = nil
            if not CloseEmptyChatBox() then
                Print(T("Masaüstü programı sohbete yazamadı ve şu mesaj gitmedi: ") .. Escape(text))
                return
            end
            if TF.PutInChat(text) then
                Print(T("Masaüstü programı mesajı sohbete yazamadı (o sırada bir tuşa basılı olabilir); mesaj sohbet kutusuna kondu, Enter ile gönderin."))
            end
            return
        end
        BridgeDown()
        NotTyped(text)
    end)
end

function TF.SendNow(text)
    local focus = GetCurrentKeyBoardFocus and GetCurrentKeyBoardFocus()
    if not DB.autosend or IsSecret(focus) or focus ~= nil then
        TF.PutInChat(text)
        return false
    end
    if OfflineAlways() then                           -- çevrimdışı: satırı yazacak köprü yok, Enter size kalır
        TF.PutInChat(text)
        return false
    end
    if BridgeKnownDown() then
        NotTyped(text)
        return false
    end

    local now = GetTime()
    if text == lastReadyText and now - lastReadyAt < READY_REPEAT_GAP then
        Print(T("Bu mesajı az önce gönderdiniz. Aynı mesajı art arda göndermek oyunun spam korumasını tetikler."))
        return false
    elseif now - lastReadyAt < READY_GAP then
        Print(T("Çok hızlı: hazır mesajlar arasında birkaç saniye bekleyin."))
        return false
    end
    lastReadyAt, lastReadyText = now, text

    local box = (ChatFrameUtil and ChatFrameUtil.ChooseBoxForSend and ChatFrameUtil.ChooseBoxForSend())
        or (ChatEdit_ChooseBoxForSend and ChatEdit_ChooseBoxForSend())
        or (DEFAULT_CHAT_FRAME and DEFAULT_CHAT_FRAME.editBox)
    local chatType = box and box.GetAttribute and box:GetAttribute("chatType")
    if IsSecret(chatType) or type(chatType) ~= "string" then chatType = "SAY" end
    if chatType == "PARTY" and not IsInGroup() then chatType = "SAY" end
    if (chatType == "RAID" or chatType == "RAID_WARNING") and not IsInRaid() then chatType = "SAY" end
    if (chatType == "GUILD" or chatType == "OFFICER") and not IsInGuild() then chatType = "SAY" end
    if chatType == "INSTANCE_CHAT" and not IsInGroup(LE_PARTY_CATEGORY_INSTANCE) then chatType = "SAY" end

    TF.TypeLine(text, box and ChannelPrefix(box, chatType))
    return true
end

-- Uçtan uca dener: metin uygulamaya gider, çevirisi oyuna geri gelir.
function TF.Test()
    appDownAt = nil
    local sent = TF.Request("my", "[test]", "The connection works.", function(result, why)
        if result then
            Print(T("|cff66dd66Bağlantı çalışıyor.|r Gelen çeviri: ") .. Escape(result))
        elseif TF.CancelNote(why) then
            Print(TF.CancelNote(why))
        else
            Print(T("|cffdd6666Köprü yanıt vermedi|r (") .. (TF.returnDiag or "?") .. T("). TranslateForever.exe çalışıyor mu?"))
        end
    end)
    if not sent then
        SendToApp(KIND_PING, "ping", 5)
        Print(T("Tek yönlü test: kare 5 saniye sol üst köşede; masaüstü penceresinde \"Oyun bağlantısı çalışıyor\" yazmalı."))
    end
end

function TF.GetSetting(key) return DB and DB[key] end

-- Arayüz dilini değiştirir ("tr" ya da "en"). Hazır gelen mesajların hâlâ değiştirilmemiş
-- etiketleri de yeni dile çevrilir. Yazılar kurulurken okunduğu için arayüz yeniden yüklenir.
function TF.SetLanguage(language)
    DB.askLanguage = nil
    if language ~= "tr" and language ~= "en" or language == DB.uiLanguage then
        Fire("settings")
        return
    end
    for _, reply in ipairs(DB.replies or {}) do
        for _, default in ipairs(DEFAULT_REPLIES) do
            local turkish, english = default[1], EN[default[1]]
            if language == "en" and reply.label == turkish and english then reply.label = english end
            if language == "tr" and reply.label == english then reply.label = turkish end
        end
    end
    DB.uiLanguage = language
    Print(T("Arayüz dili değişiyor; arayüz yeniden yükleniyor."))
    if ReloadUI then ReloadUI() end
end

-- Sözlük ilk kullanımda kurulur (çeyrek saniye kadar): gelen ilk mesajda oyun takılmasın diye önceden.
local function WarmDictionary()
    if DB.instant and TF.Offline then TF.Offline.Detect("ok") end
end

function TF.SetSetting(key, value)
    DB[key] = value
    -- Anında çeviride özgün metne dil bağlantısından dönülür: biri açılınca öteki de açılır, kapanınca kapanır.
    if key == "instant" and value then
        DB.marker = true
        WarmDictionary()
    elseif key == "marker" and not value then
        DB.instant = false
    end
    if key == "auto" or key == "autosend" then passUntil, passNo, passText, pasteBox = nil, nil, nil, nil end
    if key == "fixFont" then FixChatFonts() end
    Fire("settings")
end

--------------------------------------------------------------------------------------------
-- Komutlar ve başlangıç
--------------------------------------------------------------------------------------------
local function OnOff(v) return v and T("|cff66dd66açık|r") or T("|cffdd6666kapalı|r") end

local function Toggle(key, label)
    TF.SetSetting(key, not DB[key])
    Print(label .. ": " .. OnOff(DB[key]))
end

SLASH_TRANSLATEFOREVER1 = "/tf"
SLASH_TRANSLATEFOREVER2 = "/translateforever"
SlashCmdList.TRANSLATEFOREVER = Safe(function(msg)
    -- Yalnızca A-Z küçültülür: string.lower bazı yerel ayarlarda UTF-8 baytlarını bozar ("sözlük" tanınmaz).
    local cmd = (msg or ""):match("^%s*(%S*)"):gsub("[A-Z]", function(c) return string.char(c:byte() + 32) end)
    if cmd == "lang" or cmd == "dil" or cmd == "language" then
        local language = (msg or ""):lower():match("^%s*%S+%s+(%a+)")
        language = ({ tr = "tr", turkce = "tr", ["türkçe"] = "tr", en = "en", english = "en", ingilizce = "en" })[language]
        if language then TF.SetLanguage(language) else Print(T("Kullanım: |cffffffff/tf lang tr|r ya da |cffffffff/tf lang en|r")) end
        return
    end
    if cmd == "hata" or cmd == "errors" then
        local errors = DB.errors or {}
        PrintChat(#errors == 0 and T("Kayıtlı hata yok.") or (#errors .. T(" hata kayıtlı; en yenisi: ") .. errors[1]:gsub("|", "||")))
        return
    end
    if cmd == "" and TF.ToggleWindow then
        TF.ToggleWindow()
    elseif cmd == "auto" or cmd == "oto" then
        Toggle("auto", T("Her mesajı çevir (kapalıyken yalnızca Shift+Enter çevirir)"))
    elseif cmd == "gonder" or cmd == "gönder" or cmd == "keys" then
        Toggle("autosend", T("Tuş gönderimi (çeviriyi oyuna yaz / otomatik gönder)"))
    elseif cmd == "etiket" or cmd == "tr" or cmd == "marker" then
        Toggle("marker", T("Mesajlardaki dil bağlantısı ([TR], [RU]...)"))
    elseif cmd == "anında" or cmd == "aninda" or cmd == "instant" then
        Toggle("instant", T("Bilinen mesajları anında çevir"))
    elseif cmd == "toplu" or cmd == "batch" then
        C_Timer.After(0, TF.TranslateRecent)             -- komutun yazıldığı sohbet kutusu önce kapansın
    elseif cmd == "offline" or cmd == "cevrimdisi" or cmd == "çevrimdışı" then
        local first, second = (msg or ""):match("^%s*%S+%s+([%a%-]+)%s+([%a%-]+)")
        local my, game = TF.LanguageCode(first), TF.LanguageCode(second)
        local extra = (msg or ""):match("^%s*%S+%s+(%S)")
        if my and game then
            TF.SetLanguages(my, game)
            Print(T("Diller: ") .. TF.LanguageName(my) .. " > " .. TF.LanguageName(game))
        elseif extra then
            Print(T("Kullanım: |cffffffff/tf offline tr en|r  (benim dilim, oyun dili: tr, en, de, fr, es, it, pt, ru, pl, ja...)"))
        else
            Toggle("offlineAlways", T("Her zaman çevrimdışı çevir"))
        end
    elseif cmd == "sözlük" or cmd == "sozluk" or cmd == "dict" or cmd == "dictionary" then
        -- Sözlük penceresi (UI.lua); /tf sözlük <sözcük> aramayla açar.
        if TF.ShowDictionary then TF.ShowDictionary((msg or ""):match("^%s*%S+%s+(.-)%s*$")) end
    elseif cmd == "görev" or cmd == "gorev" or cmd == "quest" then
        if TF.TranslateQuest then TF.TranslateQuest() end
    elseif cmd == "test" then
        TF.Test()
    elseif cmd == "kare" or cmd == "frame" then
        SendToApp(KIND_PING, "ping", 5)
        Print(T("Tanılama karesi 5 saniye sol üst köşede."))
    elseif cmd == "uygulama" or cmd == "app" then
        TF.ToggleApp()
    elseif cmd == "servis" or cmd == "service" then
        TF.ToggleApp("settings")
        Print(T("Çeviri servisinin ayarları masaüstünde açıldı (Alt+Tab): servis ve anahtar. Diller oyunda seçilir: /tf ayar."))
    elseif cmd == "kilit" or cmd == "lock" then
        Toggle("chatBarLocked", T("Sohbet düğmeleri kilidi"))
    elseif cmd == "minimap" then
        Toggle("minimap", T("Minimap düğmesi"))
    elseif cmd == "collect" then                         -- geliştirici: yardımda yazmaz (Quest.lua, Capture)
        Toggle("questCapture", T("Görev metni toplama (geliştirici için, tools/import_quest_captures.py)"))
    elseif cmd == "ayar" or cmd == "ayarlar" or cmd == "settings" or cmd == "options" then
        if TF.OpenOptions then TF.OpenOptions() end
    elseif cmd == "cark" or cmd == "çark" or cmd == "wheel" then
        if TranslateForever_Wheel then TranslateForever_Wheel("down") end
    elseif cmd == "ekle" or cmd == "add" then
        local label = (msg or ""):match("^%s*%S+%s+(.-)%s*$") or ""
        if label == "" then
            Print(T("Kullanım: |cffffffff/tf ekle mesaj|r  (kendi dilinizde yazın; oyun diline otomatik çevrilir)"))
        elseif not TF.TranslateToGame(label, T("[hazır mesaj]"), function(result, how)
            if result then
                TF.AddReply(label, result)
            elseif how == "offline" then
                Print(T("Çevrimdışı sözlükte karşılık bulunamadı; hazır mesaj eklenmedi."))
            else
                Print(T("Çeviri gelmedi; hazır mesaj eklenmedi."))
            end
        end) then
            Print(T("Şu an çeviri alınamıyor (savaş, açık yazı kutusu ya da tuş gönderimi kapalı)."))
        end
    else
        PrintChat(T("Her mesajı çevir ") .. OnOff(DB.auto) .. T(" (kapalıyken Shift+Enter çevirir), tuş gönderimi ") .. OnOff(DB.autosend) .. T(", dil bağlantısı ") .. OnOff(DB.marker))
        PrintChat(T("|cffffffff/tf|r pencere  ·  |cffffffff/tf ayar|r ayarlar ve çark düzeni  ·  |cffffffff/tf cark|r hazır mesaj çarkı  ·  |cffffffff/tf ekle <mesaj>|r  ·  |cffffffff/tf auto|r  ·  |cffffffff/tf gonder|r  ·  |cffffffff/tf etiket|r  ·  |cffffffff/tf toplu|r son mesajları çevir  ·  |cffffffff/tf anında|r bilinenleri anında çevir  ·  |cffffffff/tf test|r  ·  |cffffffff/tf offline|r çevrimdışı  ·  |cffffffff/tf sözlük|r çevrimdışı sözlük  ·  |cffffffff/tf görev|r açık görevi çevir  ·  |cffffffff/tf uygulama|r masaüstü penceresi  ·  |cffffffff/tf minimap|r minimap düğmesi  ·  |cffffffff/tf lang en|r English"))
    end
end)

local events = CreateFrame("Frame")
events:RegisterEvent("ADDON_LOADED")
events:RegisterEvent("PLAYER_LOGIN")
events:RegisterEvent("PLAYER_ENTERING_WORLD")
events:RegisterEvent("DISPLAY_SIZE_CHANGED")
events:RegisterEvent("UI_SCALE_CHANGED")
events:RegisterEvent("PLAYER_REGEN_DISABLED")
events:RegisterEvent("ADDON_ACTION_BLOCKED")
events:RegisterEvent("ADDON_ACTION_FORBIDDEN")
events:SetScript("OnEvent", Safe(function(self, event, arg1, arg2)
    if event == "ADDON_LOADED" then
        if arg1 ~= ADDON_NAME then return end
        TranslateForeverDB = TranslateForeverDB or {}
        DB = TranslateForeverDB
        DB.stripOK = nil                                 -- önceki sürümün şerit kaydı (artık kullanılmıyor)
        if DB.uiLanguage ~= "tr" and DB.uiLanguage ~= "en" then
            local fresh = next(DB) == nil
            DB.uiLanguage = fresh and "en" or "tr"       -- önceki sürümden gelenler Türkçe kalır
            DB.askLanguage = fresh or nil                -- yeni kurulumda ilk girişte dil sorulur
        end
        if not DB.shiftEnterTranslates then           -- Enter olduğu gibi, Shift+Enter çevirerek gönderir
            DB.shiftEnterTranslates = true
            DB.auto = false
        end
        if DB.marker == nil then DB.marker = true end
        if DB.autosend == nil then DB.autosend = true end
        if DB.chatBar == nil then DB.chatBar = true end
        if DB.chatBarLocked == nil then DB.chatBarLocked = true end
        if DB.fixFont == nil then DB.fixFont = true end
        if DB.minimap == nil then DB.minimap = true end
        if DB.offlineAlways == nil then DB.offlineAlways = false end
        if DB.instant == nil then DB.instant = false end     -- bilinen mesajlar çevrilmiş olarak gelsin mi
        if DB.questAuto == nil then DB.questAuto = true end   -- görevler kendiliğinden çevrilir (ayarlardan kapatılır)
        if not TF.IsLanguage(DB.offlineMy) then DB.offlineMy = DB.uiLanguage == "tr" and "tr" or LocaleLanguage() end
        if not TF.IsLanguage(DB.offlineGame) then DB.offlineGame = "en" end
        -- Diller oyunda seçildiyse program onlara uyar: etiket, görev dili ve bellek baştan seçilen dille
        -- başlar, programın ilk yanıtı beklenmez. Program eski sürümse (bridgeFollows false) onun dili kalır.
        if DB.languagesSet and DB.bridgeFollows ~= false then DB.bridgeMy = DB.offlineMy end
        CleanSaved()
        if TF.Offline and TF.Offline.SetUserPhrases then TF.Offline.SetUserPhrases(DB.userPhrases) end
        if type(DB.replies) ~= "table" then
            DB.replies = {}
            for i, reply in ipairs(DEFAULT_REPLIES) do DB.replies[i] = { label = T(reply[1]), text = reply[2] } end
        end
        for i, reply in ipairs(DB.replies) do            -- simgesi olmayan eski kayıtlara sırasına göre simge
            if not reply.icon then reply.icon = TF.ICONS[(i - 1) % 10 + 1] end
        end
        Fire("settings")
    elseif event == "PLAYER_LOGIN" then
        playerGUID = UnitGUID("player")
        Layout()
        SetupIncoming()
        SetupOutgoing()
        FixChatFonts()
        WarmDictionary()
    elseif event == "PLAYER_ENTERING_WORLD" then
        self:UnregisterEvent("PLAYER_ENTERING_WORLD")
        C_Timer.After(3, function()
            SendToApp(KIND_PING, "ping")
            SendLanguages()                              -- program dilleri oyundan alır (seçildiyse)
        end)
        C_Timer.After(1, Safe(FixChatFonts))             -- sonradan oluşturulan yazma kutuları için
    elseif event == "PLAYER_REGEN_DISABLED" then         -- savaş: klavye alıcı kutusunda kalmasın
        CancelUnasked("combat")
    elseif event == "ADDON_ACTION_BLOCKED" or event == "ADDON_ACTION_FORBIDDEN" then
        if arg1 ~= ADDON_NAME then return end
        local action, locked = tostring(arg2), ChatLocked()
        local owner = issecurevariable and select(2, issecurevariable("LAST_ACTIVE_CHAT_EDIT_BOX"))  -- kutuyu bozan eklenti
        Remember(event .. " " .. action .. (locked and ", chat locked" or "") .. ", box: " .. tostring(owner))
        -- Savaş alanında oyun işlevin adını vermez: "UNKNOWN()".
        if action:find("SendChatMessage", 1, true) or (locked and action:find("UNKNOWN", 1, true)) then
            Print(T("Oyun, eklenti yüzünden mesajınızı göndermedi. /reload yazın, sonra mesajı yeniden gönderin."))
        end
    else
        Layout()
    end
end))
