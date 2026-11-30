-- TranslateForever ayar sayfası: oyunun Options > AddOns listesinde görünür.
-- Genel ayarlar ve hazır mesaj çarkının düzenleyicisi (simge, çarkta görünen yazı, gönderilecek mesaj).

local TF = _G.TranslateForever
local ui = TF.ui

local ROW_HEIGHT, LEFT = 28, 16
local ICON_X, LABEL_X, TEXT_X, TRANSLATE_X, UP_X, DOWN_X, DELETE_X = LEFT, LEFT + 36, LEFT + 196, LEFT + 440, LEFT + 498, LEFT + 524, LEFT + 550
local GREY = { 0.7, 0.7, 0.7 }

local panel = CreateFrame("Frame", "TranslateForeverOptions")
panel.name = "TranslateForever"
panel:Hide()
TF.optionsPanel = panel

local rows, checks, addButton, keyButton, picker = {}, {}, nil, nil, nil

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
        ui.Label(picker, "Simge seçin", 13):SetPoint("TOPLEFT", 8, -7)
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
    ui.AddTip(row.icon, { "Simge", "Tıklayıp çarkta görünecek simgeyi seçin." })

    row.label = EditBox(panel, 150, function(text) TF.UpdateReply(index, "label", text) end)
    row.label:SetPoint("TOPLEFT", LABEL_X + 6, y - 1)
    row.text = EditBox(panel, 232, function(text) TF.UpdateReply(index, "text", text) end)
    row.text:SetPoint("TOPLEFT", TEXT_X + 6, y - 1)

    row.translate = ui.Button(panel, "Çevir", 52, function()
        local label = row.label:GetText():match("^%s*(.-)%s*$")
        if label == "" then return end
        row.label:ClearFocus()                           -- çevirinin geri dönebilmesi için odak bırakılır
        row.text:ClearFocus()
        TF.UpdateReply(index, "label", label)
        local sent, reason = TF.Request("game", "[hazır mesaj]", label, function(result)
            if result then TF.UpdateReply(index, "text", result) else TF.Print("Çeviri gelmedi; masaüstü köprüsü açık mı?") end
        end)
        if not sent then TF.Print("Şu an çeviri alınamıyor (" .. reason .. ").") end
    end)
    row.translate:SetPoint("TOPLEFT", TRANSLATE_X, y)
    ui.AddTip(row.translate, { "Çevir", "Soldaki yazıyı oyun diline çevirip mesaj kutusuna yazar." })

    row.up = ui.Button(panel, "^", 22, function() TF.MoveReply(index, -1) end)
    row.up:SetPoint("TOPLEFT", UP_X, y)
    ui.AddTip(row.up, { "Yukarı taşı" })
    row.down = ui.Button(panel, "v", 22, function() TF.MoveReply(index, 1) end)
    row.down:SetPoint("TOPLEFT", DOWN_X, y)
    ui.AddTip(row.down, { "Aşağı taşı" })
    row.delete = ui.Button(panel, "Sil", 38, function() TF.RemoveReply(index) end)
    row.delete:SetPoint("TOPLEFT", DELETE_X, y)

    row.widgets = { row.icon, row.label, row.text, row.translate, row.up, row.down, row.delete }
    return row
end

