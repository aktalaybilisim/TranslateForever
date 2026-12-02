-- TranslateForever oyun içi arayüzü: pencere, hazır mesaj çarkı, sohbet sekmesi, minimap düğmesi.

local TF = _G.TranslateForever
local T = TF.T

local FRAME_NAME, WHEEL_NAME = "TranslateForeverFrame", "TranslateForeverWheel"
local WHEEL_ACTION = "TRANSLATEFOREVER_WHEEL"
local ICON = "Interface\\Icons\\INV_Misc_Note_01"
local WIDTH, HEIGHT, MARGIN = 480, 614, 16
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

local function Panel(parent, alpha)
    local panel = CreateFrame("Frame", nil, parent, "BackdropTemplate")
    panel:SetBackdrop(PANEL)
    panel:SetBackdropColor(0, 0, 0, alpha or 0.9)
    panel:SetBackdropBorderColor(BORDER[1], BORDER[2], BORDER[3], 1)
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

TF.ui = { Label = Label, Panel = Panel, Button = Button, Check = Check, AddTip = AddTip }   -- Options.lua kullanır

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

local function WheelKey()
    return (GetBindingKey and GetBindingKey(WHEEL_ACTION)) or T("Atanmadı")
end

local function CaptureWheelKey(button)
    if InCombatLockdown() then
        TF.Print(T("Savaştayken tuş atanamaz."))
        return
    end
    button:SetText(T("Bir tuşa basın..."))
    button:EnableKeyboard(true)
    button:SetScript("OnKeyDown", function(self, key)
        if MODIFIER_KEYS[key] then return end
        self:EnableKeyboard(false)
        self:SetScript("OnKeyDown", nil)
        if key ~= "ESCAPE" then
            local combo = (IsAltKeyDown() and "ALT-" or "") .. (IsControlKeyDown() and "CTRL-" or "")
                .. (IsShiftKeyDown() and "SHIFT-" or "") .. key
            local old1, old2 = GetBindingKey(WHEEL_ACTION)
            if old1 then SetBinding(old1) end
            if old2 then SetBinding(old2) end
            SetBinding(combo, WHEEL_ACTION)
            SaveBindings(GetCurrentBindingSet())
        end
        self:SetText(WheelKey())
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
    if frame.SetTitle then frame:SetTitle("TranslateForever") end
    if frame.GetPortrait then frame:GetPortrait():SetTexture(ICON) end

    -- Başlığın altı: köprü durumu, ayarlar ve boyut düğmeleri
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
    local options = Button(frame, T("Ayarlar"), 78, function() TF.OpenOptions() end)
    options:SetPoint("RIGHT", smaller, "LEFT", -2, 0)
    AddTip(options, { T("Ayarlar ve çark düzeni"), T("Hazır mesajların simgesini, yazısını ve mesajını düzenleyin."), "Options > AddOns > TranslateForever" })

    local inner = WIDTH - 2 * MARGIN
    local y = -66

    -- Gelen mesaj ve çevirisi
    frame.originalLabel = Label(frame, T("Gelen mesaj"), 15)
    frame.originalLabel:SetPoint("TOPLEFT", MARGIN, y)
    frame.original = TextBox(frame, 58)
    frame.original:SetPoint("TOPLEFT", MARGIN, y - 22)
    frame.original:SetWidth(inner)
    frame.original.text:SetTextColor(0.85, 0.85, 0.85)
    frame.original.text:SetText(T("Sohbette bir mesajın sonundaki [TR] bağlantısına tıklayın."))

    y = y - 90
    Label(frame, T("Çevirisi"), 15):SetPoint("TOPLEFT", MARGIN, y)
    frame.translation = TextBox(frame, 58)
    frame.translation:SetPoint("TOPLEFT", MARGIN, y - 22)
    frame.translation:SetWidth(inner)

    -- Türkçe yaz, İngilizceye çevir
    y = y - 90
    Label(frame, T("Yaz, oyun diline çevir  |cffaaaaaa(/1, /p, /w İsim öneki yazılabilir)|r"), 15):SetPoint("TOPLEFT", MARGIN, y)
    local input = CreateFrame("EditBox", nil, frame, "InputBoxTemplate")
    input:SetAutoFocus(false)
    input:SetSize(inner - 104, 26)
    input:SetPoint("TOPLEFT", MARGIN + 6, y - 22)
    input:SetFont(ChatFontNormal:GetFont(), FONT, "")
    input:SetMaxLetters(255)
    frame.input = input

    frame.output = TextBox(frame, 40)
    frame.output:SetPoint("TOPLEFT", MARGIN, y - 54)
    frame.output:SetWidth(inner)
    frame.output.text:SetTextColor(GREEN[1], GREEN[2], GREEN[3])

    local function Translate()
        local prefix, message = TF.SplitCommand(input:GetText())
        if not message:find("%S") then return end
        input:ClearFocus()                               -- çevirinin geri dönebilmesi için odak bırakılır
        frame.result, frame.prefix, frame.source = nil, prefix, message
        frame.toChat:SetOn(false)
        frame.addReply:SetOn(false)
        frame.output.text:SetText(T("|cffaaaaaaçevriliyor...|r"))
        local how = TF.TranslateOutgoing(message, function(result)
            if result then
                frame.result = result
                frame.output.text:SetText(TF.Escape(result))
                frame.toChat:SetOn(true)
                frame.addReply:SetOn(true)
            else
                frame.output.text:SetText(T("|cffdd6666Çeviri gelmedi. Masaüstü köprüsü açık mı?|r"))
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
    Button(frame, T("Çevir"), 92, Translate):SetPoint("LEFT", input, "RIGHT", 6, 0)

    -- Hazır mesajlar
    y = y - 104
    Label(frame, T("Hazır mesajlar"), 15):SetPoint("TOPLEFT", MARGIN, y - 4)
    frame.toChat = Button(frame, T("Sohbete yaz"), 110, function()
        if frame.result then TF.PutInChat((frame.prefix and frame.prefix .. " " or "") .. frame.result) end
    end)
    frame.toChat:SetPoint("TOPRIGHT", -MARGIN, y)
    frame.toChat:SetOn(false)
    AddTip(frame.toChat, { T("Sohbete yaz"), T("Çeviriyi sohbet kutusuna koyar; Enter ile gönderirsiniz.") })
    frame.addReply = Button(frame, T("Hazır mesaja ekle"), 150, function()
        if frame.result then TF.AddReply(frame.source, frame.result) end
    end)
    frame.addReply:SetPoint("RIGHT", frame.toChat, "LEFT", -4, 0)
    frame.addReply:SetOn(false)
    AddTip(frame.addReply, { T("Hazır mesaja ekle"), T("Bu çeviriyi hazır mesajlara kaydeder (en fazla ") .. TF.MAX_REPLIES .. ")." })

    y = y - 32
    local gap, columns = 4, 4
    local width = (inner - gap * (columns - 1)) / columns
    frame.replyButtons = {}
    for i = 1, TF.MAX_REPLIES do
        local button = Button(frame, "", width, function(_, mouseButton)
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
        button:SetPoint("TOPLEFT", MARGIN + col * (width + gap), y - row * 29)
        AddTip(button, function()
            local reply = TF.GetReplies()[i]
            return {
                reply and reply.label or "", reply and ("|cff66dd66" .. TF.Escape(reply.text) .. "|r") or "",
                T("Tık: sohbetin şu anki kanalına gönder"), T("Shift+tık: sohbet kutusuna yaz"), T("Shift+sağ tık: sil"),
            }
        end)
        frame.replyButtons[i] = button
    end

    -- Çark tuşu
    y = y - 92
    Label(frame, T("Çark tuşu:"), FONT, WHITE):SetPoint("TOPLEFT", MARGIN, y - 5)
    local keyButton = Button(frame, WheelKey(), 160, function(self, mouseButton)
        if mouseButton == "RightButton" then
            local old1, old2 = GetBindingKey(WHEEL_ACTION)
            if old1 then SetBinding(old1) end
            if old2 then SetBinding(old2) end
            SaveBindings(GetCurrentBindingSet())
            self:SetText(WheelKey())
        else
            CaptureWheelKey(self)
        end
    end)
    keyButton:RegisterForClicks("LeftButtonUp", "RightButtonUp")
    keyButton:SetPoint("TOPLEFT", MARGIN + 86, y)
    AddTip(keyButton, {
        T("Hazır mesaj çarkı tuşu"), T("Tık: yeni tuş ata, sonra tuşa basın (Esc: vazgeç)"), T("Sağ tık: atamayı kaldır"),
        T("Oyunda: tuşa basılı tutup fareyi mesaja çekin ve bırakın"), T("ya da tuşa basıp mesaja tıklayın."),
    })
    Button(frame, T("Çarkı aç"), 96, function() TranslateForever_Wheel("down", "click") end):SetPoint("LEFT", keyButton, "RIGHT", 6, 0)

    -- Ayarlar (2 sütun)
    y = y - 34
    frame.checks = {
        Check(frame, T("Her mesajı çevir"), "auto",
            { T("Her mesajı çevir"), T("Kapalı: Enter olduğu gibi gönderir, Shift+Enter çevirip gönderir."), T("Açık: Enter çevirir, Shift+Enter olduğu gibi gönderir.") }),
        Check(frame, T("[TR] bağlantısı"), "marker",
            { T("[TR] bağlantısı"), T("Gelen mesajların sonuna tıklanabilir [TR] ekler.") }),
        Check(frame, T("Tuş gönderimi"), "autosend",
            { T("Tuş gönderimi"), T("Köprü, çeviriyi oyuna Ctrl+V ve Enter yollayarak yazar."), T("Kapalıyken çeviriler panoda ve masaüstü penceresinde kalır.") }),
        Check(frame, T("Sohbet düğmeleri"), "chatBar",
            { T("Sohbet düğmeleri"), T("Sohbet sekmelerinin yanında Çevir, Masaüstü ve Hazır düğmeleri.") }),
    }
    for i, check in ipairs(frame.checks) do
        check:SetPoint("TOPLEFT", MARGIN - 2 + ((i - 1) % 2) * (inner / 2), y - math.floor((i - 1) / 2) * 28)
    end

    Button(frame, T("Bağlantıyı dene"), 150, TF.Test):SetPoint("BOTTOMLEFT", MARGIN, 14)
    Button(frame, T("Masaüstü penceresi"), 170, function() TF.ToggleApp() end):SetPoint("BOTTOMRIGHT", -MARGIN, 14)

    frame:Hide()
end

local function Refresh()
    if not frame then return end
    for _, check in ipairs(frame.checks) do check:SetChecked(TF.GetSetting(check.key) and true or false) end
end

local function SetStatus(alive)
    if not frame then return end
    if alive == nil then
        frame.status:SetText(T("Köprü: henüz denenmedi"))
        frame.status:SetTextColor(GREY[1], GREY[2], GREY[3])
    elseif alive then
        frame.status:SetText(T("Köprü: bağlı"))
        frame.status:SetTextColor(GREEN[1], GREEN[2], GREEN[3])
    else
        frame.status:SetText(T("Köprü: uygulama yanıt vermiyor"))
        frame.status:SetTextColor(RED[1], RED[2], RED[3])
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

TF.On("replies", RefreshReplies)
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

local function StartBarDrag()
    if TF.GetSetting("chatBarLocked") then
        if GetTime() - lastLockNote > 5 then             -- her denemede değil, arada bir hatırlat
            lastLockNote = GetTime()
            TF.Print(T("Düğmeler kilitli. Taşımak için soldaki kilit simgesine tıklayın."))
        end
        return
    end
    chatBar.moving = true
    chatBar:StartMoving()
end

local function StopBarDrag()
    if not chatBar.moving then return end
    chatBar.moving = false
    chatBar:StopMovingOrSizing()

    local dockX, dockY = DockPoint()
    local left, bottom, scale = chatBar:GetLeft(), chatBar:GetBottom(), chatBar:GetEffectiveScale()
    if dockX and type(left) == "number" and type(bottom) == "number" and type(scale) == "number" then
        local dx, dy = left * scale - dockX, bottom * scale - dockY
        local limit = SNAP_DISTANCE * UIParent:GetEffectiveScale()
        if dx * dx + dy * dy <= limit * limit then
            TF.SetSetting("chatBarPos", false)           -- yapıştı: sekmelerle birlikte durur ve boyutlanır
            TF.Print(T("Düğmeler sohbet sekmelerine yapıştı."))
            return
        end
    end
    local point, _, relativePoint, x, y = chatBar:GetPoint(1)
    TF.SetSetting("chatBarPos", { point, relativePoint, x, y })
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
    local saved = TF.GetSetting("chatBarPos")
    if type(saved) == "table" and saved[1] then
        chatBar:SetScale(1)
        chatBar:SetPoint(saved[1], UIParent, saved[2], saved[3], saved[4])
        return
    end
    local tab = RightmostChatTab()
    if tab then
        local tabScale, uiScale = tab:GetEffectiveScale(), UIParent:GetEffectiveScale()
        if type(tabScale) == "number" and type(uiScale) == "number" and uiScale > 0 then
            chatBar:SetScale(tabScale / uiScale)         -- sohbet penceresi küçültülüp büyütülmüşse ona uyar
        end
        chatBar:SetPoint("BOTTOMLEFT", tab, "BOTTOMRIGHT", 2, 0)
    elseif ChatFrame1 then
        chatBar:SetScale(1)
        chatBar:SetPoint("BOTTOMLEFT", ChatFrame1, "TOPLEFT", 150, 2)
    else
        chatBar:SetScale(1)
        chatBar:SetPoint("BOTTOMLEFT", UIParent, "BOTTOMLEFT", 180, 220)
    end
end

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
            TF.SetSetting("chatBarPos", false)           -- sohbet sekmelerinin yanına geri döner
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
        chatBar:Show()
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
-- Minimap düğmesi: sol tık pencere, sağ tık masaüstü penceresi, sürükleyerek taşınır
--------------------------------------------------------------------------------------------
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

    local function Place()
        local angle = math.rad(TF.GetSetting("minimapAngle") or 215)
        local radius = Minimap:GetWidth() / 2 + 6
        button:ClearAllPoints()
        button:SetPoint("CENTER", Minimap, "CENTER", math.cos(angle) * radius, math.sin(angle) * radius)
    end

    local function FollowCursor()
        local mx, my = Minimap:GetCenter()
        local cx, cy = GetCursorPosition()
        local scale = Minimap:GetEffectiveScale()
        TF.SetSetting("minimapAngle", math.deg(math.atan2(cy / scale - my, cx / scale - mx)))
        Place()
    end

    button:SetScript("OnDragStart", function(self) self:SetScript("OnUpdate", FollowCursor) end)
    button:SetScript("OnDragStop", function(self) self:SetScript("OnUpdate", nil) end)
    button:SetScript("OnClick", function(_, mouseButton)
        if mouseButton == "RightButton" then TF.ToggleApp() else TF.ToggleWindow() end
    end)
    button:SetScript("OnEnter", function(self)
        ShowTip(self, { "TranslateForever", T("Sol tık: pencere"), T("Sağ tık: masaüstü penceresi"), T("Sürükle: düğmeyi taşı") })
    end)
    button:SetScript("OnLeave", HideTip)
    Place()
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
