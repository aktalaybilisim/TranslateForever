-- TranslateForever görev çevirisi: görev penceresine (NPC ile konuşurken) ve görev günlüğüne kendi dilimin
-- etiketiyle ([TR], [DE]...) küçük bir düğme koyar. Tıklayınca görevin başlığı, metni ve hedefi masaüstü
-- köprüsüne gönderilir; çeviri görev penceresinin yanındaki panelde gösterilir.
--
-- Oyunlar arasındaki farklar:
--   Görev penceresi (QuestFrame): üç oyunda da var; açık sayfa QUEST_DETAIL / QUEST_PROGRESS /
--     QUEST_COMPLETE / QUEST_GREETING olaylarından bilinir, metinler oyunun Get...Text işlevlerinden alınır.
--   Görev günlüğü: Classic Era'da QuestLogFrame; WoW Forever ve Retail'de dünya haritasındaki
--     QuestMapFrame.DetailsFrame.

local TF = _G.TranslateForever
local T = TF.T
local ui = TF.ui

local PANEL_WIDTH, PANEL_HEIGHT = 340, 420
local TEXT_SIZE = 14
local BLUE = { 0.37, 0.71, 0.84 }
local GOLD, WHITE, GREY = { 1, 0.82, 0 }, { 1, 1, 1 }, { 0.7, 0.7, 0.7 }
local CACHE_LIMIT = 60

local page = "detail"            -- görev penceresinde açık sayfa
local panel                      -- çeviri paneli
local cache, cacheOrder = {}, {} -- "dil|metin" -> çeviri (bu oturum boyunca)
local buttons = {}

local function Call(fn, ...)
    if type(fn) ~= "function" then return nil end
    local ok, a, b = pcall(fn, ...)
    if ok then return a, b end
    return nil
end

local function Plain(s)
    if type(s) ~= "string" then return "" end
    s = s:gsub("|c%x%x%x%x%x%x%x%x", ""):gsub("|r", ""):gsub("|H.-|h(.-)|h", "%1"):gsub("|T.-|t", "")
    s = s:gsub("|n", "\n"):gsub("\r", "")
    return (s:gsub("^%s+", ""):gsub("%s+$", ""))
end

