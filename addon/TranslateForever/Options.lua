-- TranslateForever ayar sayfası: oyunun Options > AddOns listesinde görünür.
-- Üç sekme: Sohbet (sohbet çevirisi, sohbet düğmeleri, çevrimdışı sözlük, masaüstü programı),
-- Görevler (kendiliğinden çeviri, görev paketinin durumu, görev kütüphanesi) ve Hazır mesajlar
-- (çarkın düzenleyicisi: simge, çarkta görünen yazı, gönderilecek mesaj).

local TF = _G.TranslateForever
local ui = TF.ui
local T = TF.T

local ROW_HEIGHT, LEFT = 28, 16
local ICON_X, LABEL_X, TEXT_X, TRANSLATE_X, UP_X, DOWN_X, DELETE_X = LEFT, LEFT + 36, LEFT + 196, LEFT + 440, LEFT + 498, LEFT + 524, LEFT + 550
local COLUMN = 300                                       -- iki sütunlu işaret kutularında sağ sütun
local PAGE_TOP = -100                                    -- sekmelerin altı
local GREY, WHITE = { 0.7, 0.7, 0.7 }, { 1, 1, 1 }
local GREEN, ORANGE, RED = { 0.4, 0.87, 0.4 }, { 1, 0.6, 0.2 }, { 0.87, 0.4, 0.4 }

local panel = CreateFrame("Frame", "TranslateForeverOptions")
panel.name = "TranslateForever"
panel:Hide()
-- Hafif koyu zemin: Options penceresinin arkasındaki oyun dünyası yazıları karıştırmasın.
local backdrop = panel:CreateTexture(nil, "BACKGROUND")
backdrop:SetColorTexture(0, 0, 0, 0.55)
backdrop:SetAllPoints()
TF.optionsPanel = panel

local rows, checks, addButton, picker = {}, {}, nil, nil
local myLanguageButton, gameLanguageButton, bridgeStatus
local pages, tabs, selectedTab = {}, {}, "chat"
local quest = {}                                         -- Görevler sekmesinin yazıları ve düğmeleri

