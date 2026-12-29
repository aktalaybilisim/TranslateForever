-- The chat buttons in the game's Edit Mode, through LibEditMode in libs\LibEditMode (its own licence): a box with the
-- addon's name, a place and a size for each Edit Mode layout, the magnets of Snap.lua, when to show, and a button to
-- the settings. Dropped next to the chat tabs, or put back with Reset Position, they stick to the tabs again. Without
-- Edit Mode, or if the library fails, the buttons behave as before (UI.lua asks here and gets nothing). Plain frames:
-- nothing here is protected in a fight.
local _, ns = ...
local TF = _G.TranslateForever

-- The game's own font draws the box's dialog; it has no ş, ğ and ı and would show empty squares.
local LETTERS = { ["ş"] = "s", ["Ş"] = "S", ["ğ"] = "g", ["Ğ"] = "G", ["ı"] = "i", ["İ"] = "I" }
local function T(text) return (TF.T(text):gsub("[\196\197][\128-\191]", LETTERS)) end

local lem                                            -- the library, once the box is in Edit Mode
local bar                                            -- TranslateForeverChatBar (UI.lua)
local tried, loggedIn, editing, fighting, dragged, waiting = false, false, false, false, false, false

-- The library's Reset Position moves the box here first; the buttons then go back to the chat tabs.
local reset = { point = "BOTTOMLEFT", x = 180, y = 220 }
local WHEN = { { "always", "Her zaman" }, { "peace", "Savaş dışında" }, { "group", "Grupta ya da baskında" },
    { "instance", "Zindan ve baskınlarda" } }

---------------------------------------------------------------------------------------------
-- What each layout keeps: chatBarLayouts[layout] = { place = false (chat tabs) | { point, point, x, y } in UIParent's
-- units, size = percent }. A layout that has no place of its own uses the one saved before (chatBarPos).
local function Layouts()
    local all = TF.GetSetting("chatBarLayouts")
    return type(all) == "table" and all or {}
end

local function Layout()
    if not (lem and lem.GetActiveLayoutName) then return nil end
    local ok, name = pcall(lem.GetActiveLayoutName, lem)
    return ok and type(name) == "string" and name or nil
end

function TF.ChatBarSaved(key)
    local own = Layouts()[Layout() or ""]
    if not own then return nil end                   -- one nil, not nothing: tonumber() takes it
    return own[key]
end

-- false: there is no Edit Mode layout to keep it in.
function TF.SaveChatBar(key, value)
    local layout = Layout()
    if not layout then return false end
    local all = Layouts()
    all[layout] = all[layout] or {}
    all[layout][key] = value
    TF.SetSetting("chatBarLayouts", all)
    return true
end

function TF.ChatBarSize()
    return math.max(50, math.min(150, tonumber(TF.ChatBarSaved("size")) or 100)) / 100
end

-- "When to show"; Edit Mode always shows them, and so does a client without the box.
function TF.ChatBarWanted()
    if editing or not lem then return true end
    local when = TF.GetSetting("chatBarWhen")
    if when == "peace" then return not fighting end
    if when == "group" then return IsInGroup() and true or false end
    if when == "instance" then
        local ok, inside, kind = pcall(IsInInstance)
        return ok and inside == true and (kind == "party" or kind == "raid")
    end
    return true
end

local function UpdateShown()
    if bar and TF.GetSetting("chatBar") then bar:SetShown(TF.ChatBarWanted()) end
end

---------------------------------------------------------------------------------------------
-- Edit Mode
-- The box was moved. Dragged to the chat tabs the buttons stick to them again; typed or nudged numbers are taken as
-- they are, or a nudge near the tabs would never move them.
local function Moved(frame, _, point, x, y)
    if dragged and TF.ChatBarNearTabs() then
        TF.SaveChatBarPlace(false)
        TF.Print(TF.T("Düğmeler sohbet sekmelerine yapıştı."))    -- the chat's font has every letter
    else
        local scale = frame:GetScale() or 1
        TF.SaveChatBarPlace({ point, point, x * scale, y * scale })
    end
end

-- The dialog reads the box again: not while the mouse is down, or the slider is built anew under the player's hand.
local function RefreshDialog()
    if waiting then return end
    waiting = true
    local function try()
        if IsMouseButtonDown and IsMouseButtonDown("LeftButton") then return C_Timer.After(0.1, try) end
        waiting = false
        pcall(lem.RefreshFrameSettings, lem, bar)
    end
    C_Timer.After(0, try)
end

local function Percent(value)
    value = math.floor((tonumber(value) or 0) + 0.5)
    return TF.GetSetting("uiLanguage") == "tr" and "%" .. value or value .. "%"
end

local function Tenths(value) return math.floor((tonumber(value) or 0) * 10 + 0.5) / 10 end

local function CopyLayout(name, source)
    local all = Layouts()
    local from = all[source or Layout() or ""]
    if type(name) ~= "string" or all[name] or not from then return end   -- the library can name an old layout here
    all[name] = { place = from.place, size = from.size }
    TF.SetSetting("chatBarLayouts", all)
end

