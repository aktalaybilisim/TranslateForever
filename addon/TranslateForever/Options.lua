-- TranslateForever ayar sayfası: oyunun Options > AddOns listesinde görünür.
-- Genel ayarlar ve hazır mesaj çarkının düzenleyicisi (simge, çarkta görünen yazı, gönderilecek mesaj).

local TF = _G.TranslateForever
local ui = TF.ui
local T = TF.T

local ROW_HEIGHT, LEFT = 28, 16
local ICON_X, LABEL_X, TEXT_X, TRANSLATE_X, UP_X, DOWN_X, DELETE_X = LEFT, LEFT + 36, LEFT + 196, LEFT + 440, LEFT + 498, LEFT + 524, LEFT + 550
local GREY = { 0.7, 0.7, 0.7 }

local panel = CreateFrame("Frame", "TranslateForeverOptions")
panel.name = "TranslateForever"
panel:Hide()
TF.optionsPanel = panel

local rows, checks, addButton, keyButton, picker = {}, {}, nil, nil, nil
local myLanguageButton, gameLanguageButton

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

local function Row(index, y)
    local row = {}
    row.icon = CreateFrame("Button", nil, panel)
    row.icon:SetSize(26, 26)
    row.icon:SetPoint("TOPLEFT", ICON_X, y)
    row.icon.texture = row.icon:CreateTexture(nil, "ARTWORK")
    row.icon.texture:SetAllPoints()
    row.icon:SetHighlightTexture("Interface\\Buttons\\ButtonHilight-Square")
    row.icon:SetScript("OnClick", TF.Safe(function(self) ShowPicker(index, self) end))
    ui.AddTip(row.icon, { T("Simge"), T("Tıklayıp çarkta görünecek simgeyi seçin.") })

    row.label = EditBox(panel, 150, function(text) TF.UpdateReply(index, "label", text) end)
    row.label:SetPoint("TOPLEFT", LABEL_X + 6, y - 1)
    row.text = EditBox(panel, 232, function(text) TF.UpdateReply(index, "text", text) end)
    row.text:SetPoint("TOPLEFT", TEXT_X + 6, y - 1)

    row.translate = ui.Button(panel, T("Çevir"), 52, function()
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
                TF.Print(T("Çeviri gelmedi; masaüstü köprüsü açık mı?"))
            end
        end)
        if not sent then TF.Print(T("Şu an çeviri alınamıyor (") .. reason .. ").") end
    end)
    row.translate:SetPoint("TOPLEFT", TRANSLATE_X, y)
    ui.AddTip(row.translate, { T("Çevir"), T("Soldaki yazıyı oyun diline çevirip mesaj kutusuna yazar.") })

    row.up = ui.Button(panel, "^", 22, function() TF.MoveReply(index, -1) end)
    row.up:SetPoint("TOPLEFT", UP_X, y)
    ui.AddTip(row.up, { T("Yukarı taşı") })
    row.down = ui.Button(panel, "v", 22, function() TF.MoveReply(index, 1) end)
    row.down:SetPoint("TOPLEFT", DOWN_X, y)
    ui.AddTip(row.down, { T("Aşağı taşı") })
    row.delete = ui.Button(panel, T("Sil"), 38, function() TF.RemoveReply(index) end)
    row.delete:SetPoint("TOPLEFT", DELETE_X, y)

    row.widgets = { row.icon, row.label, row.text, row.translate, row.up, row.down, row.delete }
    return row
end