local function Refresh()
    if #rows == 0 then return end
    for _, check in ipairs(checks) do check:SetChecked(TF.GetSetting(check.key) and true or false) end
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
    ui.Label(panel, "Sohbet çevirisi. Pencere: /tf  ·  Çark: /tf cark  ·  Bu sayfa: /tf ayar", 13, GREY):SetPoint("TOPLEFT", LEFT, -40)

    local settings = {
        { "auto", "Her mesajı çevir (kapalıyken Shift+Enter çevirir)", "Kapalı: Enter olduğu gibi gönderir, Shift+Enter çevirir. Açık: tam tersi." },
        { "marker", "Gelen mesajlara [TR] bağlantısı ekle", "Bağlantıya tıklayınca mesajın çevirisi sohbete yazılır." },
        { "autosend", "Tuş gönderimi (köprü çeviriyi oyuna yazar)", "Kapalıyken çeviriler panoda ve masaüstü penceresinde kalır." },
        { "chatBar", "Sohbet düğmeleri (Çevir, Masaüstü, Hazır)", "Sohbet sekmelerinin yanındaki düğmeleri gösterir." },
        { "chatBarLocked", "Sohbet düğmelerini kilitle", "Kilit açıkken düğmeler, başlarındaki kilit simgesinden sürüklenerek taşınır." },
        { "fixFont", "Türkçe harfleri düzelt (yazma kutusu, balonlar)", "Sohbet yazma kutusunun ya da konuşma balonlarının yazı tipinde ş, ğ gibi harfler yoksa (kutucuk çıkıyorsa) sohbetin yazı tipini kullanır." },
    }
    for i, setting in ipairs(settings) do
        local check = ui.Check(panel, setting[2], setting[1], { setting[2], setting[3] })
        check:SetPoint("TOPLEFT", LEFT - 2 + ((i - 1) % 2) * 300, -62 - math.floor((i - 1) / 2) * 28)
        checks[i] = check
    end

    ui.Button(panel, "Pencereyi aç", 120, TF.ToggleWindow):SetPoint("TOPLEFT", LEFT, -152)
    ui.Button(panel, "Bağlantıyı dene", 130, TF.Test):SetPoint("TOPLEFT", LEFT + 126, -152)
    ui.Button(panel, "Çarkı aç", 100, function() TranslateForever_Wheel("down", "click") end):SetPoint("TOPLEFT", LEFT + 262, -152)
    local service = ui.Button(panel, "Çeviri servisi ve diller", 190, function()
        TF.ToggleApp("settings")
        TF.Print("Çeviri ayarları masaüstünde açıldı (Alt+Tab): diller, çeviri servisi ve anahtar.")
    end)
    service:SetPoint("TOPLEFT", LEFT + 368, -152)
    ui.AddTip(service, {
        "Çeviri servisi ve diller", "Masaüstü köprüsünün ayar penceresini açar:", "hangi dilden hangi dile çevrileceği,",
        "çeviri servisi (Google Translate ya da bir yapay zekâ) ve kendi API anahtarınız.",
    })

    local header = ui.Label(panel, "Hazır mesajlar (çark)", 16)
    header:SetPoint("TOPLEFT", LEFT, -192)
    ui.Label(panel, "Yazıp Enter'a basın; hemen kaydedilir ve çarka yansır.", 12, GREY):SetPoint("LEFT", header, "RIGHT", 12, 0)
    ui.Label(panel, "Simge", 12, GREY):SetPoint("TOPLEFT", ICON_X, -216)
    ui.Label(panel, "Çarkta görünen yazı", 12, GREY):SetPoint("TOPLEFT", LABEL_X, -216)
    ui.Label(panel, "Gönderilecek mesaj (oyun dilinde)", 12, GREY):SetPoint("TOPLEFT", TEXT_X, -216)

    for i = 1, TF.MAX_REPLIES do
        local y = -234 - (i - 1) * ROW_HEIGHT
        rows[i] = Row(i, y)
        rows[i].y = y
    end
    addButton = ui.Button(panel, "+ Yeni mesaj", 120, function()
        if TF.AddReply("Yeni mesaj", "New message") then
            local row = rows[#TF.GetReplies()]
            row.label:SetFocus()
            row.label:HighlightText()
        end
    end)
    ui.AddTip(addButton, { "Yeni mesaj", "Yazıyı kendi dilinizde girin, sonra satırdaki Çevir ile oyun dilindeki karşılığını doldurun.", "En fazla " .. TF.MAX_REPLIES .. " mesaj." })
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
        TF.Print("Ayar sayfası: Esc > Options > AddOns > TranslateForever")
    end
end