--------------------------------------------------------------------------------------------
-- Simge seçici
--------------------------------------------------------------------------------------------
local function ShowPicker(index, anchor)
    if not picker then
        picker = ui.Panel(UIParent, 0.97)
        picker:SetFrameStrata("TOOLTIP")
        picker:SetClampedToScreen(true)
        picker:EnableMouse(true)
        local columns, size, gap = 8, 30, 3
        picker:SetSize(columns * (size + gap) + gap + 8, math.ceil(#TF.ICONS / columns) * (size + gap) + gap + 34)
        ui.Label(picker, T("Simge seçin"), 13):SetPoint("TOPLEFT", 8, -7)
        ui.Button(picker, "X", 24, function() picker:Hide() end):SetPoint("TOPRIGHT", -4, -4)
        for i, texture in ipairs(TF.ICONS) do
            local button = CreateFrame("Button", nil, picker)
            button:SetSize(size, size)
            button:SetPoint("TOPLEFT", 4 + gap + ((i - 1) % columns) * (size + gap), -30 - math.floor((i - 1) / columns) * (size + gap))
            local icon = button:CreateTexture(nil, "ARTWORK")
            icon:SetAllPoints()
            icon:SetTexture(texture)
            button:SetHighlightTexture("Interface\\Buttons\\ButtonHilight-Square")
            button:SetScript("OnClick", TF.Safe(function()
                TF.UpdateReply(picker.index, "icon", texture)
                picker:Hide()
            end))
        end
    end
    if picker:IsShown() and picker.index == index then
        picker:Hide()
        return
    end
    picker.index = index
    picker:ClearAllPoints()
    picker:SetPoint("TOPLEFT", anchor, "TOPRIGHT", 6, 0)
    picker:Show()
end

--------------------------------------------------------------------------------------------
-- Yardımcılar
--------------------------------------------------------------------------------------------
-- Bölüm başlığı: altın yazı, yanında gri açıklama, altında ince çizgi.
local function Section(parent, text, y, note)
    local header = ui.Label(parent, text, 15)
    header:SetPoint("TOPLEFT", LEFT, y)
    if note then ui.Label(parent, note, 12, GREY):SetPoint("LEFT", header, "RIGHT", 12, 0) end
    local line = parent:CreateTexture(nil, "ARTWORK")
    line:SetColorTexture(1, 0.82, 0, 0.25)
    line:SetHeight(1)
    line:SetPoint("TOPLEFT", parent, "TOPLEFT", LEFT, y - 19)
    line:SetPoint("TOPRIGHT", parent, "TOPRIGHT", -LEFT, y - 19)
    return header
end

-- Ayar işaret kutuları; settings: { anahtar, yazı, ipucu }. İki sütun, columns = 1 ise tek sütun.
local function Checks(parent, settings, y, columns)
    columns = columns or 2
    for i, setting in ipairs(settings) do
        local check = ui.Check(parent, setting[2], setting[1], { setting[2], setting[3] })
        check:SetPoint("TOPLEFT", LEFT - 2 + ((i - 1) % columns) * COLUMN, y - math.floor((i - 1) / columns) * 28)
        -- Uzun yazı yandaki sütunun altına taşmasın: sığmayan kısım "..." olur, tamamı ipucunda.
        check.label:SetWidth(columns == 1 and 560 or 266)
        check.label:SetWordWrap(false)
        check.label:SetJustifyH("LEFT")
        checks[#checks + 1] = check
    end
end

-- Gri, sarmalı açıklama yazısı.
local function Note(parent, text, y, width)
    local fs = ui.Label(parent, text, 12, GREY)
    fs:SetPoint("TOPLEFT", LEFT, y)
    fs:SetWidth(width or 590)
    fs:SetWordWrap(true)
    return fs
end

--------------------------------------------------------------------------------------------
-- Hazır mesaj satırları
--------------------------------------------------------------------------------------------
local function EditBox(parent, width, onSave)
    local box = CreateFrame("EditBox", nil, parent, "InputBoxTemplate")
    box:SetAutoFocus(false)
    box:SetSize(width, 24)
    box:SetFont(ChatFontNormal:GetFont(), 13, "")
    box:SetMaxLetters(255)
    local function Save(self)
        local text = self:GetText():match("^%s*(.-)%s*$")
        if text ~= "" and text ~= self.saved then onSave(text) end
    end
    box:SetScript("OnEnterPressed", TF.Safe(function(self)
        Save(self)
        self:ClearFocus()
    end))
    box:SetScript("OnEditFocusLost", TF.Safe(Save))
    box:SetScript("OnEscapePressed", function(self)
        self:SetText(self.saved or "")
        self:ClearFocus()
    end)
    return box
end

local function Row(parent, index, y)
    local row = {}
    row.icon = CreateFrame("Button", nil, parent)
    row.icon:SetSize(26, 26)
    row.icon:SetPoint("TOPLEFT", ICON_X, y)
    row.icon.texture = row.icon:CreateTexture(nil, "ARTWORK")
    row.icon.texture:SetAllPoints()
    row.icon:SetHighlightTexture("Interface\\Buttons\\ButtonHilight-Square")
    row.icon:SetScript("OnClick", TF.Safe(function(self) ShowPicker(index, self) end))
    ui.AddTip(row.icon, { T("Simge"), T("Tıklayıp çarkta görünecek simgeyi seçin.") })

    row.label = EditBox(parent, 150, function(text) TF.UpdateReply(index, "label", text) end)
    row.label:SetPoint("TOPLEFT", LABEL_X + 6, y - 1)
    row.text = EditBox(parent, 232, function(text) TF.UpdateReply(index, "text", text) end)
    row.text:SetPoint("TOPLEFT", TEXT_X + 6, y - 1)

    row.translate = ui.Button(parent, T("Çevir"), 52, function()
        local label = row.label:GetText():match("^%s*(.-)%s*$")
        if label == "" then return end
        row.label:ClearFocus()                           -- çevirinin geri dönebilmesi için odak bırakılır
        row.text:ClearFocus()
        TF.UpdateReply(index, "label", label)
        local sent, reason = TF.TranslateToGame(label, T("[hazır mesaj]"), function(result, how)
            if result then
                TF.UpdateReply(index, "text", result)
            elseif how == "offline" then
                TF.Print(T("Çevrimdışı sözlükte karşılık bulunamadı."))
            else
                TF.Print(TF.CancelNote(how) or T("Çeviri gelmedi; masaüstü köprüsü açık mı?"))
            end
        end)
        if not sent then TF.Print(T("Şu an çeviri alınamıyor (") .. reason .. ").") end
    end)
    row.translate:SetPoint("TOPLEFT", TRANSLATE_X, y)
    ui.AddTip(row.translate, { T("Çevir"), T("Soldaki yazıyı oyun diline çevirip mesaj kutusuna yazar.") })

    row.up = ui.Button(parent, "^", 22, function() TF.MoveReply(index, -1) end)
    row.up:SetPoint("TOPLEFT", UP_X, y)
    ui.AddTip(row.up, { T("Yukarı taşı") })
    row.down = ui.Button(parent, "v", 22, function() TF.MoveReply(index, 1) end)
    row.down:SetPoint("TOPLEFT", DOWN_X, y)
    ui.AddTip(row.down, { T("Aşağı taşı") })
    row.delete = ui.Button(parent, T("Sil"), 38, function() TF.RemoveReply(index) end)
    row.delete:SetPoint("TOPLEFT", DELETE_X, y)

    row.widgets = { row.icon, row.label, row.text, row.translate, row.up, row.down, row.delete }
    return row
end

--------------------------------------------------------------------------------------------
-- Durum yazıları
--------------------------------------------------------------------------------------------
local function Paint(fs, text, color)
    fs:SetText(text)
    fs:SetTextColor(color[1], color[2], color[3])
end

local function RefreshBridge()
    if not bridgeStatus then return end
    local alive = TF.bridgeAlive
    if alive == nil then
        Paint(bridgeStatus, T("Köprü: henüz denenmedi"), GREY)
    elseif alive then
        Paint(bridgeStatus, T("Köprü: bağlı"), GREEN)
    else
        Paint(bridgeStatus, T("Köprü: uygulama yanıt vermiyor"), RED)
    end
end

local FROM = {
    bridge = "masaüstü programındaki \"Benim dilim\"",
    pack = "kurulu tek görev paketi",
    offline = "çevrimdışı sözlükteki \"Benim dilim\"",
}
local FONTS = {
    ["game-letters"] = "Yazı tipi: oyunun kendi yazı tipi; yazı tipinde olmayan harfler en yakın harfle yazılır (ş, ğ, ı: s, g, i).",
    game = "Yazı tipi: oyunun kendi yazı tipi.",
    open = "Yazı tipi: dilin bütün harflerini içeren açık lisanslı yazı tipi (Alegreya, Metamorphous).",
}

local function Thousands(n)
    local s = tostring(n)
    while true do
        local changed
        s, changed = s:gsub("^(%d+)(%d%d%d)", "%1.%2")
        if changed == 0 then return s end
    end
end

local function RefreshQuests()
    if not quest.language or not TF.QuestStatus then return end
    local s = TF.QuestStatus(selectedTab == "quests")
    Paint(quest.language, T("Görev dili: ") .. s.name .. " (" .. s.lang:upper() .. ")  |cff999999·  "
        .. T(FROM[s.from]) .. "|r", WHITE)

    if s.retail then
        Paint(quest.pack, T("Retail'de görev paketleri kullanılmaz; görevler masaüstü programıyla çevrilir."), GREY)
    elseif s.packInstalled then
        local text = T("Kurulu: ") .. s.packName
        if s.count then text = text .. "  ·  " .. Thousands(s.count) .. T(" görev") end
        if s.build then text = text .. "  ·  WoW Forever " .. s.build end
        Paint(quest.pack, text, GREEN)
    elseif s.packName then
        Paint(quest.pack, T("Kurulu değil: CurseForge'dan \"%s\" eklentisini kurun; görevlerin çoğu masaüstü programı olmadan çevrilir."):format(s.packName), ORANGE)
    else
        Paint(quest.pack, T("Bu dil için görev paketi yok; görevler masaüstü programıyla çevrilir."), GREY)
    end

    local others = {}
    for _, code in ipairs(s.installed) do others[#others + 1] = code:upper() end
    if #others > 1 then
        Paint(quest.packs, T("Kurulu görev paketleri: ") .. table.concat(others, ", ")
            .. T("  (hangisinin kullanılacağını görev dili belirler)"), GREY)
    else
        quest.packs:SetText("")
    end
    quest.box:SetHeight(#others > 1 and 100 or 80)       -- boş satır kalmasın
    Paint(quest.font, T(FONTS[s.font]), GREY)

    Paint(quest.library, T("Bu dilde kayıtlı: ") .. s.library .. T(" görev"), s.library > 0 and WHITE or GREY)
    if not quest.armed then quest.clear:SetOn(s.library > 0) end
end

local function Refresh()
    if #rows == 0 then return end
    for _, check in ipairs(checks) do check:SetChecked(TF.GetSetting(check.key) and true or false) end
    myLanguageButton:SetText(T("Benim dilim: ") .. TF.LanguageName(TF.GetSetting("offlineMy")))
    gameLanguageButton:SetText(T("Oyun dili: ") .. TF.LanguageName(TF.GetSetting("offlineGame")))
    RefreshBridge()
    RefreshQuests()

    local replies = TF.GetReplies()
    for i, row in ipairs(rows) do
        local reply = replies[i]
        for _, widget in ipairs(row.widgets) do
            if reply then widget:Show() else widget:Hide() end
        end
        if reply then
            row.icon.texture:SetTexture(TF.ReplyIcon(i))
            row.label.saved, row.text.saved = reply.label, reply.text
            if not row.label:HasFocus() then row.label:SetText(reply.label) end
            if not row.text:HasFocus() then row.text:SetText(reply.text) end
            row.up:SetOn(i > 1)
            row.down:SetOn(i < #replies)
        end
    end
    addButton:ClearAllPoints()
    addButton:SetPoint("TOPLEFT", LEFT, rows[1].y - #replies * ROW_HEIGHT - 4)
    addButton:SetOn(#replies < TF.MAX_REPLIES)
    if picker and picker:IsShown() and not replies[picker.index] then picker:Hide() end
end

--------------------------------------------------------------------------------------------
-- Sekmeler
--------------------------------------------------------------------------------------------
local function SelectTab(name)
    if not pages[name] then name = "chat" end
    selectedTab = name
    for key, page in pairs(pages) do
        if key == name then page:Show() else page:Hide() end
        local tab = tabs[key]
        if key == name then tab:LockHighlight() else tab:UnlockHighlight() end
        tab.mark:SetShown(key == name)
    end
    ui.CloseLanguages()
    if picker then picker:Hide() end
    if name == "quests" then RefreshQuests() end
end

local function Page(name)
    local page = CreateFrame("Frame", nil, panel)
    page:SetPoint("TOPLEFT", panel, "TOPLEFT", 0, PAGE_TOP)
    page:SetPoint("BOTTOMRIGHT", panel, "BOTTOMRIGHT", 0, 0)
    pages[name] = page
    return page
end

local function Tab(name, text, x)
    local tab = ui.Button(panel, text, 150, function() SelectTab(name) end)
    tab:SetPoint("TOPLEFT", x, -64)
    tab.mark = tab:CreateTexture(nil, "OVERLAY")         -- seçiliyken altında altın çizgi
    tab.mark:SetColorTexture(1, 0.82, 0, 0.9)
    tab.mark:SetHeight(2)
    tab.mark:SetPoint("TOPLEFT", tab, "BOTTOMLEFT", 6, -1)
    tab.mark:SetPoint("TOPRIGHT", tab, "BOTTOMRIGHT", -6, -1)
    tabs[name] = tab
    return tab
end

--------------------------------------------------------------------------------------------
-- Sayfalar
--------------------------------------------------------------------------------------------
local function BuildChat(page)
    Section(page, T("Sohbet çevirisi"), 0)
    Checks(page, {
        { "auto", T("Her mesajı çevir"), T("Kapalı: Enter olduğu gibi gönderir, Shift+Enter çevirir. Açık: tam tersi.") },
        { "marker", T("Gelen mesajlara dil bağlantısı ekle"), T("Bağlantıya tıklayınca mesajın çevirisi sohbete yazılır.") },
        { "autosend", T("Tuş gönderimi (köprü oyuna yazar)"), T("Kapalıyken çeviriler panoda ve masaüstü penceresinde kalır.") },
        { "offlineAlways", T("Her zaman çevrimdışı çevir"), T("Açıkken çeviriyi eklentinin içindeki sözlük yapar (8 dil, oyun ifadeleri). Kapalıyken sözlük yalnızca masaüstü programı yanıt vermezse kullanılır.") },
        { "instant", T("Bilinen mesajları anında çevir"), T("Daha önce çevrilmiş mesajlar ve kısa sözlük cümleleri sohbette çevrilmiş olarak görünür. Masaüstü programı gerekmez.")
            .. " " .. T("Yeşil [>TR] etiketine tıklayınca mesajın özgünü görünür.") },
    }, -26)

    Section(page, T("Düğmeler ve yazı"), -124)
    Checks(page, {
        { "chatBar", T("Sohbet düğmeleri (Çevir, Masaüstü, Hazır)"), T("Sohbet sekmelerinin yanındaki düğmeleri gösterir. Yeri, boyutu ve ne zaman görüneceği Düzenleme Modu'ndan (Esc > Edit Mode) ayarlanır.") },
        { "chatBarLocked", T("Sohbet düğmelerini kilitle"), T("Kilit açıkken düğmeler, başlarındaki kilit simgesinden sürüklenerek taşınır.") },
        { "fixFont", T("Türkçe harfleri düzelt (yazma kutusu, balonlar)"), T("Sohbet yazma kutusunun ya da konuşma balonlarının yazı tipinde ş, ğ gibi harfler yoksa (kutucuk çıkıyorsa) sohbetin yazı tipini kullanır.") },
        { "minimap", T("Minimap düğmesini göster"), T("Düğmenin üzerinde Shift+sol tık da gizler. Komut: /tf minimap") },
    }, -150)

    -- Çeviri dilleri: düğmeye tıklayınca dil listesi açılır (UI.lua); seçilen dil kaydedilir ve masaüstü
    -- programına gönderilir.
    Section(page, T("Diller"), -220, T("Masaüstü programı da bunları kullanır"))
    local languageTip = { T("Diller"), T("Tıklayınca dil listesi açılır. Masaüstü programı da bu dilleri kullanır; çevrimdışı sözlük bunların sekizini bilir.") }
    myLanguageButton = ui.Button(page, "", 180, function()
        ui.OpenLanguages(myLanguageButton, "offlineMy")
    end)
    myLanguageButton:SetPoint("TOPLEFT", LEFT, -248)
    ui.AddTip(myLanguageButton, languageTip)
    gameLanguageButton = ui.Button(page, "", 180, function()
        ui.OpenLanguages(gameLanguageButton, "offlineGame")
    end)
    gameLanguageButton:SetPoint("TOPLEFT", LEFT + 186, -248)
    ui.AddTip(gameLanguageButton, languageTip)
    ui.Button(page, T("Sözlük"), 100, function() TF.ShowDictionary() end):SetPoint("TOPLEFT", LEFT + 372, -248)

    local header = Section(page, T("Masaüstü programı"), -294)
    bridgeStatus = ui.Label(page, "", 12, GREY)
    bridgeStatus:SetPoint("LEFT", header, "RIGHT", 12, 0)
    ui.Button(page, T("Pencereyi aç"), 120, TF.ToggleWindow):SetPoint("TOPLEFT", LEFT, -322)
    ui.Button(page, T("Bağlantıyı dene"), 130, TF.Test):SetPoint("TOPLEFT", LEFT + 126, -322)
    local service = ui.Button(page, T("Çeviri servisi"), 220, function()
        TF.ToggleApp("settings")
        TF.Print(T("Çeviri servisinin ayarları masaüstünde açıldı (Alt+Tab): servis ve anahtar. Diller oyunda seçilir: /tf ayar."))
    end)
    service:SetPoint("TOPLEFT", LEFT + 262, -322)
    ui.AddTip(service, {
        T("Çeviri servisi"), T("Masaüstü köprüsünün ayar penceresini açar:"),
        T("çeviri servisi (Google Translate ya da bir yapay zekâ) ve kendi API anahtarınız."),
        T("Diller burada, yukarıda seçilir."),
    })
    Note(page, T("Masaüstü programı (TranslateForever.exe) sohbeti ve paketlerde olmayan görevleri çevirir. Penceresi oyunun sol üst köşesini örtmemeli."), -358)
end

local function BuildQuests(page)
    Section(page, T("Görev çevirisi"), 0)
    Checks(page, {
        { "questAuto", T("Görevleri kendiliğinden çevir"), T("Açık: paketteki ve daha önce çevrilmiş görevler açılınca çevrili görünür. Kapalı: görevler özgün metniyle açılır; görev penceresindeki dil düğmesiyle istediğinizi çevirebilirsiniz.") },
    }, -26, 1)
    Note(page, T("Açıkken paketteki ve daha önce çevrilmiş görevler, görev penceresi açılır açılmaz kendi dilinizde görünür. Görev penceresindeki mavi dil düğmesi açık görevi çevirir ya da özgün metne döndürür."), -58)

    Section(page, T("Görev paketi"), -104, T("Masaüstü programı olmadan çeviri"))
    local box = ui.Panel(page, 0.45)
    quest.box = box
    box:SetPoint("TOPLEFT", LEFT, -130)
    box:SetSize(590, 104)
    quest.language = ui.Label(box, "", 13, WHITE)
    quest.language:SetPoint("TOPLEFT", 10, -10)
    quest.pack = ui.Label(box, "", 13, WHITE)
    quest.pack:SetPoint("TOPLEFT", 10, -32)
    quest.pack:SetWidth(570)
    quest.pack:SetWordWrap(false)
    quest.font = ui.Label(box, "", 12, GREY)
    quest.font:SetPoint("TOPLEFT", 10, -56)
    quest.packs = ui.Label(box, "", 12, GREY)            -- yalnızca birden çok paket kuruluysa
    quest.packs:SetPoint("TOPLEFT", 10, -76)
    quest.font:SetWidth(570)
    quest.font:SetWordWrap(false)

    Section(page, T("Görev kütüphanesi"), -252)
    Note(page, T("Masaüstü programıyla çevrilen görevler burada saklanır (hesap geneli): aynı görev başka bir karakterle açılınca yeniden çevrilmez, hemen gelir."), -278)
    quest.library = ui.Label(page, "", 13, WHITE)
    quest.library:SetPoint("TOPLEFT", LEFT, -326)
    -- Silmek geri alınamaz: ilk tıklama sorar, birkaç saniye içinde ikinci tıklama siler.
    quest.clear = ui.Button(page, T("Kütüphaneyi temizle"), 180, function(self)
        if not quest.armed then
            quest.armed = true
            self:SetText(T("Emin misiniz? Yine tıklayın"))
            C_Timer.After(4, function()
                if quest.armed then
                    quest.armed = false
                    self:SetText(T("Kütüphaneyi temizle"))
                end
            end)
            return
        end
        quest.armed = false
        self:SetText(T("Kütüphaneyi temizle"))
        local removed = TF.ClearQuestLibrary()
        TF.Print(T("Görev kütüphanesi temizlendi: ") .. removed .. T(" görev silindi. Paketteki çeviriler duruyor."))
        RefreshQuests()
    end)
    quest.clear:SetPoint("TOPLEFT", LEFT + 300, -320)
    ui.AddTip(quest.clear, { T("Kütüphaneyi temizle"), T("Bu dildeki kayıtlı görev çevirilerini siler."),
        T("Görev paketindeki çeviriler silinmez."), T("Silmek için iki kez tıklayın.") })
end

local function BuildReplies(page)
    Section(page, T("Hazır mesajlar (çark)"), 0, T("Yazıp Enter'a basın; hemen kaydedilir ve çarka yansır."))
    ui.Label(page, T("Simge"), 12, GREY):SetPoint("TOPLEFT", ICON_X, -26)
    ui.Label(page, T("Çarkta görünen yazı"), 12, GREY):SetPoint("TOPLEFT", LABEL_X, -26)
    ui.Label(page, T("Gönderilecek mesaj (oyun dilinde)"), 12, GREY):SetPoint("TOPLEFT", TEXT_X, -26)

    for i = 1, TF.MAX_REPLIES do
        local y = -44 - (i - 1) * ROW_HEIGHT
        rows[i] = Row(page, i, y)
        rows[i].y = y
    end
    addButton = ui.Button(page, T("+ Yeni mesaj"), 120, function()
        if TF.AddReply(T("Yeni mesaj"), "New message") then
            local row = rows[#TF.GetReplies()]
            row.label:SetFocus()
            row.label:HighlightText()
        end
    end)
    ui.AddTip(addButton, { T("Yeni mesaj"), T("Yazıyı kendi dilinizde girin, sonra satırdaki Çevir ile oyun dilindeki karşılığını doldurun."), T("En fazla ") .. TF.MAX_REPLIES .. T(" mesaj.") })
    ui.Button(page, T("Çarkı aç"), 100, function() TranslateForever_Wheel("down", "click") end)
        :SetPoint("LEFT", addButton, "RIGHT", 8, 0)
end

local function Build()
    local title = ui.Label(panel, "TranslateForever", 18)
    title:SetPoint("TOPLEFT", LEFT, -14)
    ui.Label(panel, TF.VERSION, 13, GREY):SetPoint("BOTTOMLEFT", title, "BOTTOMRIGHT", 8, 1)

    -- Arayüz dili: seçili olan pasif görünür; değişince arayüz yeniden yüklenir.
    ui.Label(panel, T("Arayüz dili:"), 13, GREY):SetPoint("TOPLEFT", LEFT + 300, -19)
    local turkish = ui.Button(panel, "Türkçe", 84, function() TF.SetLanguage("tr") end)
    turkish:SetPoint("TOPLEFT", LEFT + 420, -12)
    turkish:SetOn(TF.GetSetting("uiLanguage") ~= "tr")
    local english = ui.Button(panel, "English", 84, function() TF.SetLanguage("en") end)
    english:SetPoint("TOPLEFT", LEFT + 508, -12)
    english:SetOn(TF.GetSetting("uiLanguage") ~= "en")
    ui.Label(panel, T("Pencere: /tf  ·  Çark: /tf cark  ·  Bu sayfa: /tf ayar"), 12, GREY):SetPoint("TOPLEFT", LEFT, -40)

    Tab("chat", T("Sohbet"), LEFT)
    Tab("quests", T("Görevler"), LEFT + 156)
    Tab("replies", T("Hazır mesajlar"), LEFT + 312)
    BuildChat(Page("chat"))
    BuildQuests(Page("quests"))
    BuildReplies(Page("replies"))
    SelectTab(selectedTab)

    panel:HookScript("OnHide", ui.CloseLanguages)
end

panel:SetScript("OnShow", TF.Safe(function()
    if #rows == 0 then Build() end
    Refresh()
end))
panel:SetScript("OnHide", function()
    if picker then picker:Hide() end
end)
TF.On("replies", Refresh)
TF.On("settings", Refresh)
TF.On("bridge", function() RefreshBridge() end)

-- Options > AddOns listesine kayıt
local category
if Settings and Settings.RegisterCanvasLayoutCategory and Settings.RegisterAddOnCategory then
    local ok, result = pcall(Settings.RegisterCanvasLayoutCategory, panel, "TranslateForever")
    if ok and result then
        category = result
        pcall(Settings.RegisterAddOnCategory, category)
    end
elseif InterfaceOptions_AddCategory then
    pcall(InterfaceOptions_AddCategory, panel)
end

-- Ayar sayfasını açar (/tf ayar ve penceredeki Ayarlar düğmesi). tab: "chat", "quests" ya da "replies".
function TF.OpenOptions(tab)
    if type(tab) == "string" and tab ~= "" then         -- düğmeden çağrılınca ilk değer düğmedir
        selectedTab = tab
        if #rows > 0 then SelectTab(tab) end
    end
    if category and Settings and Settings.OpenToCategory then
        pcall(Settings.OpenToCategory, category.GetID and category:GetID() or category.ID)
    elseif InterfaceOptionsFrame_OpenToCategory then
        pcall(InterfaceOptionsFrame_OpenToCategory, panel)
    else
        TF.Print(T("Ayar sayfası: Esc > Options > AddOns > TranslateForever"))
    end
end
TF.SelectOptionsTab = function(tab) SelectTab(tab) end     -- testler için
