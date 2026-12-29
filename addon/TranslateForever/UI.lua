-- TranslateForever oyun içi arayüzü: pencere, hazır mesaj çarkı, sohbet sekmesi, minimap düğmesi.

local TF = _G.TranslateForever
local T = TF.T

local FRAME_NAME, WHEEL_NAME = "TranslateForeverFrame", "TranslateForeverWheel"
local WHEEL_ACTION = "TRANSLATEFOREVER_WHEEL"
local ICON = "Interface\\Icons\\INV_Misc_Note_01"
local WIDTH, HEIGHT, MARGIN = 480, 500, 16
local FONT, FONT_SMALL, FONT_TITLE = 14, 13, 16
local GOLD, WHITE, GREY, GREEN, RED = { 1, 0.82, 0 }, { 1, 1, 1 }, { 0.6, 0.6, 0.6 }, { 0.4, 0.87, 0.4 }, { 0.87, 0.4, 0.4 }
-- Kutular oyunun ipucu kutusu çizimini kullanır: koyu zemin, yuvarlak köşeli kenarlık.
local PANEL = {
    bgFile = "Interface\\ChatFrame\\ChatFrameBackground",
    edgeFile = "Interface\\Tooltips\\UI-Tooltip-Border",
    edgeSize = 12,
    insets = { left = 3, right = 3, top = 3, bottom = 3 },
}
local BORDER = { 0.6, 0.55, 0.42 }

-- Tuş atama ekranında görünen adlar
BINDING_HEADER_TRANSLATEFOREVER = "TranslateForever"
BINDING_NAME_TRANSLATEFOREVER_WHEEL = T("Hazır mesaj çarkı")
BINDING_NAME_TRANSLATEFOREVER_WINDOW = T("Pencereyi aç/kapat")
BINDING_NAME_TRANSLATEFOREVER_RECENT = T("Son mesajları çevir")

local frame

--------------------------------------------------------------------------------------------
-- Yapı taşları
--------------------------------------------------------------------------------------------
-- Oyunun arayüz yazı tipinde bazı Türkçe harfler (ğ, ş, İ) yok; her yazı sohbet yazı tipiyle çizilir.
-- İnce, dar yazı tipleri (ör. "...-Regular.ttf") küçük boyda zor okunur; aynı ailenin kalını
-- ("...-Bold.ttf") yüklüyse o kullanılır, değilse normali kalır. target: yazı ya da yazı tipi nesnesi.
local function ApplyFont(target, size, flags)
    local file = ChatFontNormal:GetFont()
    target:SetFont(file, size, flags or "")
    local bold = type(file) == "string" and file:gsub("%-Regular%.", "-Bold.")
    if bold and bold ~= file and not target:SetFont(bold, size, flags or "") then
        target:SetFont(file, size, flags or "")
    end
    target:SetShadowColor(0, 0, 0, 1)                    -- gölge: açık zeminde de okunur
    target:SetShadowOffset(1, -1)
end

local function SetFont(fontString, size, color, flags)
    ApplyFont(fontString, size, flags)
    if color then fontString:SetTextColor(color[1], color[2], color[3]) end
end

local function Label(parent, text, size, color, flags)
    local fs = parent:CreateFontString(nil, "ARTWORK")
    SetFont(fs, size or FONT, color or GOLD, flags)
    fs:SetJustifyH("LEFT")
    fs:SetText(text)
    return fs
end

-- The border of our boxes follows the theme of PWui Forever where that addon is installed (WoW Forever only); without
-- it, and where the player left the theme off, it keeps our own colour. PWui calls back when the theme changes.
local function ThemeBorder(panel)
    local function Colour()
        local r, g, b = BORDER[1], BORDER[2], BORDER[3]
        if PWui and PWui.Color then r, g, b = PWui.Color("windows", r, g, b) end
        panel:SetBackdropBorderColor(r, g, b, 1)
    end
    Colour()
    if PWui and PWui.OnChange then PWui.OnChange(Colour) end
end

-- PWui dresses our two windows by itself, but up to half a second after they open: asked as soon as one is built (with
-- its inset and tabs), it never shows bright first.
local function ThemeWindow(window)
    if PWui and PWui.Window then PWui.Window(window) end
end

local function Panel(parent, alpha)
    local panel = CreateFrame("Frame", nil, parent, "BackdropTemplate")
    panel:SetBackdrop(PANEL)
    panel:SetBackdropColor(0, 0, 0, alpha or 0.9)
    ThemeBorder(panel)
    return panel
end

-- Koyu zeminli, kenarlıklı, sarmalı metin kutusu.
local function TextBox(parent, height)
    local box = Panel(parent, 0.6)
    box:SetBackdropColor(0, 0, 0, 0.6)
    box:SetHeight(height)
    local fs = Label(box, "", FONT, WHITE)
    fs:SetPoint("TOPLEFT", 8, -7)
    fs:SetPoint("BOTTOMRIGHT", -8, 6)
    fs:SetJustifyV("TOP")
    fs:SetWordWrap(true)
    box.text = fs
    return box
end