-- Başlık ve paragrafları tek metinde birleştirir (boş olanları atlar).
local function Join(...)
    local out = {}
    for i = 1, select("#", ...) do
        local part = Plain((select(i, ...)))
        if part ~= "" then out[#out + 1] = part end
    end
    return table.concat(out, "\n\n")
end

local function Shown(frame)
    return frame and frame.IsShown and frame:IsShown()
end

--------------------------------------------------------------------------------------------
-- Metinler
--------------------------------------------------------------------------------------------
local function DialogText()
    local title = Call(GetTitleText)
    if page == "progress" then return Join(title, Call(GetProgressText)) end
    if page == "complete" then return Join(title, Call(GetRewardText)) end
    if page == "greeting" then return Join(Call(GetGreetingText)) end
    local objective = Plain(Call(GetObjectiveText))
    return Join(title, Call(GetQuestText), objective ~= "" and (T("Görev hedefi:") .. " " .. objective) or "")
end

local function LogText()
    local title
    if C_QuestLog and C_QuestLog.GetSelectedQuest then
        local id = Call(C_QuestLog.GetSelectedQuest)
        if id and id ~= 0 and C_QuestLog.GetTitleForQuestID then title = Call(C_QuestLog.GetTitleForQuestID, id) end
    end
    if not title and GetQuestLogSelection and GetQuestLogTitle then
        local index = Call(GetQuestLogSelection)
        if index and index > 0 then title = Call(GetQuestLogTitle, index) end
    end
    local description, objective = Call(GetQuestLogQuestText)
    objective = Plain(objective)
    return Join(title, description, objective ~= "" and (T("Görev hedefi:") .. " " .. objective) or "")
end

--------------------------------------------------------------------------------------------
-- Panel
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

-- Paneli görev penceresinin yanına yerleştirir. side "left": dünya haritasındaki görev ayrıntısında
-- panel haritanın üstüne, ayrıntının soluna açılır; diğerlerinde pencerenin sağına.
local function Place(anchor, side)
    panel:ClearAllPoints()
    if side == "left" then
        panel:SetPoint("TOPRIGHT", anchor, "TOPLEFT", -4, 0)
    else
        panel:SetPoint("TOPLEFT", anchor, "TOPRIGHT", 2, 0)
    end
end

local function SetBody(text, color, hint)
    panel.text:SetText(text)
    local c = color or WHITE
    panel.text:SetTextColor(c[1], c[2], c[3])
    local height = tonumber(panel.text:GetStringHeight()) or 0
    panel.scroll:GetScrollChild():SetHeight(math.max(10, height))
    panel.scroll:SetVerticalScroll(0)
    local overflow = height > (tonumber(panel.scroll:GetHeight()) or PANEL_HEIGHT) - 4
    panel.hint:SetText(hint or (overflow and T("Fare tekerleğiyle kaydırın.") or ""))
end

local function Remember(key, value)
    if not cache[key] then
        cacheOrder[#cacheOrder + 1] = key
        if #cacheOrder > CACHE_LIMIT then cache[table.remove(cacheOrder, 1)] = nil end
    end
    cache[key] = value
end

--------------------------------------------------------------------------------------------
-- Çeviri
--------------------------------------------------------------------------------------------
local function Translate(anchor, side, text)
    if not panel then BuildPanel() end
    Place(anchor, side)
    panel.source = anchor
    panel.title:SetText(T("Görev çevirisi") .. "  |cff5fb4d6[" .. TF.MyTag() .. "]|r")
    panel:Show()
    if text == "" then
        SetBody(T("Çevrilecek görev metni bulunamadı. Görev penceresini ya da günlükte bir görevi açın."), GREY)
        return
    end
    local key = TF.MyTag() .. "|" .. text
    if cache[key] then
        SetBody(cache[key])
        return
    end
    SetBody(T("Çevriliyor..."), GREY, T("Masaüstü programı çeviriyor; birkaç saniye sürebilir."))
    panel.waiting = key
    local ok, reason, code = TF.Request("quest", T("[görev]"), text, function(result, why)
        if panel.waiting ~= key then return end          -- bu arada başka bir görev açıldı
        panel.waiting = nil
        if result and result ~= "" then
            result = TF.Escape(result):gsub("%s*<br>%s*", "\n")
            Remember(key, result)
            SetBody(result)
        elseif why == "nobridge" then
            SetBody(T("Masaüstü programı yanıt vermedi. Görev çevirisi için bilgisayarda TranslateForever.exe (1.6.5 ya da daha yeni) çalışıyor olmalı ve penceresi oyunun sol üst köşesini örtmemeli."), GREY)
        else
            SetBody(T("Çeviri gelmedi. Yeniden denemek için görev penceresindeki dil düğmesine tıklayın."), GREY)
        end
    end)
    if not ok then
        panel.waiting = nil
        if code == "down" then
            SetBody(T("Masaüstü programı az önce yanıt vermedi; biraz sonra yeniden deneyin. Görev çevirisi için TranslateForever.exe çalışıyor olmalı."), GREY)
        else
            SetBody(T("Şu an çevrilemiyor: ") .. tostring(reason) .. ".", GREY)
        end
    end
end

-- /tf görev: açık olan görev penceresini ya da günlükte seçili görevi çevirir.
function TF.TranslateQuest()
    if Shown(QuestFrame) then
        Translate(QuestFrame, "right", DialogText())
    elseif QuestMapFrame and Shown(QuestMapFrame.DetailsFrame) then
        Translate(QuestMapFrame.DetailsFrame, "left", LogText())
    elseif Shown(QuestLogFrame) then
        Translate(QuestLogFrame, "right", LogText())
    else
        TF.Print(T("Açık bir görev yok: önce bir NPC'nin görev penceresini ya da görev günlüğünü açın."))
    end
end

--------------------------------------------------------------------------------------------
-- Düğmeler
--------------------------------------------------------------------------------------------
local function TagButton(parent, getText, side)
    local button = CreateFrame("Button", nil, parent)
    button:SetSize(40, 20)
    button:SetFrameLevel((tonumber(parent.GetFrameLevel and parent:GetFrameLevel()) or 1) + 10)
    button.label = ui.Label(button, "[TR]", 14, BLUE)
    button.label:SetPoint("CENTER", 0, 0)
    button:SetScript("OnShow", function(self) self.label:SetText("[" .. TF.MyTag() .. "]") end)
    button:SetScript("OnEnter", function(self) self.label:SetTextColor(1, 1, 1) end)
    button:SetScript("OnLeave", function(self) self.label:SetTextColor(BLUE[1], BLUE[2], BLUE[3]) end)
    button:SetScript("OnClick", TF.Safe(function() Translate(parent, side, getText()) end))
    ui.AddTip(button, function()
        return { T("Görevi çevir"), T("Görevin metnini masaüstü programıyla kendi dilinize çevirir."),
                 T("Çeviri görev penceresinin yanında açılır.") }
    end)
    buttons[#buttons + 1] = button
    return button
end

-- Kaynak pencere kapanınca ya da başka bir göreve geçilince panel kapanır.
local function FollowSource(frame)
    if frame and frame.HookScript then
        frame:HookScript("OnHide", function()
            if panel and panel.source == frame then
                panel.waiting = nil
                panel:Hide()
            end
        end)
    end
end

local attached = {}
local function Attach()
    if QuestFrame and not attached.dialog then
        attached.dialog = true
        local button = TagButton(QuestFrame, DialogText, "right")
        local close = QuestFrame.CloseButton or _G.QuestFrameCloseButton
        if close then
            button:SetPoint("RIGHT", close, "LEFT", -2, 0)
        else
            button:SetPoint("TOPRIGHT", QuestFrame, "TOPRIGHT", -40, -8)
        end
        FollowSource(QuestFrame)
    end
    if QuestMapFrame and QuestMapFrame.DetailsFrame and not attached.map then
        attached.map = true
        local details = QuestMapFrame.DetailsFrame
        local button = TagButton(details, LogText, "left")
        if details.BackFrame then
            button:SetPoint("RIGHT", details.BackFrame, "RIGHT", -10, 4)
        else
            button:SetPoint("TOPRIGHT", details, "TOPRIGHT", -10, -10)
        end
        FollowSource(details)
    end
    if QuestLogFrame and not attached.log then
        attached.log = true
        local button = TagButton(QuestLogFrame, LogText, "right")
        local close = QuestLogFrame.CloseButton or _G.QuestLogFrameCloseButton
        if close then
            button:SetPoint("RIGHT", close, "LEFT", -2, 0)
        else
            button:SetPoint("TOPRIGHT", QuestLogFrame, "TOPRIGHT", -40, -8)
        end
        FollowSource(QuestLogFrame)
    end
end

-- Günlükte başka bir görev seçilince eski çeviri kapanır.
local function HookSelection()
    local function Closer()
        if panel and panel:IsShown() and panel.source ~= QuestFrame then
            panel.waiting = nil
            panel:Hide()
        end
    end
    for _, name in ipairs({ "QuestLog_SetSelection", "QuestMapFrame_ShowQuestDetails" }) do
        if type(_G[name]) == "function" and not attached[name] then
            attached[name] = true
            hooksecurefunc(name, Closer)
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
        if panel and panel.source == QuestFrame then     -- yeni sayfa: eski çeviri kapanır
            panel.waiting = nil
            panel:Hide()
        end
        for _, button in ipairs(buttons) do button.label:SetText("[" .. TF.MyTag() .. "]") end
    elseif event == "QUEST_FINISHED" then
        if panel and panel.source == QuestFrame then panel:Hide() end
    else                                                 -- giriş ya da harita gibi sonradan yüklenen arayüz
        Attach()
        HookSelection()
    end
end))

TF.QuestPanel = function() return panel end              -- testler için
TF.QuestButtons = buttons