local function AddBox(lib)
    lib:AddFrame(bar, Moved, reset, "TranslateForever")
    ns.Snap.attach(lib, bar)
    -- Around the magnets' drag: nothing places the buttons while they are on the mouse, and Moved knows a drag.
    local box = lib.frameSelections[bar]
    local start, stop = box:GetScript("OnDragStart"), box:GetScript("OnDragStop")
    box:SetScript("OnDragStart", function(...)
        bar.moving = not InCombatLockdown()
        start(...)
    end)
    box:SetScript("OnDragStop", function(...)
        bar.moving, dragged = false, true
        stop(...)
        dragged = false
        RefreshDialog()                                   -- stuck to the tabs: its X and Y are others now
    end)
    box:HookScript("OnEvent", function() bar.moving = false end)    -- a fight starts: the library ends the drag
    box:HookScript("OnHide", function() bar.moving = false end)     -- Edit Mode closed in the middle of a drag

    local values = {}
    for i, when in ipairs(WHEN) do values[i] = { value = when[1], text = T(when[2]) } end
    lib:AddFrameSettings(bar, {
        {
            kind = lib.SettingType.Dropdown, name = T("Ne zaman görünsün"), default = "always", values = values,
            desc = T("Düzenleme Modu'nda düğmeler her zaman görünür."),
            get = function() return TF.GetSetting("chatBarWhen") or "always" end,
            set = function(_, value) TF.SetSetting("chatBarWhen", value) end,
        },
        {
            kind = lib.SettingType.Slider, name = T("Boyut"), default = 100, minValue = 50, maxValue = 150, valueStep = 5,
            formatter = Percent,
            get = function() return math.floor(TF.ChatBarSize() * 100 + 0.5) end,
            set = function(_, value)
                TF.SaveChatBar("size", tonumber(value) or 100)
                RefreshDialog()
            end,
        },
    })
    lib:AddFrameSettingsButtons(bar, { { text = T("TranslateForever ayarlarını aç"), click = TF.Safe(TF.ShowSettings) } })

    lib:RegisterCallback("enter", function() editing = true UpdateShown() end)
    lib:RegisterCallback("exit", function() editing, bar.moving = false, false UpdateShown() end)
    lib:RegisterCallback("layout", function() TF.PlaceChatBar() end)
    lib:RegisterCallback("create", function(name, _, source) CopyLayout(name, source) end)
    lib:RegisterCallback("rename", function(old, new)
        local all = Layouts()
        all[new], all[old] = all[old], nil
        TF.SetSetting("chatBarLayouts", all)
    end)
    lib:RegisterCallback("delete", function(name)
        local all = Layouts()
        all[name] = nil
        TF.SetSetting("chatBarLayouts", all)
    end)
    -- The library looks at the number of the layout in use only: a new one may take the number of the last one.
    EventRegistry:RegisterFrameEventAndCallback("EDIT_MODE_LAYOUTS_UPDATED",
        function() C_Timer.After(0, TF.PlaceChatBar) end, bar)

    local internal = lib.internal
    -- Reset Position: back to the chat tabs, as at first.
    hooksecurefunc(internal.dialog, "ResetPosition", function(dialog)
        if dialog.selection and dialog.selection.parent == bar and not InCombatLockdown() then
            TF.SaveChatBarPlace(false)
            RefreshDialog()
        end
    end)
    -- A number typed in its X or Y box in a fight moves the buttons but is not saved: back to their place.
    hooksecurefunc(internal, "MoveParentToPoint", function(_, selection)
        if selection.parent == bar and InCombatLockdown() then TF.PlaceChatBar() end
    end)
    -- Its X and Y boxes show raw numbers (-3.0517578125e-05).
    if internal.dialog.Coords then
        hooksecurefunc(internal.dialog.Coords, "Update", function(coords)
            for _, field in ipairs({ coords.XEditBox, coords.YEditBox }) do
                field.value = Tenths(field.value)
                field:SetText(field.value)
            end
        end)
    end
end

-- The box is made at login, or later when the buttons are turned on for the first time.
local function Attach()
    local lib = ns.LibEditMode
    if tried or not _G.TranslateForeverChatBar then return end
    tried, bar = true, _G.TranslateForeverChatBar
    if not (lib and lib.AddFrame and lib.SettingType and EditModeManagerFrame and ns.Snap) then return end
    -- A failure is kept and shown like the addon's other errors, and the buttons behave as before.
    if not TF.Safe(function() AddBox(lib) return true end)() then return end
    lem = lib
    TF.PlaceChatBar()                                 -- the layout in use has its own place and size
    UpdateShown()
end

local events = CreateFrame("Frame")
events:SetScript("OnEvent", TF.Safe(function(_, event)
    if event == "PLAYER_REGEN_DISABLED" then
        fighting = true
    elseif event == "PLAYER_REGEN_ENABLED" then
        fighting = false
    else
        fighting = InCombatLockdown() and true or false
    end
    if event == "PLAYER_LOGIN" then
        loggedIn = true
        Attach()
    end
    UpdateShown()
end))
for _, event in ipairs({ "PLAYER_LOGIN", "PLAYER_REGEN_DISABLED", "PLAYER_REGEN_ENABLED", "GROUP_ROSTER_UPDATE",
                         "PLAYER_ENTERING_WORLD", "ZONE_CHANGED_NEW_AREA" }) do
    pcall(events.RegisterEvent, events, event)
end
TF.On("settings", function()
    if loggedIn then Attach() end
end)