-- Oyunun kendi ipucu kutusu Türkçe harfleri bozduğu için küçük bir ipucu kutusu.
local tip
local function ShowTip(owner, lines)
    if not tip then
        tip = Panel(UIParent, 0.92)
        tip:SetFrameStrata("TOOLTIP")
        tip:SetClampedToScreen(true)
        tip.lines = {}
    end
    local width = 0
    for i, text in ipairs(lines) do
        local fs = tip.lines[i]
        if not fs then
            fs = Label(tip, "", FONT_SMALL)
            fs:SetPoint("TOPLEFT", 9, -8 - (i - 1) * 17)
            tip.lines[i] = fs
        end
        SetFont(fs, FONT_SMALL, i == 1 and GOLD or WHITE)
        fs:SetText(text)
        fs:Show()
        width = math.max(width, fs:GetStringWidth() or 0)
    end
    for i = #lines + 1, #tip.lines do tip.lines[i]:Hide() end
    tip:SetSize(width + 18, #lines * 17 + 14)
    tip:ClearAllPoints()
    tip:SetPoint("BOTTOMLEFT", owner, "TOPLEFT", 0, 2)
    tip:Show()
end

local function HideTip()
    if tip then tip:Hide() end
end

local function AddTip(widget, lines)
    widget:HookScript("OnEnter", function(self) ShowTip(self, type(lines) == "function" and lines(self) or lines) end)
    widget:HookScript("OnLeave", HideTip)
end

-- Bilgi mesajları sohbete yazılmaz; ekranın üstünde birkaç saniye görünüp kaybolur.
local toast, toastToken = nil, 0
TF.On("notify", function(message)
    if not toast then
        toast = Panel(UIParent, 0.88)
        toast:SetFrameStrata("DIALOG")
        toast:SetPoint("TOP", UIParent, "TOP", 0, -150)
        toast.text = Label(toast, "", FONT, WHITE)
        toast.text:SetPoint("TOPLEFT", 12, -9)
        toast.text:SetWidth(440)
        toast.text:SetWordWrap(true)
    end
    toast.text:SetText("|cff5fb4d6TranslateForever|r  " .. message)
    toast:SetSize(464, math.max(18, toast.text:GetStringHeight() or 18) + 18)
    toast:Show()
    toastToken = toastToken + 1
    local token = toastToken
    C_Timer.After(4.5, function()
        if token == toastToken then toast:Hide() end
    end)
end)

-- Düğmeler oyunun kendi çizimini kullanır; yazıları için Türkçe harfleri olan yazı tipi nesneleri
-- (normal, üzerine gelince, pasif). button:SetOn(false) düğmeyi pasif yapar.
local buttonFonts
local function ButtonFonts()
    if not buttonFonts then
        local function Make(name, r, g, b)
            local font = CreateFont(name)
            ApplyFont(font, FONT_SMALL)
            font:SetTextColor(r, g, b)
            return font
        end
        buttonFonts = {
            normal = Make("TranslateForeverButtonFont", 1, 0.82, 0),
            highlight = Make("TranslateForeverButtonHighlightFont", 1, 1, 1),
            disabled = Make("TranslateForeverButtonDisabledFont", 0.5, 0.5, 0.5),
        }
    end
    return buttonFonts
end

local function Button(parent, text, width, onClick)
    local button = CreateFrame("Button", nil, parent, "UIPanelButtonTemplate")
    button:SetSize(width, 26)
    local fonts = ButtonFonts()
    button:SetNormalFontObject(fonts.normal)
    button:SetHighlightFontObject(fonts.highlight)
    button:SetDisabledFontObject(fonts.disabled)
    button:SetText(text ~= "" and text or " ")           -- yazı alanı hemen oluşsun
    local fs = button:GetFontString()
    if fs then
        fs:SetWidth(width - 10)
        fs:SetWordWrap(false)
    end
    button.on = true
    function button:SetOn(on)
        self.on = on and true or false
        if self.on then self:Enable() else self:Disable() end
    end
    button:SetScript("OnClick", TF.Safe(function(self, ...)
        if self.on then return onClick(self, ...) end
    end))
    return button
end

local function Check(parent, text, key, tipLines)
    local check = CreateFrame("CheckButton", nil, parent, "UICheckButtonTemplate")
    check:SetSize(26, 26)
    check.label = Label(parent, text, FONT, WHITE)
    check.label:SetPoint("LEFT", check, "RIGHT", 2, 0)
    check:SetScript("OnClick", function(self) TF.SetSetting(key, self:GetChecked() and true or false) end)
    check.key = key
    AddTip(check, tipLines)
    return check
end

-- Dil listesi: düğmenin altında açılır. which:
--   "offlineMy" / "offlineGame": benim dilim / oyun dili. Masaüstü programının 35 dili listelenir, seçim
--     TF.SetLanguages ile kaydedilir ve programa gönderilir. Çevrimdışı sözlüğün bilmedikleri gri yazılır.
--   { codes = {...}, current = kod, pick = function(kod) end }: başka bir seçim (sözlük penceresinin
--     yalnızca görünüm dilleri).
-- Diller sütunlar halinde dizilir. Liste dışına tıklamak ya da aynı düğmeye yeniden tıklamak kapatır.
local languageMenu
local LANGUAGE_W, LANGUAGE_H, LANGUAGE_ROWS = 176, 20, 12
local function CloseLanguages()
    if languageMenu then languageMenu:Hide() end
end

local function LanguageItem(menu, i)
    local item = menu.items[i]
    if item then return item end
    item = CreateFrame("Button", nil, menu)
    item:SetSize(LANGUAGE_W - 6, LANGUAGE_H)
    item:SetHighlightTexture("Interface\\QuestFrame\\UI-QuestTitleHighlight", "ADD")
    item.label = Label(item, "", FONT_SMALL)
    item.label:SetPoint("LEFT", 8, 0)
    item:SetScript("OnClick", TF.Safe(function(self)
        menu:Hide()
        if menu.pick then menu.pick(self.code) end
    end))
    menu.items[i] = item
    return item
end

local function OpenLanguages(button, which)
    if not languageMenu then
        local menu = Panel(UIParent, 0.95)
        menu:SetFrameStrata("FULLSCREEN_DIALOG")
        menu:SetClampedToScreen(true)
        menu:EnableMouse(true)
        menu:Hide()
        menu.items = {}
        menu.footer = Label(menu, "", FONT_SMALL - 1, GREY)
        menu.footer:SetPoint("BOTTOMLEFT", 12, 7)
        menu:SetScript("OnShow", function(self) pcall(self.RegisterEvent, self, "GLOBAL_MOUSE_DOWN") end)
        menu:SetScript("OnHide", function(self) pcall(self.UnregisterEvent, self, "GLOBAL_MOUSE_DOWN") end)
        menu:SetScript("OnEvent", function(self)
            if not (self:IsMouseOver() or (self.owner and self.owner:IsMouseOver())) then self:Hide() end
        end)
        languageMenu = menu
    end
    local menu = languageMenu
    if menu:IsShown() and menu.owner == button then menu:Hide() return end
    local codes, current, pick
    if type(which) == "table" then
        codes, current, pick = which.codes or {}, which.current, which.pick
    else
        codes, current = TF.LANGUAGES or {}, TF.GetSetting(which)
        pick = function(code)
            if which == "offlineMy" then TF.SetLanguages(code, nil) else TF.SetLanguages(nil, code) end
        end
    end
    menu.owner, menu.pick = button, pick
    local inDictionary = TF.Offline and TF.Offline.IS_LANG or {}
    local grey = false
    for i, code in ipairs(codes) do
        local item = LanguageItem(menu, i)
        item.code = code
        item:ClearAllPoints()
        item:SetPoint("TOPLEFT", 5 + math.floor((i - 1) / LANGUAGE_ROWS) * LANGUAGE_W, -6 - ((i - 1) % LANGUAGE_ROWS) * LANGUAGE_H)
        local name = TF.LanguageName(code)
        if code == current then
            item.label:SetText("|cffffd100> " .. name .. "|r")
        elseif inDictionary[code] then
            item.label:SetText("   " .. name)
        else
            item.label:SetText("   |cff8c8c8c" .. name .. "|r")
        end
        grey = grey or not inDictionary[code]
        item:Show()
    end
    for i = #codes + 1, #menu.items do menu.items[i]:Hide() end
    menu.footer:SetText(grey and T("Gri diller çevrimdışı sözlükte yok: yalnızca masaüstü programıyla çevrilir.") or "")
    local columns, rows = math.max(1, math.ceil(#codes / LANGUAGE_ROWS)), math.min(#codes, LANGUAGE_ROWS)
    menu:SetSize(columns * LANGUAGE_W + 6, rows * LANGUAGE_H + 12 + (grey and 18 or 0))
    menu:SetScale(button:GetEffectiveScale() / UIParent:GetEffectiveScale())
    menu:ClearAllPoints()
    menu:SetPoint("TOPLEFT", button, "BOTTOMLEFT", 0, -2)
    menu:Show()
end

TF.ui = { Label = Label, Panel = Panel, Button = Button, Check = Check, AddTip = AddTip,   -- Options.lua kullanır
          OpenLanguages = OpenLanguages, CloseLanguages = CloseLanguages }

--------------------------------------------------------------------------------------------
-- Hazır mesaj çarkı. Tuşa basılı tutup fareyi mesaja doğru çekin ve bırakın; ya da tuşa basıp
-- bırakın, sonra tıklayın. Sağ tık, Esc ya da ortaya tıklamak vazgeçer.
--
-- Görünüm: oyunun kendi çark menüsünün çizimleri (sekiz dilimli zemin ve seçili dilim vurgusu)
-- kullanılır. Bu çizimler istemcide yoksa ya da sekizden fazla mesaj varsa sade düzene düşer.
--------------------------------------------------------------------------------------------
local AskLanguage                                    -- dosyanın sonunda tanımlanır
local wheel
local ICON_SIZE, MOVE_SQ = 44, 144
local NATIVE_SLOTS, NATIVE_RADIUS = 8, 150           -- oyunun çark çizimi sekiz dilimlidir, dilimler 150 uzakta

local function HasAtlas(name)
    return C_Texture and C_Texture.GetAtlasInfo and C_Texture.GetAtlasInfo(name) ~= nil
end

local function CursorPosition()
    local x, y = GetCursorPosition()
    local scale = UIParent:GetEffectiveScale()
    return x / scale, y / scale
end

local function Slots()
    return wheel.native and NATIVE_SLOTS or math.max(wheel.count, 1)
end

local function SlotAngle(index)                      -- tepeden başlar, saat yönünde
    return math.pi / 2 - (index - 1) * 2 * math.pi / Slots()
end

-- İmlecin gösterdiği mesajın sırası (ortadaysa ya da boş dilimdeyse nil) ve imlecin açısı.
local function Aimed()
    local cx, cy = wheel.hub:GetCenter()
    local x, y = CursorPosition()
    local dx, dy = x - cx, y - cy
    if wheel.count == 0 or dx * dx + dy * dy <= wheel.deadZoneSq then return nil end
    local angle = math.atan2(dy, dx)
    local step = 2 * math.pi / Slots()
    local clockwiseFromTop = (math.pi / 2 - angle) % (2 * math.pi)
    local index = math.floor((clockwiseFromTop + step / 2) / step) % Slots() + 1
    if index > wheel.count then return nil, angle end
    return index, angle
end

local function Choose(index)
    local reply = TF.GetReplies()[index]
    wheel:Hide()
    if not reply then return end
    if PlaySound and SOUNDKIT and SOUNDKIT.IG_MAINMENU_OPTION_CHECKBOX_ON then
        PlaySound(SOUNDKIT.IG_MAINMENU_OPTION_CHECKBOX_ON)
    end
    TF.SendNow(reply.text)
end

-- Simgeyi ve çevresindeki halkayı verilen oranda büyütür (seçili mesaj biraz büyür).
local function SizeItem(item, factor)
    local size = ICON_SIZE * factor
    item.icon:SetSize(size, size)
    item.ring:ClearAllPoints()
    if wheel.talentRim then
        item.ring:SetPoint("CENTER")
        item.ring:SetSize(size * 1.13, size * 1.13)
    else
        item.ring:SetPoint("TOPLEFT", item, "CENTER", -size * 0.775, size * 0.775)
        item.ring:SetSize(size * 2.65, size * 2.65)
    end
    item.glow:SetSize(size * 1.9, size * 1.9)
end

local function WheelItem(index)
    local item = wheel.items[index]
    if not item then
        item = CreateFrame("Frame", nil, wheel.hub)
        item:SetSize(60, 60)
        item.icon = item:CreateTexture(nil, "ARTWORK")
        item.icon:SetPoint("CENTER")
        item.icon:SetTexCoord(0.07, 0.93, 0.07, 0.93)
        if item.CreateMaskTexture then               -- simgeyi yuvarlak keser
            local mask = item:CreateMaskTexture()
            mask:SetTexture("Interface\\CharacterFrame\\TempPortraitAlphaMask", "CLAMPTOBLACKADDITIVE", "CLAMPTOBLACKADDITIVE")
            mask:SetAllPoints(item.icon)
            item.icon:AddMaskTexture(mask)
        end
        item.ring = item:CreateTexture(nil, "OVERLAY")
        if wheel.talentRim then
            item.ring:SetAtlas(wheel.rimIdle)
            item.ring:SetVertexColor(0.92, 0.76, 0.52)   -- gümüş halkayı arayüzün bronzuna yaklaştırır
        else
            item.ring:SetTexture("Interface\\Minimap\\MiniMap-TrackingBorder")
        end
        item.glow = item:CreateTexture(nil, "OVERLAY", nil, 2)   -- seçili mesajın altın parlaması
        item.glow:SetTexture("Interface\\Buttons\\UI-ActionButton-Border")
        item.glow:SetBlendMode("ADD")
        item.glow:SetVertexColor(1, 0.82, 0.2)
        item.glow:SetPoint("CENTER")
        item.glow:Hide()
        item.plate = wheel.hub:CreateTexture(nil, "BACKGROUND", nil, 2)   -- yazının arkasındaki koyu şerit
        item.plate:SetColorTexture(0, 0, 0, 0.6)
        item.label = Label(wheel.hub, "", 14, WHITE, "OUTLINE")
        item.plate:SetPoint("TOPLEFT", item.label, "TOPLEFT", -5, 3)
        item.plate:SetPoint("BOTTOMRIGHT", item.label, "BOTTOMRIGHT", 5, -3)
        wheel.items[index] = item
    end
    return item
end

local function Highlight(index)
    if wheel.aimed == index then return end
    wheel.aimed = index
    for i, item in ipairs(wheel.items) do
        local on = i == index
        SizeItem(item, on and 1.18 or 1)
        if on then item.glow:Show() else item.glow:Hide() end
        item.label:SetTextColor(1, on and 0.82 or 1, on and 0 or 1)
        if wheel.talentRim then item.ring:SetAtlas(on and wheel.rimSelected or wheel.rimIdle) end
    end

    local reply = index and TF.GetReplies()[index]
    wheel.centerLabel:SetText(reply and TF.Escape(reply.label) or "")      -- ortada: seçili mesaj ve İngilizcesi
    wheel.preview:SetText(reply and TF.Escape(reply.text) or "")
    if reply then wheel.cancel:Hide() else wheel.cancel:Show() end

    if wheel.segment then                            -- oyunun çarkındaki "seçili dilim" vurgusu
        if index and wheel.native then
            local angle = SlotAngle(index)
            wheel.segment:ClearAllPoints()
            wheel.segment:SetPoint("CENTER", wheel.hub, "CENTER", NATIVE_RADIUS * math.cos(angle), NATIVE_RADIUS * math.sin(angle))
            wheel.segment:SetRotation(angle - math.rad(270))
            wheel.segment:Show()
        else
            wheel.segment:Hide()
        end
    end
end

-- wheel: bütün ekranı kaplayan tıklama alanı (ekranın neresine tıklanırsa tıklansın imlecin
-- yönündeki mesaj seçilir).  wheel.hub: çarkın çizildiği, imlecin olduğu yere konan merkez.
local function BuildWheel()
    wheel = CreateFrame("Frame", WHEEL_NAME, UIParent)
    table.insert(UISpecialFrames, WHEEL_NAME)            -- Esc ile kapanır
    wheel:SetAllPoints(UIParent)
    wheel:SetFrameStrata("FULLSCREEN_DIALOG")
    wheel:EnableMouse(true)
    wheel:Hide()
    wheel.items, wheel.lines, wheel.count = {}, {}, 0
    wheel.pointer, wheel.segment, wheel.native, wheel.deadZoneSq = false, false, false, 900

    local dim = wheel:CreateTexture(nil, "BACKGROUND")   -- çark açıkken oyun biraz kararır
    dim:SetAllPoints()
    dim:SetColorTexture(0, 0, 0, 0.3)

    local hub = CreateFrame("Frame", nil, wheel)
    hub:SetSize(460, 460)
    wheel.hub = hub

    wheel.nativeArt = HasAtlas("gamepad-radial-menu-wheelbg") and HasAtlas("gamepad-radial-menu-selected")
    wheel.talentRim = HasAtlas("talents-node-circle-gray")
    wheel.rimIdle = "talents-node-circle-gray"
    wheel.rimSelected = HasAtlas("talents-node-circle-yellow") and "talents-node-circle-yellow" or wheel.rimIdle

    wheel.background = hub:CreateTexture(nil, "BACKGROUND")
    wheel.background:SetPoint("CENTER")
    if wheel.nativeArt then
        wheel.segment = hub:CreateTexture(nil, "BORDER")
        wheel.segment:SetAtlas("gamepad-radial-menu-selected", true)
        wheel.segment:Hide()
    end
    if HasAtlas("Radial_Wheel_Select_Pointer") then      -- sade düzende imlecin yönünü gösteren ok
        wheel.pointer = hub:CreateTexture(nil, "BORDER")
        wheel.pointer:SetAtlas("Radial_Wheel_Select_Pointer", true)
        wheel.pointer:SetPoint("CENTER")
        wheel.pointer:Hide()
    end

    wheel.cancel = hub:CreateTexture(nil, "ARTWORK")
    wheel.cancel:SetPoint("CENTER")
    if HasAtlas("Radial_Wheel_Icon_Close") then
        wheel.cancel:SetAtlas("Radial_Wheel_Icon_Close", true)
    else
        wheel.cancel:SetTexture("Interface\\Buttons\\UI-GroupLoot-Pass-Up")
        wheel.cancel:SetSize(30, 30)
    end

    wheel.centerLabel = Label(hub, "", 16, GOLD, "OUTLINE")
    wheel.centerLabel:SetPoint("BOTTOM", hub, "CENTER", 0, 2)
    wheel.centerLabel:SetWidth(150)
    wheel.centerLabel:SetJustifyH("CENTER")
    wheel.centerLabel:SetWordWrap(false)
    wheel.preview = Label(hub, "", 13, GREEN, "OUTLINE")  -- gönderilecek İngilizce mesaj
    wheel.preview:SetPoint("TOP", hub, "CENTER", 0, -2)
    wheel.preview:SetWidth(150)
    wheel.preview:SetJustifyH("CENTER")
    wheel.preview:SetWordWrap(true)
    if wheel.preview.SetMaxLines then wheel.preview:SetMaxLines(3) end

    wheel.empty = Label(hub, T("Hazır mesaj yok. /tf ayar ile ekleyin."), 15, WHITE, "OUTLINE")
    wheel.empty:SetPoint("TOP", hub, "CENTER", 0, -30)

    if hub.CreateAnimationGroup then                     -- açılırken kısa bir belirme
        local intro = hub:CreateAnimationGroup()
        local fade = intro:CreateAnimation("Alpha")
        fade:SetFromAlpha(0)
        fade:SetToAlpha(1)
        fade:SetDuration(0.12)
        wheel.intro = intro
    end

    wheel:SetScript("OnUpdate", TF.Safe(function()
        local index, angle = Aimed()
        Highlight(index)
        if wheel.pointer then
            if angle and not wheel.native then
                wheel.pointer:SetRotation(angle)
                wheel.pointer:Show()
            else
                wheel.pointer:Hide()
            end
        end
    end))
    wheel:SetScript("OnMouseUp", TF.Safe(function(_, mouseButton)
        local index = mouseButton ~= "RightButton" and Aimed() or nil
        if index then Choose(index) else wheel:Hide() end
    end))
end

local function ShowWheel(mode)
    if not wheel then BuildWheel() end
    local replies = TF.GetReplies()
    local count = math.min(#replies, TF.MAX_REPLIES)
    wheel.count, wheel.mode, wheel.aimed = count, mode, false
    wheel.native = wheel.nativeArt and count <= NATIVE_SLOTS
    wheel.deadZoneSq = wheel.native and 2500 or 900
    local radius = wheel.native and NATIVE_RADIUS or (96 + math.max(0, count - 4) * 8)

    if wheel.native then
        wheel.background:SetAtlas("gamepad-radial-menu-wheelbg", true)
        wheel.background:SetVertexColor(1, 1, 1, 1)
    elseif HasAtlas("Radial_Wheel_BG") then
        wheel.background:SetAtlas("Radial_Wheel_BG", true)
        wheel.background:SetVertexColor(1, 1, 1, 1)
    else                                                 -- yedek: yarı saydam koyu daire
        wheel.background:SetTexture("Interface\\CharacterFrame\\TempPortraitAlphaMask")
        wheel.background:SetVertexColor(0, 0, 0, 0.6)
        wheel.background:SetSize(2 * radius + 130, 2 * radius + 130)
    end

    for i = 1, count do
        local item = WheelItem(i)
        local angle = SlotAngle(i)
        local cos, sin = math.cos(angle), math.sin(angle)
        item:ClearAllPoints()
        item:SetPoint("CENTER", wheel.hub, "CENTER", cos * radius, sin * radius)
        item.icon:SetTexture(TF.ReplyIcon(i))
        SizeItem(item, 1)
        item.label:SetText(TF.Escape(replies[i].label))
        item.label:ClearAllPoints()
        if wheel.native then                             -- oyunun çarkındaki gibi: yazı simgenin altında
            item.label:SetPoint("TOP", item, "CENTER", 0, -ICON_SIZE * 0.62)
            item.label:SetWidth(104)
            item.label:SetJustifyH("CENTER")
            item.label:SetWordWrap(false)
            item.plate:Hide()
        else                                             -- sade düzen: yazı simgenin dışa bakan yanında
            item.label:SetWidth(0)
            if cos > 0.35 then
                item.label:SetPoint("LEFT", item, "CENTER", ICON_SIZE * 0.72, 0)
            elseif cos < -0.35 then
                item.label:SetPoint("RIGHT", item, "CENTER", -ICON_SIZE * 0.72, 0)
            elseif sin > 0 then
                item.label:SetPoint("BOTTOM", item, "CENTER", 0, ICON_SIZE * 0.72)
            else
                item.label:SetPoint("TOP", item, "CENTER", 0, -ICON_SIZE * 0.72)
            end
            item.plate:Show()
        end
        item:Show()
        item.label:Show()

        if wheel.hub.CreateLine then                     -- sade düzende düğmelerin arasındaki çizgiler
            local line = wheel.lines[i] or wheel.hub:CreateLine(nil, "BORDER")
            wheel.lines[i] = line
            if wheel.native then
                line:Hide()
            else
                local between = angle + math.pi / count
                line:SetColorTexture(1, 0.82, 0.4, 0.25)
                line:SetThickness(1.5)
                line:SetStartPoint("CENTER", wheel.hub, math.cos(between) * 40, math.sin(between) * 40)
                line:SetEndPoint("CENTER", wheel.hub, math.cos(between) * (radius + 30), math.sin(between) * (radius + 30))
                line:Show()
            end
        end
    end
    for i = count + 1, #wheel.items do
        wheel.items[i]:Hide()
        wheel.items[i].label:Hide()
        wheel.items[i].plate:Hide()
    end
    for i = count + 1, #wheel.lines do wheel.lines[i]:Hide() end
    if count == 0 then wheel.empty:Show() else wheel.empty:Hide() end
    wheel.centerLabel:SetText("")
    wheel.preview:SetText("")
    wheel.cancel:Show()
    if wheel.segment then wheel.segment:Hide() end

    local x, y = CursorPosition()
    wheel.openX, wheel.openY = x, y
    -- Çark ekranın kenarından taşmasın: merkez, kenarlardan içeride tutulur.
    local width, height = UIParent:GetWidth(), UIParent:GetHeight()
    local marginX, marginY = radius + 130, radius + 80
    if type(width) == "number" and width > 2 * marginX then x = math.min(math.max(x, marginX), width - marginX) end
    if type(height) == "number" and height > 2 * marginY then y = math.min(math.max(y, marginY), height - marginY) end
    wheel.hub:ClearAllPoints()
    wheel.hub:SetPoint("CENTER", UIParent, "BOTTOMLEFT", x, y)
    wheel:Show()
    if wheel.intro then wheel.intro:Play() end
end
ShowWheel = TF.Safe(ShowWheel)

-- Tuş ataması. Basılı tutup fare çekilerek bırakılırsa gösterilen mesaj gönderilir; fare
-- oynatılmadan bırakılırsa çark açık kalır ve tıklamayı bekler. Tuşa yeniden basmak kapatır.
TranslateForever_Wheel = TF.Safe(function(keystate, mode)
    if keystate ~= "up" then
        if wheel and wheel:IsShown() then wheel:Hide() else ShowWheel(mode or "hold") end
        return
    end
    if not (wheel and wheel:IsShown()) or wheel.mode ~= "hold" then return end
    wheel.mode = "click"
    local x, y = CursorPosition()
    local dx, dy = x - wheel.openX, y - wheel.openY
    local index = Aimed()
    if index and dx * dx + dy * dy >= MOVE_SQ then Choose(index) end
end)

--------------------------------------------------------------------------------------------
-- Pencere
--------------------------------------------------------------------------------------------
local MODIFIER_KEYS = { LSHIFT = true, RSHIFT = true, LCTRL = true, RCTRL = true, LALT = true, RALT = true, LMETA = true, RMETA = true }

local RECENT_ACTION = "TRANSLATEFOREVER_RECENT"

local function KeyOf(action)
    return (GetBindingKey and GetBindingKey(action)) or T("Atanmadı")
end

local function NoKeysInCombat()                   -- oyun, savaştayken eklentilere tuş atatmaz
    if not InCombatLockdown() then return false end
    TF.Print(T("Savaştayken tuş atanamaz."))
    return true
end

local function ClearKeys(action)
    local old1, old2 = GetBindingKey(action)
    if old1 then SetBinding(old1) end
    if old2 then SetBinding(old2) end
end

local function CaptureKey(button, action)
    if NoKeysInCombat() then return end
    button:SetText(T("Bir tuşa basın..."))
    button:EnableKeyboard(true)
    button:SetScript("OnKeyDown", function(self, key)
        if MODIFIER_KEYS[key] then return end
        self:EnableKeyboard(false)
        self:SetScript("OnKeyDown", nil)
        if key ~= "ESCAPE" and not NoKeysInCombat() then     -- tuş beklenirken savaş başlamış olabilir
            local combo = (IsAltKeyDown() and "ALT-" or "") .. (IsControlKeyDown() and "CTRL-" or "")
                .. (IsShiftKeyDown() and "SHIFT-" or "") .. key
            ClearKeys(action)
            SetBinding(combo, action)
            SaveBindings(GetCurrentBindingSet())
        end
        self:SetText(KeyOf(action))
    end)
end

local function RefreshReplies()
    if not frame then return end
    local replies = TF.GetReplies()
    for i, button in ipairs(frame.replyButtons) do
        if replies[i] then
            button:SetText(TF.Escape(replies[i].label))
            button:Show()
        else
            button:Hide()
        end
    end
    if frame.repliesBelow then
        local rows = math.max(1, math.ceil(#replies / 4))
        local y = -30 - rows * 30 - 6
        frame.repliesBelow:ClearAllPoints()
        frame.repliesBelow:SetPoint("TOPLEFT", frame.repliesBelow:GetParent(), "TOPLEFT", 0, y)
        frame.repliesBelow:SetPoint("TOPRIGHT", frame.repliesBelow:GetParent(), "TOPRIGHT", 0, y)
    end
end

-- Pencere sekmeleri: oyunun kendi sekme şablonu (TabSystem; Portal Forever'daki gibi). Şablon yoksa
-- (eski istemci) pencerenin üstünde sade düğmeler.
local INSET_X, INSET_TOP, INSET_BOTTOM, PAGE_PAD = 12, 86, 14, 10
local PAGE_W = WIDTH - 2 * INSET_X - 2 * PAGE_PAD

local function Section(parent, text, y, note)
    local header = Label(parent, text, FONT_TITLE)
    header:SetPoint("TOPLEFT", 0, y)
    if note then
        local fs = Label(parent, note, FONT_SMALL - 1, GREY)
        fs:SetPoint("LEFT", header, "RIGHT", 10, 0)
        header.note = fs
    end
    local line = parent:CreateTexture(nil, "ARTWORK")
    line:SetColorTexture(1, 0.82, 0, 0.22)
    line:SetHeight(1)
    line:SetPoint("TOPLEFT", parent, "TOPLEFT", 0, y - 20)
    line:SetPoint("TOPRIGHT", parent, "TOPRIGHT", 0, y - 20)
    return header
end

local function Note(parent, text, y, width)
    local fs = Label(parent, text, FONT_SMALL - 1, GREY)
    fs:SetPoint("TOPLEFT", 0, y)
    fs:SetWidth(width or PAGE_W)
    fs:SetWordWrap(true)
    return fs
end

local function Paint(fs, text, color)
    fs:SetText(text)
    fs:SetTextColor(color[1], color[2], color[3])
end

local function NewPage(inset)
    local page = CreateFrame("Frame", nil, inset)
    page:SetPoint("TOPLEFT", inset, "TOPLEFT", PAGE_PAD, -PAGE_PAD)
    page:SetPoint("BOTTOMRIGHT", inset, "BOTTOMRIGHT", -PAGE_PAD, PAGE_PAD)
    page:SetScript("OnShow", function() if frame and frame.RefreshPages then frame.RefreshPages() end end)
    return page
end

local function TabsFromTemplate(host, defs)
    local tabs = CreateFrame("Frame", nil, host, "TabSystemTemplate")
    tabs.tabTemplate = "TabSystemTopButtonTemplate"
    TabSystemMixin.OnLoad(tabs)
    tabs:SetPoint("BOTTOMLEFT", host, "TOPLEFT", 18, 0)
    host.TabSystem = tabs
    Mixin(host, TabSystemOwnerMixin)
    TabSystemOwnerMixin.OnLoad(host)
    host:SetTabSystem(tabs)
    local ids = {}
    for i, d in ipairs(defs) do ids[i] = host:AddNamedTab(d.title, d.page) end
    -- Sekme adlarında ş, ğ, ı yok: oyunun kendi sekme yazı tipiyle kalabilir.
    host:SetTab(ids[1])
    return function(i) host:SetTab(ids[i]) end
end

local function TabsFallback(host, defs)
    if type(host.TabSystem) == "table" then host.TabSystem:Hide() end   -- şablon yarıda kaldıysa
    local function Choose(i)
        for j, d in ipairs(defs) do
            if j == i then d.page:Show() else d.page:Hide() end
            if d.button then d.button:SetAlpha(j == i and 1 or 0.65) end
        end
    end
    for i, d in ipairs(defs) do
        d.button = Button(frame, d.title, 104, function() Choose(i) end)
        d.button:SetPoint("BOTTOMLEFT", host, "TOPLEFT", 6 + (i - 1) * 108, 4)
    end
    Choose(1)
    return Choose
end

-- action'ın tuşunu gösteren ve değiştiren düğme: tık yeni tuş atar, sağ tık atamayı kaldırır.
local function KeyButton(parent, width, action, tip)
    local button = Button(parent, KeyOf(action), width, function(self, mouseButton)
        if mouseButton ~= "RightButton" then
            CaptureKey(self, action)
        elseif not NoKeysInCombat() then
            ClearKeys(action)
            SaveBindings(GetCurrentBindingSet())
            self:SetText(KeyOf(action))
        end
    end)
    button:RegisterForClicks("LeftButtonUp", "RightButtonUp")
    AddTip(button, tip)
    return button
end

-- Çeviri: gelen mesaj ve çevirisi; yazıp oyun diline çevirme
local function BuildTranslatePage(page)
    frame.originalLabel = Label(page, T("Gelen mesaj"), FONT_TITLE)
    frame.originalLabel:SetPoint("TOPLEFT", 0, 0)
    frame.original = TextBox(page, 58)
    frame.original:SetPoint("TOPLEFT", 0, -22)
    frame.original:SetWidth(PAGE_W)
    frame.original.text:SetTextColor(0.85, 0.85, 0.85)
    frame.original.text:SetText(T("Sohbette bir mesajın sonundaki dil bağlantısına ([TR], [RU]...) tıklayın."))

    Label(page, T("Çevirisi"), FONT_TITLE):SetPoint("TOPLEFT", 0, -90)
    frame.recentKey = KeyButton(page, 110, RECENT_ACTION, {
        T("Toplu çeviri tuşu"), T("Tık: yeni tuş ata, sonra tuşa basın (Esc: vazgeç)"), T("Sağ tık: atamayı kaldır"),
    })
    frame.recentKey:SetPoint("TOPRIGHT", 0, -83)
    frame.recent = Button(page, T("Son mesajları çevir"), 170, function()
        frame.input:ClearFocus()                         -- yazı kutusu açıkken çeviri oyuna dönemez
        TF.TranslateRecent()
    end)
    frame.recent:SetPoint("RIGHT", frame.recentKey, "LEFT", -4, 0)
    AddTip(frame.recent, { T("Son mesajları çevir"),
        T("Sohbetteki çevrilmemiş son 10 mesajı masaüstü programıyla bir kerede çevirir. Çeviriler mesajların yerine yazılır; yeşil [>TR] etiketine tıklayınca özgünü görünür."),
        T("Yeniden basınca daha eski mesajlara geçer. Yanındaki düğmeyle bir tuşa atayabilirsiniz."), "/tf toplu  ·  /tf batch" })
    frame.translation = TextBox(page, 58)
    frame.translation:SetPoint("TOPLEFT", 0, -112)
    frame.translation:SetWidth(PAGE_W)

    local writeLabel = Label(page, T("Yaz ve çevir"), FONT_TITLE)
    writeLabel:SetPoint("TOPLEFT", 0, -182)
    local prefixHint = Label(page, T("/1, /p, /w İsim öneki yazılabilir"), FONT_SMALL - 1, GREY)
    prefixHint:SetPoint("LEFT", writeLabel, "RIGHT", 10, 0)
    prefixHint:SetPoint("RIGHT", page, "RIGHT", 0, 0)
    prefixHint:SetJustifyH("LEFT")
    prefixHint:SetWordWrap(false)
    local input = CreateFrame("EditBox", nil, page, "InputBoxTemplate")
    input:SetAutoFocus(false)
    input:SetSize(PAGE_W - 104, 26)
    input:SetPoint("TOPLEFT", 6, -204)
    input:SetFont(ChatFontNormal:GetFont(), FONT, "")
    input:SetMaxLetters(255)
    frame.input = input

    frame.output = TextBox(page, 40)
    frame.output:SetPoint("TOPLEFT", 0, -236)
    frame.output:SetWidth(PAGE_W)
    frame.output.text:SetTextColor(GREEN[1], GREEN[2], GREEN[3])

    local function Translate()
        local prefix, message = TF.SplitCommand(input:GetText())
        if not message:find("%S") then return end
        input:ClearFocus()                               -- çevirinin geri dönebilmesi için odak bırakılır
        frame.result, frame.prefix, frame.source = nil, prefix, message
        frame.toChat:SetOn(false)
        frame.addReply:SetOn(false)
        frame.output.text:SetText(T("|cffaaaaaaçevriliyor...|r"))
        local how = TF.TranslateOutgoing(message, function(result, why)
            if result then
                frame.result = result
                frame.output.text:SetText(TF.Escape(result))
                frame.toChat:SetOn(true)
                frame.addReply:SetOn(true)
            else
                frame.output.text:SetText(TF.CancelNote(why) or T("|cffdd6666Çeviri gelmedi. Masaüstü köprüsü açık mı?|r"))
            end
        end)
        if how == "clipboard" then
            frame.output.text:SetText(T("|cffaaaaaaÇeviri panoya geliyor: sohbette Ctrl+V.|r"))
        elseif how == "offline" and not frame.result then
            frame.output.text:SetText(T("|cffdd6666Çevrimdışı sözlükte karşılık bulunamadı.|r"))
        end
    end
    input:SetScript("OnEnterPressed", TF.Safe(Translate))
    input:SetScript("OnEscapePressed", input.ClearFocus)
    Button(page, T("Çevir"), 92, Translate):SetPoint("LEFT", input, "RIGHT", 6, 0)

    frame.toChat = Button(page, T("Sohbete yaz"), 120, function()
        if frame.result then TF.PutInChat((frame.prefix and frame.prefix .. " " or "") .. frame.result) end
    end)
    frame.toChat:SetPoint("TOPRIGHT", 0, -284)
    frame.toChat:SetOn(false)
    AddTip(frame.toChat, { T("Sohbete yaz"), T("Çeviriyi sohbet kutusuna koyar; Enter ile gönderirsiniz.") })
    frame.addReply = Button(page, T("Hazır mesaja ekle"), 150, function()
        if frame.result then TF.AddReply(frame.source, frame.result) end
    end)
    frame.addReply:SetPoint("RIGHT", frame.toChat, "LEFT", -4, 0)
    frame.addReply:SetOn(false)
    AddTip(frame.addReply, { T("Hazır mesaja ekle"), T("Bu çeviriyi hazır mesajlara kaydeder (en fazla ") .. TF.MAX_REPLIES .. ")." })
    Note(page, T("Sohbetteki mesajlar Ayarlar sekmesindeki seçeneklere göre Enter ile ya da Shift+Enter ile çevrilip gönderilir."), -322)
end

-- Mesajlar: hazır mesaj düğmeleri ve çark
local function BuildRepliesPage(page)
    Section(page, T("Hazır mesajlar"), 0)
    local gap, columns = 4, 4
    local width = (PAGE_W - gap * (columns - 1)) / columns
    frame.replyButtons = {}
    for i = 1, TF.MAX_REPLIES do
        local button = Button(page, "", width, function(_, mouseButton)
            local reply = TF.GetReplies()[i]
            if not reply then return end
            if mouseButton == "RightButton" then
                if IsShiftKeyDown() then TF.RemoveReply(i) end
            elseif IsShiftKeyDown() then
                TF.PutInChat(reply.text)
            else
                TF.SendNow(reply.text)
            end
        end)
        button:RegisterForClicks("LeftButtonUp", "RightButtonUp")
        local col, row = (i - 1) % columns, math.floor((i - 1) / columns)
        button:SetPoint("TOPLEFT", col * (width + gap), -30 - row * 30)
        AddTip(button, function()
            local reply = TF.GetReplies()[i]
            return {
                reply and reply.label or "", reply and ("|cff66dd66" .. TF.Escape(reply.text) .. "|r") or "",
                T("Tık: sohbetin şu anki kanalına gönder"), T("Shift+tık: sohbet kutusuna yaz"), T("Shift+sağ tık: sil"),
            }
        end)
        frame.replyButtons[i] = button
    end
    -- Düğmelerin altı (ipucu, düzenleme, çark) son dolu satırın hemen altına kayar (RefreshReplies):
    -- az mesaj varken arada boşluk kalmaz.
    local below = CreateFrame("Frame", nil, page)
    below:SetHeight(200)
    frame.repliesBelow = below
    Note(below, T("Tık: gönder  ·  Shift+tık: sohbet kutusuna  ·  Shift+sağ tık: sil"), 0)
    local edit = Button(below, T("Mesajları düzenle"), 160, function() TF.OpenOptions("replies") end)
    edit:SetPoint("TOPLEFT", 0, -22)
    AddTip(edit, { T("Mesajları düzenle"), T("Hazır mesajların simgesini, yazısını ve mesajını düzenleyin."), "Options > AddOns > TranslateForever" })

    Section(below, T("Hazır mesaj çarkı"), -70)
    Label(below, T("Çark tuşu:"), FONT, WHITE):SetPoint("TOPLEFT", 0, -103)
    local keyButton = KeyButton(below, 160, WHEEL_ACTION, {
        T("Hazır mesaj çarkı tuşu"), T("Tık: yeni tuş ata, sonra tuşa basın (Esc: vazgeç)"), T("Sağ tık: atamayı kaldır"),
        T("Oyunda: tuşa basılı tutup fareyi mesaja çekin ve bırakın"), T("ya da tuşa basıp mesaja tıklayın."),
    })
    keyButton:SetPoint("TOPLEFT", 86, -98)
    Button(below, T("Çarkı aç"), 96, function() TranslateForever_Wheel("down", "click") end):SetPoint("LEFT", keyButton, "RIGHT", 6, 0)
    Note(below, T("Oyunda: tuşa basılı tutup fareyi mesaja çekin ve bırakın ya da tuşa basıp mesaja tıklayın. Sağ tık ya da Esc vazgeçer."), -136)
end

-- Görevler: kendiliğinden çeviri, açık görevi çevirme, görev paketinin durumu
local QUEST_FROM = {
    bridge = "masaüstü programındaki \"Benim dilim\"",
    pack = "kurulu tek görev paketi",
    offline = "çevrimdışı sözlükteki \"Benim dilim\"",
}

local function RefreshQuestPage()
    local q = frame and frame.quest
    if not (q and TF.QuestStatus) then return end
    local s = TF.QuestStatus(frame.pages and frame.pages[3]:IsShown())
    Paint(q.language, T("Görev dili: ") .. s.name .. " (" .. s.lang:upper() .. ")", WHITE)
    Paint(q.from, T(QUEST_FROM[s.from] or ""), GREY)
    if s.retail then
        Paint(q.pack, T("Retail'de görev paketleri kullanılmaz; görevler masaüstü programıyla çevrilir."), GREY)
    elseif s.packInstalled then
        local text = T("Kurulu: ") .. s.packName
        if s.count then text = text .. "  ·  " .. tostring(s.count):reverse():gsub("(%d%d%d)", "%1."):reverse():gsub("^%.", "") .. T(" görev") end
        Paint(q.pack, text, GREEN)
    elseif s.packName then
        Paint(q.pack, T("Kurulu değil: CurseForge'dan \"%s\" eklentisini kurun; görevlerin çoğu masaüstü programı olmadan çevrilir."):format(s.packName), { 1, 0.6, 0.2 })
    else
        Paint(q.pack, T("Bu dil için görev paketi yok; görevler masaüstü programıyla çevrilir."), GREY)
    end
    Paint(q.library, T("Bu dilde kayıtlı: ") .. s.library .. T(" görev"), s.library > 0 and WHITE or GREY)
end

local function BuildQuestPage(page)
    frame.quest = {}
    local q = frame.quest
    Section(page, T("Görev çevirisi"), 0)
    local check = Check(page, T("Görevleri kendiliğinden çevir"), "questAuto",
        { T("Görevleri kendiliğinden çevir"), T("Açık: paketteki ve daha önce çevrilmiş görevler çevrili açılır."),
          T("Kapalı: görevler özgün metniyle açılır; görev penceresindeki dil düğmesi çevirir.") })
    check:SetPoint("TOPLEFT", -2, -28)
    table.insert(frame.checks, check)
    Note(page, T("Görev penceresindeki mavi dil düğmesi ([TR]) açık görevi çevirir ya da özgün metne döndürür."), -60)
    local translate = Button(page, T("Açık görevi çevir"), 160, function() TF.TranslateQuest() end)
    translate:SetPoint("TOPLEFT", 0, -94)
    AddTip(translate, { T("Görevi çevir"), T("Görevin metnini kendi dilinize çevirip penceredeki yazının yerine koyar."), "/tf görev  ·  /tf quest" })
    local options = Button(page, T("Görev ayarları"), 150, function() TF.OpenOptions("quests") end)
    options:SetPoint("LEFT", translate, "RIGHT", 6, 0)
    AddTip(options, { T("Görev ayarları"), T("Görev paketinin durumu, yazı tipi ve görev kütüphanesi.") })

    Section(page, T("Görev paketi"), -140, T("Masaüstü programı olmadan çeviri"))
    q.language = Label(page, "", FONT, WHITE)
    q.language:SetPoint("TOPLEFT", 0, -170)
    q.from = Label(page, "", FONT_SMALL - 1, GREY)
    q.from:SetPoint("TOPLEFT", 0, -190)
    q.pack = Label(page, "", FONT_SMALL, WHITE)
    q.pack:SetPoint("TOPLEFT", 0, -212)
    q.pack:SetWidth(PAGE_W)
    q.pack:SetWordWrap(true)

    Section(page, T("Görev kütüphanesi"), -262)
    q.library = Label(page, "", FONT, WHITE)
    q.library:SetPoint("TOPLEFT", 0, -292)
    Note(page, T("Masaüstü programıyla çevrilen görevler burada saklanır (hesap geneli): aynı görev başka bir karakterle açılınca yeniden çevrilmez, hemen gelir."), -316)
end

-- Ayarlar: sohbet seçenekleri, masaüstü programı, çevrimdışı sözlük
local function BuildSettingsPage(page)
    Section(page, T("Sohbet çevirisi"), 0)
    local list = {
        Check(page, T("Her mesajı çevir"), "auto",
            { T("Her mesajı çevir"), T("Kapalı: Enter olduğu gibi gönderir, Shift+Enter çevirip gönderir."), T("Açık: Enter çevirir, Shift+Enter olduğu gibi gönderir.") }),
        Check(page, T("Dil bağlantısı"), "marker",
            { T("Dil bağlantısı"), T("Gelen mesajların sonuna kendi dilinizin kodunu ([TR], [RU]...) tıklanabilir olarak ekler.") }),
        Check(page, T("Tuş gönderimi"), "autosend",
            { T("Tuş gönderimi"), T("Köprü, çeviriyi oyuna Ctrl+V ve Enter yollayarak yazar."), T("Kapalıyken çeviriler panoda ve masaüstü penceresinde kalır.") }),
        Check(page, T("Sohbet düğmeleri"), "chatBar",
            { T("Sohbet düğmeleri"), T("Sohbet sekmelerinin yanında Çevir, Masaüstü ve Hazır düğmeleri."), T("Yeri ve boyutu: Esc > Edit Mode.") }),
        Check(page, T("Her zaman çevrimdışı"), "offlineAlways",
            { T("Her zaman çevrimdışı çevir"), T("Açık: çeviriyi eklentinin içindeki sözlük yapar."), T("Kapalı: sözlük yalnızca masaüstü programı yanıt vermezse kullanılır.") }),
        Check(page, T("Türkçe harfleri düzelt"), "fixFont",
            { T("Türkçe harfleri düzelt"), T("Sohbet yazma kutusunda ya da konuşma balonlarında harfler kutucuk çıkıyorsa"), T("sohbetin yazı tipini kullanır.") }),
        Check(page, T("Bilinen mesajları anında çevir"), "instant",
            { T("Bilinen mesajları anında çevir"), T("Daha önce çevrilmiş mesajlar ve kısa sözlük cümleleri sohbette çevrilmiş olarak görünür. Masaüstü programı gerekmez."),
              T("Yeşil [>TR] etiketine tıklayınca mesajın özgünü görünür."), "/tf anında  ·  /tf instant" }),
    }
    for i, check in ipairs(list) do
        check:SetPoint("TOPLEFT", -2 + ((i - 1) % 2) * (PAGE_W / 2), -28 - math.floor((i - 1) / 2) * 26)
        table.insert(frame.checks, check)
    end

    local header = Section(page, T("Masaüstü programı"), -142)
    frame.status2 = Label(page, "", FONT_SMALL - 1, GREY)
    frame.status2:SetPoint("LEFT", header, "RIGHT", 10, 0)
    Button(page, T("Bağlantıyı dene"), 150, TF.Test):SetPoint("TOPLEFT", 0, -170)
    Button(page, T("Masaüstü penceresi"), 170, function() TF.ToggleApp() end):SetPoint("TOPLEFT", 156, -170)

    Section(page, T("Diller"), -210, T("Masaüstü programı da bunları kullanır"))
    local languageTip = { T("Diller"), T("Tıklayınca dil listesi açılır. Masaüstü programı da bu dilleri kullanır; çevrimdışı sözlük bunların sekizini bilir.") }
    frame.myLanguage = Button(page, "", 150, function() OpenLanguages(frame.myLanguage, "offlineMy") end)
    frame.myLanguage:SetPoint("TOPLEFT", 0, -238)
    AddTip(frame.myLanguage, languageTip)
    frame.gameLanguage = Button(page, "", 150, function() OpenLanguages(frame.gameLanguage, "offlineGame") end)
    frame.gameLanguage:SetPoint("TOPLEFT", 154, -238)
    AddTip(frame.gameLanguage, languageTip)
    local dictionary = Button(page, T("Sözlük"), 120, function() TF.ShowDictionary() end)
    dictionary:SetPoint("TOPLEFT", 308, -238)
    AddTip(dictionary, { T("Çevrimdışı sözlük"), T("Sözlüğün neleri çevirdiğini gösterir: ifadeler, isimler, kalıplar."), "/tf sözlük  ·  /tf dict" })

    -- Çeviri belleği: köprünün çevirdiği kısa mesajlar; aynısı yeniden gelince servise sorulmaz
    Section(page, T("Çeviri belleği"), -274, T("Aynı mesaj servise yeniden sorulmaz"))
    frame.memory = Label(page, "", FONT, WHITE)
    frame.memory:SetPoint("TOPLEFT", 0, -307)
    -- Temizlemeden önce oyunun onay penceresi sorulur
    StaticPopupDialogs["TRANSLATEFOREVER_CLEAR_MEMORY"] = {
        text = "%s", button1 = YES, button2 = NO,
        OnAccept = function() TF.ClearMemory() end,
        timeout = 0, whileDead = true, hideOnEscape = true, preferredIndex = 3,
    }
    frame.clearMemory = Button(page, T("Belleği temizle"), 140, function()
        local count = TF.MemoryCount()
        if count == 0 then
            TF.Print(T("Çeviri belleği zaten boş."))
            return
        end
        StaticPopup_Show("TRANSLATEFOREVER_CLEAR_MEMORY",
            T("Çeviri belleğindeki ") .. count .. T(" çeviri silinsin mi?") .. "\n" .. T("Sözlüğe eklenenler silinmez."))
    end)
    frame.clearMemory:SetPoint("TOPRIGHT", 0, -302)
    AddTip(frame.clearMemory, { T("Çeviri belleği"),
        T("Masaüstü programının çevirdiği kısa mesajlar hesap genelinde saklanır; aynı mesaj başka bir satırda tıklanınca ya da yeniden yazılınca servise sorulmadan buradan gelir."),
        T("Kısa sözlük cümleleri de servise sorulmadan sözlükle çevrilir."),
        T("Giden mesajda ikisi de, masaüstü programı oyunda seçtiğiniz dillere uyuyorsa kullanılır (eski program kendi oyun dilini kullanır)."),
        T("Temizlemek, yanlış saklanan çevirileri siler. Sözlüğe eklenenler silinmez.") })

    frame.addMemory = Button(page, T("Sözlüğe ekle"), 130, function()
        if TF.MemoryCount() == 0 then
            TF.Print(T("Çeviri belleği boş: önce masaüstü programıyla birkaç mesaj çevirin."))
            return
        end
        local finished = TF.AddMemoryToDictionary(function(added)
            if added > 0 then
                TF.Print(added .. T(" çeviri sözlüğe eklendi. Masaüstü programı kapalıyken de çevrilir."))
            else
                TF.Print(T("Bellekteki çevirilerin hepsi zaten sözlükte."))
            end
        end)
        if not finished then TF.Print(T("Çeviriler sözlüğe ekleniyor; birkaç saniye sürebilir.")) end
    end)
    frame.addMemory:SetPoint("TOPRIGHT", frame.clearMemory, "TOPLEFT", -6, 0)
    AddTip(frame.addMemory, { T("Sözlüğe ekle"),
        T("Bellekteki çeviriler kendi sözlüğünüze eklenir: masaüstü programı kapalıyken de çevrilir ve Sözlük penceresinde görünür."),
        T("Belleği temizleseniz de sözlükte kalır.") })

    local all = Button(page, T("Tüm ayarlar"), 150, function() TF.OpenOptions() end)
    all:SetPoint("TOPLEFT", 0, -342)
    AddTip(all, { T("Tüm ayarlar"), T("Ayar sayfası: sohbet, görevler ve hazır mesajlar."), "Options > AddOns > TranslateForever" })
    local minimap = Check(page, T("Minimap düğmesini göster"), "minimap",
        { T("Minimap düğmesini göster"), T("Düğmenin üzerinde Shift+sol tık da gizler. Komut: /tf minimap") })
    minimap:SetPoint("TOPLEFT", -2 + PAGE_W / 2, -342)
    table.insert(frame.checks, minimap)
end

local function Build()
    frame = CreateFrame("Frame", FRAME_NAME, UIParent, "PortraitFrameTemplate")
    table.insert(UISpecialFrames, FRAME_NAME)            -- Esc ile kapanır
    frame:SetSize(WIDTH, HEIGHT)
    frame:SetFrameStrata("HIGH")
    frame:SetToplevel(true)
    frame:SetClampedToScreen(true)
    frame:SetMovable(true)
    frame:EnableMouse(true)
    frame:RegisterForDrag("LeftButton")
    frame:SetScript("OnDragStart", frame.StartMoving)
    frame:SetScript("OnDragStop", function(self)
        self:StopMovingOrSizing()
        local point, _, relativePoint, x, y = self:GetPoint(1)
        TF.SetSetting("window", { point, relativePoint, x, y })
    end)
    frame:SetScale(TF.GetSetting("scale") or 1)
    local saved = TF.GetSetting("window")
    if type(saved) == "table" and saved[1] then
        frame:SetPoint(saved[1], UIParent, saved[2], saved[3], saved[4])
    else
        frame:SetPoint("CENTER")
    end
    if frame.SetTitle then frame:SetTitle(TF.VERSION ~= "" and "TranslateForever " .. TF.VERSION or "TranslateForever") end
    if frame.GetPortrait then frame:GetPortrait():SetTexture(ICON) end
    frame.checks = {}

    -- Başlığın altı: köprü durumu ve boyut düğmeleri
    frame.status = Label(frame, "", FONT_SMALL, GREY)
    frame.status:SetPoint("TOPLEFT", 64, -34)
    local function Resize(delta)
        local scale = math.min(1.5, math.max(0.7, (TF.GetSetting("scale") or 1) + delta))
        TF.SetSetting("scale", scale)
        frame:SetScale(scale)
    end
    local bigger = Button(frame, "A+", 36, function() Resize(0.1) end)
    bigger:SetPoint("TOPRIGHT", -12, -28)
    AddTip(bigger, { T("Pencereyi büyüt") })
    local smaller = Button(frame, "A-", 36, function() Resize(-0.1) end)
    smaller:SetPoint("RIGHT", bigger, "LEFT", -2, 0)
    AddTip(smaller, { T("Pencereyi küçült") })

    local inset = CreateFrame("Frame", nil, frame, "InsetFrameTemplate")
    inset:SetPoint("TOPLEFT", frame, "TOPLEFT", INSET_X, -INSET_TOP)
    inset:SetPoint("BOTTOMRIGHT", frame, "BOTTOMRIGHT", -INSET_X, INSET_BOTTOM)

    local pages = { NewPage(inset), NewPage(inset), NewPage(inset), NewPage(inset) }
    frame.pages = pages
    BuildTranslatePage(pages[1])
    BuildRepliesPage(pages[2])
    BuildQuestPage(pages[3])
    BuildSettingsPage(pages[4])
    frame.RefreshMemory = function()
        if frame.memory and TF.MemoryCount then
            local count = TF.MemoryCount()
            local shade = count > 0 and 1 or 0.6
            local text = T("Kayıtlı: ") .. count .. T(" çeviri")
            local own = TF.UserPhraseCount and TF.UserPhraseCount() or 0
            if own > 0 then text = text .. "  |cff999999(" .. T("sözlükte: ") .. own .. ")|r" end
            frame.memory:SetText(text)
            frame.memory:SetTextColor(shade, shade, shade)
        end
    end
    frame.RefreshPages = function()
        RefreshQuestPage()
        frame.RefreshMemory()
        if frame.myLanguage then
            frame.myLanguage:SetText(T("Benim dilim: ") .. TF.LanguageName(TF.GetSetting("offlineMy")))
            frame.gameLanguage:SetText(T("Oyun dili: ") .. TF.LanguageName(TF.GetSetting("offlineGame")))
        end
    end

    local defs = {
        { title = T("Çeviri"), page = pages[1] }, { title = T("Mesajlar"), page = pages[2] },
        { title = T("Görevler"), page = pages[3] }, { title = T("Ayarlar"), page = pages[4] },
    }
    local ok, choose = false, nil
    if TabSystemMixin and TabSystemOwnerMixin and Mixin then ok, choose = pcall(TabsFromTemplate, inset, defs) end
    if not ok or type(choose) ~= "function" then choose = TabsFallback(inset, defs) end
    frame.SelectTab = choose

    frame:HookScript("OnHide", CloseLanguages)
    ThemeWindow(frame)
    frame:Hide()
end

local function Refresh()
    if not frame then return end
    for _, check in ipairs(frame.checks) do check:SetChecked(TF.GetSetting(check.key) and true or false) end
    frame.RefreshPages()
end

local function SetStatus(alive)
    if not frame then return end
    local text, color
    if alive == nil then
        text, color = T("Köprü: henüz denenmedi"), GREY
    elseif alive then
        text, color = T("Köprü: bağlı"), GREEN
    else
        text, color = T("Köprü: uygulama yanıt vermiyor"), RED
    end
    -- başlığın altında ve Ayarlar sekmesinin "Masaüstü programı" bölümünde
    for _, fs in ipairs({ frame.status, frame.status2 }) do
        fs:SetText(text)
        fs:SetTextColor(color[1], color[2], color[3])
    end
end

function TF.ToggleWindow()
    if not frame then
        Build()
        Refresh()
        RefreshReplies()
        SetStatus(TF.bridgeAlive)
    end
    if frame:IsShown() then frame:Hide() else frame:Show() end
end

-- The window at its Settings tab (the button in Edit Mode).
function TF.ShowSettings()
    if not frame or not frame:IsShown() then TF.ToggleWindow() end
    frame.SelectTab(4)
end

TF.On("replies", RefreshReplies)
TF.On("settings", Refresh)
TF.On("memory", function()                                  -- yeni çeviri kaydedildi: sayaç hemen güncellensin
    if frame and frame.RefreshMemory then frame.RefreshMemory() end
end)
TF.On("bridge", function(alive)
    TF.bridgeAlive = alive
    SetStatus(alive)
end)
TF.On("original", function(m)
    if not frame then return end
    frame.originalLabel:SetText(T("Gelen mesaj  |cff999999[") .. TF.Escape(m.label) .. "] " .. TF.Escape(m.author) .. "|r")
    frame.original.text:SetText(TF.Escape(m.text))
    frame.translation.text:SetText(T("|cff999999çevriliyor...|r"))
end)
TF.On("translation", function(_, result)
    if frame then frame.translation.text:SetText(result) end
end)

-- Minimap'in eklenti listesi (TOC: AddonCompartmentFunc)
function TranslateForever_OnAddonCompartmentClick()
    TF.ToggleWindow()
end

--------------------------------------------------------------------------------------------
-- Çevrimdışı sözlük penceresi (/tf sözlük, /tf dict): kendi dilinizdeki yazılış ve oyun dilindeki
-- karşılığı iki sütunda; bölümler, arama, dil seçimi. Satıra tıklamak karşılığı sohbet kutusuna yazar.
--------------------------------------------------------------------------------------------
local DICT_NAME = "TranslateForeverDictionary"
local DICT_WIDTH, DICT_HEIGHT, DICT_ROWS, DICT_ROW = 560, 600, 16, 22
local DICT_SECTIONS = {
    { key = "phrases", title = "İfadeler", hint = "Hazır ifadeler: yazdığınız ifade, karşılığıyla değiştirilir." },
    { key = "nouns", title = "İsimler", hint = "İsimler kalıplardaki ... yerine gelir; ekli hâlleri de tanınır (zindana, gruba)." },
    { key = "templates", title = "Kalıplar", hint = "Kalıplarda ... yerine bir isim ya da ad gelir: ... lazım = need ..." },
    { key = "kept", title = "Kısaltmalar", hint = "Kısaltmalar her dilde aynı yazılır; çeviride olduğu gibi kalır." },
}
local dict

-- Kalıplardaki %s, %1, %2 "..." olarak gösterilir; | işareti sohbet kodu sayılmasın diye ikilenir.
local function DictText(s)
    return ((s or ""):gsub("%%[s%d]", "..."):gsub("|", "||"))
end

-- Sözlük penceresinin dilleri yalnızca görünümdür (dict.my, dict.game): değiştirmek ve "Değiştir" asıl
-- dilleri (masaüstü programının da kullandığı) değiştirmez. Pencere açılınca asıl dillerle başlar;
-- sözlükte olmayan dilin yerine İngilizce gösterilir.
local function DictionaryLanguages()
    local IS_LANG = TF.Offline and TF.Offline.IS_LANG or {}
    local my, game = TF.GetSetting("offlineMy"), TF.GetSetting("offlineGame")
    dict.my = IS_LANG[my] and my or "en"
    dict.game = IS_LANG[game] and game or "en"
end

local function FillDictionary()
    if not (dict and TF.Offline) then return end
    if not dict.my then DictionaryLanguages() end
    local my, game = dict.my, dict.game
    local list = TF.Offline.List(my, game, dict.query)
    dict.myLanguage:SetText(T("Benim dilim: ") .. TF.LanguageName(my))
    dict.gameLanguage:SetText(T("Oyun dili: ") .. TF.LanguageName(game))
    dict.leftHeader:SetText(TF.LanguageName(my))
    dict.rightHeader:SetText(my == game and "" or TF.LanguageName(game))

    -- Aramada seçili bölümde sonuç yoksa sonucu olan ilk bölüme geçilir.
    if dict.query ~= "" and #list[dict.section] == 0 then
        for _, section in ipairs(DICT_SECTIONS) do
            if #list[section.key] > 0 then dict.section = section.key break end
        end
    end
    for _, tab in ipairs(dict.tabs) do
        tab:SetText(T(tab.section.title) .. " (" .. #list[tab.section.key] .. ")")
        if tab.section.key == dict.section then tab:LockHighlight() else tab:UnlockHighlight() end
        if tab.section.key == dict.section then dict.hint:SetText(T(tab.section.hint)) end
    end

    local items = list[dict.section]
    dict.items = items
    dict.offset = math.max(0, math.min(dict.offset, #items - DICT_ROWS))
    for i, row in ipairs(dict.rows) do
        local item = items[dict.offset + i]
        if item then
            row.left:SetText(DictText(item[1]))
            row.right:SetText(DictText(item[2]))
            -- Tıklayınca sohbet kutusuna yazılan: karşılık (yoksa yazılışın kendisi); kalıplar yazılmaz.
            row.put = dict.section ~= "templates" and (item[2] or item[1]) or false
            row:Show()
        else
            row.put = false
            row:Hide()
        end
    end
    if #items == 0 then
        dict.empty:SetText(dict.query ~= "" and (T("Sözlükte bulunamadı: ") .. DictText(dict.query)) or "")
    else
        dict.empty:SetText("")
    end
    local first = #items == 0 and 0 or dict.offset + 1
    dict.position:SetText(first .. "-" .. math.min(dict.offset + DICT_ROWS, #items) .. " / " .. #items)
    dict.previous:SetOn(dict.offset > 0)
    dict.next:SetOn(dict.offset + DICT_ROWS < #items)
end

local function ScrollDictionary(delta)
    dict.offset = dict.offset + delta
    FillDictionary()
end

local function BuildDictionary()
    dict = CreateFrame("Frame", DICT_NAME, UIParent, "PortraitFrameTemplate")
    table.insert(UISpecialFrames, DICT_NAME)             -- Esc ile kapanır
    dict:SetSize(DICT_WIDTH, DICT_HEIGHT)
    dict:SetFrameStrata("HIGH")
    dict:SetToplevel(true)
    dict:SetClampedToScreen(true)
    dict:SetMovable(true)
    dict:EnableMouse(true)
    dict:RegisterForDrag("LeftButton")
    dict:SetScript("OnDragStart", dict.StartMoving)
    dict:SetScript("OnDragStop", function(self)
        self:StopMovingOrSizing()
        local point, _, relativePoint, x, y = self:GetPoint(1)
        TF.SetSetting("dictWindow", { point, relativePoint, x, y })
    end)
    dict:SetScript("OnHide", CloseLanguages)
    dict:SetScale(TF.GetSetting("scale") or 1)
    local saved = TF.GetSetting("dictWindow")
    if type(saved) == "table" and saved[1] then
        dict:SetPoint(saved[1], UIParent, saved[2], saved[3], saved[4])
    else
        dict:SetPoint("CENTER")
    end
    if dict.SetTitle then dict:SetTitle(T("Çevrimdışı sözlük")) end
    -- Şablonun başlık yazı tipinde "ş", "ğ", "İ" yok ("Çevrimd□ı"): başlık da sohbet yazı tipiyle çizilir.
    local title = (dict.GetTitleText and dict:GetTitleText()) or (dict.TitleContainer and dict.TitleContainer.TitleText)
    if title then ApplyFont(title, FONT) end
    if dict.GetPortrait then dict:GetPortrait():SetTexture("Interface\\Icons\\INV_Misc_Book_09") end
    dict.query, dict.section, dict.offset = "", "phrases", 0

    Label(dict, T("Masaüstü programı olmadan çeviren, eklentinin içindeki sözlük"), FONT_SMALL, GREY):SetPoint("TOPLEFT", 64, -34)
    local inner = DICT_WIDTH - 2 * MARGIN

    -- Diller: tıklayınca dil listesi açılır; "Değiştir" iki dili yer değiştirir.
    local languageTip = { T("Listelenen diller"), T("Yalnızca bu pencerede, hangi dilden hangi dile listeleneceğini seçer. Çeviri dilleriniz TranslateForever penceresinin Ayarlar sekmesindedir.") }
    local function Pick(self, key)
        OpenLanguages(self, { codes = TF.Offline.LANGS, current = dict[key], pick = function(code)
            dict[key] = code
            FillDictionary()
        end })
    end
    dict.myLanguage = Button(dict, "", 200, function(self) Pick(self, "my") end)
    dict.myLanguage:SetPoint("TOPLEFT", MARGIN, -62)
    AddTip(dict.myLanguage, languageTip)
    dict.gameLanguage = Button(dict, "", 200, function(self) Pick(self, "game") end)
    dict.gameLanguage:SetPoint("LEFT", dict.myLanguage, "RIGHT", 4, 0)
    AddTip(dict.gameLanguage, languageTip)
    local swap = Button(dict, T("Değiştir"), inner - 408, function()
        dict.my, dict.game = dict.game, dict.my
        FillDictionary()
    end)
    swap:SetPoint("LEFT", dict.gameLanguage, "RIGHT", 4, 0)
    AddTip(swap, { T("Değiştir"), T("Listelenen iki dili yer değiştirir; çeviri dillerinize dokunmaz.") })

    -- Arama: iki dilin yazılışlarında aranır, aksan ve büyük harf fark etmez.
    Label(dict, T("Ara:"), FONT, WHITE):SetPoint("TOPLEFT", MARGIN, -104)
    local search = CreateFrame("EditBox", nil, dict, "InputBoxTemplate")
    search:SetAutoFocus(false)
    search:SetSize(inner - 52, 26)
    search:SetPoint("TOPLEFT", MARGIN + 46, -98)
    search:SetFont(ChatFontNormal:GetFont(), FONT, "")
    search:SetMaxLetters(60)
    search:SetScript("OnTextChanged", TF.Safe(function(self)
        dict.query = (self:GetText() or ""):match("^%s*(.-)%s*$")
        dict.offset = 0
        FillDictionary()
    end))
    search:SetScript("OnEscapePressed", search.ClearFocus)
    search:SetScript("OnEnterPressed", search.ClearFocus)
    AddTip(search, { T("Ara"), T("Kendi dilinizde ya da oyun dilinde yazın: lazım, portal, bye...") })
    dict.search = search

    -- Bölümler
    local gap = 4
    local tabWidth = (inner - gap * (#DICT_SECTIONS - 1)) / #DICT_SECTIONS
    dict.tabs = {}
    for i, section in ipairs(DICT_SECTIONS) do
        local tab = Button(dict, "", tabWidth, function()
            dict.section, dict.offset = section.key, 0
            FillDictionary()
        end)
        tab.section = section
        tab:SetPoint("TOPLEFT", MARGIN + (i - 1) * (tabWidth + gap), -134)
        dict.tabs[i] = tab
    end
    dict.hint = Label(dict, "", FONT_SMALL, GREY)
    dict.hint:SetPoint("TOPLEFT", MARGIN + 2, -166)
    dict.hint:SetWidth(inner)

    -- Liste: iki sütun, fare tekerleğiyle kayar
    local top, half = -190, inner / 2
    dict.leftHeader = Label(dict, "", FONT_SMALL)
    dict.leftHeader:SetPoint("TOPLEFT", MARGIN + 6, top)
    dict.rightHeader = Label(dict, "", FONT_SMALL)
    dict.rightHeader:SetPoint("TOPLEFT", MARGIN + half + 6, top)
    local box = Panel(dict, 0.5)
    box:SetPoint("TOPLEFT", MARGIN - 4, top - 16)
    box:SetSize(inner + 8, DICT_ROWS * DICT_ROW + 8)
    box:EnableMouseWheel(true)
    box:SetScript("OnMouseWheel", function(_, delta) ScrollDictionary(-delta * 3) end)
    dict.rows = {}
    for i = 1, DICT_ROWS do
        local row = CreateFrame("Button", nil, box)
        row:SetSize(inner, DICT_ROW)
        row:SetPoint("TOPLEFT", 4, -4 - (i - 1) * DICT_ROW)
        local stripe = row:CreateTexture(nil, "BACKGROUND")
        stripe:SetAllPoints()
        stripe:SetColorTexture(1, 1, 1, i % 2 == 0 and 0.05 or 0)
        row:SetHighlightTexture("Interface\\QuestFrame\\UI-QuestTitleHighlight", "ADD")
        row.left = Label(row, "", FONT, WHITE)
        row.left:SetPoint("LEFT", 6, 0)
        row.left:SetWidth(half - 12)
        row.left:SetWordWrap(false)
        row.right = Label(row, "", FONT, GREEN)
        row.right:SetPoint("LEFT", half + 2, 0)
        row.right:SetWidth(half - 12)
        row.right:SetWordWrap(false)
        row:EnableMouseWheel(true)
        row:SetScript("OnMouseWheel", function(_, delta) ScrollDictionary(-delta * 3) end)
        row:SetScript("OnClick", TF.Safe(function(self)
            if self.put then TF.PutInChat(self.put) end
        end))
        AddTip(row, function(self)
            local lines = { self.left:GetText() or "" }
            if (self.right:GetText() or "") ~= "" then lines[2] = "|cff66dd66" .. self.right:GetText() .. "|r" end
            lines[#lines + 1] = self.put and T("Tık: sohbet kutusuna yaz") or T("Kalıp: ... yerine bir isim yazın")
            return lines
        end)
        dict.rows[i] = row
    end
    dict.empty = Label(box, "", FONT, GREY)
    dict.empty:SetPoint("TOP", 0, -24)

    -- Sayfa düğmeleri
    dict.previous = Button(dict, "<", 34, function() ScrollDictionary(-DICT_ROWS) end)
    dict.previous:SetPoint("BOTTOMLEFT", MARGIN, 14)
    AddTip(dict.previous, { T("Önceki sayfa") })
    dict.next = Button(dict, ">", 34, function() ScrollDictionary(DICT_ROWS) end)
    dict.next:SetPoint("LEFT", dict.previous, "RIGHT", 4, 0)
    AddTip(dict.next, { T("Sonraki sayfa") })
    dict.position = Label(dict, "", FONT_SMALL, GREY)
    dict.position:SetPoint("LEFT", dict.next, "RIGHT", 8, 0)
    Label(dict, T("Tık: sohbet kutusuna yaz  ·  Tekerlek: kaydır"), FONT_SMALL, GREY):SetPoint("BOTTOMRIGHT", -MARGIN, 20)
    ThemeWindow(dict)
    dict:Hide()
end

-- /tf sözlük [arama]: pencereyi açar (aramayla) ya da kapatır.
function TF.ShowDictionary(query)
    if not dict then BuildDictionary() end
    query = query and query:match("^%s*(.-)%s*$") or ""
    if query == "" and dict:IsShown() then
        dict:Hide()
        return
    end
    dict.search:SetText(query)                       -- OnTextChanged listeyi doldurur
    dict.query, dict.offset = query, 0
    if not dict:IsShown() then DictionaryLanguages() end   -- açılınca asıl dillerle başlar
    FillDictionary()
    dict:Show()
end

TF.On("settings", function()
    if dict and dict:IsShown() then FillDictionary() end
end)

--------------------------------------------------------------------------------------------
-- Sohbet çubuğu: sohbet sekmelerinin yanında "Çeviri" sekmesi ve "Hazır" düğmesi
--------------------------------------------------------------------------------------------
local chatBar

-- Düğmeler, sohbet sekmelerinin satırında küçük altın madalyon simgelerdir (Icons/*.tga, çizimi
-- docs/logo/make_icons.py). Açık/seçili olan renkli, kapalı olan gri ve soluktur; ne oldukları
-- üzerine gelince yazar. label metni görünmez ama durumu tutar ("Çevir: açık").
local BAR_ICON = 22
local ICON_DIR = "Interface\\AddOns\\TranslateForever\\Icons\\"
local BAR_ICONS = { translate = ICON_DIR .. "translate", app = ICON_DIR .. "desktop", quick = ICON_DIR .. "quick" }

local function TabLook(tab, selected, hover)
    tab.selected = selected
    local lit = selected or tab.alwaysLit
    tab.icon:SetDesaturated(not (lit or hover))
    tab.icon:SetAlpha((lit or hover) and 1 or 0.6)
    if tab.mark then tab.mark:SetShown(selected and true or false) end
end

-- Kilit açıkken düğmeler herhangi birinden (ya da kilit simgesinden) tutulup sürüklenir.
-- Sohbet sekmelerinin yanına yaklaştırılıp bırakılırsa mıknatıs gibi oraya yapışır.
local lastLockNote = -100
local SNAP_DISTANCE = 60                         -- sekmelerin yanındaki yere bu kadar yakınsa yapışır
local RightmostChatTab                           -- aşağıda tanımlanır

-- Düğmelerin sekmelerin yanındaki yeri: son sohbet sekmesinin sağ alt köşesi (ekran pikseli).
local function DockPoint()
    local tab = RightmostChatTab()
    if not tab then return nil end
    local right, bottom, scale = tab:GetRight(), tab:GetBottom(), tab:GetEffectiveScale()
    if type(right) ~= "number" or type(bottom) ~= "number" or type(scale) ~= "number" then return nil end
    return right * scale, bottom * scale
end

-- Whether the buttons were left close enough to their place beside the chat tabs to stick there.
local function NearTabs()
    local dockX, dockY = DockPoint()
    local left, bottom, scale = chatBar:GetLeft(), chatBar:GetBottom(), chatBar:GetEffectiveScale()
    if not (dockX and type(left) == "number" and type(bottom) == "number" and type(scale) == "number") then return false end
    local dx, dy = left * scale - dockX, bottom * scale - dockY
    local limit = SNAP_DISTANCE * UIParent:GetEffectiveScale()
    return dx * dx + dy * dy <= limit * limit
end
TF.ChatBarNearTabs = NearTabs

-- Where the buttons belong: false = beside the chat tabs, else { point, relativePoint, x, y } in UIParent's units.
-- Each Edit Mode layout keeps its own (EditMode.lua); chatBarPos holds it where there is no Edit Mode, and for a layout
-- the buttons were never moved in.
local function SavedPlace()
    local place
    if TF.ChatBarSaved then place = TF.ChatBarSaved("place") end
    if place == nil then place = TF.GetSetting("chatBarPos") end
    return place
end

local function SavePlace(place)
    if not (TF.SaveChatBar and TF.SaveChatBar("place", place)) then TF.SetSetting("chatBarPos", place) end
end
TF.SaveChatBarPlace = SavePlace

local function StartBarDrag()
    if TF.GetSetting("chatBarLocked") then
        if GetTime() - lastLockNote > 5 then             -- her denemede değil, arada bir hatırlat
            lastLockNote = GetTime()
            TF.Print(T("Düğmeler kilitli. Taşımak için soldaki kilit simgesine tıklayın."))
        end
        return
    end
    chatBar.moving = true
    chatBar:SetMovable(true)                             -- Edit Mode's box leaves it off when it closes
    chatBar:StartMoving()
end

local function StopBarDrag()
    if not chatBar.moving then return end
    chatBar.moving = false
    chatBar:StopMovingOrSizing()

    if NearTabs() then
        SavePlace(false)                                 -- yapıştı: sekmelerle birlikte durur ve boyutlanır
        TF.Print(T("Düğmeler sohbet sekmelerine yapıştı."))
        return
    end
    local point, _, relativePoint, x, y = chatBar:GetPoint(1)
    local scale = chatBar:GetScale()                     -- GetPoint counts in the buttons' own units
    SavePlace({ point, relativePoint, x * scale, y * scale })
end

-- Kilit simgesi yalnızca kilit açıkken ya da fare düğmelerin üzerindeyken görünür.
local function ShowLock(hover)
    if not (chatBar and chatBar.lock) then return end
    local locked = TF.GetSetting("chatBarLocked")
    chatBar.lock:SetAlpha((not locked) and 1 or (hover and 0.8 or 0))
end

local function TabButton(text, texture)
    local tab = CreateFrame("Button", nil, chatBar)
    tab:SetSize(BAR_ICON, BAR_ICON)
    tab.icon = tab:CreateTexture(nil, "ARTWORK")
    tab.icon:SetAllPoints()
    tab.icon:SetTexture(texture)
    tab:SetHighlightTexture("Interface\\Minimap\\UI-Minimap-ZoomButton-Highlight", "ADD")  -- yuvarlak parıltı
    tab.mark = tab:CreateTexture(nil, "OVERLAY")         -- seçiliyken altında altın çizgi
    tab.mark:SetColorTexture(1, 0.82, 0, 0.9)
    tab.mark:SetPoint("TOPLEFT", tab, "BOTTOMLEFT", 1, -1)
    tab.mark:SetPoint("BOTTOMRIGHT", tab, "BOTTOMRIGHT", -1, -3)
    tab.selected, tab.alwaysLit = false, false
    tab.label = Label(tab, text, FONT_SMALL)             -- görünmez; durumu ve ipucu adını tutar
    tab.label:Hide()
    tab:RegisterForClicks("LeftButtonUp", "RightButtonUp")
    tab:RegisterForDrag("LeftButton")
    tab:SetScript("OnDragStart", TF.Safe(StartBarDrag))
    tab:SetScript("OnDragStop", TF.Safe(StopBarDrag))
    tab:HookScript("OnEnter", function(self) TabLook(self, self.selected, true) ShowLock(true) end)
    tab:HookScript("OnLeave", function(self) TabLook(self, self.selected, false) ShowLock(false) end)
    TabLook(tab, false)
    return tab
end

-- "Masaüstü" seçiliyken masaüstü çeviri penceresi görünür; başka bir sohbet sekmesine geçince gizlenir.
local function SelectAppTab(selected)
    if not chatBar or chatBar.selected == selected then return end
    chatBar.selected = selected
    TabLook(chatBar.appTab, selected)
    TF.ToggleApp(selected and "show" or "hide")
end

function RightmostChatTab()
    local count = (Constants and Constants.ChatFrameConstants and Constants.ChatFrameConstants.MaxChatWindows)
        or NUM_CHAT_WINDOWS or 10
    local best, bestRight
    for i = 1, count do
        local tab, chatFrame = _G["ChatFrame" .. i .. "Tab"], _G["ChatFrame" .. i]
        if tab and chatFrame and chatFrame.isDocked and tab:IsShown() then
            local right = tab:GetRight()
            if type(right) == "number" and (not bestRight or right > bestRight) then best, bestRight = tab, right end
        end
    end
    return best
end

-- Simgeleri yan yana dizer; kilit en sağdadır. Simgeler sekme yazısının hizasında durur.
local BAR_GAP, BAR_BASE = 4, 4
local function FitTabs()
    local x = 4
    for _, tab in ipairs(chatBar.tabs) do
        tab:ClearAllPoints()
        tab:SetPoint("BOTTOMLEFT", chatBar, "BOTTOMLEFT", x, BAR_BASE)
        x = x + BAR_ICON + BAR_GAP
    end
    chatBar.lock:ClearAllPoints()
    chatBar.lock:SetPoint("BOTTOMLEFT", chatBar, "BOTTOMLEFT", x, BAR_BASE + 2)
    chatBar:SetWidth(x + 16)
end

-- Kullanıcı düğmeleri taşıdıysa oraya; taşımadıysa (ya da sekmelere yapıştırdıysa) sohbet
-- sekmelerinin yanına, onların ölçeğinde yerleştirir.
local function PlaceChatBar()
    if not chatBar or chatBar.moving then return end     -- sürüklenirken yerinden oynatma
    chatBar:ClearAllPoints()
    FitTabs()
    local size = TF.ChatBarSize and TF.ChatBarSize() or 1     -- Edit Mode's Size (EditMode.lua)
    local saved = SavedPlace()
    if type(saved) == "table" and saved[1] then
        chatBar:SetScale(size)
        chatBar:SetPoint(saved[1], UIParent, saved[2], saved[3] / size, saved[4] / size)
        return
    end
    local tab = RightmostChatTab()
    if tab then
        local tabScale, uiScale = tab:GetEffectiveScale(), UIParent:GetEffectiveScale()
        if type(tabScale) == "number" and type(uiScale) == "number" and uiScale > 0 then
            chatBar:SetScale(tabScale / uiScale * size)  -- sohbet penceresi küçültülüp büyütülmüşse ona uyar
        end
        chatBar:SetPoint("BOTTOMLEFT", tab, "BOTTOMRIGHT", 2, 0)
    elseif ChatFrame1 then
        chatBar:SetScale(size)
        chatBar:SetPoint("BOTTOMLEFT", ChatFrame1, "TOPLEFT", 150, 2)
    else
        chatBar:SetScale(size)
        chatBar:SetPoint("BOTTOMLEFT", UIParent, "BOTTOMLEFT", 180, 220)
    end
end
TF.PlaceChatBar = PlaceChatBar

local function BuildChatBar()
    chatBar = CreateFrame("Frame", "TranslateForeverChatBar", UIParent)
    chatBar:SetSize(100, 28)
    -- Sohbet sekmelerinin (LOW) üstünde: sekmelerin görünmeyen üst kısmı simgeleri örtüp fareyi almasın.
    chatBar:SetFrameStrata("MEDIUM")
    chatBar:SetMovable(true)
    chatBar:SetClampedToScreen(true)
    chatBar.selected, chatBar.moving, chatBar.tabs = false, false, {}

    -- Kilit: tıklayınca kilitler/açar. Kilit açıkken düğmeler sürüklenerek taşınır.
    local lock = CreateFrame("Button", nil, chatBar)
    lock:SetSize(16, 16)
    lock:SetHighlightTexture("Interface\\Buttons\\ButtonHilight-Square")
    lock.icon = lock:CreateTexture(nil, "ARTWORK")
    lock.icon:SetAllPoints()
    lock:RegisterForClicks("LeftButtonUp", "RightButtonUp")
    lock:RegisterForDrag("LeftButton")
    lock:SetScript("OnClick", TF.Safe(function(_, mouseButton)
        if mouseButton == "RightButton" then
            SavePlace(false)                             -- sohbet sekmelerinin yanına geri döner
        else
            local locked = not TF.GetSetting("chatBarLocked")
            TF.SetSetting("chatBarLocked", locked)
            TF.Print(locked and T("Düğmeler |cffdd6666kilitlendi|r.")
                or T("Düğmeler |cff66dd66kilitli değil|r: herhangi birinden tutup sürükleyin, sonra kilide tıklayıp sabitleyin."))
        end
    end))
    lock:SetScript("OnDragStart", TF.Safe(StartBarDrag))
    lock:SetScript("OnDragStop", TF.Safe(StopBarDrag))
    lock:HookScript("OnEnter", function() ShowLock(true) end)
    lock:HookScript("OnLeave", function() ShowLock(false) end)
    AddTip(lock, function()
        if TF.GetSetting("chatBarLocked") then
            return { T("Düğmeler kilitli"), T("Tık: kilidi aç, sonra düğmeleri sürükleyip taşıyın"), T("Sağ tık: sohbet sekmelerinin yanına geri al") }
        end
        return { T("Düğmeler kilitli değil"), T("Düğmelerden birini tutup istediğiniz yere sürükleyin."), T("Sohbet sekmelerine yaklaştırıp bırakırsanız oraya yapışır."), T("Tık: kilitle"), T("Sağ tık: sohbet sekmelerinin yanına geri al") }
    end)
    chatBar.lock = lock

    -- "Çevir" düğmesi: açıkken yazdıklarınız İngilizceye çevrilir, kapalıyken olduğu gibi gider.
    chatBar.autoToggle = TabButton("", BAR_ICONS.translate)
    chatBar.autoToggle:SetScript("OnClick", TF.Safe(function(_, mouseButton)
        if mouseButton == "RightButton" then
            TF.ToggleWindow()
            return
        end
        local on = not TF.GetSetting("auto")
        TF.SetSetting("auto", on)
        TF.Print(on and T("Çevir |cff66dd66açık|r: Enter çevirip gönderir, Shift+Enter olduğu gibi gönderir.")
            or T("Çevir |cffdd6666kapalı|r: Enter olduğu gibi gönderir, Shift+Enter çevirip gönderir."))
    end))
    AddTip(chatBar.autoToggle, function(self)
        return {
            self.label:GetText(), T("Kapalı: Enter olduğu gibi gönderir, Shift+Enter çevirip gönderir."),
            T("Açık: Enter çevirir, Shift+Enter olduğu gibi gönderir."), T("Sağ tık: TranslateForever penceresi"),
        }
    end)

    chatBar.appTab = TabButton(T("Masaüstü"), BAR_ICONS.app)
    chatBar.appTab:SetScript("OnClick", TF.Safe(function(_, mouseButton)
        if mouseButton == "RightButton" then TF.ToggleWindow() else SelectAppTab(not chatBar.selected) end
    end))
    AddTip(chatBar.appTab, {
        T("Masaüstü penceresi"), T("Seçiliyken masaüstü çeviri penceresi görünür;"), T("başka bir sohbet sekmesine geçince gizlenir."),
        T("Sağ tık: TranslateForever penceresi"),
    })

    local quick = TabButton(T("Hazır"), BAR_ICONS.quick)
    quick.alwaysLit = true
    TabLook(quick, false)
    chatBar.tabs = { chatBar.autoToggle, chatBar.appTab, quick }
    quick:SetScript("OnClick", TF.Safe(function(_, mouseButton)
        if mouseButton == "RightButton" then TF.ToggleWindow() else TranslateForever_Wheel("down", "click") end
    end))
    AddTip(quick, { T("Hazır mesajlar"), T("Tık: mesaj çarkını aç, seçtiğiniz mesaj gönderilir."), T("Sağ tık: mesaj ekle / sil (pencere)") })

    -- Gerçek bir sohbet sekmesi seçilince "Masaüstü" bırakılır.
    local function Deselect() SelectAppTab(false) end
    if type(FCFDock_SelectWindow) == "function" then hooksecurefunc("FCFDock_SelectWindow", Deselect) end
    if type(FCF_Tab_OnClick) == "function" then hooksecurefunc("FCF_Tab_OnClick", Deselect) end
    if type(FCFDock_UpdateTabs) == "function" then hooksecurefunc("FCFDock_UpdateTabs", PlaceChatBar) end
end

local function RefreshChatBar()
    if TF.GetSetting("chatBar") then
        if not chatBar then BuildChatBar() end
        local on = TF.GetSetting("auto") and true or false
        chatBar.autoToggle.label:SetText(on and T("Çevir: açık") or T("Çevir: kapalı"))
        TabLook(chatBar.autoToggle, on)
        local locked = TF.GetSetting("chatBarLocked") and true or false
        chatBar.lock.icon:SetTexture(locked and "Interface\\Buttons\\LockButton-Locked-Up" or "Interface\\Buttons\\LockButton-Unlocked-Up")
        ShowLock(false)
        PlaceChatBar()
        chatBar:SetShown(not TF.ChatBarWanted or TF.ChatBarWanted())   -- Edit Mode's "when to show"
    elseif chatBar then
        SelectAppTab(false)
        chatBar:Hide()
    end
end

TF.On("settings", function()
    Refresh()
    RefreshChatBar()
end)

--------------------------------------------------------------------------------------------
-- Minimap button: left click opens the window, right click the desktop window, Shift + left click hides the
-- button, dragging moves it. Whether it is shown is the "minimap" setting (settings boxes, /tf minimap).
--------------------------------------------------------------------------------------------
-- Which quarters of the minimap are round, for addons that change its shape (they define GetMinimapShape):
-- bottom right, bottom left, top right, top left.
local ROUND_QUARTERS = {
    ROUND = { true, true, true, true }, SQUARE = {},
    ["CORNER-TOPLEFT"] = { [4] = true }, ["CORNER-TOPRIGHT"] = { [3] = true },
    ["CORNER-BOTTOMLEFT"] = { [2] = true }, ["CORNER-BOTTOMRIGHT"] = { [1] = true },
    ["SIDE-LEFT"] = { [2] = true, [4] = true }, ["SIDE-RIGHT"] = { [1] = true, [3] = true },
    ["SIDE-TOP"] = { [3] = true, [4] = true }, ["SIDE-BOTTOM"] = { [1] = true, [2] = true },
    ["TRICORNER-TOPLEFT"] = { [2] = true, [3] = true, [4] = true }, ["TRICORNER-TOPRIGHT"] = { [1] = true, [3] = true, [4] = true },
    ["TRICORNER-BOTTOMLEFT"] = { [1] = true, [2] = true, [4] = true }, ["TRICORNER-BOTTOMRIGHT"] = { [1] = true, [2] = true, [3] = true },
}

local function CreateMinimapButton()
    if not Minimap then return end
    local button = CreateFrame("Button", "TranslateForeverMinimapButton", Minimap)
    button:SetSize(31, 31)
    button:SetFrameStrata("MEDIUM")
    button:SetFrameLevel(8)
    button:RegisterForClicks("LeftButtonUp", "RightButtonUp")
    button:RegisterForDrag("LeftButton")
    button:SetHighlightTexture("Interface\\Minimap\\UI-Minimap-ZoomButton-Highlight")

    local icon = button:CreateTexture(nil, "BACKGROUND")
    icon:SetTexture(ICON)
    icon:SetSize(20, 20)
    icon:SetPoint("CENTER")
    icon:SetTexCoord(0.07, 0.93, 0.07, 0.93)
    local ring = button:CreateTexture(nil, "OVERLAY")
    ring:SetTexture("Interface\\Minimap\\MiniMap-TrackingBorder")
    ring:SetSize(53, 53)
    ring:SetPoint("TOPLEFT")

    local dragged                                    -- the angle while the button is dragged; saved when it is let go
    local function Place()
        local angle = math.rad(dragged or TF.GetSetting("minimapAngle") or 160)   -- no other addon of ours starts here
        local x, y = math.cos(angle), math.sin(angle)
        local rx, ry = Minimap:GetWidth() / 2 + 6, Minimap:GetHeight() / 2 + 6
        local quarters = ROUND_QUARTERS[GetMinimapShape and GetMinimapShape() or "ROUND"] or ROUND_QUARTERS.ROUND
        if quarters[1 + (x < 0 and 1 or 0) + (y > 0 and 2 or 0)] then
            x, y = x * rx, y * ry
        else                                             -- along the edges of a square corner
            x = math.max(-rx, math.min(x * (rx * math.sqrt(2) - 10), rx))
            y = math.max(-ry, math.min(y * (ry * math.sqrt(2) - 10), ry))
        end
        button:ClearAllPoints()
        button:SetPoint("CENTER", Minimap, "CENTER", x, y)
    end

    local function FollowCursor()
        local mx, my = Minimap:GetCenter()
        local cx, cy = GetCursorPosition()
        local scale = Minimap:GetEffectiveScale()
        dragged = math.deg(math.atan2(cy / scale - my, cx / scale - mx))
        Place()
    end

    -- Saving refreshes every open window, so it is done once here, not on every frame of the drag.
    local function StopDragging(self)
        self:SetScript("OnUpdate", nil)
        if not dragged then return end
        local angle = dragged
        dragged = nil
        TF.SetSetting("minimapAngle", angle)
    end
    local function ShowOrHide()
        if TF.GetSetting("minimap") then button:Show() else button:Hide() end
    end

    button:SetScript("OnDragStart", function(self)
        HideTip()
        self:SetScript("OnUpdate", FollowCursor)
    end)
    button:SetScript("OnDragStop", StopDragging)
    button:SetScript("OnHide", StopDragging)
    button:SetScript("OnClick", function(_, mouseButton)
        if mouseButton == "RightButton" then
            TF.ToggleApp()
        elseif IsShiftKeyDown() then
            HideTip()
            TF.SetSetting("minimap", false)
            -- In the chat, not as a notice: the notice is gone in a few seconds, this line can be read again.
            TF.PrintChat(T("Minimap düğmesi gizlendi. Geri getirmek için: |cffffffff/tf minimap|r ya da Ayarlar > \"Minimap düğmesini göster\"."))
        else
            TF.ToggleWindow()
        end
    end)
    button:SetScript("OnEnter", function(self)
        ShowTip(self, { "TranslateForever", T("Sol tık: pencere"), T("Sağ tık: masaüstü penceresi"),
            T("Shift+sol tık: düğmeyi gizle"), T("Sürükle: düğmeyi taşı") })
    end)
    button:SetScript("OnLeave", HideTip)
    Minimap:HookScript("OnSizeChanged", Place)
    TF.On("settings", ShowOrHide)
    Place()
    ShowOrHide()
end

--------------------------------------------------------------------------------------------
-- İlk kurulumda arayüz dili sorusu
--------------------------------------------------------------------------------------------
AskLanguage = function()
    local dialog = Panel(UIParent, 0.95)
    dialog:SetFrameStrata("DIALOG")
    dialog:SetSize(380, 132)
    dialog:SetPoint("CENTER", 0, 120)
    Label(dialog, "TranslateForever", FONT_TITLE):SetPoint("TOP", 0, -14)
    local question = Label(dialog, "Choose the interface language.\nArayüz dilini seçin.", FONT, WHITE)
    question:SetPoint("TOP", 0, -42)
    question:SetJustifyH("CENTER")
    local function Choose(language)
        dialog:Hide()
        TF.SetLanguage(language)
    end
    Button(dialog, "English", 130, function() Choose("en") end):SetPoint("BOTTOMRIGHT", dialog, "BOTTOM", -6, 16)
    Button(dialog, "Türkçe", 130, function() Choose("tr") end):SetPoint("BOTTOMLEFT", dialog, "BOTTOM", 6, 16)
end

local loader = CreateFrame("Frame")
loader:RegisterEvent("PLAYER_LOGIN")
loader:RegisterEvent("PLAYER_ENTERING_WORLD")
loader:SetScript("OnEvent", TF.Safe(function(self, event)
    if event == "PLAYER_LOGIN" then
        BINDING_NAME_TRANSLATEFOREVER_WHEEL = T("Hazır mesaj çarkı")      -- dil artık belli
        BINDING_NAME_TRANSLATEFOREVER_WINDOW = T("Pencereyi aç/kapat")
        BINDING_NAME_TRANSLATEFOREVER_RECENT = T("Son mesajları çevir")
        CreateMinimapButton()
        RefreshChatBar()
    else
        self:UnregisterEvent("PLAYER_ENTERING_WORLD")
        C_Timer.After(2, function()
            PlaceChatBar()                               -- sohbet sekmeleri yerleştikten sonra yeniden hizala
            if TF.GetSetting("askLanguage") then AskLanguage() end
        end)
    end
end))