local function Refresh()
    if #rows == 0 then return end
    for _, check in ipairs(checks) do check:SetChecked(TF.GetSetting(check.key) and true or false) end
    if myLanguageButton then
        myLanguageButton:SetText(T("Benim dilim: ") .. TF.LanguageName(TF.GetSetting("offlineMy")))
        gameLanguageButton:SetText(T("Oyun dili: ") .. TF.LanguageName(TF.GetSetting("offlineGame")))
    end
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
-- Sayfa
--------------------------------------------------------------------------------------------
local function Build()
    ui.Label(panel, "TranslateForever", 18):SetPoint("TOPLEFT", LEFT, -14)

    -- Arayüz dili: seçili olan pasif görünür; değişince arayüz yeniden yüklenir.
    ui.Label(panel, T("Arayüz dili:"), 13, GREY):SetPoint("TOPLEFT", LEFT + 300, -19)
    local turkish = ui.Button(panel, "Türkçe", 84, function() TF.SetLanguage("tr") end)
    turkish:SetPoint("TOPLEFT", LEFT + 420, -12)
    turkish:SetOn(TF.GetSetting("uiLanguage") ~= "tr")
    local english = ui.Button(panel, "English", 84, function() TF.SetLanguage("en") end)
    english:SetPoint("TOPLEFT", LEFT + 508, -12)
    english:SetOn(TF.GetSetting("uiLanguage") ~= "en")
    ui.Label(panel, T("Sohbet çevirisi. Pencere: /tf  ·  Çark: /tf cark  ·  Bu sayfa: /tf ayar"), 13, GREY):SetPoint("TOPLEFT", LEFT, -40)

    local settings = {
        { "auto", T("Her mesajı çevir (kapalıyken Shift+Enter çevirir)"), T("Kapalı: Enter olduğu gibi gönderir, Shift+Enter çevirir. Açık: tam tersi.") },
        { "marker", T("Gelen mesajlara [TR] bağlantısı ekle"), T("Bağlantıya tıklayınca mesajın çevirisi sohbete yazılır.") },
        { "autosend", T("Tuş gönderimi (köprü çeviriyi oyuna yazar)"), T("Kapalıyken çeviriler panoda ve masaüstü penceresinde kalır.") },
        { "chatBar", T("Sohbet düğmeleri (Çevir, Masaüstü, Hazır)"), T("Sohbet sekmelerinin yanındaki düğmeleri gösterir.") },
        { "chatBarLocked", T("Sohbet düğmelerini kilitle"), T("Kilit açıkken düğmeler, başlarındaki kilit simgesinden sürüklenerek taşınır.") },
        { "fixFont", T("Türkçe harfleri düzelt (yazma kutusu, balonlar)"), T("Sohbet yazma kutusunun ya da konuşma balonlarının yazı tipinde ş, ğ gibi harfler yoksa (kutucuk çıkıyorsa) sohbetin yazı tipini kullanır.") },
        { "offlineAlways", T("Her zaman çevrimdışı çevir (masaüstü programı olmadan)"), T("Açıkken çeviriyi eklentinin içindeki sözlük yapar (8 dil, oyun ifadeleri). Kapalıyken sözlük yalnızca masaüstü programı yanıt vermezse kullanılır.") },
    }
    for i, setting in ipairs(settings) do
        local check = ui.Check(panel, setting[2], setting[1], { setting[2], setting[3] })
        check:SetPoint("TOPLEFT", LEFT - 2 + ((i - 1) % 2) * 300, -62 - math.floor((i - 1) / 2) * 28)
        checks[i] = check
    end

    -- Çevrimdışı çeviri dilleri: düğmeye tıklayınca dil listesi açılır, seçilen dil kaydedilir.
    -- Liste dışında bir yere tıklamak, aynı düğmeye yeniden tıklamak ya da sayfayı kapatmak listeyi kapatır.
    local languages = TF.Offline.LANGS
    local ITEM = 20
    local menu = ui.Panel(panel, 0.95)
    menu:SetFrameStrata("DIALOG")
    menu:SetSize(150, #languages * ITEM + 12)
    menu:EnableMouse(true)
    menu:Hide()
    menu.items = {}
    for i, code in ipairs(languages) do
        local item = CreateFrame("Button", nil, menu)
        item:SetSize(140, ITEM)
        item:SetPoint("TOPLEFT", 5, -6 - (i - 1) * ITEM)
        item:SetHighlightTexture("Interface\\QuestFrame\\UI-QuestTitleHighlight", "ADD")
        item.label = ui.Label(item, "", 13)
        item.label:SetPoint("LEFT", 8, 0)
        item.code = code
        item:SetScript("OnClick", TF.Safe(function(self)
            menu:Hide()
            TF.SetSetting(menu.setting, self.code)
        end))
        menu.items[i] = item
    end
    menu:SetScript("OnShow", function(self)                     -- dışarı tıklayınca kapanır
        pcall(self.RegisterEvent, self, "GLOBAL_MOUSE_DOWN")
    end)
    menu:SetScript("OnHide", function(self) pcall(self.UnregisterEvent, self, "GLOBAL_MOUSE_DOWN") end)
    menu:SetScript("OnEvent", function(self)
        if not (self:IsMouseOver() or (self.owner and self.owner:IsMouseOver())) then self:Hide() end
    end)
    panel:HookScript("OnHide", function() menu:Hide() end)

    local function OpenLanguages(button, setting)
        if menu:IsShown() and menu.setting == setting then menu:Hide() return end
        menu.setting, menu.owner = setting, button
        local current = TF.GetSetting(setting)
        for _, item in ipairs(menu.items) do
            local name = TF.LanguageName(item.code)
            item.label:SetText(item.code == current and ("|cffffd100> " .. name .. "|r") or ("   " .. name))
        end
        menu:ClearAllPoints()
        menu:SetPoint("TOPLEFT", button, "BOTTOMLEFT", 0, -2)
        menu:Show()
    end

    local languageTip = { T("Çevrimdışı çeviri dilleri"), T("Tıklayınca dil listesi açılır. Masaüstü programının dilleri kendi Ayarlar penceresindedir.") }
    myLanguageButton = ui.Button(panel, "", 150, function()
        OpenLanguages(myLanguageButton, "offlineMy")
    end)
    myLanguageButton:SetPoint("TOPLEFT", LEFT + 300, -144)
    ui.AddTip(myLanguageButton, languageTip)
    gameLanguageButton = ui.Button(panel, "", 150, function()
        OpenLanguages(gameLanguageButton, "offlineGame")
    end)
    gameLanguageButton:SetPoint("TOPLEFT", LEFT + 454, -144)
    ui.AddTip(gameLanguageButton, languageTip)

    ui.Button(panel, T("Pencereyi aç"), 120, TF.ToggleWindow):SetPoint("TOPLEFT", LEFT, -180)
    ui.Button(panel, T("Bağlantıyı dene"), 130, TF.Test):SetPoint("TOPLEFT", LEFT + 126, -180)
    ui.Button(panel, T("Çarkı aç"), 100, function() TranslateForever_Wheel("down", "click") end):SetPoint("TOPLEFT", LEFT + 262, -180)
    local service = ui.Button(panel, T("Çeviri servisi ve diller"), 190, function()
        TF.ToggleApp("settings")
        TF.Print(T("Çeviri ayarları masaüstünde açıldı (Alt+Tab): diller, çeviri servisi ve anahtar."))
    end)
    service:SetPoint("TOPLEFT", LEFT + 368, -180)
    ui.AddTip(service, {
        T("Çeviri servisi ve diller"), T("Masaüstü köprüsünün ayar penceresini açar:"), T("hangi dilden hangi dile çevrileceği,"),
        T("çeviri servisi (Google Translate ya da bir yapay zekâ) ve kendi API anahtarınız."),
    })

    local header = ui.Label(panel, T("Hazır mesajlar (çark)"), 16)
    header:SetPoint("TOPLEFT", LEFT, -220)
    ui.Label(panel, T("Yazıp Enter'a basın; hemen kaydedilir ve çarka yansır."), 12, GREY):SetPoint("LEFT", header, "RIGHT", 12, 0)
    ui.Label(panel, T("Simge"), 12, GREY):SetPoint("TOPLEFT", ICON_X, -244)
    ui.Label(panel, T("Çarkta görünen yazı"), 12, GREY):SetPoint("TOPLEFT", LABEL_X, -244)
    ui.Label(panel, T("Gönderilecek mesaj (oyun dilinde)"), 12, GREY):SetPoint("TOPLEFT", TEXT_X, -244)

    for i = 1, TF.MAX_REPLIES do
        local y = -262 - (i - 1) * ROW_HEIGHT
        rows[i] = Row(i, y)
        rows[i].y = y
    end
    addButton = ui.Button(panel, T("+ Yeni mesaj"), 120, function()
        if TF.AddReply(T("Yeni mesaj"), "New message") then
            local row = rows[#TF.GetReplies()]
            row.label:SetFocus()
            row.label:HighlightText()
        end
    end)
    ui.AddTip(addButton, { T("Yeni mesaj"), T("Yazıyı kendi dilinizde girin, sonra satırdaki Çevir ile oyun dilindeki karşılığını doldurun."), T("En fazla ") .. TF.MAX_REPLIES .. T(" mesaj.") })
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

-- Ayar sayfasını açar (/tf ayar ve penceredeki Ayarlar düğmesi).
function TF.OpenOptions()
    if category and Settings and Settings.OpenToCategory then
        pcall(Settings.OpenToCategory, category.GetID and category:GetID() or category.ID)
    elseif InterfaceOptionsFrame_OpenToCategory then
        pcall(InterfaceOptionsFrame_OpenToCategory, panel)
    else
        TF.Print(T("Ayar sayfası: Esc > Options > AddOns > TranslateForever"))
    end
end
