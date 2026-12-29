"""Eklentiyi sahte bir WoW API'siyle gerçek Lua 5.1'de çalıştırır ve ürettiği pikselleri
masaüstü çözücüsüyle okur.  Gereken: pip install lupa.   Çalıştırma: python tests/test_addon.py
"""
import math
import os
import random
import re
import sys

from lupa import lua51

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def _toc_files():
    """TOC'taki yükleme sırası (Bindings.xml oyun tarafından ayrıca yüklenir)."""
    with open(os.path.join(ROOT, "addon", "TranslateForever", "TranslateForever.toc"), encoding="utf-8") as f:
        return tuple(line.strip() for line in f if line.strip().endswith(".lua") and not line.startswith("#"))


ADDON_FILES = _toc_files()
sys.path.insert(0, os.path.join(ROOT, "app"))
import bridge  # noqa: E402

WOW_STUBS = r"""
bit = {}
local function norm(x) return x % 4294967296 end
local function bitop(a, b, f)
    local r, p = 0, 1
    a, b = norm(a), norm(b)
    for _ = 1, 32 do
        local x, y = a % 2, b % 2
        if f(x, y) then r = r + p end
        a, b, p = (a - x) / 2, (b - y) / 2, p * 2
    end
    return r
end
function bit.band(a, b) return bitop(a, b, function(x, y) return x == 1 and y == 1 end) end
function bit.bxor(a, b) return bitop(a, b, function(x, y) return x ~= y end) end
function bit.lshift(a, n) return norm(a * 2 ^ n) end
function bit.rshift(a, n) return math.floor(norm(a) / 2 ^ n) end

-- Bilinmeyen her yöntem çağrılabilir ve yine sahte bir nesne döndürür.
local Mock
Mock = function(t) return setmetatable(t, { __index = function() return function() return Mock({}) end end }) end

FRAMES, TEXTURES, PRINTS, TIMERS, CHATLINES, FONTSTRINGS = {}, {}, {}, {}, {}, {}
RELOADS = 0
function ReloadUI() RELOADS = RELOADS + 1 end
NOW, COMBAT, FOCUS = 1000, false, nil

function CreateFrame(_, name)
    local f = Mock({ shown = true, scripts = {}, hooks = {}, scale = 1, w = 0, h = 0, text = "", checked = false })
    function f:Show() self.shown = true end
    function f:Hide() self.shown = false end
    function f:IsShown() return self.shown end
    function f:SetShown(v) self.shown = v and true or false end
    function f:GetScript(n) return self.scripts[n] end
    function f:GetScale() return self.scale end
    function f:SetScript(n, fn) self.scripts[n] = fn end
    function f:HookScript(n, fn) self.hooks[n] = fn end
    f.events = {}
    function f:RegisterEvent(e) self.events[e] = true end
    function f:UnregisterEvent(e) self.events[e] = nil end
    function f:UnregisterAllEvents() self.events = {} end
    function f:SetSize(w, h) self.w, self.h = w, h end
    function f:SetScale(s) self.scale = s end
    function f:SetPoint(_, _, _, x, y) if type(x) == "number" then self.cx, self.cy = x, y end end
    function f:GetCenter() return self.cx or 0, self.cy or 0 end
    function f:GetPoint() return "BOTTOMLEFT", nil, "BOTTOMLEFT", self.cx or 0, self.cy or 0 end
    function f:GetLeft() return self.cx or 0 end
    function f:GetBottom() return self.cy or 0 end
    function f:GetRight() return (self.cx or 0) + self.w end
    function f:GetEffectiveScale() return 0.64 * self.scale end
    function f:GetText() return self.text end
    function f:SetText(t) self.text = t end
    function f:SetFocus() FOCUS = self end
    function f:ClearFocus() if FOCUS == self then FOCUS = nil end end
    function f:HasFocus() return FOCUS == self end
    function f:SetChecked(v) self.checked = v end
    function f:GetChecked() return self.checked end
    function f:IsMouseOver() return self.mouseOver == true end
    function f:SetBackdropBorderColor(r, g, b, a) self.border = { r, g, b, a } end
    function f:CreateFontString()
        local fs = Mock({ text = "" })
        function fs:SetText(t) self.text = t end
        function fs:GetText() return self.text end
        function fs:GetStringWidth() return 40 end
        function fs:GetStringHeight() return 14 end
        FONTSTRINGS[#FONTSTRINGS + 1] = fs
        return fs
    end
    function f:CreateTexture()
        local t = Mock({ shown = false, x = 0, y = 0, r = 0, g = 0, b = 0, size = 0, owner = name or "" })
        function t:SetColorTexture(r, g, b) self.r, self.g, self.b = r, g, b end
        function t:SetPoint(_, _, _, x, y) self.x, self.y = x, y end
        function t:SetSize(w) self.size = w end
        function t:Show() self.shown = true end
        function t:Hide() self.shown = false end
        TEXTURES[#TEXTURES + 1] = t
        return t
    end
    if name then _G[name] = f end
    FRAMES[#FRAMES + 1] = f
    return f
end

UIParent = Mock({})
function UIParent:GetEffectiveScale() return 0.64 end
Minimap = Mock({})
function Minimap:GetWidth() return 140 end
function Minimap:GetHeight() return 140 end
function Minimap:GetCenter() return 900, 900 end
function Minimap:GetEffectiveScale() return 1 end
ChatFontNormal = Mock({})
function ChatFontNormal:GetFont() return "Fonts\\ARIALN.TTF", 14, "" end
GameTooltip = Mock({})
function CreateFont() return Mock({}) end
UISpecialFrames = {}
StaticPopupDialogs, POPUPS, YES, NO = {}, {}, "Yes", "No"
function StaticPopup_Show(name, text) POPUPS[#POPUPS + 1] = { name = name, text = text } end
function GetPhysicalScreenSize() return 2560, 1440 end
CURSOR_X, CURSOR_Y = 640, 640
function GetCursorPosition() return CURSOR_X, CURSOR_Y end
function UnitGUID() return "Player-1-ME" end
function GetTime() return NOW end
function InCombatLockdown() return COMBAT end
function GetCurrentKeyBoardFocus() return FOCUS end
function strlenutf8(s) local _, n = s:gsub("[^\128-\191]", "") return n end
SHIFT, IN_GROUP, IN_RAID, IN_GUILD, SENT, BINDINGS = false, false, false, false, {}, {}
function IsShiftKeyDown() return SHIFT end
function IsControlKeyDown() return false end
function IsAltKeyDown() return false end
function IsInGroup() return IN_GROUP end
function IsInRaid() return IN_RAID end
function IsInGuild() return IN_GUILD end
function GetChannelName(id) if id == 1 then return 1, "General" end return 0 end
function GetBindingKey(action) return BINDINGS[action] end
function SetBinding(key, action) if action then BINDINGS[action] = key else for a, k in pairs(BINDINGS) do if k == key then BINDINGS[a] = nil end end end end
function SaveBindings() end
function GetCurrentBindingSet() return 1 end
C_ChatInfo = { SendChatMessage = function(text, chatType, _, target) SENT[#SENT + 1] = { text = text, chatType = chatType, target = target } end }
function FCFDock_SelectWindow() end
Settings = {}
function Settings.RegisterCanvasLayoutCategory(frame, name) return { name = name, GetID = function() return 7 end } end
function Settings.RegisterAddOnCategory(category) REGISTERED_CATEGORY = category.name end
function Settings.OpenToCategory(id) OPENED_CATEGORY = id end
function hooksecurefunc(owner, name, hook)
    if type(owner) ~= "table" then owner, name, hook = _G, owner, name end
    local original = owner[name]
    owner[name] = function(...) original(...) hook(...) end
end
DEFAULT_CHAT_FRAME = { AddMessage = function(_, msg) PRINTS[#PRINTS + 1] = msg end }
CHAT_FRAME = { AddMessage = function(_, msg) CHATLINES[#CHATLINES + 1] = msg end }
C_Timer = { After = function(_, fn) TIMERS[#TIMERS + 1] = fn end }
SlashCmdList = {}
EventRegistry = { callbacks = {} }
function EventRegistry:RegisterCallback(event, fn, owner) self.callbacks[event] = function(...) return fn(owner, ...) end end
LinkUtil = { handlers = {} }
function LinkUtil.IsLinkHandlerRegistered(t) return LinkUtil.handlers[t] ~= nil end
function LinkUtil.RegisterLinkHandler(t, fn) LinkUtil.handlers[t] = fn end
ChatFrameUtil = { filters = {} }
function ChatFrameUtil.AddMessageEventFilter(event, fn) ChatFrameUtil.filters[event] = fn end
function ChatFrameUtil.ActivateChat(box) box.active = true; FOCUS = box end
function ChatFrameUtil.GetActiveWindow() return ACTIVE end      -- açık sohbet yazma kutusu (yoksa nil)
function ChatFrameUtil.DeactivateChat(box) box.active = false; ACTIVE = nil; DEACTIVATED = box end

-- Olayı, onu kaydetmiş (RegisterEvent) çerçevelere iletir.
function FireEvent(event, ...)
    for _, f in ipairs(FRAMES) do
        if f.events[event] and f.scripts.OnEvent then f.scripts.OnEvent(f, event, ...) end
    end
end

function RunTimers()
    local pending = TIMERS
    TIMERS = {}
    for _, fn in ipairs(pending) do fn() end
end

function NewEditBox(chatType, tellTarget)
    local box = Mock({ text = "", chatType = chatType, tellTarget = tellTarget, active = false, hooks = {} })
    function box:GetText() return self.text end
    function box:SetText(t) self.text = t end
    function box:GetChatType() return self.chatType end
    function box:SetChatType(t) self.chatType = t end
    function box:GetTellTarget() return self.tellTarget end
    function box:SetTellTarget(t) self.tellTarget = t end
    function box:GetAttribute(name) return rawget(self, name) end
    function box:HookScript(n, fn) self.hooks[n] = fn end
    return box
end
function ChatFrameUtil.ChooseBoxForSend()
    SENDBOX = SENDBOX or NewEditBox("SAY")
    return SENDBOX
end
function ChatFrameUtil.OpenChat(text)
    OPENED = NewEditBox("SAY")
    OPENED.text, OPENED.active = text, true
    return OPENED
end

-- Kullanıcının kutuya yazması / uygulamanın yapıştırması: metin değişir, kanca çalışır.
function TypeInto(box, text)
    box.text = text
    if box.hooks.OnTextChanged then box.hooks.OnTextChanged(box, true) end
    return box.text
end
function PreSend(box) EventRegistry.callbacks["ChatFrame.OnEditBoxPreSendText"](box) end
function FocusLost(box) EventRegistry.callbacks["ChatFrame.OnEditBoxFocusLost"](box) end
function Filter(event, msg, author, lineID, guid)
    return ChatFrameUtil.filters[event]({}, event, msg, author, "", "2. Trade - City", "", "", 0, 2, "Trade", 0, lineID, guid)
end
KNOWN_LANGUAGES = { { "Orcish", 1 }, { "Taurahe", 3 } }      -- karakterin bildiği diller (Tauren)
function GetNumLanguages() return #KNOWN_LANGUAGES end
function GetLanguageByIndex(i) return KNOWN_LANGUAGES[i][1], KNOWN_LANGUAGES[i][2] end
function FilterLanguage(event, msg, author, lineID, language, languageID)
    return ChatFrameUtil.filters[event]({}, event, msg, author, language, "", "", "", 0, 0, "", languageID,
        lineID, "Player-1-OTHER")
end
function Click(lineID) LinkUtil.handlers.tforever("tforever:" .. lineID, "[TR]", nil, { frame = CHAT_FRAME }) end
function ReceiverType(text)
    local r = TranslateForeverReceiver
    r.text = text
    r.scripts.OnTextChanged(r, true)
    return r.text
end
function ReceiverPaste(text)                      -- uygulamanın Ctrl+V ve Enter'ı
    local r = TranslateForeverReceiver
    r.text = text
    r.scripts.OnTextChanged(r, true)
    r.scripts.OnEnterPressed(r)
end
function ReceiverFocused() return FOCUS == TranslateForeverReceiver end
"""


# Oyunun Düzenleme Modu: LibEditMode (libs/LibEditMode, gerçeği yüklenir) bunları okur. EditModeManagerFrame
# gösterilince mod açılır. LAYOUTS: etkin düzenin sırası (1 = hazır "Modern") ve oyuncunun düzenleri.
EDIT_MODE_STUBS = r"""
Enum = { EditModeSettingDisplayType = { Dropdown = 0, Checkbox = 1, Slider = 2 } }
EDIT_MODE_MODERN_SYSTEM_MAP = {}
HEADER_COLON, RESET_TO_DEFAULT, HUD_EDIT_MODE_RESET_POSITION = ":", "Reset To Default", "Reset Position"
function Mixin(t, ...)
    for _, m in ipairs({ ... }) do for k, v in pairs(m) do t[k] = v end end
    return t
end
function CopyTable(t)
    local c = {}
    for k, v in pairs(t) do c[k] = type(v) == "table" and CopyTable(v) or v end
    return c
end
function securecallfunction(fn, ...) return fn(...) end
function table.wipe(t) for k in pairs(t) do t[k] = nil end return t end
function GenerateClosure(fn, a) return function(...) return fn(a, ...) end end
function CreateUnsecuredObjectPool(create)
    local pool = { free = {}, active = {}, create = create }
    function pool:Acquire()                 -- kütüphane bu yöntemi başka havuzlarda da kullanır
        local o = table.remove(self.free)
        local new = o == nil
        if new then o = self.create(self) end
        self.active[#self.active + 1] = o
        return o, new
    end
    function pool:ReleaseAll()
        for _, o in ipairs(self.active) do self.free[#self.free + 1] = o end
        self.active = {}
    end
    return pool
end
LAYOUTS = { active = 1, names = {} }
C_EditMode = { GetLayouts = function()
    local list = {}
    for i, n in ipairs(LAYOUTS.names) do list[i] = { layoutName = n } end
    return { activeLayout = LAYOUTS.active, layouts = list }
end }
-- Bir olayı birden çok dinleyen (kütüphane ve eklenti) sırayla alır.
local lists = {}
function EventRegistry:RegisterCallback(event, fn, owner)
    lists[event] = lists[event] or {}
    table.insert(lists[event], function(...) return fn(owner, ...) end)
    self.callbacks[event] = function(...) for _, f in ipairs(lists[event]) do f(...) end end
end
EventRegistry.RegisterFrameEventAndCallback = EventRegistry.RegisterCallback
function EventRegistry:TriggerEvent(event, ...) if self.callbacks[event] then self.callbacks[event](...) end end

function UIParent:GetSize() return 1920, 1080 end
local create = CreateFrame
function CreateFrame(kind, name, parent, template)
    local f = create(kind, name, parent, template)
    -- Oyunda olmayan alan nil'dir; kütüphane bunlara bakar (dialog.selection). Büyük harfliler yöntem sayılır.
    local methods = getmetatable(f).__index
    setmetatable(f, { __index = function(t, k)
        if type(k) == "string" and k:match("^%l") then return nil end
        return methods(t, k)
    end })
    f.parentFrame = parent
    function f:GetParent() return self.parentFrame or UIParent end
    function f:GetTop() return (self.cy or 0) + self.h end
    -- cx, cy: sol alt köşe (çerçevenin ölçüsünde). UIParent'a bir noktasından asılınca hesaplanır; sürüklenen
    -- (StartMoving) çerçevenin köşesini test kendisi yazar.
    function f:SetPoint(point, a, b, c, d)
        local to, x, y = UIParent, a, b
        if type(a) ~= "number" then to, x, y = a, c, d end
        if type(x) ~= "number" or type(y) ~= "number" then return end
        if to ~= UIParent then self.point, self.cx, self.cy = nil, x, y return end    -- sohbet sekmesine asılı
        local fx = point:find("LEFT") and 0 or point:find("RIGHT") and 1 or 0.5
        local fy = point:find("BOTTOM") and 0 or point:find("TOP") and 1 or 0.5
        self.point, self.ox, self.oy = point, x, y
        self.cx = (1920 / self.scale - self.w) * fx + x
        self.cy = (1080 / self.scale - self.h) * fy + y
    end
    function f:GetPoint()
        if self.point then return self.point, nil, self.point, self.ox, self.oy end
        return "BOTTOMLEFT", nil, "BOTTOMLEFT", self.cx or 0, self.cy or 0
    end
    function f:StartMoving() self.point = nil end
    if template == "EditModeSystemSelectionTemplate" then     -- çerçevenin üstündeki Düzenleme Modu kutusu
        f.parent = parent
        function f:HookScript(n, fn)
            local first = self.scripts[n]
            self.scripts[n] = first and function(...) first(...) fn(...) end or fn
        end
        function f:ShowHighlighted() self.isSelected = false; self:Show() end
        function f:ShowSelected() self.isSelected = true; self:Show() end
    end
    return f
end

local shownHooks = { OnShow = {}, OnHide = {} }
EditModeManagerFrame = CreateFrame("Frame")
EditModeManagerFrame.shown = false
function EditModeManagerFrame:HookScript(n, fn) table.insert(shownHooks[n], fn) end
function EditModeManagerFrame:Show() self.shown = true; for _, fn in ipairs(shownHooks.OnShow) do fn(self) end end
function EditModeManagerFrame:Hide() self.shown = false; for _, fn in ipairs(shownHooks.OnHide) do fn(self) end end
function EditModeManagerFrame:IsSnapEnabled() return false end
EditModeSystemSettingsDialog = CreateFrame("Frame")

function UseLayout(active, names)
    LAYOUTS.active, LAYOUTS.names = active, names or LAYOUTS.names
    EventRegistry:TriggerEvent("EDIT_MODE_LAYOUTS_UPDATED", C_EditMode.GetLayouts())
    RunTimers()
end
function SaveLayouts(names)                       -- düzen eklendi, silindi ya da adı değişti
    LAYOUTS.names = names
    EventRegistry:TriggerEvent("EditMode.SavedLayouts")
    RunTimers()
end
"""


def _library_scripts():
    folder = os.path.join(ROOT, "addon", "TranslateForever", "libs", "LibEditMode")
    with open(os.path.join(folder, "embed.xml"), encoding="utf-8") as f:
        return [os.path.join(folder, *name.split("\\")) for name in re.findall(r"<Script file='([^']+)'", f.read())]


def boot(toast=False, translate_all=True, language="tr", strip=False, secrets=False, saved="", before="",
         edit_mode=False):
    """edit_mode: oyunun Düzenleme Modu ve kütüphanesi de yüklenir (testlerin çoğu onsuz, bugünkü davranışla).
    before: eklentiden önce yüklenen başka bir eklentinin Lua'sı (PWui gibi).
    language: "tr" / "en" kayıtlı dil; None ise hiç kaydı olmayan yeni kurulum.
    strip: geniş ekran (2560 piksel); testlerin çoğu dar ekranla çalışır. Kare her iki durumda da sol üstte.
    secrets: gizli değerleri olan istemci (Forever, Retail); SECRET gizli bir değerdir.
    saved: önceki oturumdan kalan kayıt alanları (Lua), örneğin 'bridgeMy = "tr"'."""
    lua = lua51.LuaRuntime(unpack_returned_tuples=True)
    lua.execute(WOW_STUBS)
    if secrets:
        lua.execute("SECRET = {}; function issecretvalue(v) return v == SECRET end")
    if not strip:
        lua.execute("function GetPhysicalScreenSize() return 1000, 1440 end")
    if language:
        lua.execute('TranslateForeverDB = { uiLanguage = "%s", %s }' % (language, saved))
    if edit_mode:
        lua.execute(EDIT_MODE_STUBS)
    if before:
        lua.execute(before)
    load = lua.eval("function(src, name) return assert(loadstring(src, name)) end")
    lua.execute("ADDON_NS = {}")
    ns = lua.globals().ADDON_NS                      # oyundaki gibi bütün dosyalar aynı tabloyu alır
    for name in ADDON_FILES:
        path = os.path.join(ROOT, "addon", "TranslateForever", *name.split("\\"))
        with open(path, encoding="utf-8") as f:
            load(f.read(), "@" + name)("TranslateForever", ns)
        if edit_mode and name.endswith("namespaced.lua"):
            for script in _library_scripts():
                with open(script, encoding="utf-8") as f:
                    load(f.read(), "@" + os.path.basename(script))("TranslateForever", ns)
    g = lua.globals()
    lua.execute("NOTES = {}; TranslateForever.rethrow = true")     # eklenti hataları testte gizlenmesin
    if not toast:
        lua.execute('TranslateForever.On("notify", function(message) NOTES[#NOTES + 1] = message end)')
    for frame in g.FRAMES.values():
        if frame.scripts.OnEvent:
            frame.scripts.OnEvent(frame, "ADDON_LOADED", "TranslateForever")
    for frame in list(g.FRAMES.values()):
        if frame.scripts.OnEvent:
            frame.scripts.OnEvent(frame, "PLAYER_LOGIN")
    if translate_all:                                # testlerin çoğu "her mesajı çevir" açıkken yazıldı
        lua.execute('TranslateForever.SetSetting("auto", true)')
    return lua, g


def screen(g, noise_seed=1):
    """Sahte dokulardan, oyun ekranının sol üst köşesini BGRA olarak üretir."""
    rng = random.Random(noise_seed)
    pixels = bytearray(rng.randrange(256) for _ in range(bridge.WIDTH * bridge.HEIGHT * 4))
    if not g.TranslateForeverBridge.shown:
        return pixels
    for tex in g.TEXTURES.values():
        if not tex.shown or tex.owner != "TranslateForeverBridge":
            continue
        x0, y0, size = int(tex.x), int(-tex.y), int(tex.size)
        color = bytes((int(tex.b) * 255, int(tex.g) * 255, int(tex.r) * 255, 255))
        for y in range(y0, y0 + size):
            start = (y * bridge.WIDTH + x0) * 4
            pixels[start:start + size * 4] = color * size
    return pixels


def advance(g, seconds):
    frame = g.TranslateForeverBridge
    if frame.shown:
        frame.scripts.OnUpdate(frame, seconds)


def drain(g):
    for _ in range(50):
        advance(g, 10)


def lines(table):
    return list(table.values())


def typed(frame, result):
    """Köprünün (her sürümünün) sohbete yazdığı satır "önek çeviri"dir; oyun kanal komutunu ayıklayınca
    kutuda kalan mesajı döndürür. frame: eklentinin giden mesaj karesi."""
    assert frame.kind == bridge.KIND_OUTGOING_AUTO, frame
    line = frame.text.split("\n")[1] + " " + result
    return re.sub(r"^/(?:\d+|w \S+|cw \S+ \S+|[a-z]+) ", "", line)


def sent_for_translation(g, box, text):
    """Oyuncu text'i gönderdi: köprüye giden kare."""
    box.text = text
    g.PreSend(box)
    assert box.text == ""
    return _collect_frames(g)[-1]


def slash(g, text):
    g.SlashCmdList.TRANSLATEFOREVER(text)


# ---- piksel köprüsü ---------------------------------------------------------------------
def test_scale_is_one_physical_pixel():
    _, g = boot()
    slash(g, "kare")
    assert abs(g.TranslateForeverBridge.scale * 0.64 * 1440 / 768 - 1) < 1e-9


def test_ping_and_idle():
    _, g = boot()
    assert bridge.decode(screen(g)) is None, "boşta kare görünmemeli"
    slash(g, "kare")
    assert bridge.decode(screen(g)) == bridge.Frame(bridge.KIND_PING, 1, "ping")
    advance(g, 4.9)
    assert bridge.decode(screen(g)) is not None, "tanılama karesi 5 sn kalmalı"
    advance(g, 0.2)
    assert bridge.decode(screen(g)) is None


def test_queue_shows_frames_in_order():
    _, g = boot()
    for i, text in enumerate(("bir", "iki", "üç")):
        g.Filter("CHAT_MSG_SAY", text, "A", 100 + i, "Player-1-OTHER")
        g.Click(100 + i)
    seen = []
    for _ in range(40):
        frame = bridge.decode(screen(g))
        if frame and (not seen or seen[-1] != frame):
            seen.append(frame)
        advance(g, 0.05)
    assert [f.text.split("\n")[3] for f in seen] == ["bir", "iki", "üç"], seen
    assert [f.seq for f in seen] == [1, 2, 3]
    assert not g.TranslateForeverBridge.shown


def test_long_utf8_message_is_cut_cleanly():
    _, g = boot()
    text = "ş" * 127 + "x"                           # 255 bayt, WoW'un sohbet sınırı
    g.Filter("CHAT_MSG_GUILD", text, "Uzun İsimli Oyuncu", 9, "Player-1-OTHER")
    g.Click(9)
    frame = bridge.decode(screen(g))
    assert frame and frame.text == "1CL\nmy:lang\n[Guild] Uzun İsimli Oyuncu\n" + text, frame
    assert g.TranslateForeverBridge.h <= bridge.HEIGHT
    assert g.TranslateForever.Utf8Cut("ab" + "ş" * 10, 5) == "abş"   # 5. bayt bir 'ş'nin ortası


def test_corruption_is_rejected():
    _, g = boot()
    slash(g, "kare")
    pixels = screen(g)
    col = len(bridge.LOCATOR) + 5                    # bir veri hücresinin rengini boz
    o = ((bridge.CELL // 2) * bridge.WIDTH + col * bridge.CELL + bridge.CELL // 2) * 4
    pixels[o] ^= 0xFF
    assert bridge.decode(pixels) is None
    for seed in range(200):                          # rastgele oyun görüntüsü kare sanılmamalı
        rng = random.Random(seed)
        assert bridge.decode(bytes(rng.randrange(256) for _ in range(bridge.WIDTH * bridge.HEIGHT * 4))) is None


def test_decoder_tolerates_washed_out_colors():
    _, g = boot()
    slash(g, "kare")
    pixels = bytearray(60 + v * 150 // 255 for v in screen(g))   # siyah 60, beyaz 210
    assert bridge.decode(pixels) == bridge.Frame(bridge.KIND_PING, 1, "ping")


# ---- gelen mesajlar ---------------------------------------------------------------------
def test_incoming_click_round_trip():
    _, g = boot()
    discard, msg, author = g.Filter(
        "CHAT_MSG_PARTY", "need |cffa335ee|Hitem:19019::::::::60:::::|h[Thunderfury]|h|r pls ||", "Thrall-Realm", 4242,
        "Player-1-OTHER")[:3]
    assert discard is False and author == "Thrall-Realm"
    assert msg.endswith("|Htforever:0:4242|h[TR]|h|r"), msg

    g.Click(4242)
    frame = bridge.decode(screen(g))
    assert frame == bridge.Frame(bridge.KIND_REQUEST, 1, "1CL\nmy:lang\n[Party] Thrall-Realm\nneed [Thunderfury] pls |"), frame
    assert g.ReceiverFocused(), "çeviri beklenirken alıcı kutusu odakta olmalı"

    g.ReceiverPaste("[[TF:1]][Thunderfury] lazım | lütfen")
    assert lines(g.CHATLINES) == ["|cff5fb4d6[TR]|r |cffffd100Thrall-Realm:|r [Thunderfury] lazım || lütfen"]
    assert not g.ReceiverFocused() and not g.TranslateForeverReceiver.shown, "odak geri verilmeli"

    # kanal mesajında kanal adı etiket olur
    drain(g)
    g.Filter("CHAT_MSG_CHANNEL", "WTS [Arcanite Bar] x5", "Seller", 77, "Player-1-OTHER")
    g.Click(77)
    assert bridge.decode(screen(g)).text == "2CL\nmy:lang\n[2. Trade - City] Seller\nWTS [Arcanite Bar] x5"


def test_translation_is_written_where_chattynator_shows_it():
    # Chattynator bağlantı tıklamalarını görünmeyen (saydam) kendi penceresinden geçirir; oraya yazılan
    # görünmez. Ana sohbet penceresine yazılanı ise kendi pencerelerinde gösterir.
    lua, g = boot()
    lua.execute("""
        HIDDEN = {}
        ChattynatorHyperlinkHandler = { AddMessage = function(_, msg) HIDDEN[#HIDDEN + 1] = msg end }
        CHAT_FRAME = ChattynatorHyperlinkHandler
    """)
    g.Filter("CHAT_MSG_SAY", "the weather is weird today", "Bob", 1, "Player-1-OTHER")
    g.Click(1)
    g.ReceiverPaste("[[TF:1]]bugün hava tuhaf")
    assert lines(g.HIDDEN) == [], "görünmeyen pencereye yazılmamalı"
    assert lines(g.PRINTS)[-1] == "|cff5fb4d6[TR]|r |cffffd100Bob:|r bugün hava tuhaf", lines(g.PRINTS)

    slash(g, "offline")                              # çevrimdışı çeviri de aynı yere yazılır
    g.Filter("CHAT_MSG_SAY", "hola, necesitamos tanque", "Pepe", 9, "Player-1-OTHER")
    g.Click(9)
    assert lines(g.HIDDEN) == []
    assert lines(g.PRINTS)[-1] == "|cff5fb4d6[TR]|r |cffffd100Pepe:|r selam, tank lazım |cff999999(çevrimdışı ES>TR)|r"


# ---- bilinen mesajları anında çevirme ve toplu çeviri --------------------------------------
# Oyunun iki sohbet penceresi: mesaj her pencerede filtreden ayrı geçer, satır oyunun yazdığı gibi kurulur.
# TransformMessages oyundakiyle aynı işi yapar (ScrollingMessageFrame.lua).
CHAT_WINDOWS = r"""
    local function Window()
        local f = { history = {} }
        function f:AddMessage(msg, ...) self.history[#self.history + 1] = { msg, ... } end
        function f:GetNumMessages() return #self.history end
        function f:GetMessageInfo(i) return unpack(self.history[i]) end
        function f:TransformMessages(predicate, transform)
            for i, entry in ipairs(self.history) do
                if predicate(unpack(entry)) then self.history[i] = { transform(unpack(entry)) } end
            end
        end
        return f
    end
    ChatFrame1, ChatFrame2 = Window(), Window()
    function C_ChatInfo.ReplaceIconAndGroupExpressions(text, noIcons, noGroups)
        if not noIcons then text = text:gsub("{star}", "|TInterface\\Icon_1:0|t"):gsub("{skull}", "|TInterface\\Icon_8:0|t") end
        if not noGroups then text = text:gsub("{g1}", "[Bob Ann]") end
        return text
    end
    DEFAULT_CHAT_FRAME = ChatFrame1
    function Say(lineID, author, msg)
        for _, f in ipairs({ ChatFrame1, ChatFrame2 }) do
            local hide, text = Filter("CHAT_MSG_SAY", msg, author, lineID, "Player-1-OTHER")
            text = C_ChatInfo.ReplaceIconAndGroupExpressions(text or msg, NO_ICONS, not GROUPS):gsub("     +", "    ")
            f:AddMessage(("|Hplayer:%s:%d:SAY|h[%s]|h says: "):format(author, lineID, author) .. text, 1, 0.5, 0.25, "extra")
        end
    end
    function Press(f, i)
        local link = f.history[i][1]:match("|H(tforever:[%d:]+)|h")
        LinkUtil.handlers.tforever(link, "[TR]", nil, { frame = f })
    end
"""


def _chat_boot(saved="instant = true, ", memory=None, before="", **options):
    """memory: önceden çevrilmiş mesajlar (küçük harfle) -> çevirisi."""
    entries = "".join('["in:tr:%s"] = "%s", ' % item for item in (memory or {}).items())
    order = "".join('"in:tr:%s", ' % key for key in (memory or {}))
    saved += 'languagesSet = true, bridgeFollows = true, bridgeMy = "tr", offlineMy = "tr", offlineGame = "en", memory = { entries = { %s }, order = { %s } }, ' % (entries, order)
    lua, g = boot(saved=saved, before=CHAT_WINDOWS + before, **options)
    return lua, g


def _shown(window):
    """Penceredeki satırların metni ve etiketi: oyuncu bağlantısı, renkler ve bağlantı adresi atılır."""
    text = [entry[1] for entry in window.history.values()]
    return [re.sub(r"\|c[0-9a-f]{8}|\|r|\|H.*?\|h|\|h", "", line).split(" says: ")[-1] for line in text]


def test_known_messages_show_up_translated():
    lua, g = _chat_boot(memory={"anyone up for a dungeon later": "sonra zindana gelen var mı"})
    g.Say(1, "Bob", "need tank")                                 # sözlük cümlesi
    g.Say(2, "Ann", "Anyone up for a  dungeon later")            # bellekte
    g.Say(3, "Cem", "tank var mı")                               # zaten Türkçe
    g.Say(4, "Dan", "kill the healer first")                     # sözcük sözcük çevrilirdi: kullanılmaz
    g.Say(5, "Eda", "on")                                        # kısa tek sözcük: Fransızca "biz" değil
    g.Say(6, "Fay", "the")                                       # sözlükteki karşılığı boş
    want = ["tank lazım [>TR]", "sonra zindana gelen var mı [>TR]", "tank var mı [TR]", "kill the healer first [TR]",
            "on [TR]", "the [TR]"]
    assert _shown(g.ChatFrame1) == want, _shown(g.ChatFrame1)
    assert _shown(g.ChatFrame2) == want, "her pencerede aynı"
    assert not _collect_frames(g), "masaüstü programına bir şey sorulmaz"

    # Yeşil etiket: özgün metin aynı satırda görünür, yeniden tıklayınca çevirisi. Renk ve ek bilgiler kalır.
    g.Press(g.ChatFrame2, 1)
    for window in (g.ChatFrame1, g.ChatFrame2):
        assert _shown(window) == ["need tank [TR]"] + want[1:], _shown(window)
        assert list(window.history[1].values())[1:] == [1, 0.5, 0.25, "extra"]
    g.Press(g.ChatFrame1, 1)
    assert _shown(g.ChatFrame1) == want and _shown(g.ChatFrame2) == want
    assert not _collect_frames(g) and not g.TranslateForeverReceiver.shown, "tuşlara dokunulmaz"


def test_known_message_toggles_the_message_and_not_the_name():
    lua, g = _chat_boot(memory={"bob": "saç kesimi"})
    g.Say(1, "bob", "bob")
    assert g.ChatFrame1.history[1][1].startswith("|Hplayer:bob:1:SAY|h[bob]|h says: saç kesimi "), g.ChatFrame1.history[1][1]
    g.Press(g.ChatFrame1, 1)
    assert g.ChatFrame1.history[1][1].startswith("|Hplayer:bob:1:SAY|h[bob]|h says: bob "), g.ChatFrame1.history[1][1]
    g.Press(g.ChatFrame1, 1)
    assert g.ChatFrame1.history[1][1].startswith("|Hplayer:bob:1:SAY|h[bob]|h says: saç kesimi ")


def test_instant_translation_is_off_until_turned_on_and_needs_the_tag():
    lua, g = _chat_boot(saved="")
    g.Say(1, "Bob", "need tank")
    assert g.TranslateForeverDB.instant is False and _shown(g.ChatFrame1) == ["need tank [TR]"]
    slash(g, "etiket")
    assert g.TranslateForeverDB.marker is False
    slash(g, "anında")                                           # özgününe etiketle dönülür: etiket de açılır
    assert g.TranslateForeverDB.instant is True and g.TranslateForeverDB.marker is True
    g.Say(2, "Bob", "need tank")
    assert _shown(g.ChatFrame1)[-1] == "tank lazım [>TR]"
    slash(g, "etiket")
    assert g.TranslateForeverDB.instant is False and g.TranslateForeverDB.marker is False
    g.Say(3, "Bob", "need tank")
    assert _shown(g.ChatFrame1)[-1] == "need tank"


def test_instant_translation_keeps_links_and_skips_bad_entries():
    item = "|cff0070dd|Hitem:12360::::::::60|h[Arcanite Bar]|h|r"
    memory = {"wts [arcanite bar] 5g": "satılık [Arcanite Bar] 5g", "wtb [arcanite bar] now": "alınır Arkanit Külçe hemen",
              "the weather is odd": "(çeviri yapılamadı: zaman aşımı)", "100% sure": "%100 | eminim"}
    lua, g = _chat_boot(memory=memory)
    g.Say(1, "Bob", "wts %s 5g" % item)
    g.Say(2, "Bob", "wtb %s now" % item)                         # çeviride bağlantının yeri belli değil
    g.Say(3, "Bob", "the weather is odd")                        # önceki sürümün sakladığı hata yazısı
    g.Say(4, "Bob", "100% sure")
    raw = [entry[1] for entry in g.ChatFrame1.history.values()]
    assert "says: satılık %s 5g " % item in raw[0], raw[0]
    assert "says: wtb %s now " % item in raw[1], "bağlantı kaybolacaksa mesaj özgün kalır: " + raw[1]
    assert "says: the weather is odd " in raw[2], raw[2]
    assert "says: %100 || eminim " in raw[3], "| işareti kaçışlı yazılır: " + raw[3]
    g.Press(g.ChatFrame1, 1)
    assert "says: wts %s 5g " % item in g.ChatFrame1.history[1][1]
    g.Press(g.ChatFrame1, 3)                                     # hata yazısı çeviri sayılmaz: yeniden sorulur
    assert _collect_frames(g)[-1].text.endswith("the weather is odd")
    g.ReceiverPaste("[[TF:1CL:tr>en:c]](çeviri yapılamadı: zaman aşımı)")
    g.Say(6, "Bob", "gemma riba kolt")
    g.Press(g.ChatFrame1, 6)                                     # beşinci satır yukarıdaki hata yazısı
    assert _collect_frames(g)[-1].text.endswith("gemma riba kolt")
    g.ReceiverPaste("[[TF:2CL:tr>en:c]](translation failed: timed out)")
    assert g.TranslateForeverDB.memory.entries["in:tr:gemma riba kolt"] is None, "hata yazısı saklanmaz"
    g.Say(5, "Bob", "the weather is odd")
    assert _shown(g.ChatFrame1)[-1] == "the weather is odd [TR]"


def test_translated_item_name_becomes_the_link_again():
    # Google "[Archmage's Belt]" adını da çevirir: tek ad çevrildiyse yeri ayraçtan bellidir.
    belt = "|cffa335ee|Hitem:16802::::::::60|h[Archmage's Belt]|h|r"
    bar = "|cff0070dd|Hitem:12360::::::::60|h[Arcanite Bar]|h|r"
    lua, g = _chat_boot(saved="")
    g.Say(1, "Bob", "gemma or riba %s - /w me" % belt)
    g.TranslateForever.TranslateRecent()
    drain(g)
    g.ReceiverPaste("[[TF:1CL:tr>en:c]]gemma veya riba [Başbüyücünün Kemeri] - /w me")
    assert g.ChatFrame1.GetNumMessages(g.ChatFrame1) == 1, "yeni satır yazılmaz"
    assert "says: gemma veya riba %s - /w me " % belt in g.ChatFrame1.history[1][1], g.ChatFrame1.history[1][1]
    restore = g.TranslateForever.RestoreLinks
    assert restore("[Arcanite Bar] ile [Kemer]", "%s for %s" % (belt, bar)) == bar + " ile " + belt
    for result, source in (("[Külçe] ile [Kemer]", "%s for %s" % (belt, bar)),          # sıra değişmiş olabilir
                           ("[LFM] tank Kemer", "[LFM] tank " + belt),                   # kalan ayraç bağlantı değil
                           ("[Kemer] [yeni]", "new " + belt), ("Kemer", belt)):
        assert restore(result, source) == result, result


def test_english_trade_message_is_not_taken_for_turkish():
    # "wts" Türkçede de geçer; başka sözcüğü tanınmayan mesaj Türkçe sayılıp atlanmaz.
    lua, g = _chat_boot(saved="")
    g.Say(1, "Bob", "WTS Portal from UC -> ORG/TB, 50s")
    g.Say(2, "Cem", "wts portal")                                # her sözcüğü Türkçede de var: sorulmaz
    g.Say(3, "Cem", "zindana gelen var mı")
    g.TranslateForever.TranslateRecent()
    assert _batch_request(g)[1] == ["WTS Portal from UC -> ORG/TB, 50s"]


def test_instant_translation_with_always_offline():
    lua, g = _chat_boot(saved="instant = true, offlineAlways = true, ")
    g.Say(1, "Bob", "need tank")
    assert _shown(g.ChatFrame1) == ["tank lazım [>TR]"]
    g.Press(g.ChatFrame1, 1)
    assert _shown(g.ChatFrame1) == ["need tank [TR]"]


def test_translated_line_of_an_older_session_has_no_original():
    lua, g = _chat_boot()
    lua.execute(r"""ChatFrame1:AddMessage("|Hplayer:Bob:3:SAY|h[Bob]|h says: tank lazım |cff66dd66|Htforever:999:3|h[>TR]|h|r")""")
    g.Press(g.ChatFrame1, 1)
    assert lines(g.NOTES)[-1] == "Bu mesaj artık bellekte değil." and not _collect_frames(g)


def _batch_request(g):
    """Toplu çeviri isteği: köprünün birleştirdiği metin -> (başlık satırları, mesajlar)."""
    frames = _collect_frames(g)
    text = _assemble(frames)[2]
    head, body = text.split("\n")[:3], text.split("\n")[3:]
    return head, body


def test_recent_messages_are_translated_in_one_request():
    lua, g = _chat_boot(saved="", memory={"see you soon friend": "yakında görüşürüz dostum"})
    item = "|cff0070dd|Hitem:12360::::::::60|h[Arcanite Bar]|h|r"
    g.Say(1, "Bob", "kill the healer first")
    g.Say(2, "Cem", "bu akşam zindana kim gelir arkadaşlar çok sıkıldım burada valla ya")   # Türkçe: sorulmaz
    g.Say(3, "Ann", "see you soon friend")                       # bellekte: sorulmaz
    g.Say(4, "Dan", "selling %s cheap today" % item)
    g.Say(5, "Eve", "gemma riba kolt")                           # program olduğu gibi döndürür: çevrilecek yanı yok
    g.TranslateForever.TranslateRecent()
    assert _shown(g.ChatFrame1)[2] == "yakında görüşürüz dostum [>TR]", "bilinen hemen çevrilir"
    head, body = _batch_request(g)
    assert head == ["1CL", "lines", "[3 mesaj]"], head
    assert body == ["kill the healer first", "selling [Arcanite Bar] cheap today", "gemma riba kolt"], body
    g.TranslateForever.TranslateRecent()                         # yanıt beklenirken yeniden basıldı
    assert not _collect_frames(g)

    g.ReceiverPaste("[[TF:1CL:tr>en:c]]önce şifacıyı öldürün<br>bugün ucuza [Arcanite Bar] satıyorum<br>Gemma riba kolt")
    for window in (g.ChatFrame1, g.ChatFrame2):
        assert _shown(window) == [
            "önce şifacıyı öldürün [>TR]", "bu akşam zindana kim gelir arkadaşlar çok sıkıldım burada valla ya [TR]",
            "yakında görüşürüz dostum [>TR]", "bugün ucuza [Arcanite Bar] satıyorum [>TR]", "gemma riba kolt [TR]",
        ], _shown(window)
    assert "bugün ucuza %s satıyorum" % item in g.ChatFrame1.history[4][1], "bağlantı yerinde"
    assert not g.TranslateForeverReceiver.shown and lines(g.NOTES) == [], lines(g.NOTES)
    assert g.TranslateForeverDB.memory.entries["in:tr:kill the healer first"] == "önce şifacıyı öldürün"
    g.Press(g.ChatFrame2, 1)
    assert _shown(g.ChatFrame1)[0] == "kill the healer first [TR]"

    g.TranslateForever.TranslateRecent()                         # hepsi çevrildi ya da Türkçe
    assert not _collect_frames(g) and lines(g.NOTES)[-1] == "Çevrilecek yeni mesaj yok."


def test_recent_messages_come_ten_at_a_time_and_fit_the_request():
    lua, g = _chat_boot(saved="")
    for i in range(1, 15):
        g.Say(i, "Bob", "gemma riba kolt number%d" % i)
    g.TranslateForever.TranslateRecent()
    head, body = _batch_request(g)
    assert body == ["gemma riba kolt number%d" % i for i in range(5, 15)], body
    g.ReceiverPaste("[[TF:1CL:tr>en:c]]" + "<br>".join("çeviri %d" % i if i != 7 else "" for i in range(5, 15)))
    assert lines(g.NOTES)[-1] == "Çevrilemeyen mesaj: 1. Yeniden deneyebilirsiniz."
    slash(g, "toplu")                                            # sıradaki eskiler ve çevrilemeyen
    g.RunTimers()
    assert _batch_request(g)[1] == ["gemma riba kolt number%d" % i for i in (1, 2, 3, 4, 7)]

    lua, g = _chat_boot(saved="")
    for i in range(1, 11):
        g.Say(i, "Bob", ("%d " % i) + "qwz " * 60)               # uzun mesajlar: istek 1500 baytı aşmaz
    g.TranslateForever.TranslateRecent()
    body = _batch_request(g)[1]
    assert len(body) == 6 and body[-1].startswith("10 "), [len(b) for b in body]
    assert len("\n".join(body).encode("utf-8")) < 1510


def test_recent_messages_search_does_not_stall_the_game():
    lua, g = _chat_boot(saved="", before="CLOCK = 0; function debugprofilestop() CLOCK = CLOCK + 3; return CLOCK end\n")
    for i in range(1, 9):
        g.Say(i, "Bob", "gemma riba kolt number%d" % i)
    g.TranslateForever.TranslateRecent()                         # süre dolunca iş sonraki kareye kalır
    assert not g.TranslateForeverReceiver.shown
    g.TranslateForever.TranslateRecent()                         # bu arada yeniden basmak ikinci bir iş başlatmaz
    for _ in range(10):
        g.RunTimers()
    assert len(_batch_request(g)[1]) == 8


def test_recent_messages_say_why_nothing_was_translated():
    lua, g = _chat_boot(saved="")
    g.Say(1, "Bob", "gemma riba kolt")
    g.Say(2, "Bob", "gemma riba zult")
    original = _shown(g.ChatFrame1)
    g.TranslateForever.TranslateRecent()
    drain(g)
    g.ReceiverPaste("[[TF:1CL:tr>en:c]]eski program iki satırı tek çeviri yapar")
    assert lines(g.NOTES)[-1] == ("Masaüstü programı eski sürüm: toplu çeviriyi bilmiyor. Güncelleyin: "
                                  "github.com/aktalaybilisim/TranslateForever"), lines(g.NOTES)
    g.TranslateForever.TranslateRecent()
    drain(g)
    g.ReceiverPaste("[[TF:2CL:tr>en:c]](çeviri yapılamadı: zaman aşımı)")
    assert lines(g.NOTES)[-1] == "(çeviri yapılamadı: zaman aşımı)"
    g.TranslateForever.TranslateRecent()
    drain(g)
    g.TranslateForeverReceiver.scripts.OnEscapePressed(g.TranslateForeverReceiver)
    assert lines(g.NOTES)[-1] == "Çeviriden vazgeçildi."
    lua.execute("function InCombatLockdown() return true end")
    g.TranslateForever.TranslateRecent()
    assert lines(g.NOTES)[-1] == "Toplu çeviri şu an yapılamıyor: savaştasınız."
    lua.execute("function InCombatLockdown() return false end")
    lua.execute('TranslateForever.SetSetting("offlineAlways", true)')
    g.TranslateForever.TranslateRecent()
    assert lines(g.NOTES)[-1].startswith("Son mesajlar sözlükte yok."), lines(g.NOTES)
    lua.execute('TranslateForever.SetSetting("marker", false)')
    g.TranslateForever.TranslateRecent()
    assert lines(g.NOTES)[-1] == "Toplu çeviri için gelen mesajlardaki dil bağlantısı açık olmalı: /tf etiket"
    assert _shown(g.ChatFrame1) == original, "hiçbirinde satırlar değişmez"


def test_translations_are_new_lines_with_chattynator():
    # Chattynator satırları kendi listesinde tutar; oyunun pencerelerindeki satırlar görünmez.
    lua, g = _chat_boot(saved="", before="ChattynatorHyperlinkHandler = { AddMessage = function() error('görünmez') end }\n")
    g.Say(1, "Bob", "kill the healer first")
    g.Say(2, "Ann", "gemma riba kolt")
    g.TranslateForever.TranslateRecent()
    drain(g)
    g.ReceiverPaste("[[TF:1CL:tr>en:c]]önce şifacıyı öldürün<br>uydurma söz")
    assert _shown(g.ChatFrame1) == ["kill the healer first [TR]", "gemma riba kolt [TR]",
                                    "[TR] Bob: önce şifacıyı öldürün", "[TR] Ann: uydurma söz"], _shown(g.ChatFrame1)
    link = "tforever:" + g.TranslateForever.LinkSession + ":"
    handler = lua.eval("function(link) LinkUtil.handlers.tforever(link, '', nil, { frame = ChattynatorHyperlinkHandler }) end")
    handler(link + "1")                                          # özgün satırın etiketi: çevirisi yeniden yazılır
    assert _shown(g.ChatFrame1)[-1] == "[TR] Bob: önce şifacıyı öldürün"
    slash(g, "anında")
    g.Say(3, "Bob", "kill the healer first")                     # artık bellekte: çevrilmiş gelir
    assert _shown(g.ChatFrame1)[-1] == "önce şifacıyı öldürün [>TR]"
    handler(link + "3")
    assert _shown(g.ChatFrame1)[-1] == "[TR] Bob: kill the healer first (özgün)"


def test_lines_with_raid_icons_change_in_place():
    # Oyun {star} gibi yazıları filtreden sonra simgeye çevirir, çok boşluğu kısaltır: satırdaki yazı farklıdır.
    star, skull = "|TInterface\\Icon_1:0|t", "|TInterface\\Icon_8:0|t"
    for setup, icon in (("", True), ("NO_ICONS = true", False), ("GROUPS = true", True)):
        lua, g = _chat_boot(memory={"{star} raid tonight {g1}": "{star} bu gece raid {g1}"})
        lua.execute(setup)
        group = "[Bob Ann]" if "GROUPS" in setup else "{g1}"
        g.Say(1, "Bob", "{star} raid       tonight {g1}")
        assert "says: %s bu gece raid %s " % (star if icon else "{star}", group) in g.ChatFrame1.history[1][1]
        g.Press(g.ChatFrame1, 1)
        g.Press(g.ChatFrame1, 1)
        g.Press(g.ChatFrame1, 1)
        assert g.ChatFrame1.GetNumMessages(g.ChatFrame1) == 1, "yeni satır yazılmaz: %s" % lines(g.ChatFrame1.history[2])
        assert "says: %s raid    tonight {g1} |cff5fb4d6" % star in g.ChatFrame1.history[1][1], g.ChatFrame1.history[1][1]
        g.Say(2, "Ann", "{skull} gemma riba kolt")
        g.TranslateForever.TranslateRecent()
        drain(g)
        g.ReceiverPaste("[[TF:1CL:tr>en:c]]{skull} uydurma söz")
        assert "says: %s uydurma söz |cff66dd66" % skull in g.ChatFrame1.history[2][1], g.ChatFrame1.history[2][1]
        assert g.ChatFrame1.GetNumMessages(g.ChatFrame1) == 2


def test_recent_messages_leave_out_what_no_window_shows():
    # Filtre, pencerede kapalı olan kanalların mesajları için de çağrılır; onlar hiç satır olmaz.
    lua, g = _chat_boot(saved="")
    g.Say(1, "Bob", "gemma riba kolt")
    for i in range(2, 14):
        g.Filter("CHAT_MSG_CHANNEL", "gemma riba hidden%d" % i, "Bot", i, "Player-1-OTHER")
    g.TranslateForever.TranslateRecent()
    assert _batch_request(g)[1] == ["gemma riba kolt"]
    g.ReceiverPaste("[[TF:1CL:tr>en:c]]uydurma söz")
    assert _shown(g.ChatFrame1) == ["uydurma söz [>TR]"], _shown(g.ChatFrame1)


def test_reused_line_number_does_not_show_another_message():
    lua, g = _chat_boot()
    g.Say(1, "Bob", "need tank")
    g.Say(1, "Ann", "gemma riba kolt")                           # geçmişi gösteren eklenti numarayı önce kullanmış
    assert _shown(g.ChatFrame1) == ["tank lazım [>TR]", "gemma riba kolt [TR]"], _shown(g.ChatFrame1)


def test_instant_translation_does_not_search_for_typos():
    # Yazım yanlışı aramak bütün isimlere bakar, sohbete düşen her mesajda yapılırsa oyun takılır. Tıklayınca aranır.
    lua, g = _chat_boot()
    g.Say(1, "Bob", "where is ogrinmar")
    assert _shown(g.ChatFrame1) == ["where is ogrinmar [TR]"], _shown(g.ChatFrame1)
    g.Press(g.ChatFrame1, 1)
    assert not _collect_frames(g) and "orgrimmar nerede" in _shown(g.ChatFrame1)[-1], _shown(g.ChatFrame1)


def test_window_button_translates_recent_messages_while_its_box_is_open():
    lua, g = _chat_boot(saved="")
    g.Say(1, "Bob", "gemma riba kolt")
    g.TranslateForever.ToggleWindow()
    cleared = []
    window = g.TranslateForeverFrame
    lua.globals().CLEARED = lambda *_: cleared.append(g.TranslateForeverReceiver.shown)
    lua.execute("TranslateForeverFrame.input.ClearFocus = function() CLEARED() end")
    window.recent.scripts.OnClick(window.recent, "LeftButton")
    assert len(cleared) == 1 and not cleared[0], "kutu istekten önce bırakılır"
    assert _batch_request(g)[1] == ["gemma riba kolt"]


def test_secret_chat_lines_are_left_alone():
    lua, g = _chat_boot(saved="", secrets=True)
    lua.execute("ChatFrame1:AddMessage(SECRET, 1, 1, 1)")
    g.Say(1, "Bob", "gemma riba kolt")
    g.TranslateForever.TranslateRecent()
    drain(g)
    g.ReceiverPaste("[[TF:1CL:tr>en:c]]uydurma söz")
    assert lua.eval("ChatFrame1.history[1][1] == SECRET")
    assert g.ChatFrame1.history[2][1].count("uydurma söz") == 1, "gizli satırdan sonraki satırlar da değişir"


def test_program_translates_separate_messages_in_one_go():
    import translator
    calls, google_calls = [], []
    replies = {"text": "1. bir\n2) iki\n4. dört"}

    def fake_llm(text, target, settings, style, prompt, timeout):
        calls.append((text, prompt, timeout))
        return replies["text"]

    def fake_google(text, target, timeout=0):
        google_calls.append(text)
        if text == "bad":
            raise translator.TranslationError("yok")
        return "G:" + text

    saved = translator.openai_compatible, translator.google
    translator.openai_compatible, translator.google = fake_llm, fake_google
    try:
        config = {"provider": "openai", "openai": {"base_url": "https://x.test/v1", "model": "m", "api_key": "k"}}
        app = translator.Translator(config)
        # Servis üçüncü satırı atladı: yalnızca onu Google çevirir, sıra bozulmaz
        assert app.translate_lines(["one", "two", "three", "4. four"], "tr") == ["bir", "iki", "G:three", "dört"]
        assert calls[0][0] == "1. one\n2. two\n3. three\n4. 4. four" and "4 separate chat messages" in calls[0][1]
        assert calls[0][2] <= translator.LINES_LLM_TIMEOUT and google_calls == ["three"]
        assert app.translate_lines(["two", "one"], "tr") == ["iki", "bir"] and len(calls) == 1, "çevrilmiş olan yeniden sorulmaz"
        assert app.translate("one", "tr") == "bir", "tek mesajla aynı bellek"

        plain = translator.Translator({"provider": "google"})
        google_calls.clear()
        assert plain.translate_lines(["a", "bad", "c"], "tr") == ["G:a", "", "G:c"], "çevrilemeyen boş kalır"
        assert sorted(google_calls) == ["a", "bad", "c"], "karışık dilde her satır ayrı sorulur"
        try:
            plain.translate_lines(["bad"], "tr")
            raise AssertionError("hiçbiri çevrilemezse hata verilir")
        except translator.TranslationError:
            pass
    finally:
        translator.openai_compatible, translator.google = saved
    assert translator.numbered_lines("Here you go:\n1. a\n1. b\n7. x\n2.\n3: c", 3) == {0: "a", 2: "c"}


def test_google_does_not_translate_item_names():
    import translator
    asked, answers = [], []

    def fake_post(url, data, headers, timeout):
        asked.append(translator.urllib.parse.parse_qs(data.decode())["q"][0])
        return [[[answers.pop(0), "", None]], None, "en"]

    saved = translator._post
    translator._post = fake_post
    try:
        answers[:] = ["[2] için [ 1 ] satıyorum"]                # sıra değişse de her ad yerini bulur
        assert translator.google("WTS [Archmage's Belt] for [Arcanite Bar]", "tr") == \
            "[Arcanite Bar] için [Archmage's Belt] satıyorum"
        assert asked == ["WTS [1] for [2]"]
        asked.clear()
        answers[:] = ["satıyorum", "[Kemer] satıyorum"]          # yer tutucu kayboldu: olduğu gibi sorulur
        assert translator.google("WTS [Archmage's Belt]", "tr") == "[Kemer] satıyorum"
        assert asked == ["WTS [1]", "WTS [Archmage's Belt]"]
        asked.clear()
        answers[:] = ["[merhaba]", "selam"]                      # yalnızca ayraçlı yazı ya da ayraç yok
        assert translator.google("[hello]", "tr") == "[merhaba]" and translator.google("hi", "tr") == "selam"
        assert asked == ["[hello]", "hi"]
    finally:
        translator._post = saved


def test_program_does_not_wait_for_a_stuck_line():
    import threading
    import time
    import translator
    release = threading.Event()

    def fake_google(text, target, timeout=0):
        if text.startswith("stuck"):
            release.wait(10)
        return "G:" + text

    saved = translator.google, translator.LINES_TIMEOUT
    translator.google, translator.LINES_TIMEOUT = fake_google, 0.6
    try:
        app = translator.Translator({"provider": "google"})
        started = time.monotonic()
        assert app.translate_lines(["a", "stuck", "c"], "tr") == ["G:a", "", "G:c"]
        assert time.monotonic() - started < 2, "takılan satır beklenmez"
        try:
            app.translate_lines(["stuck2"], "tr")
            raise AssertionError("süre doldu")
        except translator.TranslationError as exc:
            assert str(exc) in ("zaman aşımı", "timed out")
        started = time.monotonic()                               # istek kuyrukta beklemişse süresi çoktan işliyor
        try:
            app.translate_lines(["late"], "tr", started - 5)
            raise AssertionError("süre doldu")
        except translator.TranslationError:
            assert time.monotonic() - started < 0.4
        release.set()
        for _ in range(100):
            if ("stuck", "tr") in app._cache:
                break
            time.sleep(0.02)
        assert app.translate_lines(["stuck"], "tr") == ["G:stuck"], "geç gelen çeviri boşa gitmez"
    finally:
        release.set()
        translator.google, translator.LINES_TIMEOUT = saved


def test_program_returns_the_batch_in_order_on_one_line():
    main, keys = _bridge_main(), []
    paste = main.bridge.paste_and_enter
    try:
        app = _returning_app(main, keys)
        app._on_frame(bridge.Frame(bridge.KIND_PART, 1, "12\n1\n2\n12CL\nlines\n[3 mesaj]\nhello th"))
        app._on_frame(bridge.Frame(bridge.KIND_PART, 2, "12\n2\n2\nere\nsecond\nthird"))
        assert app.calls == [("hello there\nsecond\nthird", "tr", "[3 mesaj]", "lines", "12CL:tr>en:c")], app.calls

        shown = []
        app.translator = __import__("types").SimpleNamespace(last_fallback="")
        app.translator.translate_lines = lambda texts, target, started: ["mer<br>haba", "", "üç\nüncü"]
        app.events = __import__("queue").Queue()
        app._submit = lambda work: work()
        app._show = lambda *args: shown.append(args)
        main.App._translate(app, *app.calls[0])
        assert keys[0] == ("pano", "[[TF:12CL:tr>en:c]]mer haba<br><br>üç üncü"), keys
        app.events.get()[1]()
        assert shown[0][1] == "mer<br>haba\n…\nüç\nüncü" and shown[0][-1] == "returned", shown

        def fail(texts, target, started):
            raise main.TranslationError("ağ yok")
        keys.clear()
        app.translator.translate_lines = fail
        main.App._translate(app, *app.calls[0])
        assert keys[0][1].startswith("[[TF:12CL:tr>en:c]](çeviri yapılamadı: ağ yok)"), keys
    finally:
        main.bridge.paste_and_enter = paste


def test_keyboard_waits_longer_than_the_program_works_on_a_batch():
    import translator
    main = _bridge_main()
    with open(os.path.join(ROOT, "addon", "TranslateForever", "Core.lua"), encoding="utf-8") as f:
        wait = float(re.search(r"^local RETURN_WAIT = ([\d.]+)", f.read(), re.M).group(1))
    assert translator.LINES_LLM_TIMEOUT < translator.LINES_TIMEOUT < main.LINES_RETURN_MAX_SECONDS < wait


def test_old_chat_history_line_is_translated_from_the_line_itself():
    lua, g = boot()
    # önceki oturumdan kalan sohbet geçmişi: bağlantının oturum numarası başka, satır bellekte değil
    lua.execute(r"""
        HISTORY = {
            "|Hplayer:Kotsuni-Realm:3:SAY|h[Kotsuni Uru]|h says: inv |cff5fb4d6|Htforever:999:3|h[TR]|h|r",
            "|Hplayer:Yunoh-Realm:12:SAY|h[|cffc0c0ffYunoh Dedale|r]|h says: no boss for me yet |cff5fb4d6|Htforever:999:12|h[TR]|h|r",
        }
        CHAT_FRAME.GetNumMessages = function() return #HISTORY end
        CHAT_FRAME.GetMessageInfo = function(_, i) return HISTORY[i] end
    """)
    g.Filter("CHAT_MSG_SAY", "new message", "Bob", 12, "Player-1-OTHER")   # bu oturumda da 12 numaralı satır var
    g.LinkUtil.handlers.tforever("tforever:999:12", "[TR]", None, lua.eval("{ frame = CHAT_FRAME }"))
    frame = bridge.decode(screen(g))
    assert frame and frame.text == "1CL\nmy:lang\n[Say] Yunoh Dedale\nno boss for me yet", frame
    assert not [n for n in lines(g.NOTES) if "bellekte" in n]


def test_message_in_a_language_the_character_does_not_know_is_not_sent():
    _, g = boot()
    # karşı fraksiyonun Common dili: oyun asıl sözcükleri göndermez, uydurma sözcükler gösterir
    msg = g.FilterLanguage("CHAT_MSG_SAY", "Aesire endirvis tiras majis majis ve agol :U", "Alli", 41, "Common", 7)[1]
    assert msg.endswith("|Htforever:0:41|h[TR]|h|r"), msg
    g.Click(41)
    assert bridge.decode(screen(g)) is None, "köprüye istek gitmemeli"
    assert not g.ReceiverFocused() and not lines(g.CHATLINES)
    assert lines(g.NOTES)[-1] == ("Bu mesaj Common dilinde. Karakteriniz bu dili bilmediği için oyun asıl yazıyı "
                                  "göstermiyor; çevrilemez."), lines(g.NOTES)

    # bildiği başka bir dil (Taurahe), herkesin anladığı Universal ve dilsiz kanal mesajı çevrilir
    for line_id, language, language_id in ((42, "Taurahe", 3), (43, "Universal", 0), (44, "", 0)):
        drain(g)
        text = "the weather is weird %d" % line_id       # her biri ayrı: bellekten yanıtlanmasın
        g.FilterLanguage("CHAT_MSG_SAY", text, "Bob", line_id, language, language_id)
        g.Click(line_id)
        frame = bridge.decode(screen(g))
        assert frame and frame.kind == bridge.KIND_REQUEST and frame.text.endswith(text), (language, frame)
        g.ReceiverPaste("[[TF:%s]]merhaba" % frame.text.split("\n")[0])


def test_chat_hidden_by_the_game_is_explained_once():
    # battleground maçında ve boss savaşında oyun sohbet yazısını gizli değer yapar ve eklentinin
    # filtresini hiç çağırmaz: dil bağlantısı eklenemez. Oyuncuya nedeni oturumda bir kez söylenir.
    _, g = boot(secrets=True)
    hidden = ("Oyun şu an sohbet yazılarını eklentilerden gizliyor (battleground maçı ya da boss savaşı gibi). "
              "Bu sürede gelen mesajlarda [TR] bağlantısı olmaz ve mesajlar çevrilemez; maç ya da savaş bitince "
              "yeniden çalışır.")
    g.FireEvent("CHAT_MSG_INSTANCE_CHAT", "inc mid", "Bob")          # açık mesaj: açıklama yok
    assert lines(g.NOTES) == []
    g.TranslateForever.SetSetting("marker", False)                   # dil bağlantısı kapalı: söylenecek bir şey yok
    g.FireEvent("CHAT_MSG_INSTANCE_CHAT", g.SECRET, g.SECRET)
    assert lines(g.NOTES) == []
    g.TranslateForever.SetSetting("marker", True)
    g.FireEvent("CHAT_MSG_INSTANCE_CHAT", g.SECRET, g.SECRET)
    assert lines(g.NOTES) == [hidden], lines(g.NOTES)
    g.FireEvent("CHAT_MSG_SAY", g.SECRET, g.SECRET)
    assert len(g.NOTES) == 1, "oturumda bir kez"

    _, en = boot(secrets=True, language="en")
    en.FireEvent("CHAT_MSG_SAY", en.SECRET, en.SECRET)
    assert lines(en.NOTES)[-1].startswith("The game is hiding chat text from addons right now"), lines(en.NOTES)

    _, classic = boot()                                              # gizli değer yok (Classic Era)
    assert not [f for f in classic.FRAMES.values() if f.events["CHAT_MSG_SAY"]]


def test_outgoing_frame_is_shown_again_once_if_the_bridge_missed_it():
    lua, g = boot()
    box = g.NewEditBox("SAY")
    box.text = "kale kapısında buluşalım"
    g.PreSend(box)
    first = bridge.decode(screen(g))
    assert first.kind == bridge.KIND_OUTGOING_AUTO and first.text == "Say\n/s [[TF>1]]\nkale kapısında buluşalım"
    drain(g)
    g.RunTimers()                                    # 2,5 sn'de kare yinelenir; 7 sn'de hâlâ yanıt yok
    again = bridge.decode(screen(g))
    assert again.kind == bridge.KIND_OUTGOING_AUTO and again.text == "↻ Say\n/s [[TF>1]]\nkale kapısında buluşalım", again
    assert g.OPENED.text != "", "kaybolmasın: (çevrimdışı çevrilip) sohbet kutusuna geri konur"


def test_unanswered_request_frame_is_shown_again_once():
    # Köprü isteğin karesini kaçırdıysa (ekranın sol üstünü bir şey örttüyse) kare 2,5 sn'de bir kez daha
    # gösterilir; tek kaçan kare köprüyü bir dakikalığına "kapalı" saydırıp mesajı sözlüğe bırakmaz.
    lua, g = boot()
    run_first_timer = lua.eval("function() local t = table.remove(TIMERS, 1); t() end")   # yalnızca yineleme
    g.Filter("CHAT_MSG_SAY", "zork me and tip what you want", "Mauri", 1, "Player-1-OTHER")
    lua.execute("TIMERS = {}")                       # açılıştan kalan zamanlayıcılar
    g.Click(1)
    first = bridge.decode(screen(g))
    assert first == bridge.Frame(bridge.KIND_REQUEST, 1, "1CL\nmy:lang\n[Say] Mauri\nzork me and tip what you want")
    advance(g, 0.5)
    assert bridge.decode(screen(g)) == first, "istek karesi giden mesajınki gibi 0,6 sn görünür"
    advance(g, 0.2)
    assert bridge.decode(screen(g)) is None
    run_first_timer()                                # 2,5 sn: yanıt yok, alıcı odakta ve boş
    again = bridge.decode(screen(g))
    assert again == bridge.Frame(bridge.KIND_REQUEST, 2, "1CL\nmy:lang\n↻ [Say] Mauri\nzork me and tip what you want"), again
    assert g.ReceiverFocused()
    g.ReceiverPaste("[[TF:1:tr]]bana yaz, ne istersen bahşiş ver")
    assert lines(g.CHATLINES) == ["|cff5fb4d6[TR]|r |cffffd100Mauri:|r bana yaz, ne istersen bahşiş ver"]
    g.RunTimers()                                    # 6,5 sn: yanıt gelmişti, zaman aşımı yok
    assert lines(g.NOTES) == [] and not g.TranslateForever.BridgeKnownDown()

    # yanıt yinelemeden önce geldiyse kare yinelenmez
    drain(g)
    g.Filter("CHAT_MSG_SAY", "zork for blorpmines", "Bob", 2, "Player-1-OTHER")
    g.Click(2)
    g.ReceiverPaste("[[TF:2]]ölü madenlere gelen var mı")
    drain(g)
    g.RunTimers()
    assert bridge.decode(screen(g)) is None and lines(g.NOTES) == []

    # köprü yapıştırmaya başladıysa ya da kullanıcı başka bir kutuya geçtiyse yinelenmez
    for setup in ("pasting", "typing"):
        lua2, g2 = boot()
        g2.Filter("CHAT_MSG_SAY", "zork for blorpmines", "Bob", 3, "Player-1-OTHER")
        lua2.execute("TIMERS = {}")
        g2.Click(3)
        drain(g2)
        if setup == "pasting":
            g2.TranslateForeverReceiver.text = "[[TF:1]]ölü"
        else:
            lua2.execute("FOCUS = NewEditBox('SAY')")
        lua2.eval("function() local t = table.remove(TIMERS, 1); t() end")()
        assert bridge.decode(screen(g2)) is None, setup

    # ikinci deneme de yanıtsız kaldıysa eskisi gibi: köprü kapalı sayılır, sözlük denenir
    _, g3 = boot()
    g3.Filter("CHAT_MSG_SAY", "blorp", "Bob", 4, "Player-1-OTHER")
    g3.Click(4)
    g3.RunTimers()
    notes = lines(g3.NOTES)
    assert "Masaüstü programı yanıt vermiyor" in notes[0] and g3.TranslateForever.BridgeKnownDown(), notes


def _cancelled(g):
    """Köprüye gönderilen iptal karelerindeki istek numaraları."""
    return [number for text in _frames_of(g, bridge.KIND_CANCEL) for number in text.split("\n")]


def test_combat_gives_the_keyboard_back_and_cancels_the_request():
    lua, g = boot()
    tf = g.TranslateForever
    g.Filter("CHAT_MSG_SAY", "the weather is weird today", "Bob", 1, "Player-1-OTHER")
    g.Click(1)
    assert g.ReceiverFocused()
    lua.execute('COMBAT = true; FireEvent("PLAYER_REGEN_DISABLED")')
    assert not g.ReceiverFocused(), "savaşta tuşlar görünmez kutuya gitmemeli"
    assert _cancelled(g) == ["1"], "köprü çeviriyi yazmaya kalkmasın"
    assert lines(g.NOTES) == ["Çeviri masaüstü penceresinde (savaştasınız)."], lines(g.NOTES)
    g.RunTimers()                                    # yineleme ve zaman aşımı artık bir şey yapmaz
    assert bridge.decode(screen(g)) is None and len(g.NOTES) == 1 and not tf.BridgeKnownDown()
    lua.execute('FireEvent("PLAYER_REGEN_DISABLED")')    # bekleyen istek yokken kare gönderilmez
    assert bridge.decode(screen(g)) is None

    got = []                                         # pencereden istenen çeviride de
    lua.execute("COMBAT = false")
    tf.TranslateOutgoing("bir dakika bekleyin", lambda *args: got.append(args))
    lua.execute('COMBAT = true; FireEvent("PLAYER_REGEN_DISABLED")')
    assert got == [(None, "combat")] and not g.ReceiverFocused() and _cancelled(g) == ["2"]


def test_cancelled_quest_request_stops_showing_its_parts():
    lua, g = boot()
    lua.execute('TranslateForever.Request("quest", "[q]", string.rep("x", 2000), function(...) ANSWER = { ... } end)')
    advance(g, 0.35)                                 # ikinci parça ekranda, ötekiler sırada
    assert bridge.decode(screen(g)).text.startswith("1\n2\n")
    lua.execute('FireEvent("PLAYER_REGEN_DISABLED")')
    advance(g, 0.01)
    assert [f.kind for f in _collect_frames(g)] == [bridge.KIND_CANCEL], "kalan parçalar gösterilmez"
    assert lua.eval("ANSWER[2]") == "combat"


def test_escape_tells_the_program_to_drop_the_request():
    _, g = boot()
    g.Filter("CHAT_MSG_SAY", "the weather is weird today", "Bob", 1, "Player-1-OTHER")
    g.Click(1)
    r = g.TranslateForeverReceiver
    r.scripts.OnEscapePressed(r)
    assert not g.ReceiverFocused() and _cancelled(g) == ["1"]
    assert lines(g.NOTES) == ["Çeviriden vazgeçildi."], "köprü kapalı sanılmasın"


def test_text_box_clicked_while_waiting_cancels_the_request():
    lua, g = boot()
    g.Filter("CHAT_MSG_SAY", "the weather is weird today", "Bob", 1, "Player-1-OTHER")
    g.Click(1)
    r = g.TranslateForeverReceiver
    r.scripts.OnEditFocusLost(r)                     # odak hemen geri döndü: bir şey olmaz
    run_last_timer = lua.eval("function() table.remove(TIMERS)() end")
    run_last_timer()
    assert g.ReceiverFocused() and lines(g.NOTES) == []
    lua.execute("FOCUS = NewEditBox('SAY')")         # oyuncu yazmaya başladı: köprü yazdığının üstüne yapıştırmasın
    r.scripts.OnEditFocusLost(r)
    run_last_timer()
    assert _cancelled(g) == ["1"] and not r.shown
    assert lines(g.NOTES) == ["Çeviri masaüstü penceresinde (bir yazı kutusu açık)."], lines(g.NOTES)
    g.RunTimers()
    assert len(g.NOTES) == 1 and not g.TranslateForever.BridgeKnownDown()


def test_old_program_is_not_left_typing_into_the_game():
    """İptali bilmeyen program yanıtı yine yazar. Alıcı beklemezse Enter'ı sohbet kutusunu açar ve savaşta
    tuşlar Esc'ye kadar sohbete yazılırdı; onunla eskisi gibi yanıt beklenir. Esc her zaman bırakır."""
    def ask(saved, first_reply=None):
        lua, g = boot(saved=saved)
        line = 1
        g.Filter("CHAT_MSG_SAY", "the weather is weird today", "Bob", line, "Player-1-OTHER")
        g.Click(line)
        if first_reply:
            g.ReceiverPaste(first_reply)
            drain(g)
            g.RunTimers()
            g.TranslateForeverDB.memory = None
            g.Click(line)
        assert g.ReceiverFocused()
        return lua, g

    for saved, reply in (("", "[[TF:1CL:tr>en]]bugün hava tuhaf"), ("appCancels = false", None)):   # bu ve önceki oturum
        lua, g = ask(saved, reply)
        assert g.TranslateForeverDB.appCancels is False
        lua.execute('COMBAT = true; FireEvent("PLAYER_REGEN_DISABLED")')
        assert g.ReceiverFocused() and _cancelled(g) == [], "yanıtı alıcı kutusu karşılar"
        g.ReceiverPaste("[[TF:%s]]bugün hava tuhaf" % ("2CL:tr>en" if reply else "1CL:tr>en"))
        assert not g.ReceiverFocused() and "bugün hava tuhaf" in lines(g.CHATLINES)[-1]

    lua, g = ask("appCancels = false")
    r = g.TranslateForeverReceiver
    r.scripts.OnEscapePressed(r)
    assert not g.ReceiverFocused()

    lua, g = ask("appCancels = false", "[[TF:1CL:tr>en:c]]bugün hava tuhaf")      # program güncellendi
    assert g.TranslateForeverDB.appCancels is True
    lua.execute('COMBAT = true; FireEvent("PLAYER_REGEN_DISABLED")')
    assert not g.ReceiverFocused() and _cancelled(g) == ["2"]


def test_mark_is_removed_even_when_something_fails():
    """İşaret, çeviriyle ilgili başka bir iş hata verse de öteki oyunculara gitmez."""
    lua, g = boot()
    box = g.NewEditBox("PARTY")
    frame = sent_for_translation(g, box, "kale kapısında buluşalım")
    lua.execute('TranslateForever.On("bridge", function() error("boom") end)')
    box.text = typed(frame, "let's meet at the castle gate")
    try:
        g.PreSend(box)                               # oyunda hata yutulur ve kutudaki gönderilir
        raise AssertionError("hata hiç oluşmadı: test bir şeyi sınamıyor")
    except lua51.LuaError:
        pass
    assert box.text == "let's meet at the castle gate", box.text

    _, g = boot(secrets=True)                        # oyun kanal türünü gizlese de
    box = g.NewEditBox("PARTY")
    frame = sent_for_translation(g, box, "kale kapısında buluşalım")
    box.text, box.chatType = typed(frame, "let's meet at the castle gate"), g.SECRET
    g.PreSend(box)
    assert box.text == "let's meet at the castle gate", box.text


def test_program_that_stops_after_an_answer_is_noticed():
    """Az önce yanıt veren köprünün yazamaması bir kez hoş görülür; ikincisinde kapalı sayılır."""
    lua, g = boot()
    tf, box = g.TranslateForever, g.NewEditBox("PARTY")
    g.Filter("CHAT_MSG_SAY", "the weather is weird", "Bob", 1, "Player-1-OTHER")
    g.Click(1)
    g.ReceiverPaste("[[TF:1CL:tr>en:c]]hava tuhaf")
    g.RunTimers()
    for down in (False, True):
        drain(g)
        sent_for_translation(g, box, "tekrar merhaba")
        g.RunTimers()
        assert bool(tf.BridgeKnownDown()) is down, lines(g.NOTES)[-1]
        assert ("yanıt vermiyor" in lines(g.NOTES)[-1]) is down and g.OPENED.text != "", "mesaj kaybolmaz"
        lua.execute("NOW = NOW + 8")


def test_draft_is_kept_when_the_program_could_not_type():
    lua, g = boot()
    box = g.NewEditBox("PARTY")

    def answered(line):
        g.Filter("CHAT_MSG_SAY", "the weather is weird", "Bob", line, "Player-1-OTHER")
        g.Click(line)
        g.ReceiverPaste("[[TF:%s]]hava tuhaf" % _collect_frames(g)[-1].text.split("\n")[0])
        g.TranslateForeverDB.memory = None
        g.RunTimers()
        drain(g)

    for line, send in ((1, lambda: sent_for_translation(g, box, "tekrar merhaba")),
                       (2, lambda: g.TranslateForever.SendNow("tekrar merhaba"))):
        g.ACTIVE, g.OPENED = None, None
        answered(line)
        send()
        g.ACTIVE = g.NewEditBox("PARTY")             # oyuncu bu arada yeni bir mesaj yazıyor
        g.ACTIVE.text = "yarım kalan"
        g.RunTimers()
        assert g.OPENED is None and g.ACTIVE.text == "yarım kalan", "yazdığının üstüne yazılmaz"
        assert lines(g.NOTES)[-1].endswith("şu mesaj gitmedi: tekrar merhaba"), lines(g.NOTES)[-1]


def test_quest_page_change_cancels_the_request_of_the_old_page():
    """Sayfa değişince eski sayfanın isteği unutuluyor, klavyeyi süresi dolana kadar tutuyordu."""
    lua, g = _quest_boot()
    lua.execute("""
        TranslateForeverQuestPacks = { tr = { Get = function(id) return { title = "Tek İyi Brinescale..." } end } }
        QUEST_ID = 95776
        function GetTitleText() return "The Only Good Brinescale..." end
        function GetProgressText() return PROGRESS or "They are a foe worthy of my blade." end
    """)
    g.Filter("CHAT_MSG_SAY", "the weather is weird today", "Bob", 1, "Player-1-OTHER")
    g.Click(1)
    g.ReceiverPaste("[[TF:1CL:tr>en:c]]bugün hava tuhaf")
    drain(g)
    g.RunTimers()
    for cancelled, progress in (([], "They are a foe worthy of my blade."), (["2"], "Another page.")):
        g.PROGRESS = progress
        _fire(g, "QUEST_PROGRESS")
        lua.execute("QuestProgressTitleText:SetText(GetTitleText()); QuestProgressText:SetText(GetProgressText())")
        assert _cancelled(g) == cancelled
        lua.execute("local list = TIMERS; TIMERS = {}; KEPT = list; for _, fn in ipairs(list) do fn() end")
        assert g.ReceiverFocused()
    lua.execute("QuestFrame.hooks.OnHide(QuestFrame)")
    assert not g.ReceiverFocused(), "pencere kapanınca bekleyen hiçbir istek kalmaz"


def test_line_the_program_could_not_type_is_not_blamed_on_a_missing_program():
    """Köprü az önce yanıt verdi: satırı yazamadıysa (çok uzun, geç, tuş basılı) kapalı sayılmaz."""
    lua, g = boot()
    tf = g.TranslateForever

    def answer(line):                                # köprü bir isteği yanıtladı: çalışıyor
        g.Filter("CHAT_MSG_SAY", "the weather is weird", "Bob", line, "Player-1-OTHER")
        g.Click(line)
        number = _collect_frames(g)[-1].text.split("CL", 1)[0]
        g.ReceiverPaste("[[TF:%s]]hava tuhaf" % number)
        g.RunTimers()
        g.TranslateForeverDB.memory = None

    answer(1)
    box = g.NewEditBox("PARTY")
    box.text = "tekrar merhaba"
    g.PreSend(box)
    g.RunTimers()                                    # köprü satırı yazmadı
    assert not tf.BridgeKnownDown(), "dakika boyunca sözlüğe düşülmemeli"
    assert g.OPENED.text == "tekrar merhaba", "mesaj geri konur; çeviri panoda"
    assert "sohbete yazamadı" in lines(g.NOTES)[-1] and "yanıt vermiyor" not in "".join(lines(g.NOTES))
    g.OPENED.text = "hello again"                    # üstüne yapıştırılan çeviri olduğu gibi gider
    g.PreSend(g.OPENED)
    assert g.OPENED.text == "hello again"

    drain(g)
    answer(2)
    drain(g)
    assert tf.SendNow("Ready!") is True              # hazır mesaj da öyle
    g.RunTimers()
    assert g.OPENED.text == "Ready!" and not tf.BridgeKnownDown()
    assert "mesajı sohbete yazamadı" in lines(g.NOTES)[-1]

    drain(g)
    answer(3)
    drain(g)
    lua.execute("NOW = NOW + 121")                   # köprüden iki dakikadır ses yok: kapalı sayılır
    box.text = "tekrar merhaba"
    g.PreSend(box)
    g.RunTimers()
    assert tf.BridgeKnownDown() and "yanıt vermiyor" in lines(g.NOTES)[-1]


def test_late_duplicate_answer_does_not_cancel_the_next_request():
    # eski köprü hem ilk kareyi hem yinelenenini çevirdiyse ikinci yanıt artık beklenmiyordur: yok sayılır
    _, g = boot()
    g.Filter("CHAT_MSG_SAY", "blorp tank", "Bob", 1, "Player-1-OTHER")
    g.Filter("CHAT_MSG_SAY", "flurb heal", "Bob", 2, "Player-1-OTHER")
    g.Click(1)
    g.ReceiverPaste("[[TF:1]]tank lazım")
    drain(g)
    g.Click(2)
    g.ReceiverPaste("[[TF:1]]tank lazım")            # ilk isteğin geç kalan ikinci yanıtı
    assert g.ReceiverFocused(), "bekleyen ikinci istek iptal edilmemeli"
    g.ReceiverPaste("[[TF:2]]şifacı lazım")
    assert lines(g.CHATLINES) == ["|cff5fb4d6[TR]|r |cffffd100Bob:|r tank lazım",
                                  "|cff5fb4d6[TR]|r |cffffd100Bob:|r şifacı lazım"], lines(g.CHATLINES)


def test_tag_shows_my_language():
    _, g = boot()
    tf = g.TranslateForever
    msg = g.Filter("CHAT_MSG_SAY", "the weather is weird today", "Ivan", 501, "Player-1-OTHER")[1]
    assert msg.endswith("|h[TR]|h|r"), "köprü dilini söylemeden önce sözlüğün dili"
    g.Click(501)
    g.ReceiverPaste("[[TF:1:ru]]привет")             # köprü: kendi dilim Rusça
    assert lines(g.CHATLINES)[-1] == "|cff5fb4d6[RU]|r |cffffd100Ivan:|r привет"
    assert tf.GetSetting("bridgeMy") == "ru"
    msg = g.Filter("CHAT_MSG_SAY", "hi again", "Ivan", 502, "Player-1-OTHER")[1]
    assert msg.endswith("|Htforever:0:502|h[RU]|h|r"), msg
    drain(g)
    g.Click(502)
    g.ReceiverPaste("[[TF:2:zh-CN]]你好")             # bölge eki etikette görünmez
    assert lines(g.CHATLINES)[-1].startswith("|cff5fb4d6[ZH]|r")
    slash(g, "offline")                              # her zaman çevrimdışı: sözlüğün dili (tr)
    msg = g.Filter("CHAT_MSG_SAY", "need tank", "Ivan", 503, "Player-1-OTHER")[1]
    assert msg.endswith("|h[TR]|h|r"), msg


def test_incoming_falls_back_to_overlay_when_return_is_unsafe():
    for setup in ("combat", "typing", "keys_off"):
        lua, g = boot()
        if setup == "combat":
            lua.execute("COMBAT = true")
        elif setup == "typing":
            lua.execute("FOCUS = NewEditBox('SAY')")
        else:
            slash(g, "gonder")
        g.Filter("CHAT_MSG_SAY", "hello there", "Bob", 5, "Player-1-OTHER")
        g.Click(5)
        frame = bridge.decode(screen(g))
        assert frame == bridge.Frame(bridge.KIND_INCOMING, 1, "Say\nBob\nhello there"), (setup, frame)
        reason = {"combat": "savaştasınız", "typing": "bir yazı kutusu açık", "keys_off": "tuş gönderimi kapalı"}[setup]
        assert lines(g.NOTES)[-1] == "Çeviri masaüstü penceresinde (" + reason + ").", lines(g.NOTES)
        if setup != "typing":
            assert not g.ReceiverFocused(), setup


def test_unanswered_request_times_out_and_app_is_not_retried_for_a_while():
    lua, g = boot()
    g.Filter("CHAT_MSG_SAY", "blorp", "Bob", 1, "Player-1-OTHER")
    g.Filter("CHAT_MSG_SAY", "flurb", "Bob", 2, "Player-1-OTHER")
    g.Click(1)
    g.RunTimers()                                    # 6,5 sn doldu (kare 2,5 sn'de yinelendi), yanıt yok
    assert not g.ReceiverFocused(), "zaman aşımında klavye geri verilmeli"
    notes = lines(g.NOTES)
    assert "Masaüstü programı yanıt vermiyor" in notes[0], notes
    assert "github.com/aktalaybilisim/TranslateForever" in notes[0], "nereden indirileceği yazmalı"
    assert notes[1:] == ["Çevrimdışı sözlükte bu mesajın karşılığı yok."], "sözlük denendi, karşılık yok"
    assert lines(g.PRINTS) == [], "bilgi mesajları sohbete yazılmamalı"

    drain(g)
    g.Click(2)                                       # uygulama kapalı sayılır: odak alınmaz
    assert bridge.decode(screen(g)).kind == bridge.KIND_INCOMING
    assert not g.ReceiverFocused()
    assert len(g.NOTES) == 3, "uzun uyarı tekrarlanmaz; yalnızca sözlüğün sonucu söylenir"

    drain(g)
    lua.execute("NOW = NOW + 61")
    g.Click(2)
    assert bridge.decode(screen(g)).kind == bridge.KIND_REQUEST


def test_return_that_lost_focus_is_not_blamed_on_a_missing_bridge():
    lua, g = boot()
    g.Filter("CHAT_MSG_SAY", "blorp", "Bob", 1, "Player-1-OTHER")
    g.Click(1)
    lua.execute("FOCUS = NewEditBox('SAY')")         # kullanıcı başka bir kutuya tıkladı
    g.RunTimers()
    assert lines(g.NOTES) == ["Çeviri oyuna ulaşmadı. Masaüstü köprüsü açık mı? (Çeviri orada görünüyor olabilir.)"]


def test_missing_bridge_puts_ready_messages_in_the_chat_box():
    lua, g = boot()
    tf = g.TranslateForever
    assert tf.SendNow("Ready!") is True
    assert bridge.decode(screen(g)) == bridge.Frame(bridge.KIND_TYPE, 1, "/s Ready!")
    g.RunTimers()                                    # 6 sn geçti, köprü satırı yazmadı
    assert g.OPENED.text == "Ready!", "mesaj kaybolmamalı: sohbet kutusuna konmalı"
    notes = lines(g.NOTES)
    assert len(notes) == 1 and "Masaüstü programı yanıt vermiyor" in notes[0] and "github.com" in notes[0], notes
    assert tf.BridgeKnownDown()
    assert len(g.SENT) == 0, "eklenti sohbete kendisi mesaj göndermemeli"

    drain(g)
    lua.execute("NOW = NOW + 3")
    assert tf.SendNow("Thanks!") is False            # köprü az önce yanıt vermedi: hiç kare gönderilmez
    assert bridge.decode(screen(g)) is None and g.OPENED.text == "Thanks!"
    assert lines(g.NOTES)[-1] == "Masaüstü programı yanıt vermiyor; mesaj sohbet kutusuna kondu, Enter ile gönderin."
    g.PreSend(g.OPENED)                              # Enter: olduğu gibi gider, çevrilmez
    assert g.OPENED.text == "Thanks!" and bridge.decode(screen(g)) is None

    lua.execute("NOW = NOW + 61")                    # bir dakika sonra köprü yeniden denenir
    assert tf.SendNow("Ready!") is True
    assert bridge.decode(screen(g)).kind == bridge.KIND_TYPE
    box = g.NewEditBox("SAY")
    box.text = "Ready!"                              # bu kez köprü yazdı
    g.PreSend(box)
    assert box.text == "Ready!" and not tf.BridgeKnownDown()
    g.RunTimers()
    assert g.OPENED.text == "Thanks!", "köprü yazdıysa mesaj ikinci kez kutuya konmamalı"


def test_missing_bridge_gives_back_the_outgoing_message():
    lua, g = boot()
    box = g.NewEditBox("PARTY")
    box.text = "tekrar merhaba"                       # sözlük cümlesi değil ama sözlük çevirebilir
    g.PreSend(box)
    assert box.text == ""
    g.RunTimers()                                    # köprü çeviriyi yazmadı
    assert g.OPENED.text == "again hello", "mesaj kaybolmamalı: sözlükle çevrilip kutuya konur"
    assert "github.com" in lines(g.NOTES)[-1]
    g.PreSend(g.OPENED)                              # Enter: kutudaki çeviri olduğu gibi gider
    assert g.OPENED.text == "again hello"

    drain(g)
    box.text = "tekrar"                              # köprü az önce yanıt vermedi: beklemeden sözlükle
    g.PreSend(box)
    assert box.text == "again" and bridge.decode(screen(g)) is None, "tamamı çevrildi: hemen gider"
    notes = len(g.NOTES)
    box.text = "Ahmet tekrar"                        # ad eksik sayılmaz: çevirisiyle hemen gider
    g.PreSend(box)
    assert box.text == "Ahmet again"
    assert len(g.NOTES) == notes, "çevrilen mesajda bildirim yok"
    unsent = "Çevrimdışı sözlükte karşılığı yok; mesajınız yazıldığı gibi gönderildi."
    box.text = "qwzx abcd tekrar"                    # çoğu bilinmiyor: yazıldığı gibi gider, bildirilir
    g.PreSend(box)
    assert box.text == "qwzx abcd tekrar", "ikinci Enter gerekmez"
    assert len(g.NOTES) == notes + 1 and lines(g.NOTES)[-1] == unsent
    box.text = "qwzx"                                # hiç karşılık yok: yazıldığı gibi, bildirilir
    g.PreSend(box)
    assert box.text == "qwzx" and len(g.NOTES) == notes + 2 and lines(g.NOTES)[-1] == unsent
    for quiet in ("Ahmet", "123", ":)", "hello, need tank"):   # ad, sayı, işaret ya da zaten oyun dilinde
        box.text = quiet
        g.PreSend(box)
        assert box.text == quiet and len(g.NOTES) == notes + 2, "bildirim yok: " + quiet

    _, none = boot()                                 # sözlükte hiç karşılık yoksa yazılan geri konur
    box = none.NewEditBox("PARTY")
    box.text = "qwzx"
    none.PreSend(box)
    none.RunTimers()
    assert none.OPENED.text == "qwzx"
    assert "Masaüstü programı yanıt vermiyor" in lines(none.NOTES)[-1]

    _, ok = boot()                                   # köprü zamanında yazdıysa geri konmaz
    box = ok.NewEditBox("SAY")
    frame = sent_for_translation(ok, box, "tekrar merhaba")   # sözlük cümlesi değil ama sözlük çevirebilir
    box.text = typed(frame, "hello")
    ok.PreSend(box)
    assert box.text == "hello"
    ok.RunTimers()
    assert ok.OPENED is None and lines(ok.NOTES) == []


def _frames_until_idle(g):
    seen = []
    for _ in range(80):
        frame = bridge.decode(screen(g))
        if frame and (not seen or seen[-1] != frame):
            seen.append(frame)
        advance(g, 10)
    return seen


def test_enter_pressed_while_the_bridge_types_sends_again_then_puts_it_back():
    lua, g = boot()
    text = "kale kapısında buluşalım"
    box = g.NewEditBox("GUILD")
    box.text = text
    g.PreSend(box)
    g.FocusLost(box)                                 # gönderimin kendi kapanışı: sayılmaz
    lua.execute("NOW = NOW + 1")
    g.FocusLost(box)                                 # köprü yazarken Enter'a basıldı: kutu erken kapandı
    left = g.NewEditBox("GUILD")                     # köprünün son Enter'ı boş bir kutuyu açık bıraktı
    left.active = True
    g.ACTIVE = left
    drain(g)
    g.RunTimers()                                    # çeviri gelmedi
    assert left.active is False and g.ACTIVE is None, "boş kutu kapanmalı: köprünün Enter'ı kutuyu yeniden açabilsin"
    assert g.OPENED is None, "kutuya konmaz: köprü bir kez daha yazar"
    assert lines(g.NOTES) == [], "ilk denemede uyarı yok"
    last = _frames_until_idle(g)[-1]
    assert last.kind == bridge.KIND_OUTGOING_AUTO and last.text == "Guild\n/g [[TF>2]]\n" + text, last
    assert not g.TranslateForever.BridgeKnownDown()

    lua.execute("NOW = NOW + 1")                     # ikinci yazmada da Enter'a basıldı
    g.FocusLost(box)
    g.RunTimers()
    assert g.OPENED.text == text, "özgün mesaj kutuya geri konmalı"
    assert "Enter'a basıldı" in lines(g.NOTES)[-1]
    assert "yanıt vermiyor" not in "".join(lines(g.NOTES)), "köprü çalışıyor: uyarı yok"
    assert not g.TranslateForever.BridgeKnownDown(), "çevrimdışına geçilmemeli"
    drain(g)
    g.PreSend(g.OPENED)                              # yeniden gönderilince yine köprüyle çevrilir
    assert g.OPENED.text == ""
    assert bridge.decode(screen(g)).kind == bridge.KIND_OUTGOING_AUTO

    lua, g = boot()                                  # o sırada yeni bir mesaj yazılıyorsa üstüne yazılmaz
    box = g.NewEditBox("GUILD")
    box.text = text
    g.PreSend(box)
    lua.execute("NOW = NOW + 1")
    g.FocusLost(box)
    typing = g.NewEditBox("GUILD")
    typing.text, typing.active = "yeni mesaj", True
    g.ACTIVE = typing
    g.RunTimers()
    assert typing.text == "yeni mesaj" and g.DEACTIVATED is None and g.OPENED is None
    assert lines(g.NOTES)[-1].endswith(text)


# ---- çevrimdışı çeviri ------------------------------------------------------------------
def test_offline_dictionary_translates_game_phrases():
    _, g = boot()
    offline = g.TranslateForever.Offline
    tr = lambda text, a, b: offline.Translate(text, a, b)[:2]
    assert tr("selam, tank lazım", "tr", "en") == ("hello, need tank", 1)
    assert tr("tank ve healer lazım", "tr", "en") == ("need tank and healer", 1), "sözcük sırası kalıpla çevrilir"
    assert tr("Hazırım", "tr", "en") == ("Ready", 1), "büyük harf korunur"
    assert tr("hazirim", "tr", "en")[0] == "ready", "Türkçe harfsiz yazılan da tanınır"
    assert tr("need healer", "en", "tr") == ("healer lazım", 1)
    assert tr("where is the bank", "en", "tr") == ("banka nerede", 1), "tanım edatı atılır"
    assert tr("нужен танк", "ru", "tr") == ("tank lazım", 1)
    assert tr("hola, necesitamos tanque", "es", "tr") == ("selam, tank lazım", 1)
    assert tr("danke für die gruppe", "de", "en") == ("thanks for the group", 1)
    link = "|cff1eff00|Hitem:123::|h[Arcanite Bar]|h|r"
    result, coverage = tr("WTS " + link + " {skull}", "en", "tr")
    assert result == link + " {skull} satılık" and coverage == 1, "bağlantı ve işaret aynen kalır"
    assert tr("qwzx 123", "en", "tr") == (None, 0), "sözlükte hiçbir şey yoksa çeviri yok"
    result, coverage = tr("hello qwzx, need tank", "en", "tr")
    assert result == "selam qwzx, tank lazım" and 0 < coverage < 1, "bilinmeyen sözcük olduğu gibi kalır"
    assert tr("Adım Sabri", "tr", "en") == ("My name is Sabri", 1), "ad eksik sayılmaz"
    assert tr("hello Ahmet", "en", "tr") == ("selam Ahmet", 1)
    assert tr("isminiz nedir acaba", "tr", "en") == ("what's your name", 1)
    assert tr("как тебя зовут", "ru", "tr") == ("adın ne", 1)

    # Türkçe ekler, kısaltmalar, yer adları ve kalıplar
    assert tr("zindana gidelim mi", "tr", "en") == ("let's go to dungeon", 1), "ek atılınca isim bulunur"
    assert tr("bu görevi nerede bulabilirim", "tr", "en") == ("where can i find this quest", 1)
    assert tr("beni gruba davet et", "tr", "en") == ("invite me", 1)
    assert tr("нужно танков", "ru", "en") == ("need tank", 1), "Rusça ek de atılır"
    assert tr("invvvv plsss", "en", "tr") == ("beni davet et", 1), "uzatılmış yazım sadeleşir (inv pls)"
    assert tr("gg nooo", "en", "tr") == ("iyi oyundu hayır", 1), "iki harf (gg) olduğu gibi kalır"
    assert tr("lf2m tank sm cath", "en", "tr") == ("tank sm cath lazım", 1), "kısaltmalar olduğu gibi kalır"
    assert tr("кто идет в мертвые копи", "ru", "tr") == ("deadmines için gelen var mı", 1)
    assert tr("how do i get to ironforge from here", "en", "de") == ("wie komme ich nach eisenschmiede von hier", 1)
    result, coverage = tr("wts [Copper Bar] x20", "en", "tr")
    assert (result, coverage) == ("[Copper Bar] x20 satılık", 1), "elle yazılmış eşya adı bölünmez"
    assert tr("is this zone dead", "en", "tr")[1] < 0.8, "bilinmeyen sözcükler kapsamayı düşürür"
    assert tr("need qwzx", "en", "tr")[1] < 1, "kalıbın içindeki bilinmeyen küçük harfli sözcük de eksik sayılır"
    assert tr("Ogrinmara portal up, tip or 50s", "en", "tr") == ("Orgrimmar portalı açık, bahşiş veya 50s", 1), \
        "yanlış yazılmış ve ek almış yer adı da tanınır"
    assert tr("hey selling [ogrinmar] portal 50s", "en", "tr") == ("selam [orgrimmar] portal 50s satılık", 1)
    assert tr("orgrimmara gidelim", "tr", "en") == ("let's go to orgrimmar", 1)
    assert tr("i'm fine", "en", "tr")[0] == "iyiyim" and tr("good", "en", "tr")[0] == "iyi"

    # Cümle başı büyük harfi Türkçe harflerle de doğru olmalı
    assert tr("Good game", "en", "tr")[0] == "İyi oyundu", "Türkçede i'nin büyüğü İ'dir (Iyi değil)"
    assert tr("Good night", "en", "tr")[0] == "İyi geceler"
    assert tr("Sorry", "en", "tr")[0] == "Özür dilerim" and tr("Now", "en", "tr")[0] == "Şimdi"
    assert tr("sorry", "en", "tr")[0] == "özür dilerim", "küçük harfle yazılan büyütülmez"
    assert tr("İyi oyundu", "tr", "en")[0] == "Good game", "İ, Ö, Ş ile başlayan cümle de büyük harfli sayılır"
    assert tr("Özür dilerim", "tr", "en")[0] == "Sorry" and tr("İyiyim", "tr", "en")[0] == "I'm fine"
    assert tr("Привет", "ru", "tr")[0] == "Selam" and tr("Hello", "en", "ru")[0] == "Привет"
    assert tr("Inv me", "en", "it")[0] == "Invitami", "İ yalnızca Türkçeye çevirirken kullanılır"
    assert tr("güle güle", "tr", "en") == ("bye", 1) and tr("Üzgünüm", "tr", "en") == ("Sorry", 1)
    assert tr("ağır ol", "tr", "en") == ("slow down", 1) and tr("ölüyüm", "tr", "en") == ("i died", 1)
    for text, want in (("aggro bende", "i have aggro"), ("1 kişi daha lazım", "need 1 more"),   # günlük oyun dili
                       ("5 dakikaya dönerim", "back in 5 min"), ("çantam dolu", "my bags are full"),
                       ("stormwind portalı açar mısın", "portal to stormwind please"), ("tank yok", "no tank"),
                       ("git başka yerde sat portalını", "go somewhere else sell portal"),
                       ("var mı portal isteyen", "anyone want portal"),             # soru eki önde de olur
                       ("portal isteyen var mı", "anyone want portal"), ("var mı tank", "any tank"),
                       ("var mı", "anyone"), ("su ister misin", "do you want water")):
        assert tr(text, "tr", "en") == (want, 1), (text, tr(text, "tr", "en"))
    assert tr("where can i buy food", "en", "tr") == ("yemek nereden alınır", 1)
    for text, frm, to, want in (                         # iki boşluklu kalıp: diller sözcük sırasını değiştirir
            ("lf1m healer for deadmines", "en", "tr", "deadmines için healer lazım"),
            ("LF tank for SM", "en", "tr", "SM için tank lazım"),
            ("any tank for sm", "en", "tr", "sm için tank var mı"),
            ("deadmines için healer lazım", "tr", "en", "need healer for deadmines"),
            ("need tank for sm", "en", "de", "suchen tank für sm"),
            ("wts portal to stormwind pst", "en", "tr", "stormwind portalı satılık bana yazın"),
            ("need 1 more dps", "en", "tr", "1 dps daha lazım"),
            ("1 kişi daha lazım", "tr", "en", "need 1 more")):
        assert tr(text, frm, to) == (want, 1), (text, tr(text, frm, to))
    # "üç" sadeleşince Undercity'nin "uc"suna eşit; yazıldığı gibi ayrılır
    assert tr("üç healer lazım", "tr", "en") == ("need three healer", 1)
    assert tr("UC nerede", "tr", "en") == ("Where is Undercity", 1) and tr("uc portalı açık", "tr", "en")[0] == "undercity portal up"
    assert tr("dont pull", "en", "tr") == ("pull yapma", 1) and tr("skull first", "en", "de") == ("totenkopf zuerst", 1)
    _, _, glosses, unknown, _, _ = offline.Translate("this zone feels dead lol", "en", "tr")
    assert unknown == 2, "tanınmayan sözcük sayısı da döner (zone, feels)"
    assert [tuple(glosses[i].values()) for i in range(1, len(glosses) + 1)] == [("this", "bu"), ("dead", "ölü")], \
        "aynı yazılan (lol) anlam listesine girmez"

    # Kalıp boşluğu dışındaki bilinmeyen sözcük cümleyi bozar; boşluktaki çoğunlukla bir addır
    whole = lambda text: offline.Whole(offline.Translate(text, "en", "tr")[4])
    assert not whole("this mob hits hard lol"), "bu mob hits zor lol cümle olarak gösterilmez"
    assert whole("you need to go to crossroads") and whole("anyone know where the hogger is")
    assert whole("where are the gnoll camps"), "boşluktaki bilinmeyen sözcükler (gnoll) ad sayılır"
    for text, want in (("my bag is full", "çantam dolu"), ("where is the auction house", "müzayede nerede"),
                       ("this server is so laggy", "bu sunucu çok lag"), ("sorry i was afk", "özür dilerim afkydım"),
                       ("LFM SM cath need heals", "SM cath için healer lazım"),
                       ("need 1 more dps for wc then go", "wc için 1 dps daha lazım sonra başlıyoruz"),
                       ("can someone help me with this quest", "bu görev için yardım edebilecek var mı"),
                       ("where can i train first aid", "ilk yardım nereden öğrenilir"),
                       ("who wants to group for quests", "görev için grup kurmak isteyen var mı"),
                       ("WTS [Linen Cloth] 5s each", "[Linen Cloth] 5s satılık tanesi")):
        assert tr(text, "en", "tr") == (want, 1), (text, tr(text, "en", "tr"))
    assert tr("you need to go to crossroads", "en", "tr")[0] == "crossroads tarafına git"

    detect = offline.Detect
    assert detect("merci beaucoup", "tr") == "fr" and detect("obrigado", "tr") == "pt"
    assert detect("grazie mille", "tr") == "it" and detect("нужен танк", "tr") == "ru"
    assert detect("gg", "tr") == "tr", "her dilde aynı sözcükte kullanıcının dili seçilir"
    assert detect("qwzx", "tr") is None


def test_offline_mode_translates_without_the_bridge():
    lua, g = boot()
    tf = g.TranslateForever
    assert tf.GetSetting("offlineMy") == "tr" and tf.GetSetting("offlineGame") == "en"
    assert tf.GetSetting("offlineAlways") is False
    slash(g, "offline")
    assert tf.GetSetting("offlineAlways") is True

    box = g.NewEditBox("PARTY")
    box.text = "selam, tank lazım"
    g.PreSend(box)
    assert box.text == "hello, need tank", "çeviri kutuya yazılır, oyun onu gönderir"
    assert bridge.decode(screen(g)) is None, "köprüye hiçbir şey gitmez"

    g.Filter("CHAT_MSG_SAY", "hola, necesitamos tanque", "Pepe", 9, "Player-1-OTHER")
    g.Click(9)
    assert lines(g.CHATLINES)[-1] == "|cff5fb4d6[TR]|r |cffffd100Pepe:|r selam, tank lazım |cff999999(çevrimdışı ES>TR)|r"
    assert bridge.decode(screen(g)) is None and not g.ReceiverFocused()
    g.Filter("CHAT_MSG_SAY", "teşekkürler", "Ali", 10, "Player-1-OTHER")
    g.Click(10)
    assert lines(g.NOTES)[-1] == "Bu mesaj zaten sizin dilinizde görünüyor."
    g.Filter("CHAT_MSG_SAY", "this zone feels dead lol", "Bob", 11, "Player-1-OTHER")
    g.Click(11)
    assert lines(g.CHATLINES)[-1] == ("|cff5fb4d6[TR]|r |cffffd100Bob:|r this = bu, dead = ölü "
                                      "|cff999999(çevrimdışı, sözcükler EN>TR)|r"), "yarım çeviri yerine anlamlar"

    box.text = "kılıç satan var mı"                   # kalıba girse de bilinmeyen Türkçe sözcük gönderilmez
    g.PreSend(box)
    assert box.text == "kılıç satan var mı"
    always = "\"Her zaman çevrimdışı çevir\" açık, masaüstü programı kullanılmıyor. Kapatmak için: /tf offline"
    assert lines(g.NOTES)[-1] == always, "masaüstü programının neden kullanılmadığı söylenir"
    box.text = "bu yer çok kötü qwzx"                 # yarısı bilinmiyor: yazıldığı gibi gider
    g.PreSend(box)
    assert box.text == "bu yer çok kötü qwzx"
    assert lines(g.NOTES).count(always) == 1, "hatırlatma oturumda bir kez"
    assert lines(g.NOTES)[-1] == "Çevrimdışı sözlükte karşılığı yok; mesajınız yazıldığı gibi gönderildi.", \
        "çevrilmeden giden mesaj bildirilir"
    notes = len(g.NOTES)
    for typed, sent in (("Güle güle", "Bye"), ("merhaba dostlar", "hello guys"), ("Herkese selam", "Hello everyone"),
                        ("grup kuralım", "let's group up"), ("tank var mı", "any tank"), ("hazır mısınız", "are you ready"),
                        ("var mı portal isteyen", "anyone want portal")):
        box.text = typed                                 # sözlükte var: çevrilir, bildirim yok
        g.PreSend(box)
        assert box.text == sent and len(g.NOTES) == notes, typed

    assert tf.SendNow("Ready!") is False and g.OPENED.text == "Ready!", "hazır mesaj kutuya konur, Enter size kalır"
    assert bridge.decode(screen(g)) is None

    result = []
    tf.TranslateOutgoing("bekleyin lütfen", lambda r, how=None: result.append((r, how)))
    assert result == [("wait please", "offline")]

    slash(g, "add hazırım")
    replies = tf.GetReplies()
    assert replies[len(replies)].text == "ready" and replies[len(replies)].label == "hazırım"

    prints = len(g.PRINTS)                               # /tf sözlük: sözlük kendi penceresinde açılır
    slash(g, "sözlük")
    window = g.TranslateForeverDictionary
    assert window.shown and len(g.PRINTS) == prints, "sohbete hiçbir şey yazılmaz"
    rows = [window.rows[i] for i in range(1, len(window.rows) + 1)]
    shown = lambda: [(r.left.text, r.right.text) for r in rows if r.shown]
    assert shown()[0] == ("selam", "hello") and len(shown()) == 16
    tabs = [window.tabs[i] for i in range(1, 5)]
    assert tabs[0].text.startswith("İfadeler (") and tabs[1].text.startswith("İsimler (")
    assert window.myLanguage.text == "Benim dilim: Türkçe" and window.gameLanguage.text == "Oyun dili: İngilizce"
    assert window.position.text.startswith("1-16 / ") and not window.previous.on and window.next.on
    window.next.scripts.OnClick(window.next, "LeftButton")         # sonraki sayfa
    assert window.position.text.startswith("17-32 / ") and window.previous.on
    tabs[2].scripts.OnClick(tabs[2], "LeftButton")                 # kalıplar: %s yerine "..."
    text = " ".join(left + " " + right for left, right in shown())
    assert "... lazım" in text and "%s" not in text and "%1" not in text
    g.OPENED = None
    rows[0].scripts.OnClick(rows[0], "LeftButton")                 # kalıp sohbete yazılmaz
    assert g.OPENED is None
    tabs[0].scripts.OnClick(tabs[0], "LeftButton")
    rows[0].scripts.OnClick(rows[0], "LeftButton")                 # satıra tık: karşılığı sohbet kutusuna
    assert g.OPENED.text == "hello"

    slash(g, "sozluk kaçtım")                            # arama: eşleşen yazılış ve karşılığı
    assert shown() == [("kaçtım", "gtg")]
    slash(g, "sözlük BYE")                               # oyun dilinde de aranır
    assert ("görüşürüz", "bye") in shown()
    slash(g, "sözlük portal")
    assert window.section == "phrases" and ("portal açık", "portal up") in shown()
    slash(g, "sözlük qwzx")
    assert shown() == [] and window.empty.text == "Sözlükte bulunamadı: qwzx" and window.position.text == "0-0 / 0"
    slash(g, "sözlük")                                   # aramasız komut pencereyi kapatır
    assert not window.shown
    slash(g, "dict")
    assert window.shown and window.query == ""
    window.search.text = "tank"                          # arama kutusu: yazdıkça süzülür
    window.search.scripts.OnTextChanged(window.search, True)
    assert shown() and all("tank" in left + " " + right for left, right in shown())
    tabs[1].scripts.OnClick(tabs[1], "LeftButton")
    assert ("tank", "tank") in shown()
    swap = [f for f in g.FRAMES.values() if f.text == "Değiştir"][0]
    swap.scripts.OnClick(swap, "LeftButton")             # listelenen diller yer değiştirir, liste yenilenir
    assert window.myLanguage.text == "Benim dilim: İngilizce" and window.leftHeader.text == "İngilizce"
    assert tf.GetSetting("offlineMy") == "tr" and tf.GetSetting("offlineGame") == "en", "çeviri dilleri değişmez"
    swap.scripts.OnClick(swap, "LeftButton")

    slash(g, "offline de en")
    assert tf.GetSetting("offlineMy") == "de" and lines(g.NOTES)[-1] == "Diller: Almanca > İngilizce"
    slash(g, "offline zh-cn EN")                         # programın dilleri de, büyük/küçük harf fark etmez
    assert tf.GetSetting("offlineMy") == "zh-CN" and tf.GetSetting("offlineGame") == "en"
    slash(g, "offline xx en")
    assert lines(g.NOTES)[-1].startswith("Kullanım: ") and tf.GetSetting("offlineMy") == "zh-CN"


def test_offline_languages_can_be_changed_in_the_options():
    _, g = boot()
    panel = g.TranslateForeverOptions
    panel.scripts.OnShow(panel)
    buttons = [f for f in g.FRAMES.values() if isinstance(f.text, str) and f.text.startswith("Benim dilim: ")]
    assert len(buttons) == 1 and buttons[0].text == "Benim dilim: Türkçe"
    buttons[0].scripts.OnClick(buttons[0], "LeftButton")         # dil listesi açılır
    items = {f.code: f for f in g.FRAMES.values() if isinstance(f.code, str)}
    assert len(items) == 35 and items["tr"].label.text.endswith("Türkçe|r"), "seçili dil işaretli"
    assert "8c8c8c" in items["ja"].label.text and "8c8c8c" not in items["pt"].label.text, "sözlükte olmayan gri"
    items["pt"].scripts.OnClick(items["pt"], "LeftButton")
    assert g.TranslateForever.GetSetting("offlineMy") == "pt" and buttons[0].text == "Benim dilim: Portekizce"
    assert bridge.decode(screen(g)) == bridge.Frame(bridge.KIND_LANGS, 1, "pt\nen"), "masaüstü programına gider"



def _frames_of(g, kind):
    """Kuyruktaki karelerden bu türde olanların metinleri (kuyruk boşalana kadar)."""
    return [f.text for f in _collect_frames(g) if f.kind == kind]


def test_languages_are_chosen_in_the_addon_and_the_program_follows():
    lua, g = boot()
    tf, db = g.TranslateForever, g.TranslateForeverDB
    assert db.languagesSet is None and (db.offlineMy, db.offlineGame) == ("tr", "en")
    g.FireEvent("PLAYER_ENTERING_WORLD")
    g.RunTimers()
    assert _frames_of(g, bridge.KIND_LANGS) == [], "diller seçilmeden programa gönderilmez"

    # Önceki sürümden gelen: diller ilk yanıtta masaüstü programından alınır
    g.Filter("CHAT_MSG_SAY", "the weather is weird today", "Bob", 1, "Player-1-OTHER")
    g.Click(1)
    assert bridge.decode(screen(g)).text.startswith("1CL\nmy:lang\n"), "istek iki dili de ister"
    g.ReceiverPaste("[[TF:1CL:ru>de]]привет")
    drain(g)
    assert (db.offlineMy, db.offlineGame, db.languagesSet, db.bridgeFollows) == ("ru", "de", True, True)
    assert lines(g.NOTES)[-1] == ("Diller masaüstü programından alındı: Rusça > Almanca. Artık oyunda seçilir: "
                                  "TranslateForever penceresi > Ayarlar.")

    # Oyunda seçilen dil programa gider (kaçırılmasın diye bir kez daha)
    tf.SetLanguages("tr", "en")
    assert db.bridgeMy == "tr", "program yeni dile geçer: etiket de"
    assert _frames_of(g, bridge.KIND_LANGS) == ["tr\nen"]
    g.RunTimers()
    assert _frames_of(g, bridge.KIND_LANGS) == ["tr\nen"]
    assert tf.SetLanguages("tr", "xx") is False and db.offlineGame == "en"

    # Program başka dille yanıt verdi (kareyi kaçırdı): diller yeniden gönderilir, en çok 10 sn'de bir
    g.Filter("CHAT_MSG_SAY", "my cat ate the quest item", "Bob", 2, "Player-1-OTHER")
    g.Click(2)
    g.ReceiverPaste("[[TF:2CL:ru>de]]пока")
    assert _frames_of(g, bridge.KIND_LANGS) == ["tr\nen"]
    assert (db.offlineMy, db.offlineGame) == ("tr", "en"), "oyundaki seçim geçerlidir"
    g.Filter("CHAT_MSG_SAY", "see you at the old mill tomorrow", "Bob", 3, "Player-1-OTHER")
    g.Click(3)
    g.ReceiverPaste("[[TF:3CL:ru>de]]до встречи")
    assert _frames_of(g, bridge.KIND_LANGS) == []

    # Girişte (ping'den sonra) programa gönderilir
    _, again = boot()
    again.TranslateForever.SetLanguages("de", "fr")
    drain(again)
    again.RunTimers()
    drain(again)
    again.FireEvent("PLAYER_ENTERING_WORLD")
    again.RunTimers()
    sent = _collect_frames(again)
    assert [f.kind for f in sent] == [bridge.KIND_PING, bridge.KIND_LANGS] and sent[1].text == "de\nfr", sent


def test_old_desktop_program_is_told_once_to_update():
    _, g = boot()
    tf, db = g.TranslateForever, g.TranslateForeverDB
    tf.SetLanguages("tr", "ru")
    drain(g)
    g.Filter("CHAT_MSG_SAY", "the weather is weird today", "Bob", 1, "Player-1-OTHER")
    g.Click(1)
    g.ReceiverPaste("[[TF:1CL:tr]]merhaba")               # eski program: numarayı olduğu gibi, yalnızca kendi dilim
    assert db.bridgeFollows is False and lines(g.CHATLINES)[-1].endswith("merhaba")
    assert lines(g.NOTES)[-1].startswith("Masaüstü programı eski sürüm: oyunda seçtiğiniz dilleri bilmiyor")
    count = len(g.NOTES)
    g.Filter("CHAT_MSG_SAY", "my cat ate the quest item", "Bob", 2, "Player-1-OTHER")
    g.Click(2)
    g.ReceiverPaste("[[TF:2CL::s]]güle güle")               # eski program, şerit işaretiyle
    assert len(g.NOTES) == count, "bir kez söylenir"
    assert lines(g.CHATLINES)[-1].endswith("güle güle")

    box = g.NewEditBox("SAY")                            # program uymuyor: giden mesaj sözlükten gitmez
    box.text = "selam"
    g.PreSend(box)
    assert box.text == "" and _frames_of(g, bridge.KIND_OUTGOING_AUTO) == ["Say\n/s [[TF>1]]\nselam"]



def test_chat_tag_follows_the_chosen_language_at_once():
    _, g = boot()
    tf, db = g.TranslateForever, g.TranslateForeverDB
    db.bridgeMy, db.bridgeFollows = "tr", False           # eski programın son yanıtından kalan
    tf.SetLanguages("bg", "el")
    msg = g.Filter("CHAT_MSG_SAY", "the weather is weird today", "Bob", 1, "Player-1-OTHER")[1]
    assert msg.endswith("[BG]|h|r"), msg
    drain(g)
    g.RunTimers()
    drain(g)
    g.Click(1)
    g.ReceiverPaste("[[TF:1CL:tr]]bugün hava tuhaf")       # program eski: kendi dilini bildirir, etiket düzelir
    msg = g.Filter("CHAT_MSG_SAY", "my cat ate the quest item", "Bob", 2, "Player-1-OTHER")[1]
    assert msg.endswith("[TR]|h|r"), msg

    # Sonraki oturum: diller önceden seçilmişse etiket açılışta seçilen dille başlar
    _, later = boot(saved='languagesSet = true, offlineMy = "bg", offlineGame = "el", bridgeMy = "tr"')
    msg = later.Filter("CHAT_MSG_SAY", "the weather is weird today", "Bob", 1, "Player-1-OTHER")[1]
    assert msg.endswith("[BG]|h|r"), msg
    _, old = boot(saved='languagesSet = true, offlineMy = "bg", bridgeMy = "tr", bridgeFollows = false')
    msg = old.Filter("CHAT_MSG_SAY", "the weather is weird today", "Bob", 1, "Player-1-OTHER")[1]
    assert msg.endswith("[TR]|h|r"), "eski program kendi dilinde çevirir: " + msg

def test_outgoing_shortcuts_when_the_program_follows_the_addon():
    _, g = boot()
    tf, db = g.TranslateForever, g.TranslateForeverDB
    tf.SetLanguages("tr", "en")
    drain(g)
    g.RunTimers()
    drain(g)
    g.Filter("CHAT_MSG_SAY", "the weather is weird today", "Bob", 1, "Player-1-OTHER")
    g.Click(1)
    g.ReceiverPaste("[[TF:1CL:tr>en]]merhaba")            # program eklentinin dillerine uyuyor
    drain(g)
    assert db.bridgeFollows is True

    box = g.NewEditBox("PARTY")
    box.text = "selam, tank lazım"                       # sözlük cümlesi: servise sorulmadan hemen gider
    g.PreSend(box)
    assert box.text == "hello, need tank" and bridge.decode(screen(g)) is None

    box = g.NewEditBox("SAY")
    box.text = "kale kapısında buluşalım"                # sözlükte yok: program çevirir
    g.PreSend(box)
    assert box.text == ""
    box.text = typed(bridge.decode(screen(g)), "let's meet at the castle gate")      # program yazdı
    g.PreSend(box)
    drain(g)
    assert db.memory.entries["out:tr>en:kale kapısında buluşalım"] == "let's meet at the castle gate"
    box.text = "Kale kapısında buluşalım"                # aynı mesaj: bellekten
    g.PreSend(box)
    assert box.text == "let's meet at the castle gate" and bridge.decode(screen(g)) is None

    got = []                                             # pencereden çevirmek de bellekten
    assert tf.TranslateOutgoing("kale kapısında buluşalım", lambda result, *rest: got.append(result)) == "offline"
    assert got == ["let's meet at the castle gate"]

    tf.SetLanguages("tr", "ru")                          # oyun dili değişti: İngilizce çeviri kullanılmaz
    drain(g)
    g.RunTimers()
    drain(g)
    box.text = "kale kapısında buluşalım"
    g.PreSend(box)
    assert box.text == "" and bridge.decode(screen(g)).kind == bridge.KIND_OUTGOING_AUTO


def test_language_missing_from_the_dictionary_is_explained():
    _, g = boot()
    tf = g.TranslateForever
    tf.SetLanguages("ja", "en")
    slash(g, "offline")                                  # her zaman çevrimdışı
    box = g.NewEditBox("SAY")
    box.text = "selam"
    g.PreSend(box)
    assert box.text == "selam", "yazıldığı gibi gider"
    assert lines(g.NOTES)[-1] == "Japonca çevrimdışı sözlükte yok; mesajınız yazıldığı gibi gönderildi."
    g.Filter("CHAT_MSG_SAY", "the weather is weird today", "Bob", 1, "Player-1-OTHER")
    g.Click(1)
    assert lines(g.NOTES)[-1] == ("Japonca çevrimdışı sözlükte yok; gelen mesajlar yalnızca masaüstü programıyla "
                                  "çevrilir.")

    slash(g, "dict")                                     # sözlük penceresi sözlükteki bir dille açılır
    assert g.TranslateForeverDictionary.myLanguage.text == "Benim dilim: İngilizce"


def test_addon_languages_match_the_desktop_program():
    main = _bridge_main()
    lua, g = boot()
    tf = g.TranslateForever
    count = lua.eval("#TranslateForever.LANGUAGES")
    codes = [tf.LANGUAGES[i] for i in range(1, count + 1)]
    assert codes == [code for code, _, _ in main.translator.LANGUAGES], "aynı diller, aynı sırada"
    assert [tf.LanguageName(c) for c in codes] == [name for _, name, _ in main.translator.LANGUAGES]
    g.TranslateForeverDB.uiLanguage = "en"
    assert [tf.LanguageName(c) for c in codes] == [english for _, _, english in main.translator.LANGUAGES]
    assert tf.LanguageCode("ZH-tw") == "zh-TW" and tf.LanguageCode("xx") is None


def test_bridge_takes_the_languages_from_the_addon():
    import types
    main = _bridge_main()
    main.i18n.set_language("tr")
    saved, written, calls = [], [], []
    main.save_config = lambda config: saved.append((config["my_language"], config["game_language"]))
    main.config_mtime = lambda: 1
    fake = types.SimpleNamespace(config={"my_language": "tr", "game_language": "en"}, _parts={},
                                 _recent_requests={}, languages_from_game=False,
                                 _translate=lambda *args: calls.append(args),
                                 _write=lambda parts: written.extend(parts), _provider_note=lambda: ("çeviri", "note"))
    for name in ("_on_frame", "_collect_part", "_apply_game_languages"):
        setattr(fake, name, getattr(main.App, name).__get__(fake))

    fake._on_frame(bridge.Frame(bridge.KIND_LANGS, 1, "ru\nde"))
    assert (fake.config["my_language"], fake.config["game_language"]) == ("ru", "de") and fake.languages_from_game
    assert saved == [("ru", "de")] and written == [("Diller oyundaki eklentiden alındı.", "note"), ("çeviri", "note")]
    fake._on_frame(bridge.Frame(bridge.KIND_LANGS, 2, "ru\nde"))     # aynı diller: yeniden kaydedilmez
    fake._on_frame(bridge.Frame(bridge.KIND_LANGS, 3, "xx\nen"))     # tanınmayan dil: alınmaz
    assert saved == [("ru", "de")] and fake.config["my_language"] == "ru"

    fake._on_frame(bridge.Frame(bridge.KIND_REQUEST, 4, "5CL\nmy:lang\n[x]\nhello"))
    fake._on_frame(bridge.Frame(bridge.KIND_REQUEST, 5, "6L\ngame\n[x]\nhi"))
    fake._on_frame(bridge.Frame(bridge.KIND_PART, 6, "7\n1\n1\n7L\nquest\n[q]\ntext"))
    fake._on_frame(bridge.Frame(bridge.KIND_REQUEST, 7, "8\nmy:lang\n[x]\nhey"))       # eski eklenti
    assert [(c[1], c[-1]) for c in calls] == [("ru", "5CL:ru>de:c"), ("de", "6L:ru>de"), ("ru", "7L:ru>de"),
                                              ("ru", "8:ru")], calls

def test_desktop_button_says_when_the_program_is_not_running():
    lua, g = boot()
    tf = g.TranslateForever
    tf.ToggleApp()
    drain(g)
    g.RunTimers()                                    # köprü "[ping]"e yanıt vermedi
    assert lines(g.NOTES)[-1].startswith("Masaüstü programı çalışmıyor, pencere açılamadı."), lines(g.NOTES)
    count = len(g.NOTES)
    tf.ToggleApp("show")                             # kapalı olduğu biliniyor: hemen söylenir, soru yok
    assert len(g.NOTES) == count + 1 and not g.ReceiverFocused()
    tf.ToggleApp("hide")                             # gizlerken sorulmaz
    assert len(g.NOTES) == count + 1

    _, ok = boot()                                   # köprü yakın zamanda yanıt verdiyse hiç sorulmaz
    ok.Filter("CHAT_MSG_SAY", "hi", "Bob", 1, "Player-1-OTHER")
    ok.Click(1)
    ok.ReceiverPaste("[[TF:1]]selam")
    drain(ok)
    ok.TranslateForever.ToggleApp()
    advance(ok, 0.35)
    assert bridge.decode(screen(ok)) is None and lines(ok.NOTES) == []


def test_receiver_swallows_typing_and_enter_cancels():
    _, g = boot()
    g.Filter("CHAT_MSG_SAY", "the weather is weird today", "Bob", 1, "Player-1-OTHER")
    g.Click(1)
    assert g.ReceiverType("w") == "" and g.ReceiverType("ş") == "", "yazılan harfler yutulmalı"
    r = g.TranslateForeverReceiver
    r.scripts.OnEnterPressed(r)                      # kullanıcı Enter'a bastı
    assert not g.ReceiverFocused()
    assert lines(g.CHATLINES) == []


def test_stray_return_in_chat_box_is_never_sent():
    _, g = boot()
    g.Filter("CHAT_MSG_SAY", "the weather is weird today", "Bob", 1, "Player-1-OTHER")
    g.Click(1)
    box = g.NewEditBox("GUILD")
    box.text = "taslak [[TF:1]]selam"                # yanıt, kullanıcının açtığı sohbet kutusuna düştü
    g.PreSend(box)
    assert box.text == "", "çeviri sohbete gönderilmemeli"
    assert lines(g.CHATLINES) == ["|cff5fb4d6[TR]|r |cffffd100Bob:|r selam"]
    g.RunTimers()
    assert g.OPENED.text == "taslak ", "taslak sohbet kutusuna geri konmalı"

    stale = g.NewEditBox("SAY")                      # bekleyen istek yokken de gönderilmez
    stale.text = "[[TF:999]]eski yanıt"
    g.PreSend(stale)
    assert stale.text == ""


def test_own_messages_are_not_marked():
    _, g = boot()
    assert g.Filter("CHAT_MSG_SAY", "selam", "Ben", 5, "Player-1-ME") is False


def test_marker_can_be_disabled():
    _, g = boot()
    slash(g, "etiket")
    assert g.Filter("CHAT_MSG_SAY", "hello", "Other", 6, "Player-1-OTHER") is False


# ---- giden mesajlar ---------------------------------------------------------------------
def test_outgoing_is_typed_by_the_bridge_with_channel_prefix():
    cases = [
        ("WHISPER", {"tellTarget": "Jaina"}, "Whisper > Jaina\n/w Jaina [[TF>1]]\n"),
        ("WHISPER", {"tellTarget": "Dark Mage"}, "Whisper > Dark Mage\n/cw Dark Mage [[TF>1]]\n"),
        ("CHANNEL", {"channelTarget": 1}, "Channel\n/1 [[TF>1]]\n"),
        ("PARTY", {}, "Party\n/p [[TF>1]]\n"),
        ("SAY", {}, "Say\n/s [[TF>1]]\n"),
    ]
    for chat_type, attrs, head in cases:
        _, g = boot()
        box = g.NewEditBox(chat_type)
        for key, value in attrs.items():
            box[key] = value
        box.text = "selam, nasılsın? şğüöçıİ"
        g.PreSend(box)
        assert box.text == "", "Türkçe mesaj gönderilmemeli"
        frame = bridge.decode(screen(g))
        assert frame == bridge.Frame(bridge.KIND_OUTGOING_AUTO, 1, head + "selam, nasılsın? şğüöçıİ"), frame
        assert not box.active, "kutuyu eklenti açmaz; köprü Enter ile açar"

        box.text = typed(frame, "hi, how are you?")  # köprü yazdı ve Enter'a bastı
        g.PreSend(box)
        assert box.text == "hi, how are you?", "köprünün yazdığı çeviri olduğu gibi gitmeli"
        box.text = "kale kapısında buluşalım"                 # sonraki mesaj yine yakalanır
        g.PreSend(box)
        assert box.text == ""


def test_whisper_without_a_command_is_typed_to_the_same_person():
    """Battle.net fısıltısında ve adı gizli fısıltıda "/w Ad" yazılamaz: köprü satırı komutsuz yazar."""
    text = "kale kapısında buluşalım"

    def whisper(chat_type, secret):
        lua, g = boot(secrets=True)
        box = g.NewEditBox(chat_type, g.SECRET if secret else "|Kq1|k")
        frame = sent_for_translation(g, box, text)
        assert frame.kind == bridge.KIND_OUTGOING_AUTO, "panoda kalmamalı"
        assert frame.text.split("\n")[1:] == [" [[TF>1]]", text], frame
        lua.execute("NOW = NOW + 1")
        return lua, g, box, typed(frame, "let's meet at the gate")

    for chat_type, secret in (("BN_WHISPER", False), ("BN_WHISPER", True), ("WHISPER", True)):
        _, g, box, line = whisper(chat_type, secret)
        box.text = line
        g.PreSend(box)
        assert box.text == "let's meet at the gate" and lines(g.NOTES) == []

        _, g, box, line = whisper(chat_type, secret)     # o arada başka bir fısıltıya geçildi
        box.SetTellTarget(box, "Jaina")
        box.text = line
        g.PreSend(box)
        assert box.text == "" and "let's meet at the gate" in lines(g.NOTES)[-1]

        _, g, box, line = whisper(chat_type, secret)     # o arada başka bir kanala geçildi
        box.chatType = "SAY"
        box.text = line
        g.PreSend(box)
        assert box.text == "" and "let's meet at the gate" in lines(g.NOTES)[-1]

        _, g, box, line = whisper(chat_type, secret)     # köprünün Enter'ı başka bir kutuyu açtı
        other = g.NewEditBox(chat_type, "Jaina")
        other.text = line
        g.PreSend(other)
        assert other.text == "" and len(g.NOTES) == 1

    _, g, box, line = whisper("BN_WHISPER", False)       # aynı kişi yeniden seçildi: gider
    box.SetTellTarget(box, "|Kq1|k")
    box.text = line
    g.PreSend(box)
    assert box.text == "let's meet at the gate" and lines(g.NOTES) == []


# ---- savaşta ve maçta sohbet kilidi --------------------------------------------------------
# Oyunun kuralı (Forever 1.60.1, Warsong): kilitliyken bir eklentinin kutuya koyduğu metin gitmez. Enter(kutu, satır):
# satır klavyeden yazılıp Enter'a basılır; döner: giden metin, "HELD" (eklenti tuttu) ya da "BLOCKED" (oyun engelledi).
CHAT_LOCK = r"""
LOCKED = false
Enum = Enum or {}
Enum.AddOnRestrictionType = { Combat = 0, PvPMatch = 3, Chat = 5 }
C_RestrictedActions = { IsAddOnRestrictionActive = function(kind) return LOCKED and kind == 5 end }
function Enter(box, line)
    local touched = false
    box.SetText = function(self, text) self.text = text; touched = true end
    box.text = line
    PreSend(box)
    if box.text == "" then return "HELD" end
    if touched and (LOCKED or COMBAT) then return "BLOCKED" end
    return box.text
end
"""
GATE = "kale kapısında buluşalım"


def locked_boot(locked=True, **kwargs):
    lua, g = boot(**kwargs)
    lua.execute(CHAT_LOCK)
    g.LOCKED = locked
    return lua, g


def test_messages_are_translated_in_a_match_without_touching_the_text():
    for start in ("LOCKED = true", "COMBAT = true"):         # maç ve boss; savaş
        lua, g = locked_boot(False)
        lua.execute(start + "; IN_GROUP = true")
        box = g.NewEditBox("INSTANCE_CHAT")
        for source, line in ((GATE, "let's meet at the gate"), ("bayrak bende", "I have the flag … “go”")):
            assert g.Enter(box, source) == "HELD"
            frame = _collect_frames(g)[-1]
            assert frame.kind == bridge.KIND_OUTGOING_AUTO
            assert frame.text == "Instance\n/i\n" + source, "işaret konmaz: silmek metne dokunmaktır"
            assert g.Enter(box, typed(frame, line)) == line, "köprünün yazdığı satıra dokunulmadan gider"
        item = "|cff1eff00|Hitem:123::|h[Arcanite Bar]|h|r"
        assert g.Enter(box, "kimde var " + item + " lazım") == "HELD"
        line = typed(_collect_frames(g)[-1], "who has [Arcanite Bar]")
        assert g.Enter(box, line) == line, "bağlantı geri konamaz: o da metne dokunmaktır"
        assert lines(g.NOTES) == [] and g.OPENED is None

    lua, g = locked_boot(False)                              # kilit yokken eskisi gibi: numaralı işaret
    assert g.Enter(g.NewEditBox("SAY"), GATE) == "HELD"
    assert _collect_frames(g)[-1].text == "Say\n/s [[TF>1]]\n" + GATE
    lua, g = boot()                                          # Classic Era: savaşta da kısıtlama yok
    lua.execute("COMBAT = true")
    assert sent_for_translation(g, g.NewEditBox("SAY"), GATE).text == "Say\n/s [[TF>1]]\n" + GATE
    lua, g = locked_boot(False)                              # işlev orada da var; savaş tek başına kilit sayılmaz
    lua.execute("COMBAT = true; WOW_PROJECT_ID = 2; WOW_PROJECT_CLASSIC = 2")
    assert sent_for_translation(g, g.NewEditBox("SAY"), GATE).text == "Say\n/s [[TF>1]]\n" + GATE
    assert g.TranslateForever.PutInChat("Ready!") is True
    g.LOCKED = True                                          # oyun kısıtlamayı kendisi bildirirse yine uyulur
    assert g.TranslateForever.PutInChat("Ready!") is False


def test_known_messages_go_through_the_program_in_a_match():
    lua, g = locked_boot(False, saved='languagesSet = true, bridgeFollows = true, offlineMy = "tr", offlineGame = "en"')
    box = g.NewEditBox("PARTY")
    assert g.Enter(box, "selam, tank lazım") == "hello, need tank", "kilit yokken hemen gider"
    g.LOCKED = True
    assert g.Enter(box, "selam, tank lazım") == "HELD"
    frame = _collect_frames(g)[-1]
    assert frame.kind == bridge.KIND_OUTGOING_AUTO and frame.text.endswith("selam, tank lazım")


def test_line_that_needs_a_change_in_a_match_is_typed_again_by_the_program():
    def again(g, box, line, expected):
        assert g.Enter(box, line) == "HELD"
        frame = _collect_frames(g)[-1]
        assert frame == bridge.Frame(bridge.KIND_TYPE, frame.seq, expected), frame
        plain = expected.split(" ", 1)[1]
        assert g.Enter(box, plain) == plain, "ikinci yazılışında dokunulmaz"

    _, g = locked_boot(False)
    box = g.NewEditBox("INSTANCE_CHAT")
    assert g.Enter(box, GATE) == "HELD"
    frame = _collect_frames(g)[-1]
    g.LOCKED = True                                          # çeviri beklenirken maç başladı
    again(g, box, typed(frame, "let's meet at the gate"), "/i let's meet at the gate")
    again(g, box, "[[TF>]]from the window", "/i from the window")
    again(g, box, "!selam millet", "/i selam millet")
    slash(g, "gonder")                                       # tuş gönderimi kapalı: yazacak kimse yok
    assert g.Enter(box, "!selam millet") == "!selam millet", "engellenmektense işaretiyle gider"


def test_whisper_to_a_hidden_name_in_a_match_reaches_only_that_person():
    for same in (True, False):
        lua, g = locked_boot(secrets=True)
        box = g.NewEditBox("WHISPER", g.SECRET)
        assert g.Enter(box, GATE) == "HELD"
        frame = _collect_frames(g)[-1]
        assert frame.text.split("\n")[1:] == ["", GATE], frame
        lua.execute("NOW = NOW + 1")
        if not same:
            box.SetTellTarget(box, "Jaina")
        sent = g.Enter(box, "let's meet at the gate")
        assert sent == ("let's meet at the gate" if same else "HELD")
        assert len(g.NOTES) == (0 if same else 1)

    whisper = g.NewEditBox("WHISPER", g.SECRET)              # çevirisi hiç gelmeyen fısıltı sonraki mesajı tutmamalı
    assert g.Enter(whisper, GATE) == "HELD"
    lua.execute("NOW = NOW + 8")
    slash(g, "gonder")
    assert g.Enter(g.NewEditBox("SAY"), GATE) == "HELD"
    assert g.Enter(g.NewEditBox("SAY"), "let's meet at the gate") == "let's meet at the gate"


def test_hidden_whisper_that_cannot_be_typed_again_in_a_match_is_shown():
    """Çeviri beklenirken savaş başladı ve satır yeniden yazdırılamıyor: engellenip kaybolmaz."""
    _, g = locked_boot(False, secrets=True)
    box = g.NewEditBox("WHISPER", g.SECRET)
    assert g.Enter(box, GATE) == "HELD"
    frame = _collect_frames(g)[-1]
    g.LOCKED = True
    assert g.Enter(box, typed(frame, "let's meet at the gate")) == "HELD"
    assert lines(g.NOTES)[-1].endswith("let's meet at the gate") and g.OPENED is None


def test_open_chat_box_is_not_closed_by_the_addon_in_a_match():
    for locked in (True, False):
        lua, g = locked_boot(locked)
        box = g.NewEditBox("PARTY")
        assert g.Enter(box, GATE) == "HELD"
        frame = _collect_frames(g)[-1]
        assert g.Enter(box, typed(frame, "let's meet at the gate")) == "let's meet at the gate"    # program çalışıyor
        lua.execute("NOW = NOW + 1")
        assert g.Enter(box, "ikinci mesajım burada") == "HELD"
        lua.execute("ACTIVE = NewEditBox('PARTY'); ACTIVE.text = ''; DEACTIVATED = nil; OPENED = nil")
        g.RunTimers()                                        # satırı yazamadı; oyuncunun boş kutusu açık
        assert (g.DEACTIVATED is None) is locked and (g.OPENED is None) is locked
        assert any("ikinci mesajım burada" in note for note in lines(g.NOTES)) is locked, lines(g.NOTES)


def test_without_the_program_a_message_goes_as_typed_in_a_match():
    _, g = locked_boot(saved="offlineAlways = true")
    box = g.NewEditBox("PARTY")
    assert g.Enter(box, "tekrar merhaba") == "tekrar merhaba", "çevrilmiş metni oyun engellerdi"
    assert "yazıldığı gibi gönderildi" in lines(g.NOTES)[-1]
    assert g.Enter(box, "ok") == "ok" and len(g.NOTES) == 1, "çevirisi aynı olan mesajda bildirim yok"
    g.LOCKED = False
    assert g.Enter(box, "tekrar merhaba") == "again hello"


def test_chat_box_is_not_opened_by_the_addon_in_a_match():
    lua, g = locked_boot()
    tf = g.TranslateForever
    assert tf.PutInChat("Ready!") is False and g.OPENED is None
    assert lines(g.NOTES)[-1].endswith("Ready!")

    box = g.NewEditBox("PARTY")                              # köprü yazmadı: mesaj kaybolmaz, bildirilir
    assert g.Enter(box, "qwzx") == "HELD"
    g.RunTimers()
    assert g.OPENED is None
    notes = lines(g.NOTES)
    assert any(note.endswith("qwzx") for note in notes)
    assert not any("kutusuna kondu" in note or "geri kondu" in note for note in notes), notes

    lua.execute("NOW = NOW + 40")                            # program yine yanıt vermedi: kısa bildirim de yanıltmasın
    for _ in range(2):
        tf.Test()                                            # "kapalı" bilgisini siler
        assert g.Enter(box, "qwzx") == "HELD"
        g.RunTimers()
    notes = lines(g.NOTES)
    assert not any("kutusuna kondu" in note or "geri kondu" in note for note in notes), notes

    g.LOCKED = False
    assert tf.PutInChat("Ready!") is True and g.OPENED.text == "Ready!"


def test_message_blocked_by_the_game_is_recorded_and_explained():
    lua, g = locked_boot()
    lua.execute('function issecurevariable(name) return false, "OtherAddon" end')
    g.FireEvent("ADDON_ACTION_BLOCKED", "OtherAddon", "UNKNOWN()")
    assert g.TranslateForeverDB.errors is None and lines(g.NOTES) == [], "başka eklentinin engeli bizim değil"
    g.FireEvent("ADDON_ACTION_BLOCKED", "TranslateForever", "UNKNOWN()")
    assert "/reload" in lines(g.NOTES)[-1]
    first = g.TranslateForeverDB.errors[1]
    assert first.endswith("ADDON_ACTION_BLOCKED UNKNOWN(), chat locked, box: OtherAddon"), first
    g.LOCKED = False
    g.FireEvent("ADDON_ACTION_FORBIDDEN", "TranslateForever", "UNKNOWN()")
    assert len(g.NOTES) == 1 and len(g.TranslateForeverDB.errors) == 2, "sohbetle ilgisi belli değil: yalnızca kaydedilir"
    g.FireEvent("ADDON_ACTION_BLOCKED", "TranslateForever", "SendChatMessage()")
    assert len(g.NOTES) == 2


def test_pass_window_expires():
    lua, g = boot()
    box = g.NewEditBox("SAY")
    box.text = "kale kapısında buluşalım"
    g.PreSend(box)
    lua.execute("NOW = NOW + 7")                     # köprü 6 sn içinde yazmadı
    box.text = "tekrar merhaba"
    g.PreSend(box)
    assert box.text == "", "süre dolunca sıradaki mesaj yine çevrilmeli"


def test_clipboard_mode_when_key_sending_is_off():
    _, g = boot()
    slash(g, "gonder")
    box = g.NewEditBox("SAY")
    box.text = "kale kapısında buluşalım"
    g.PreSend(box)
    assert bridge.decode(screen(g)) == bridge.Frame(bridge.KIND_OUTGOING, 1, "Say\nkale kapısında buluşalım")
    box.text = "hello"                               # kullanıcı Enter, Ctrl+V, Enter yaptı
    g.PreSend(box)
    assert box.text == "hello", "elle yapıştırılan çeviri olduğu gibi gitmeli"


def test_item_and_quest_links_are_not_translated():
    item = "|cff0070dd|Hitem:15210::::::::12:::::::|h[Speedsteel Rapier]|h|r"
    quest = "|cnIQ1:|Hquest:783:1|h[A Threat Within]|h|r"
    _, g = boot()
    box = g.NewEditBox("GUILD")
    box.text = item                                  # yalnızca bağlantı: çevrilmeden olduğu gibi gider
    g.PreSend(box)
    assert box.text == item
    assert screen(g) is None or bridge.decode(screen(g)) is None, "köprüye istek gitmemeli"

    box.text = "bu kılıç kimde var " + item + " ve " + quest + " görevi"
    g.PreSend(box)
    assert box.text == ""
    frame = bridge.decode(screen(g))
    assert "[Speedsteel Rapier]" in frame.text and "|H" not in frame.text, frame
    box.text = typed(frame, "who has this sword [Speedsteel Rapier] and the [A Threat Within] quest")
    g.PreSend(box)                                   # köprünün yazdığı çeviri: adlar yine bağlantı olur
    assert box.text == "who has this sword " + item + " and the " + quest + " quest", box.text

    tf = g.TranslateForever
    assert tf.RestoreLinks("[Speedsteel Rapier] lazım", item + " needed") == item + " lazım"
    assert tf.RestoreLinks("translated name", item) == "translated name"

    # Gelen mesaj: yalnızca bağlantıysa dil bağlantısı eklenmez, metin varsa eklenir.
    assert g.Filter("CHAT_MSG_GUILD", item, "Bob", 51, "Player-1-OTHER") is False
    assert g.Filter("CHAT_MSG_GUILD", "selling " + item, "Bob", 52, "Player-1-OTHER") is not False


def test_raw_prefix_auto_off_and_non_chat_types():
    _, g = boot()
    box = g.NewEditBox("SAY")
    box.text = "!gg"
    g.PreSend(box)
    assert box.text == "gg"

    other = g.NewEditBox("VOICE_TEXT")
    other.text = "merhaba"
    g.PreSend(other)
    assert other.text == "merhaba"

    slash(g, "auto")
    box.text = "merhaba"
    g.PreSend(box)
    assert box.text == "merhaba", "auto kapalıyken dokunulmamalı"
    assert bridge.decode(screen(g)) is None


# ---- pencere ve komutlar ----------------------------------------------------------------
def test_window_builds_and_toggles():
    _, g = boot()
    slash(g, "")
    frame = g.TranslateForeverFrame
    assert frame.shown and frame.scale == 1
    assert frame.toChat.on is False, "çeviri yokken Sohbete yaz pasif olmalı"
    slash(g, "")
    assert not g.TranslateForeverFrame.shown
    assert lines(g.UISpecialFrames) == ["TranslateForeverFrame"]
    g.TranslateForever_OnAddonCompartmentClick()
    assert g.TranslateForeverFrame.shown


# PWui Forever'ın sahtesi: tema açıkken verilen rengi PWUI.shade ile koyulaştırır (nil: tema kapalı). Asıl eklentide
# OnChange yalnızca girişten sonra hemen çağırır; burada dosyalar yüklenirken de çağırması sakıncasız.
PWUI_STUB = r"""
PWUI = { shade = 0.5, listeners = {}, windows = {}, areas = {} }
PWui = {
    Color = function(area, r, g, b)
        PWUI.areas[area] = true
        local k = PWUI.shade or 1
        return r * k, g * k, b * k
    end,
    OnChange = function(fn) PWUI.listeners[#PWUI.listeners + 1] = fn; fn() end,
    Window = function(frame) PWUI.windows[#PWUI.windows + 1] = frame end,
}
function PWuiChange(shade) PWUI.shade = shade; for _, fn in ipairs(PWUI.listeners) do fn() end end
"""


def _open_boxes(lua, g):
    """İki pencereyi ve bir ipucu kutusunu açar; kenarlık rengi verilmiş her kutunun rengini döndürür."""
    slash(g, "")
    slash(g, "sozluk")
    return lua.eval("""(function()
        local out = {}
        for _, f in ipairs(FRAMES) do
            local c = rawget(f, "border")
            if c then out[#out + 1] = string.format("%.3f %.3f %.3f %.0f", c[1], c[2], c[3], c[4]) end
        end
        return out
    end)()""")


def test_box_borders_keep_their_own_colour_without_pwui():
    lua, g = boot()
    colours = lines(_open_boxes(lua, g))
    assert len(colours) > 3 and set(colours) == {"0.600 0.550 0.420 1"}


def test_box_borders_and_windows_follow_the_theme_of_pwui():
    lua, g = boot(before=PWUI_STUB)
    colours = lines(_open_boxes(lua, g))
    assert len(colours) > 3 and set(colours) == {"0.300 0.275 0.210 1"}
    assert dict(g.PWUI.areas) == {"windows": True}
    assert lua.eval("#PWUI.windows == 2 and PWUI.windows[1] == TranslateForeverFrame "
                    "and PWUI.windows[2] == TranslateForeverDictionary")

    for shade, expected in ((0.25, "0.150 0.138 0.105 1"), (None, "0.600 0.550 0.420 1")):   # değişti, kapandı
        g.PWuiChange(shade)
        assert set(lines(_open_boxes(lua, g))) == {expected}


def _click_minimap(g, mouse="LeftButton", shift=False):
    button = g.TranslateForeverMinimapButton
    g.SHIFT = shift
    button.scripts.OnClick(button, mouse)
    g.SHIFT = False


def test_minimap_button_is_hidden_with_shift_click_and_brought_back():
    # A new install (language None) and a player who updates, with and without secret values (Forever and Retail / Classic Era).
    for language, secrets in (("tr", False), ("en", True), (None, False), (None, True)):
        _, g = boot(language=language, secrets=secrets)
        tf, button = g.TranslateForever, g.TranslateForeverMinimapButton
        assert button.shown and tf.GetSetting("minimap") is True, "shown until the player hides it"
        _click_minimap(g)
        assert g.TranslateForeverFrame.shown, "a left click opens the window"
        _click_minimap(g)
        assert not g.TranslateForeverFrame.shown, "and closes it"

        prints = len(g.PRINTS)
        _click_minimap(g, shift=True)
        assert not button.shown and g.TranslateForeverDB.minimap is False, "Shift + left click hides it"
        assert not g.TranslateForeverFrame.shown, "and opens nothing"
        said = lines(g.PRINTS)[prints:]
        assert len(said) == 1 and "/tf minimap" in said[0], said
        box = "Minimap düğmesini göster" if language == "tr" else "Show the minimap button"
        assert box in said[0], said

        tf.SetSetting("auto", True)                  # another setting changes: it stays hidden
        assert not button.shown
        slash(g, "minimap")
        assert button.shown and g.TranslateForeverDB.minimap is True, "the slash command brings it back"
        slash(g, "minimap")
        assert not button.shown, "and hides it"


def test_minimap_button_right_click_still_opens_the_desktop_window():
    for shift in (False, True):
        _, g = boot()
        _click_minimap(g, "RightButton", shift)
        assert bridge.decode(screen(g)).kind == bridge.KIND_APP_TOGGLE
        assert g.TranslateForeverMinimapButton.shown


def test_minimap_button_stays_hidden_in_the_next_session_and_keeps_its_place():
    _, g = boot(saved="minimap = false, minimapAngle = 90")
    button = g.TranslateForeverMinimapButton
    assert not button.shown and g.TranslateForeverDB.minimapAngle == 90
    slash(g, "minimap")
    assert button.shown and abs(button.cx) < 1e-9 and abs(button.cy - 76) < 1e-9, (button.cx, button.cy)


def test_minimap_button_starts_at_160_degrees_and_a_saved_angle_is_kept():
    # A new install, a player who never dragged the button, and one who left it at the old start (215).
    for language, saved, angle in ((None, "", 160), ("tr", "", 160), ("tr", "minimapAngle = 215", 215)):
        _, g = boot(language=language, saved=saved)
        button = g.TranslateForeverMinimapButton
        x, y = 76 * math.cos(math.radians(angle)), 76 * math.sin(math.radians(angle))
        assert abs(button.cx - x) < 1e-6 and abs(button.cy - y) < 1e-6, (angle, button.cx, button.cy)
        assert g.TranslateForeverDB.minimapAngle == (angle if saved else None), "saved only when it is dragged"


def test_minimap_button_has_a_box_in_the_window_and_on_the_options_page():
    lua, g = boot()
    button = g.TranslateForeverMinimapButton
    slash(g, "")
    g.TranslateForeverOptions.scripts.OnShow(g.TranslateForeverOptions)
    key_of = lua.eval("function(f) return rawget(f, 'key') end")
    boxes = [f for f in g.FRAMES.values() if key_of(f) == "minimap"]
    assert len(boxes) == 2 and all(box.checked is True for box in boxes)
    for box in boxes:
        box.checked = False
        box.scripts.OnClick(box)
        assert not button.shown and not any(other.checked for other in boxes), "both boxes follow the setting"
        box.checked = True
        box.scripts.OnClick(box)
        assert button.shown and all(other.checked for other in boxes)
    _click_minimap(g, shift=True)
    assert not any(box.checked for box in boxes), "hidden with a click: the boxes are cleared"


def test_minimap_button_tooltip_names_every_click():
    expected = {
        "tr": ["TranslateForever", "Sol tık: pencere", "Sağ tık: masaüstü penceresi", "Shift+sol tık: düğmeyi gizle",
               "Sürükle: düğmeyi taşı"],
        "en": ["TranslateForever", "Left-click: window", "Right-click: desktop window", "Shift+left-click: hide the button",
               "Drag: move the button"],
    }
    for language, tip in expected.items():
        _, g = boot(language=language)
        before = len(g.FONTSTRINGS)
        button = g.TranslateForeverMinimapButton
        button.scripts.OnEnter(button)
        assert [fs.text for fs in lines(g.FONTSTRINGS)[before:]] == tip


def test_wheel_key_is_not_changed_in_combat():
    """Savaşta SetBinding engellenir ve oyun "eklenti engellendi" uyarısı gösterirdi."""
    lua, g = boot()
    lua.execute("""
        BLOCKED = 0
        local bind = SetBinding
        function SetBinding(...) if COMBAT then BLOCKED = BLOCKED + 1 else bind(...) end end
        SetBinding("F7", "TRANSLATEFOREVER_WHEEL")
    """)
    slash(g, "")
    handler = lua.eval("function(f) return rawget(f.scripts, 'OnClick') end")
    button = next(f for f in g.FRAMES.values() if f.text == "F7" and handler(f))
    warned = "Savaştayken tuş atanamaz."

    g.COMBAT = True
    button.scripts.OnClick(button, "RightButton")    # sağ tık: atamayı kaldır
    assert g.BLOCKED == 0 and g.BINDINGS.TRANSLATEFOREVER_WHEEL == "F7" and lines(g.NOTES)[-1] == warned
    g.COMBAT = False
    button.scripts.OnClick(button, "LeftButton")     # tuş beklenirken savaş başladı
    assert button.text == "Bir tuşa basın..."
    g.COMBAT = True
    count = len(g.NOTES)
    button.scripts.OnKeyDown(button, "F8")
    assert g.BLOCKED == 0 and g.BINDINGS.TRANSLATEFOREVER_WHEEL == "F7", "tuş değişmez"
    assert len(g.NOTES) == count + 1 and lines(g.NOTES)[-1] == warned
    assert button.text == "F7" and button.scripts.OnKeyDown is None, "düğme tuş beklemeyi bırakır"

    g.COMBAT = False                                 # savaş dışında ikisi de çalışır
    button.scripts.OnClick(button, "LeftButton")
    button.scripts.OnKeyDown(button, "F8")
    assert g.BINDINGS.TRANSLATEFOREVER_WHEEL == "F8"
    button.scripts.OnClick(button, "RightButton")
    assert g.BINDINGS.TRANSLATEFOREVER_WHEEL is None


def test_dragging_the_minimap_button_saves_once():
    lua, g = boot()
    button, db = g.TranslateForeverMinimapButton, g.TranslateForeverDB
    lua.execute('SAVES = 0; TranslateForever.On("settings", function() SAVES = SAVES + 1 end)')
    button.scripts.OnDragStart(button)
    for step in range(50):                           # every save refreshes all windows: not once per frame
        g.CURSOR_X, g.CURSOR_Y = 900 + step, 1300
        button.scripts.OnUpdate(button)
    assert g.SAVES == 0 and db.minimapAngle is None and abs(button.cy) > 70, "the button still follows the cursor"
    button.scripts.OnDragStop(button)
    assert g.SAVES == 1 and abs(db.minimapAngle - math.degrees(math.atan2(400, 49))) < 1e-6
    button.scripts.OnDragStop(button)
    assert g.SAVES == 1, "nothing was dragged: nothing to save"

    button.scripts.OnDragStart(button)               # hidden while it is dragged: the angle is not lost
    g.CURSOR_X, g.CURSOR_Y = 1300, 900
    button.scripts.OnUpdate(button)
    button.scripts.OnHide(button)
    assert button.scripts.OnUpdate is None and abs(db.minimapAngle) < 1e-6


def test_minimap_button_is_dragged_round_the_minimap():
    lua, g = boot()
    button = g.TranslateForeverMinimapButton

    def drag(x, y):
        g.CURSOR_X, g.CURSOR_Y = x, y
        button.scripts.OnDragStart(button)
        button.scripts.OnUpdate(button)
        button.scripts.OnDragStop(button)
        assert button.scripts.OnUpdate is None
        return button.cx, button.cy

    x, y = drag(900, 1300)                           # straight above the middle of the minimap (900, 900)
    assert abs(g.TranslateForeverDB.minimapAngle - 90) < 1e-6 and abs(x) < 1e-6 and abs(y - 76) < 1e-6
    x, y = drag(1300, 1300)
    assert abs(x - y) < 1e-6 and abs(x - 76 * 0.5 ** 0.5) < 1e-6, "on the circle"
    lua.execute('function GetMinimapShape() return "SQUARE" end')
    x, y = drag(1300, 1300)
    assert 60 < x <= 76 and abs(x - y) < 1e-6, "a square minimap: out in its corner"

    button.scripts.OnDragStart(button)               # hidden while it is dragged: it lets go of the cursor
    button.scripts.OnHide(button)
    assert button.scripts.OnUpdate is None


def test_window_translate_and_put_in_chat():
    _, g = boot()
    got = []
    how = g.TranslateForever.TranslateOutgoing("bir dakika bekleyin", lambda result: got.append(result))
    assert how == "request"
    assert bridge.decode(screen(g)) == bridge.Frame(bridge.KIND_REQUEST, 1, "1CL\ngame\n[pencere] sen\nbir dakika bekleyin")
    g.ReceiverPaste("[[TF:1]]wait a minute")
    assert got == ["wait a minute"]

    g.TranslateForever.PutInChat("wait a minute")    # "Sohbete yaz": gönderirken yeniden çevrilmez
    box = g.OPENED
    g.PreSend(box)
    assert box.text == "wait a minute"


def test_dictionary_sentences_skip_the_service_only_when_incoming():
    _, g = boot()
    offline = g.TranslateForever.Offline
    phrase = lambda text, a="tr", b="en": offline.Translate(text, a, b)[5]
    for text in ("selam", "selam, nasılsın", "teşekkürler", "inv atar mısın", "çantam dolu", "tank ve healer lazım"):
        assert phrase(text), text
    assert phrase("need tank for sm", "en", "tr") and phrase("ty", "en", "tr")
    for text in ("ben çok iyi", "bir dakika bekleyin", "tekrar merhaba", "Ahmet gel", "kale kapısında buluşalım"):
        assert not phrase(text), "sözcük sözcük dizilen ya da bilinmeyen sözcüklü çeviri: " + text

    # giden: köprü açıkken sözlük kullanılmaz. Oyun dilini köprü seçer ve eklenti onu bilmez: köprüde
    # Rusça seçiliyken sözlüğün oyun dili (İngilizce) "selam"ı "hello" diye gönderiyordu.
    assert g.TranslateForever.GetSetting("offlineGame") == "en"
    box = g.NewEditBox("PARTY")
    box.text = "selam, nasılsın"
    g.PreSend(box)
    frame = bridge.decode(screen(g))
    assert box.text == "" and frame.kind == bridge.KIND_OUTGOING_AUTO and frame.text.endswith("\n/p [[TF>1]]\nselam, nasılsın"), frame
    box.text = typed(frame, "привет, как дела")       # köprü kendi oyun diline çevirip yazdı
    g.PreSend(box)
    assert box.text == "привет, как дела"
    drain(g)

    # gelen: tıklanınca köprüye sorulmaz (hedef kendi dilim; köprü onu bildirir)
    g.Filter("CHAT_MSG_SAY", "need tank for sm", "Bob", 31, "Player-1-OTHER")
    g.Click(31)
    assert bridge.decode(screen(g)) is None and not g.ReceiverFocused()
    assert lines(g.CHATLINES)[-1] == "|cff5fb4d6[TR]|r |cffffd100Bob:|r sm için tank lazım |cff999999(sözlük)|r"

    # pencere ve hazır mesaj da köprüye gider
    got = []
    assert g.TranslateForever.TranslateOutgoing("teşekkürler", lambda result, *rest: got.append(result)) == "request"
    frame = bridge.decode(screen(g))
    assert frame.kind == bridge.KIND_REQUEST and frame.text.split("\n")[1:4:2] == ["game", "teşekkürler"], frame
    g.ReceiverPaste("[[TF:%s]]спасибо" % frame.text.split("\n")[0])
    drain(g)
    assert got == ["спасибо"]

    # köprünün "kendi dilim"i sözlükte yoksa gelen sözlük cümlesi de köprüye gider
    g.TranslateForever.SetSetting("bridgeMy", "ja")
    g.Filter("CHAT_MSG_SAY", "need tank for sm", "Bob", 32, "Player-1-OTHER")
    g.Click(32)
    assert bridge.decode(screen(g)).kind == bridge.KIND_REQUEST


def test_bridge_translations_are_kept_in_the_memory():
    _, g = boot()
    tf = g.TranslateForever
    plain = "kale kapısında buluşalım"
    box = g.NewEditBox("SAY")
    frame = sent_for_translation(g, box, plain)
    assert frame.text == "Say\n/s [[TF>1]]\n" + plain
    box.text = typed(frame, "let's meet at the castle gate")     # köprü yazdı
    g.PreSend(box)
    assert tf.MemoryCount() == 1

    # Giden mesaj bellekten gelmez: köprünün oyun dili o arada değişmiş olabilir (İngilizce saklanan
    # çeviri, köprüde Rusça seçiliyken yine İngilizce giderdi). Köprü yeniden çevirir, bellek güncellenir.
    frame = sent_for_translation(g, box, "Kale  kapısında buluşalım ")   # büyük harf ve boşluk farkı aynı mesajdır
    box.text = typed(frame, "встретимся у ворот замка")                  # (köprüye gitti)
    g.PreSend(box)
    assert tf.MemoryCount() == 1

    # gelen mesaj: köprünün çevirisi saklanır, aynı mesaj başka satırda bellekten gelir
    g.Filter("CHAT_MSG_SAY", "the weather is weird today", "Bob", 41, "Player-1-OTHER")
    g.Click(41)
    g.ReceiverPaste("[[TF:1]]bugün hava tuhaf")
    drain(g)
    g.Filter("CHAT_MSG_SAY", "the weather is weird today", "Ann", 42, "Player-1-OTHER")
    g.Click(42)
    assert bridge.decode(screen(g)) is None
    assert lines(g.CHATLINES)[-1] == "|cff5fb4d6[TR]|r |cffffd100Ann:|r bugün hava tuhaf |cff999999(bellek)|r"
    assert tf.MemoryCount() == 2

    # pencereden çevrilen de saklanır; yeniden çevrilince yine köprüye gider
    got = []
    tf.TranslateOutgoing("akşam baskına katılacak mısın", lambda result, *rest: got.append(result))
    g.ReceiverPaste("[[TF:2]]will you join the raid tonight")
    drain(g)
    assert tf.TranslateOutgoing("akşam baskına katılacak mısın", lambda result, *rest: got.append(result)) == "request"
    g.ReceiverPaste("[[TF:3]]will you join the raid tonight")
    drain(g)
    assert got == ["will you join the raid tonight"] * 2 and tf.MemoryCount() == 3

    # bağlantı içeren mesaj saklanmaz
    link = "|cff1eff00|Hitem:123::|h[Arcanite Bar]|h|r"
    frame = sent_for_translation(g, box, "kalede " + link + " satan var mı acaba ki")
    box.text = typed(frame, "anyone selling [Arcanite Bar]")
    g.PreSend(box)
    assert box.text == "anyone selling " + link and tf.MemoryCount() == 3

    # pencerenin Ayarlar sekmesinde sayısı ve iki tıklamayla temizleme
    slash(g, "")
    frame = g.TranslateForeverFrame
    frame.RefreshPages()
    assert frame.memory.text == "Kayıtlı: 3 çeviri"
    frame.clearMemory.scripts.OnClick(frame.clearMemory, "LeftButton")
    assert tf.MemoryCount() == 3, "tıklama yalnızca onay penceresini açar"
    popup = g.POPUPS[len(g.POPUPS)]
    assert popup.name == "TRANSLATEFOREVER_CLEAR_MEMORY" and "3 çeviri silinsin mi?" in popup.text
    g.StaticPopupDialogs[popup.name].OnAccept()
    assert tf.MemoryCount() == 0 and frame.memory.text == "Kayıtlı: 0 çeviri"

    # pencere açıkken yeni çeviri kaydedilince sayaç kendiliğinden güncellenir
    request = sent_for_translation(g, box, plain)
    box.text = typed(request, "let's meet at the castle gate")
    g.PreSend(box)
    assert frame.memory.text == "Kayıtlı: 1 çeviri"


HYPHEN = "\u2011"                                  # bölünmez tire: oyunun yazı tipinde yok, kutu görünür


def test_characters_the_game_font_lacks_are_replaced():
    main = _bridge_main()
    translator = main.translator
    _, g = boot()
    tf = g.TranslateForever
    # program ile eklenti aynı karakterleri aynı şeye çevirir; ötekilere dokunulmaz
    for code in [*range(0xA0, 0x3100), 0xFEFF]:
        assert tf.GameText("a%sb" % chr(code)) == translator.game_text("a%sb" % chr(code)), hex(code)
    kept = "that\u2019s \u201cfine\u201d \u2014 ok\u2026 şğıİ привет 中文 \u00a0x"
    assert tf.GameText(kept) == kept and translator.game_text(kept) == kept

    # köprünün sohbet kutusuna yazdığı çeviri: düz tireyle gider ve belleğe öyle yazılır
    box = g.NewEditBox("PARTY")
    frame = sent_for_translation(g, box, "kimse yarım kalan zindana gelmez")
    box.text = typed(frame, "nobody will show up for the half%sdone dungeon" % HYPHEN)
    g.PreSend(box)
    assert box.text == "nobody will show up for the half-done dungeon"
    assert list(g.TranslateForeverDB.memory.entries.values()) == [box.text]
    drain(g)

    # masaüstü penceresinden yazılan ve eklentiye geri dönen çeviriler
    box.text = "[[TF>]]half%sdone" % HYPHEN
    g.PreSend(box)
    assert box.text == "half-done"
    got = []
    tf.TranslateOutgoing("yarım kalmış bir iş", lambda result, *rest: got.append(result))
    g.ReceiverPaste("[[TF:1]]half%sdone job" % HYPHEN)
    assert got == ["half-done job"], got


def test_bad_characters_saved_by_older_versions_are_cleaned():
    _, g = boot(saved='''memory = { order = { "out:tr:yarım" }, entries = { ["out:tr:yarım"] = "half%sdone" } },
        userPhrases = { { tr = "yarım kalmış", en = "half%sdone" } }''' % (HYPHEN, HYPHEN))
    assert g.TranslateForeverDB.memory.entries["out:tr:yarım"] == "half-done"
    assert g.TranslateForeverDB.userPhrases[1].en == "half-done"


def test_program_sends_only_characters_the_game_can_show():
    translator = _bridge_main().translator
    settings = {"provider": "openai", "openai": {"base_url": "http://localhost:1/v1", "model": "x"}}
    original = translator.openai_compatible
    translator.openai_compatible = lambda *args, **kw: "a half%sdone\u202fdungeon\n\nNext" % HYPHEN
    try:
        tool = translator.Translator(settings)
        assert tool.translate("yarım", "en") == "a half-done dungeon\n\nNext"
        assert tool.translate_quest("yarım", "en") == "a half-done dungeon\n\nNext", "paragraflar korunur"
    finally:
        translator.openai_compatible = original


# ---- masaüstü programının çeviri servisleri ----------------------------------------------
ACCOUNT = "0123456789abcdef0123456789abcdef"
seen_versions = []                                 # _ai_server'a gelen anthropic-version başlıkları


def _ai_server(status=200, answer="hello", headers=(), reply=None):
    """OpenAI uyumlu sahte servis; gelen istekleri (yol, anahtar, gövde) biriktirir. reply: yanıtın kendisi."""
    import http.server
    import json
    import threading
    seen = []
    seen_versions.clear()

    class Handler(http.server.BaseHTTPRequestHandler):
        def do_POST(self):
            body = self.rfile.read(int(self.headers["Content-Length"])).decode("utf-8")
            seen.append((self.path, self.headers.get("Authorization"), json.loads(body)))
            seen_versions.append(self.headers.get("anthropic-version"))
            chat = {"choices": [{"message": {"content": answer}}]} if status == 200 else {"error": body}
            self.send_response(status)
            for name, value in headers:
                self.send_header(name, value)
            self.end_headers()
            self.wfile.write(json.dumps(reply or chat).encode("utf-8"))

        def log_message(self, *_args):
            pass

    server = http.server.HTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server, seen


def test_cloudflare_address_is_built_from_the_account_id():
    translator = _bridge_main().translator
    cloudflare = translator.SERVICE_BY_ID["cloudflare"]
    url = "https://api.cloudflare.com/client/v4/accounts/%s/ai/v1" % ACCOUNT
    for typed in (ACCOUNT, "  " + ACCOUNT.upper() + "\n", "https://dash.cloudflare.com/%s/ai/workers-ai" % ACCOUNT, url):
        assert translator.full_address(cloudflare, typed) == url, typed
    assert translator.shown_address(cloudflare, url) == ACCOUNT
    assert translator.shown_address(cloudflare, cloudflare["base_url"]) == "", "yer tutucu kutuda görünmez"
    for wrong in ("", "abc", ACCOUNT + "0", ACCOUNT[:-1]):
        assert translator.full_address(cloudflare, wrong) == "", wrong
        settings = {"base_url": translator.full_address(cloudflare, wrong), "model": "m", "api_key": "k"}
        assert not translator.llm_ready(settings), "hesap kimliği olmadan Google kullanılır"
    for service in translator.SERVICES:
        if service["base_url"]:
            assert translator.service_by_address(translator.full_address(service, service["base_url"].format(
                account=ACCOUNT)) + "/") == service["id"]
    assert translator.service_by_address("https://example.com/v1") == translator.service_by_address("") == "custom"


def test_every_ai_service_sends_its_own_key_model_and_parameters():
    translator = _bridge_main().translator
    server, seen = _ai_server()
    try:
        for service in translator.SERVICES:
            if service["id"] in ("google", "local", "custom", "claude"):     # Claude'un testi ayrı
                continue
            assert service["model"] and service["key_url"].startswith("https://"), service["id"]
            settings = {"base_url": "http://127.0.0.1:%d/v1" % server.server_port, "model": service["model"],
                        "api_key": "key-" + service["id"], "extra": service["extra"]}
            assert translator.openai_compatible("selam", "en", settings) == "hello"
            path, key, body = seen.pop()
            assert path == "/v1/chat/completions" and key == "Bearer key-" + service["id"]
            assert body["model"] == service["model"] and body["messages"][1]["content"] == "selam"
            assert all(body[name] == value for name, value in service["extra"].items())
    finally:
        server.shutdown()


def _claude_answers(translator, status=200, **reply):
    """Claude seçiliyken sahte servise bir çeviri yaptırır: (çeviri ya da hata, gelen istek)."""
    server, seen = _ai_server(status, reply=reply)
    claude = translator.SERVICE_BY_ID["claude"]
    original, translator.CLAUDE_HOST = translator.CLAUDE_HOST, "127.0.0.1"
    try:
        return translator.openai_compatible("gizli mesaj", "en", {
            "base_url": "http://127.0.0.1:%d/v1/" % server.server_port, "model": claude["model"], "api_key": "k",
            "extra": claude["extra"]}), seen[0]
    except translator.TranslationError as exc:
        return exc, seen[0]
    finally:
        translator.CLAUDE_HOST = original
        server.shutdown()


def test_claude_is_asked_through_its_own_api():
    translator = _bridge_main().translator
    claude = translator.SERVICE_BY_ID["claude"]
    assert claude["base_url"] == "https://%s/v1" % translator.CLAUDE_HOST and claude["key_url"].startswith("https://")
    assert translator.service_by_address(claude["base_url"]) == "claude"
    # model önce düşünebilir: yalnızca metin parçaları çeviridir
    answer, (path, key, body) = _claude_answers(translator, stop_reason="end_turn", content=[
        {"type": "thinking", "thinking": "", "signature": "x"}, {"type": "text", "text": " secret "},
        {"type": "text", "text": "message "}])
    assert answer == "secret message", answer
    assert path == "/v1/messages" and key == "Bearer k" and seen_versions == [translator.CLAUDE_VERSION]
    assert body["model"] == claude["model"] and body["max_tokens"] >= 4000
    assert body["messages"] == [{"role": "user", "content": "gizli mesaj"}] and "English" in body["system"]
    assert body["output_config"] == {"effort": "low"}, "oyun bekliyor: az düşünür"
    assert not {"temperature", "top_p", "top_k"} & set(body), "bu alanlar 400 döndürür"
    # başka bir adres OpenAI biçiminde sorulmaya devam eder
    server, seen = _ai_server()
    settings = {"base_url": "http://127.0.0.1:%d/v1" % server.server_port, "model": "claude-haiku-5-5", "api_key": "k"}
    assert translator.openai_compatible("selam", "en", settings) == "hello" and seen[0][0] == "/v1/chat/completions"
    server.shutdown()


def test_claude_answer_that_is_cut_or_refused_is_not_used():
    translator = _bridge_main().translator
    for reason in ("max_tokens", "refusal"):
        answer, _ = _claude_answers(translator, stop_reason=reason, content=[{"type": "text", "text": "yarım"}])
        assert isinstance(answer, translator.TranslationError) and "yarım" not in str(answer), reason
    for reply in ({"content": None, "stop_reason": "end_turn"}, {"content": [{"type": "text", "text": "x"}]}):
        assert isinstance(_claude_answers(translator, **reply)[0], translator.TranslationError), reply


def test_paid_services_say_so_and_are_never_a_backup():
    translator = _bridge_main().translator
    paid = [service["id"] for service in translator.SERVICES if service.get("paid")]
    assert paid == ["claude", "xai"] and not any(translator.SERVICE_BY_ID[name].get("free") for name in paid)
    services = {service["id"]: {"base_url": "https://x", "model": "m", "api_key": "k"} for service in translator.SERVICES}
    assert not set(paid) & {name for name, _settings in translator.backup_services("groq", services)}
    assert [name for name, _settings in translator.backup_services("claude", services)] == [
        "cloudflare", "groq", "gemini", "openrouter", "zai"], "Claude seçiliyken ücretsizler yedektir"


def test_reason_hidden_in_a_bad_request_is_told():
    main = _bridge_main()
    translator = main.translator
    answers = {"Your credit balance is too low to access the Anthropic API.": 402,
               "This API key is not scoped to a workspace, so this request must include the header": 403,
               "Incorrect API key provided. You can obtain an API key from": 401, "Please pass a valid API key": 401,
               "messages: something else": 400}
    for message, status in answers.items():
        error, _ = _claude_answers(translator, 400, error={"message": message + " gizli mesaj"})
        assert error.status == status, (message, error.status)
        assert ("(" in str(error)) == (status != 400) and "gizli" not in str(error), error
    assert {status for _sign, status, _hint in translator.BAD_REQUEST_REASONS} <= set(translator.REST_CODES)


def test_service_error_says_why_without_repeating_the_message():
    main = _bridge_main()
    translator = main.translator
    original = translator.google
    translator.google = lambda text, target, timeout=0: "google"
    try:
        for status, hint in translator.HTTP_HINTS.items():
            server, _ = _ai_server(status)
            tool = translator.Translator({"provider": "openai", "openai": {
                "base_url": "http://127.0.0.1:%d/v1" % server.server_port, "model": "m", "api_key": "k"}})
            assert tool.translate("gizli mesaj", "en") == "google"
            server.shutdown()
            assert str(status) in tool.last_fallback and main.tr(hint) in tool.last_fallback, tool.last_fallback
            assert "gizli" not in tool.last_fallback, "hata günlüğe yazılır, sohbet metni yazılmaz"
    finally:
        translator.google = original


def _backup_config(**extra):
    """Groq seçili; Cloudflare, OpenRouter ve ücretli xAI'nin de anahtarı var, Z.ai'ninki yok."""
    entry = {"model": "m", "api_key": "k"}
    return {"provider": "openai", "service": "groq", "openai": {**entry, "base_url": "https://groq", "extra": {}},
            "services": {"openrouter": {**entry, "base_url": "https://openrouter"},
                         "cloudflare": {**entry, "base_url": "https://cloudflare"},
                         "xai": {**entry, "base_url": "https://xai"},
                         "zai": {**entry, "base_url": "https://zai", "api_key": ""}}, **extra}


class _FakeServices:
    """Saat ve servisler sahte: answers servis adına göre metin, hata ya da işlev; asked sorulma sırası."""

    def __init__(self, translator, **answers):
        self.translator, self.answers, self.asked, self.now = translator, answers, [], 1000.0
        self.saved = translator.openai_compatible, translator.google, translator.time

    def __enter__(self):
        self.translator.openai_compatible = self.ask
        self.translator.google = lambda text, target, timeout=0: "google"
        self.translator.time = type("Clock", (), {"monotonic": staticmethod(lambda: self.now)})
        return self

    def __exit__(self, *_):
        self.translator.openai_compatible, self.translator.google, self.translator.time = self.saved

    def ask(self, text, target, settings, style="", prompt="", timeout=0):
        name = settings["base_url"].split("//")[1]
        self.asked.append((name, timeout))
        answer = self.answers[name]
        if isinstance(answer, Exception):
            raise answer
        return answer() if callable(answer) else answer

    def names(self):
        names, self.asked = [name for name, _timeout in self.asked], []
        return names


def test_backup_services_are_free_ones_with_a_key_in_order():
    translator = _bridge_main().translator
    order = lambda config: [service for service, _settings in translator.Translator(config).services()]  # noqa: E731
    assert order(_backup_config()) == ["groq", "cloudflare", "openrouter"], "ücretli ve anahtarsız servis yedek olmaz"
    assert order(_backup_config(backup_services=False)) == ["groq"]
    assert order(_backup_config(provider="google")) == [], "Google seçiliyse yapay zekâ kullanılmaz"
    backups = dict(translator.Translator(_backup_config()).services())
    assert backups["cloudflare"]["extra"] == translator.SERVICE_BY_ID["cloudflare"]["extra"]


def test_backup_translates_and_the_full_service_rests():
    translator = _bridge_main().translator
    full = translator.TranslationError("HTTP Error 429", 429)
    with _FakeServices(translator, groq=full, cloudflare="yedek", openrouter="son") as fake:
        tool = translator.Translator(_backup_config())
        assert tool.translate("bir", "en") == "yedek" and fake.names() == ["groq", "cloudflare"]
        assert tool.last_fallback == "Cloudflare Workers AI. Groq: HTTP Error 429"
        tool.last_fallback = ""
        assert tool.translate_quest("iki", "en") == tool.translate_either("üç", "tr", "en") == "yedek"
        assert fake.names() == ["cloudflare"] * 2 and tool.last_fallback == "", "dinlenen servis denenmez, not düşülmez"
        for pause in (60, 120, 240, 480, 900, 900):          # süre katlanır, 15 dakikada durur
            fake.now += pause - 1
            tool.translate("önce %s %s" % (pause, fake.now), "en")
            assert fake.names() == ["cloudflare"], pause
            fake.now += 2
            tool.translate("sonra %s %s" % (pause, fake.now), "en")
            assert fake.names() == ["groq", "cloudflare"], pause
        tool.clear_cache()                                   # ayarlar kaydedildi: hemen yeniden denenir
        fake.answers["groq"] = "seçili"
        assert tool.translate("bir", "en") == "seçili" and fake.names() == ["groq"]
        fake.answers["groq"] = translator.TranslationError("HTTP Error 429", 429, 5)     # servis 5 saniye istedi
        tool.translate("dört", "en")
        fake.now += 6
        fake.names()
        tool.translate("beş", "en")
        assert fake.names()[0] == "groq"


def test_backups_never_make_the_game_wait_longer():
    translator = _bridge_main().translator
    slow = translator.TranslationError("timed out")

    def late(seconds):
        def answer():
            fake.now += seconds
            raise slow
        return answer

    with _FakeServices(translator, groq=late(translator.TIMEOUT), cloudflare="yedek", openrouter="son") as fake:
        tool = translator.Translator(_backup_config())
        assert tool.translate("bir", "en") == "google" and fake.names() == ["groq"], "süre bitti: yedeğe geçilmez"
        assert tool.last_fallback.startswith("Google Translate. Groq: ")
        fake.answers["groq"] = late(3)
        assert tool.translate("iki", "en") == "yedek", "zaman aşımı servisi dinlendirmez"
        assert fake.asked == [("groq", translator.TIMEOUT), ("cloudflare", translator.TIMEOUT - 3)]
        fake.names()
        fake.answers["groq"] = ""                            # boş yanıt: öteki servislerin hakkı harcanmaz
        assert tool.translate("üç", "en") == "google" and fake.names() == ["groq"]
        for name in ("groq", "cloudflare", "openrouter"):
            fake.answers[name] = translator.TranslationError("HTTP Error 401", 401)
        assert tool.translate("dört", "en") == "google" and fake.names() == ["groq", "cloudflare", "openrouter"]


def test_wait_time_asked_by_the_service_is_read():
    translator = _bridge_main().translator
    for value, seconds in (("7", 7), ("2.5", 2.5), ("Wed, 21 Oct 2026 07:28:00 GMT", 0), ("", 0)):
        server, _ = _ai_server(429, headers=[("Retry-After", value)])
        try:
            translator.openai_compatible("a", "en", {"base_url": "http://127.0.0.1:%d" % server.server_port, "model": "m"})
            raise AssertionError("429 hata olmalı")
        except translator.TranslationError as exc:
            assert (exc.status, exc.retry_after) == (429, seconds), value
        finally:
            server.shutdown()


def test_each_service_keeps_its_own_key():
    settings = _bridge_main().settings
    groq = {"base_url": "https://api.groq.com/openai/v1", "model": "g", "api_key": "groq-key", "extra": {"x": 1}}
    # tek servis tutan eski ayar: anahtar, adresinden anlaşılan servisin altına geçer
    for config in ({"provider": "openai", "service": "groq", "openai": groq}, {"provider": "google", "openai": groq}):
        services = settings.saved_services(config)
        assert list(services) == ["groq"] and services["groq"]["api_key"] == "groq-key"
    services["openrouter"] = {"base_url": "https://openrouter.ai/api/v1", "model": "o", "api_key": "or-key"}
    services["zai"] = {"base_url": "https://api.z.ai/api/paas/v4", "model": "z", "api_key": ""}
    services["local"] = {"base_url": "http://localhost:11434/v1", "model": "gemma", "api_key": ""}
    stored = settings.services_to_save(services)
    assert sorted(stored) == ["groq", "local", "openrouter"], "anahtarı olmayan servis yazılmaz"
    assert "extra" not in stored["groq"]
    # dosyadan okununca seçili servis en güncel hâliyle, ötekiler kendi anahtarlarıyla gelir
    again = settings.saved_services({"provider": "openai", "service": "groq", "services": stored,
                                     "openai": {**groq, "api_key": "new-key"}})
    assert again["groq"]["api_key"] == "new-key" and again["openrouter"]["api_key"] == "or-key"
    assert settings.saved_services({"provider": "google", "openai": {"base_url": "", "api_key": ""}}) == {}


def test_desktop_program_texts_have_an_english_version():
    import ast
    main = _bridge_main()
    texts = {service[name] for service in main.translator.SERVICES for name in ("label", "free", "paid")
             if service.get(name)}
    texts |= set(main.translator.HTTP_HINTS.values()) | {hint for *_, hint in main.translator.BAD_REQUEST_REASONS}
    for name in ("settings.py", "translator.py", "main.pyw"):
        with open(os.path.join(ROOT, "app", name), encoding="utf-8") as f:
            tree = ast.parse(f.read())
        texts |= {node.args[0].value for node in ast.walk(tree) if isinstance(node, ast.Call)
                  and getattr(node.func, "id", "") == "tr" and isinstance(node.args[0], ast.Constant)}
    turkish = re.compile("[çğıöşüÇĞİÖŞÜ]")
    missing = sorted(text for text in texts if text not in main.i18n.EN and turkish.search(text))
    assert not missing, missing


def test_memory_can_be_added_to_the_dictionary():
    _, g = boot()
    tf = g.TranslateForever
    plain = "kale kapısında buluşalım"
    box = g.NewEditBox("SAY")
    frame = sent_for_translation(g, box, plain)
    box.text = typed(frame, "let's meet at the castle gate")     # köprü yazdı
    g.PreSend(box)
    g.Filter("CHAT_MSG_SAY", "the weather is weird today", "Bob", 41, "Player-1-OTHER")
    g.Click(41)
    g.ReceiverPaste("[[TF:1]]bugün hava tuhaf")
    drain(g)
    assert tf.MemoryCount() == 2

    slash(g, "")
    frame = g.TranslateForeverFrame
    frame.addMemory.scripts.OnClick(frame.addMemory, "LeftButton")
    assert tf.UserPhraseCount() == 2 and tf.MemoryCount() == 2, "bellek de kalır"
    assert frame.memory.text.startswith("Kayıtlı: 2 çeviri") and "sözlükte: 2" in frame.memory.text
    frame.addMemory.scripts.OnClick(frame.addMemory, "LeftButton")
    assert tf.UserPhraseCount() == 2, "aynısı iki kez eklenmez"

    # bellek temizlense de sözlükten çevrilir (masaüstü programı kapalıyken de)
    tf.ClearMemory()
    offline = tf.Offline
    assert offline.Translate("Kale kapısında buluşalım", "tr", "en")[0] == "Let's meet at the castle gate"
    assert offline.Incoming("the weather is weird today", "tr")[0] == "bugün hava tuhaf"
    assert any(item[1] == plain for item in lines(offline.List("tr", "en", "kale kapısında").phrases))

    # kayıt yeniden yüklenince de sözlükte (SavedVariables)
    saved = g.TranslateForeverDB.userPhrases
    offline.SetUserPhrases(None)
    assert offline.Translate(plain, "tr", "en")[0] != "let's meet at the castle gate"
    offline.SetUserPhrases(saved)
    assert offline.Translate(plain, "tr", "en")[0] == "let's meet at the castle gate"


def test_long_messages_are_not_looked_up_in_the_dictionary_for_nothing():
    """En fazla 8 sözcüklü cümle sözlükten gelebilir; uzun mesajda bütün dillerin taranması boşunaydı."""
    lua, g = boot(saved='languagesSet = true, bridgeFollows = true, offlineMy = "tr", offlineGame = "en"')
    lua.execute("""
        LOOKUPS = 0
        for _, name in ipairs({ "Detect", "Translate" }) do
            local real = TranslateForever.Offline[name]
            TranslateForever.Offline[name] = function(...) LOOKUPS = LOOKUPS + 1; return real(...) end
        end
    """)
    trade = "WTS [Arcanite Bar] x5 and [Thunderfury] pst me with offers, also need tank and healer for sm tonight"
    g.Filter("CHAT_MSG_SAY", trade, "Bob", 1, "Player-1-OTHER")
    g.Click(1)
    assert _collect_frames(g)[-1].text.endswith(trade), "mesaj programa gider"
    assert g.LOOKUPS == 0, g.LOOKUPS
    g.ReceiverPaste("[[TF:1CL:tr>en]]satılık")
    box = g.NewEditBox("PARTY")
    sent_for_translation(g, box, "bu akşam saat dokuzda kale kapısında buluşup hep birlikte zindana gidelim mi")
    assert g.LOOKUPS == 0, "giden uzun mesajda da"
    g.Filter("CHAT_MSG_SAY", "need tank for sm", "Bob", 2, "Player-1-OTHER")
    g.Click(2)                                       # kısa cümle eskisi gibi sözlükten
    assert lines(g.CHATLINES)[-1].endswith("sm için tank lazım |cff999999(sözlük)|r") and g.LOOKUPS > 0


def test_adding_the_memory_to_the_dictionary_is_spread_over_frames():
    count = 40
    entries = ["in:tr:zork blorp %d" % i for i in range(count)] + ["out:tr>en:kale kapısı %d" % i for i in range(count)]
    lua, g = boot(saved="memory = { order = { %s }, entries = { %s } }" % (
        ", ".join('"%s"' % key for key in entries), ", ".join('["%s"] = "sonuç %d"' % (key, i) for i, key in enumerate(entries))))
    lua.execute("""
        DETECTED = 0
        local detect = TranslateForever.Offline.Detect
        TranslateForever.Offline.Detect = function(...) DETECTED = DETECTED + 1; return detect(...) end
    """)
    tf = g.TranslateForever
    slash(g, "")
    button = g.TranslateForeverFrame.addMemory
    g.RunTimers()
    button.scripts.OnClick(button, "LeftButton")
    steps, total = [g.DETECTED], g.DETECTED
    assert "birkaç saniye" in lines(g.NOTES)[-1], lines(g.NOTES)
    button.scripts.OnClick(button, "LeftButton")     # iş sürerken ikinci tıklama yeni bir iş başlatmaz
    assert g.DETECTED == total
    while tf.UserPhraseCount() < 2 * count and len(steps) < 200:
        g.RunTimers()
        steps.append(g.DETECTED - total)
        total = g.DETECTED
    g.RunTimers()
    assert max(steps) <= 2, "bir karede en çok iki dil tahmini: %r" % steps
    assert total == count and tf.UserPhraseCount() == 2 * count, "dili bilinen giden kayıtlarda tahmin yapılmaz"
    assert lines(g.NOTES)[-1].startswith("80 çeviri sözlüğe eklendi"), lines(g.NOTES)[-1]

    button.scripts.OnClick(button, "LeftButton")     # hepsi sözlükte: yeniden tahmin yapılmaz
    assert g.DETECTED == total and tf.UserPhraseCount() == 2 * count
    assert lines(g.NOTES)[-1] == "Bellekteki çevirilerin hepsi zaten sözlükte."


def test_test_command_and_app_toggle():
    _, g = boot()
    slash(g, "test")
    assert bridge.decode(screen(g)).text == "1CL\nmy:lang\n[test]\nThe connection works."
    g.ReceiverPaste("[[TF:1]]Bağlantı çalışıyor.")
    assert any("Bağlantı çalışıyor" in p for p in lines(g.NOTES))

    drain(g)
    slash(g, "uygulama")
    assert bridge.decode(screen(g)).kind == bridge.KIND_APP_TOGGLE


def test_own_message_is_never_saved_as_the_translation_of_another():
    """Çeviri beklenirken yazılan ikinci mesaj ilkinin çevirisi sayılıp belleğe giriyor, ilk mesaj yeniden
    yazılınca onun yerine gidiyordu."""
    source, reply = "bu zindanda kalkanım kırıldı", "my shield broke in this dungeon"
    for auto in (False, True):
        lua, g = boot(saved='languagesSet = true, bridgeFollows = true, offlineMy = "tr", offlineGame = "en"')
        tf, box = g.TranslateForever, g.NewEditBox("PARTY")
        tf.SetSetting("auto", auto)
        g.SHIFT = not auto
        frame = sent_for_translation(g, box, source)
        lua.execute("SHIFT = false; NOW = NOW + 3")
        other = g.NewEditBox("SAY")
        other.text = "brb phone"
        g.PreSend(other)
        assert tf.MemoryCount() == 0, "oyuncunun kendi mesajı saklanmaz"
        if auto:                                     # o da her mesaj gibi çevrilir, çevrilmeden gitmez
            assert other.text == "" and _collect_frames(g)[-1].text.endswith("\nbrb phone")
        else:
            assert other.text == "brb phone"

        box.text = typed(frame, reply)               # köprünün yazdığı satır numarasından tanınır
        g.PreSend(box)
        assert box.text == reply
        assert dict(g.TranslateForeverDB.memory.entries) == {"out:tr>en:" + source: reply}
        g.SHIFT = not auto
        box.text = source                            # aynı mesaj: bellekten, doğru çevirisiyle
        g.PreSend(box)
        assert box.text == reply, box.text


def test_translation_is_saved_for_the_message_it_belongs_to():
    _, g = boot()
    first, second = g.NewEditBox("PARTY"), g.NewEditBox("GUILD")
    a = sent_for_translation(g, first, "kale kapısında buluşalım")
    b = sent_for_translation(g, second, "akşam baskına katılacak mısın")
    second.text = typed(b, "will you join the raid tonight")     # ikincisi önce yazıldı
    g.PreSend(second)
    first.text = typed(a, "let's meet at the castle gate")
    g.PreSend(first)
    assert (first.text, second.text) == ("let's meet at the castle gate", "will you join the raid tonight")
    assert dict(g.TranslateForeverDB.memory.entries) == {
        "out::kale kapısında buluşalım": "let's meet at the castle gate",
        "out::akşam baskına katılacak mısın": "will you join the raid tonight"}


def test_hand_pasted_text_is_sent_as_it_is_but_not_saved():
    lua, g = boot()
    tf = g.TranslateForever
    slash(g, "gonder")                               # tuş gönderimi kapalı: çeviri panoya gelir
    box = g.NewEditBox("SAY")
    box.text = "kale kapısında buluşalım"
    g.PreSend(box)
    lua.execute("NOW = NOW + 40")
    box.text = "brb phone"                           # yapıştırılan çeviri mi, kendi mesajı mı: bilinemez
    g.PreSend(box)
    assert box.text == "brb phone" and tf.MemoryCount() == 0

    _, g = boot()                                    # uzun mesaj işaretsiz gider: yeri daralmaz, zaten saklanmaz
    box, long_text = g.NewEditBox("SAY"), "kale kapısında buluşalım " * 6
    frame = sent_for_translation(g, box, long_text)
    assert frame.text.split("\n")[1] == "/s", frame
    box.text = typed(frame, "let's meet at the castle gate")
    g.PreSend(box)
    assert box.text == "let's meet at the castle gate" and g.TranslateForever.MemoryCount() == 0


def test_program_types_the_prefix_it_was_given():
    """Eklentinin işareti önekle gider; program satırı "önek çeviri" diye kurduğu sürece geri gelir."""
    import threading
    import types
    main = _bridge_main()
    typed_lines = []
    main.set_clipboard = lambda text: True
    fake = types.SimpleNamespace(config={}, delivery_lock=threading.Lock(),
                                 _type_line=lambda line, started: typed_lines.append(line) or True)
    assert main.App._deliver(fake, "hello", "auto", 0.0, "/p [[TF>7]]") == "sent"
    assert typed_lines == ["/p [[TF>7]] hello"]


def test_raw_mark_from_desktop_window_is_sent_untranslated():
    for auto in (True, False):
        _, g = boot()
        if not auto:
            slash(g, "auto")
        box = g.NewEditBox("CHANNEL")
        box.text = "[[TF>]]Hello everyone"            # köprünün yazdığı hazır çeviri
        g.PreSend(box)
        assert box.text == "Hello everyone", (auto, box.text)
        assert bridge.decode(screen(g)) is None, "yeniden çeviriye gitmemeli"


def test_split_command():
    _, g = boot()
    split = g.TranslateForever.SplitCommand
    assert split("/1 merhaba dünya") == ("/1", "merhaba dünya")
    assert split("/w Jaina selam nasılsın") == ("/w Jaina", "selam nasılsın")
    assert split("/cw Dark Mage selam") == ("/cw Dark Mage", "selam")
    assert split("  merhaba ") == (None, "merhaba")
    assert split("/dance") == (None, "/dance")


def test_ready_message_is_typed_by_the_bridge_into_the_current_channel():
    lua, g = boot()
    send = g.TranslateForever.SendNow
    box = g.ChatFrameUtil.ChooseBoxForSend()

    def typed():
        frame = bridge.decode(screen(g))
        drain(g)
        lua.execute("NOW = NOW + 20")                # spam koruması: gönderimler arasında zaman geçer
        return frame and (frame.kind, frame.text)

    box.chatType = "PARTY"                           # grupta değilken Say'e düşer
    assert send("Ready!") is True and typed() == (bridge.KIND_TYPE, "/s Ready!")
    lua.execute("IN_GROUP = true")
    send("Ready!")
    assert typed() == (bridge.KIND_TYPE, "/p Ready!")
    box.chatType, box.channelTarget = "CHANNEL", 1
    send("Hello zone")
    assert typed() == (bridge.KIND_TYPE, "/1 Hello zone")
    box.chatType, box.tellTarget = "WHISPER", "Dark Mage"
    send("hi")
    assert typed() == (bridge.KIND_TYPE, "/cw Dark Mage hi")
    box.chatType = "BN_WHISPER"                      # öneki olmayan tür: oyundaki son kanala
    send("hey")
    chat = g.NewEditBox("SAY")                       # köprünün yazdığı satır yeniden çevrilmez
    chat.text = "hey"
    g.PreSend(chat)
    assert chat.text == "hey"
    assert typed() == (bridge.KIND_TYPE, "hey")
    assert bridge.decode(screen(g)) is None and len(g.SENT) == 0, "eklenti sohbete kendisi mesaj göndermemeli"

    lua.execute("FOCUS = NewEditBox('SAY')")         # bir şey yazılırken: sohbet kutusuna konur
    assert send("Ready!") is False and g.OPENED.text == "Ready!" and typed() is None
    lua.execute("FOCUS = nil")
    slash(g, "gonder")                               # tuş gönderimi kapalıyken de öyle
    assert send("Thanks!") is False and g.OPENED.text == "Thanks!"


def test_replies_can_be_added_and_removed():
    _, g = boot()
    tf = g.TranslateForever
    assert len(tf.GetReplies()) == 8 and tf.GetReplies()[2].text == "Ready!"

    slash(g, "ekle tank hazır mı?")                  # İngilizcesi köprüden gelir
    assert bridge.decode(screen(g)).text == "1CL\ngame\n[hazır mesaj]\ntank hazır mı?"
    g.ReceiverPaste("[[TF:1]]is the tank ready?")
    assert tf.GetReplies()[9].label == "tank hazır mı?" and tf.GetReplies()[9].text == "is the tank ready?"

    tf.RemoveReply(1)
    assert len(tf.GetReplies()) == 8 and tf.GetReplies()[1].text == "Ready!"
    assert tf.AddReply("a", "b") and tf.AddReply("c", "d")
    assert tf.AddReply("e", "f") is False, "en fazla 10 hazır mesaj"


def test_wheel_hold_sweep_release_and_click():
    lua, g = boot()

    def cursor(dx, dy):                              # çark merkezine göre, arayüz biriminde
        lua.execute(f"CURSOR_X, CURSOR_Y = {(1000 + dx) * 0.64}, {(1000 + dy) * 0.64}")

    def typed():
        frame = bridge.decode(screen(g))
        drain(g)
        lua.execute("NOW = NOW + 20")                # spam koruması: gönderimler arasında zaman geçer
        return frame and frame.text

    cursor(0, 0)
    g.TranslateForever_Wheel("down")                 # tuşa basıldı: çark imlecin olduğu yerde açılır
    wheel = g.TranslateForeverWheel
    items = wheel["items"]                           # lupa: .items Python yöntemiyle çakışır
    assert wheel.shown and sum(1 for item in items.values() if item.shown) == 8
    cursor(0, 100)                                   # fare yukarı çekildi: 1. mesaj
    wheel.scripts.OnUpdate(wheel, 0.02)
    assert wheel.aimed == 1
    g.TranslateForever_Wheel("up")
    assert not wheel.shown and typed() == "/s Hello!"

    cursor(0, 0)
    g.TranslateForever_Wheel("down")
    g.TranslateForever_Wheel("up")                   # fare oynamadan bırakıldı: tıklama bekler
    assert wheel.shown and typed() is None
    cursor(100, 0)                                   # sağ: 8 mesajda 3. sıra
    wheel.scripts.OnMouseUp(wheel, "LeftButton")
    assert not wheel.shown and typed() == "/s One sec, brb"

    g.TranslateForever_Wheel("down", "click")        # düğmeden açıldı (imleç sağda kaldı: merkez orası)
    cursor(100, 100)
    wheel.scripts.OnMouseUp(wheel, "RightButton")    # sağ tık vazgeçer
    assert not wheel.shown and typed() is None
    g.TranslateForever_Wheel("down", "click")
    wheel.scripts.OnMouseUp(wheel, "LeftButton")     # fare oynamadan ortadaki X'e tık vazgeçer
    assert not wheel.shown and typed() is None
    g.TranslateForever_Wheel("down")
    g.TranslateForever_Wheel("down")                 # tuşa yeniden basmak kapatır
    assert not wheel.shown


def test_wheel_uses_the_game_wheel_art_with_eight_fixed_slots():
    lua, g = boot()
    lua.execute("C_Texture = { GetAtlasInfo = function() return {} end }")     # çizimler istemcide var
    tf = g.TranslateForever
    for _ in range(3):
        tf.RemoveReply(8 - _)                        # 5 mesaj kalsın: 6-8. dilimler boş
    lua.execute("CURSOR_X, CURSOR_Y = 640, 640")
    g.TranslateForever_Wheel("down", "click")
    wheel = g.TranslateForeverWheel
    assert wheel.native is True and wheel.count == 5

    def aim(dx, dy):
        lua.execute(f"CURSOR_X, CURSOR_Y = {(1000 + dx) * 0.64}, {(1000 + dy) * 0.64}")
        wheel.scripts.OnUpdate(wheel, 0.02)
        return rawget(wheel, "aimed")                # sahte nesnede olmayan alan işlev döner; ham oku

    rawget = lua.eval("rawget")
    assert aim(0, 30) is None, "ortadaki geniş alan hiçbir şey seçmez"
    assert aim(0, 120) == 1 and aim(120, 0) == 3 and aim(0, -120) == 5
    assert aim(-120, 0) is None, "boş dilim seçilmez"
    wheel.scripts.OnMouseUp(wheel, "LeftButton")     # boş dilime tık vazgeçer
    assert not wheel.shown and bridge.decode(screen(g)) is None

    tf.AddReply("a", "b"); tf.AddReply("c", "d"); tf.AddReply("e", "f"); tf.AddReply("g", "h")
    g.TranslateForever_Wheel("down", "click")        # 9 mesaj: sekiz dilime sığmaz, sade düzen
    assert wheel.native is False and wheel.count == 9


def test_window_reply_buttons():
    lua, g = boot()
    slash(g, "")
    buttons = g.TranslateForeverFrame.replyButtons
    assert [buttons[i].shown for i in range(1, 11)] == [True] * 8 + [False] * 2
    buttons[1].scripts.OnClick(buttons[1], "LeftButton")
    assert bridge.decode(screen(g)) == bridge.Frame(bridge.KIND_TYPE, 1, "/s Hello!")
    drain(g)
    lua.execute("SHIFT = true")
    buttons[1].scripts.OnClick(buttons[1], "LeftButton")          # Shift+tık: sohbet kutusuna
    assert g.OPENED.text == "Hello!" and bridge.decode(screen(g)) is None
    buttons[1].scripts.OnClick(buttons[1], "RightButton")         # Shift+sağ tık: sil
    assert len(g.TranslateForever.GetReplies()) == 7 and not buttons[8].shown
    for i in (1, 2):
        buttons[i].hooks.OnEnter(buttons[i])                      # ipucu hatasız açılmalı
        buttons[i].hooks.OnLeave(buttons[i])


def test_ready_messages_are_throttled_against_spam():
    lua, g = boot()
    send = g.TranslateForever.SendNow
    assert send("Ready!") is True
    drain(g)
    assert send("Ready!") is False and bridge.decode(screen(g)) is None, "aynı mesaj art arda gitmemeli"
    lua.execute("NOW = NOW + 1")
    assert send("Thanks!") is False and bridge.decode(screen(g)) is None, "iki mesaj arasında en az 2 sn"
    lua.execute("NOW = NOW + 2")
    assert send("Thanks!") is True
    drain(g)
    lua.execute("NOW = NOW + 10")
    assert send("Ready!") is True, "başka bir mesajdan sonra eski mesaj yeniden gönderilebilir"
    drain(g)
    lua.execute("NOW = NOW + 16")
    assert send("Ready!") is True, "15 sn sonra aynı mesaj yeniden gönderilebilir"
    assert len(g.NOTES) == 2


def test_replies_can_be_edited_reordered_and_given_icons():
    _, g = boot()
    tf = g.TranslateForever
    assert tf.ReplyIcon(1).endswith("Spell_Holy_WordFortitude") and tf.ReplyIcon(2).endswith("Ability_Warrior_BattleShout")
    tf.UpdateReply(1, "label", "Merhaba")
    tf.UpdateReply(1, "text", "Hi there!")
    tf.UpdateReply(1, "icon", tf.ICONS[41])
    first = tf.GetReplies()[1]
    assert (first.label, first.text) == ("Merhaba", "Hi there!") and first.icon.endswith("UI-RaidTargetingIcon_1")
    tf.UpdateReply(1, "text", "")                    # boş değer yazılmaz
    assert tf.GetReplies()[1].text == "Hi there!"

    tf.MoveReply(1, 1)                               # simge mesajla birlikte taşınır
    assert tf.GetReplies()[2].label == "Merhaba" and tf.ReplyIcon(2).endswith("UI-RaidTargetingIcon_1")
    assert tf.GetReplies()[1].label == "Hazırım" and tf.ReplyIcon(1).endswith("Ability_Warrior_BattleShout")
    tf.MoveReply(1, -1)                              # sınırın dışına taşınmaz
    assert tf.GetReplies()[1].label == "Hazırım"


def test_options_page_is_registered_and_edits_the_wheel():
    lua, g = boot()
    assert g.REGISTERED_CATEGORY == "TranslateForever", "Options > AddOns listesine kaydolmalı"
    slash(g, "ayar")
    assert g.OPENED_CATEGORY == 7

    panel = g.TranslateForeverOptions
    panel.scripts.OnShow(panel)                      # sayfa ilk açılışta kurulur
    rows = lua.eval("function() local t = {} for _, f in ipairs(FRAMES) do if rawget(f, 'saved') then t[#t + 1] = f end end return t end")()
    boxes = list(rows.values())                      # sırayla: 1. satır yazı, 1. satır mesaj, 2. satır yazı, ...
    assert boxes[0].text == "Selam" and boxes[1].text == "Hello!" and boxes[2].text == "Hazırım"

    boxes[0].text = "  Selamlar  "                   # yazıyı değiştirip Enter
    boxes[0].scripts.OnEnterPressed(boxes[0])
    assert g.TranslateForever.GetReplies()[1].label == "Selamlar"
    boxes[1].text = "Greetings!"                     # kutudan çıkınca da kaydedilir
    boxes[1].scripts.OnEditFocusLost(boxes[1])
    assert g.TranslateForever.GetReplies()[1].text == "Greetings!"
    boxes[1].text = "yarım"
    boxes[1].scripts.OnEscapePressed(boxes[1])       # Esc vazgeçer
    assert boxes[1].text == "Greetings!" and g.TranslateForever.GetReplies()[1].text == "Greetings!"

    g.TranslateForever_Wheel("down", "click")        # çark yeni yazıyı gösterir
    assert g.TranslateForeverWheel["items"][1].label.text == "Selamlar"


def test_chat_box_font_without_turkish_letters_is_replaced():
    lua, g = boot()
    assert g.TranslateForever.GetSetting("fixFont") is True, "varsayılan: açık"
    lua.execute(r"""
        function FontBox(file)
            local box = NewEditBox("SAY")
            box.font = { file, 12, "" }
            function box:GetFont() return unpack(self.font) end
            function box:SetFont(f, size, flags) self.font = { f, size, flags } end
            return box
        end
        FRIZ, ROBOTO = "Fonts\\FRIZQT__.TTF", "Interface/AddOns/FlareUI/Media/Fonts/RobotoCondensed-Regular.ttf"
        ChatFrame1EditBox = FontBox(FRIZ)
        ChatFrame1EditBox.header = FontBox(FRIZ)
        ChatFrame2EditBox = FontBox(ROBOTO)
        -- konuşma balonu: yazı tipi ailesi; aile kendi yazı tipini vermez, Latin metni "roman" üyesi çizer
        BUBBLE_ROMAN, BUBBLE_KOREAN = FontBox(FRIZ), FontBox("Fonts\\2002.TTF")
        BUBBLE_ROMAN.font[2] = 13
        ChatBubbleFont = FontBox(FRIZ)
        function ChatBubbleFont:GetFont() return nil end
        function ChatBubbleFont:GetFontObjectForAlphabet(alphabet)
            return alphabet == "roman" and BUBBLE_ROMAN or BUBBLE_KOREAN
        end
    """)
    font = lua.eval("function(box) return table.concat(box.font, '|') end")
    box, header, other = g.ChatFrame1EditBox, g.ChatFrame1EditBox.header, g.ChatFrame2EditBox

    g.TranslateForever.SetSetting("fixFont", True)   # kutular yeniden taranır
    assert font(box) == "Fonts\\ARIALN.TTF|12|", "ş, ğ içermeyen yazı tipi sohbet yazı tipiyle değişmeli"
    assert font(header) == "Fonts\\ARIALN.TTF|12|", "baştaki 'Say:' yazısı da"
    assert font(other) == g.ROBOTO + "|12|", "Türkçe harfleri olan yazı tipine dokunulmaz"
    assert font(g.BUBBLE_ROMAN) == "Fonts\\ARIALN.TTF|13|", "konuşma balonunun Latin yazı tipi de"
    assert font(g.BUBBLE_KOREAN) == "Fonts\\2002.TTF|12|", "öteki alfabelerin yazı tipine dokunulmaz"

    box.SetFont(box, g.FRIZ, 14, "OUTLINE")          # arayüz eklentisi yazı tipini yeniden verir
    assert font(box) == "Fonts\\ARIALN.TTF|14|OUTLINE", "boyut ve kenarlık korunur"
    other.SetFont(other, g.ROBOTO, 13, "")
    assert font(other) == g.ROBOTO + "|13|"

    g.TranslateForever.SetSetting("fixFont", False)  # kapatılınca özgün yazı tipi geri gelir
    assert font(box) == g.FRIZ + "|14|OUTLINE" and font(header) == g.FRIZ + "|12|"
    assert font(g.BUBBLE_ROMAN) == g.FRIZ + "|13|"
    box.SetFont(box, g.FRIZ, 12, "")
    assert font(box) == g.FRIZ + "|12|"


def test_by_default_enter_sends_as_typed_and_shift_enter_translates():
    lua, g = boot(translate_all=False)
    assert g.TranslateForever.GetSetting("auto") is False
    assert g.TranslateForeverChatBar.autoToggle.label.text == "Çevir: kapalı"
    box = g.NewEditBox("PARTY")
    box.text = "kale kapısında buluşalım"
    g.PreSend(box)                                   # Enter: olduğu gibi gider
    assert box.text == "kale kapısında buluşalım" and bridge.decode(screen(g)) is None

    lua.execute("SHIFT = true")
    g.PreSend(box)                                   # Shift+Enter: çevrilir
    assert box.text == ""
    frame = bridge.decode(screen(g))
    assert frame == bridge.Frame(bridge.KIND_OUTGOING_AUTO, 1, "Party\n/p [[TF>1]]\nkale kapısında buluşalım")
    box.text = typed(frame, "hello")                 # köprü yazdı; Shift hâlâ basılı olsa da yeniden çevrilmez
    g.PreSend(box)
    assert box.text == "hello"

    box.text = "!gg"                                 # "!" çevrilecek mesajı da olduğu gibi gönderir
    g.PreSend(box)
    assert box.text == "gg"


def test_upgrade_turns_translate_all_off_once():
    lua = lua51.LuaRuntime(unpack_returned_tuples=True)
    lua.execute(WOW_STUBS)
    lua.execute("TranslateForeverDB = { auto = true, marker = true, autosend = true }")   # önceki sürümün kaydı
    load = lua.eval("function(src, name) return assert(loadstring(src, name)) end")
    for name in ADDON_FILES:
        with open(os.path.join(ROOT, "addon", "TranslateForever", *name.split("\\")), encoding="utf-8") as f:
            load(f.read(), "@" + name)("TranslateForever", lua.table())
    g = lua.globals()
    events = [f for f in g.FRAMES.values() if f.scripts.OnEvent]
    for frame in events:
        frame.scripts.OnEvent(frame, "ADDON_LOADED", "TranslateForever")
    assert g.TranslateForeverDB.auto is False, "geçişte bir kez kapatılır"
    g.TranslateForeverDB.auto = True                 # kullanıcı sonradan açarsa
    for frame in events:
        frame.scripts.OnEvent(frame, "ADDON_LOADED", "TranslateForever")
    assert g.TranslateForeverDB.auto is True, "sonraki girişlerde kullanıcının seçimi korunur"


def test_shift_enter_sends_untranslated():
    lua, g = boot()
    box = g.NewEditBox("SAY")
    lua.execute("SHIFT = true")
    box.text = "kale kapısında buluşalım"
    g.PreSend(box)
    assert box.text == "kale kapısında buluşalım" and bridge.decode(screen(g)) is None
    lua.execute("SHIFT = false")
    g.PreSend(box)
    assert box.text == "", "Shift olmadan çevrilir"


def test_chat_bar_translate_toggle():
    _, g = boot()
    toggle = g.TranslateForeverChatBar.autoToggle
    assert toggle.label.text == "Çevir: açık"
    toggle.scripts.OnClick(toggle, "LeftButton")
    assert g.TranslateForever.GetSetting("auto") is False and toggle.label.text == "Çevir: kapalı"
    box = g.NewEditBox("SAY")
    box.text = "kale kapısında buluşalım"
    g.PreSend(box)
    assert box.text == "kale kapısında buluşalım", "kapalıyken ne yazılırsa o gider"
    toggle.scripts.OnClick(toggle, "LeftButton")
    g.PreSend(box)
    assert box.text == "" and toggle.label.text == "Çevir: açık"


def test_chat_buttons_can_be_unlocked_moved_and_reset():
    _, g = boot()
    tf, bar = g.TranslateForever, g.TranslateForeverChatBar
    lock = bar.lock
    assert tf.GetSetting("chatBarLocked") is True

    bar.cx, bar.cy = 300, 400                        # kilitliyken sürüklemek konumu kaydetmez
    lock.scripts.OnDragStart(lock)
    lock.scripts.OnDragStop(lock)
    assert not tf.GetSetting("chatBarPos")

    assert any("kilitli" in n for n in lines(g.NOTES)), "kilitliyken sürükleme denemesi nedenini söylemeli"

    lock.scripts.OnClick(lock, "LeftButton")         # kilidi aç
    assert tf.GetSetting("chatBarLocked") is False
    tab = bar.autoToggle                             # düğmenin kendisinden tutup sürükle
    tab.scripts.OnDragStart(tab)
    bar.cx, bar.cy = 300, 400
    tf.SetSetting("auto", True)                      # sürüklenirken yenileme yerinden oynatmaz
    assert (bar.cx, bar.cy) == (300, 400)
    tab.scripts.OnDragStop(tab)
    saved = tf.GetSetting("chatBarPos")
    assert (saved[1], saved[3], saved[4]) == ("BOTTOMLEFT", 300, 400)
    bar.cx, bar.cy = 0, 0
    tf.SetSetting("auto", True)                      # herhangi bir yenilemede kayıtlı konuma döner
    assert (bar.cx, bar.cy) == (300, 400)

    lock.scripts.OnClick(lock, "LeftButton")         # kilitle
    assert tf.GetSetting("chatBarLocked") is True
    lock.scripts.OnClick(lock, "RightButton")        # sağ tık: sohbet sekmelerinin yanına geri al
    assert not tf.GetSetting("chatBarPos")
    slash(g, "kilit")
    assert tf.GetSetting("chatBarLocked") is False


def test_chat_buttons_snap_to_the_chat_tabs_like_a_magnet():
    lua = lua51.LuaRuntime(unpack_returned_tuples=True)
    lua.execute(WOW_STUBS)
    # gerçek bir sohbet sekmesi: sağ alt köşesi (400, 300), sohbet penceresi %80 ölçekte
    lua.execute("""
        TranslateForeverDB = { uiLanguage = "tr" }
        ChatFrame1 = { isDocked = true }
        local tab = CreateFrame("Button", "ChatFrame1Tab")
        tab.cx, tab.cy, tab.w, tab.scale = 380, 300, 20, 0.8
    """)
    load = lua.eval("function(src, name) return assert(loadstring(src, name)) end")
    for name in ADDON_FILES:
        with open(os.path.join(ROOT, "addon", "TranslateForever", *name.split("\\")), encoding="utf-8") as f:
            load(f.read(), "@" + name)("TranslateForever", lua.table())
    g = lua.globals()
    lua.execute("NOTES = {}; TranslateForever.rethrow = true")
    lua.execute('TranslateForever.On("notify", function(message) NOTES[#NOTES + 1] = message end)')
    for event in ("ADDON_LOADED", "PLAYER_LOGIN"):
        for frame in list(g.FRAMES.values()):
            if frame.scripts.OnEvent:
                frame.scripts.OnEvent(frame, event, "TranslateForever")
    tf, bar = g.TranslateForever, g.TranslateForeverChatBar
    assert abs(bar.scale - 0.8) < 1e-9, "yapışıkken sohbet sekmesinin ölçeğini alır"

    tf.SetSetting("chatBarLocked", False)
    tab = bar.autoToggle
    tab.scripts.OnDragStart(tab)
    bar.cx, bar.cy = 900, 700                        # sekmelerden uzağa bırakıldı: orada kalır
    tab.scripts.OnDragStop(tab)
    # GetPoint düğmelerin kendi ölçüsünde (0.8) sayar; kayıt UIParent ölçüsündedir, düğmeler bırakıldığı yerde kalır
    assert tf.GetSetting("chatBarPos")[3] == 720 and bar.scale == 1 and bar.cx == 720

    tab.scripts.OnDragStart(tab)
    bar.cx, bar.cy = 330, 245                        # sekmenin sağ alt köşesi ekranda (320, 240): yakına bırakıldı, yapışır
    tab.scripts.OnDragStop(tab)
    assert not tf.GetSetting("chatBarPos") and abs(bar.scale - 0.8) < 1e-9
    assert any("yapıştı" in n for n in g.NOTES.values())


# Sağ alt köşesi (400, 300) olan, %80 ölçekli bir sohbet sekmesi: düğmeler yanında durur.
CHAT_TAB = r"""
ChatFrame1 = { isDocked = true }
local tab = CreateFrame("Button", "ChatFrame1Tab")
tab.cx, tab.cy, tab.w, tab.scale = 380, 300, 20, 0.8
"""


def _edit_box(saved="", language="tr"):
    """Düzenleme Modu'yla açılış: eklenti, kutusu ve ayarları."""
    lua, g = boot(edit_mode=True, before=CHAT_TAB, saved=saved, language=language)
    lib = g.ADDON_NS.LibEditMode
    bar = g.TranslateForeverChatBar
    return lua, g, lib, bar, lib.frameSelections[bar]


def _drag_box(box, bar, x, y):
    box.scripts.OnDragStart(box)
    bar.cx, bar.cy = x, y
    box.scripts.OnDragStop(box)


def _middle(bar):
    """Düğmelerin (100 x 28) ortasının ekrandaki yeri, UIParent ölçüsünde."""
    return round((bar.cx + 50) * bar.scale, 3), round((bar.cy + 14) * bar.scale, 3)


def _place(tf, layout):
    place = tf.GetSetting("chatBarLayouts")[layout].place
    return place and (place[1], place[3], place[4])


def test_chat_buttons_have_a_box_in_edit_mode_with_a_place_for_each_layout():
    lua, g, lib, bar, box = _edit_box()
    tf = g.TranslateForever
    assert box is not None and box.system.GetSystemName() == "TranslateForever"
    assert abs(bar.scale - 0.8) < 1e-9, "taşınmadıkça sekmelerin yanında ve onların ölçeğinde"
    assert tf.GetSetting("chatBarLocked") is True            # kilit Düzenleme Modu'ndaki taşımayı engellemez
    g.EditModeManagerFrame.Show(g.EditModeManagerFrame)
    _drag_box(box, bar, 1000, 700)                           # sürüklerken ölçek 0.8, boşta 1
    kept, there = _place(tf, "Modern"), (840.0, 571.2)
    assert kept and not tf.GetSetting("chatBarPos") and bar.scale == 1
    assert _middle(bar) == there, "bırakıldığı yerde"
    tf.SetSetting("auto", True)                              # herhangi bir yenileme yerinden oynatmaz
    assert _middle(bar) == there and _place(tf, "Modern") == kept

    g.UseLayout(2, lua.table("Baskın"))                      # bu düzende taşınmadı: sekmelerin yanında
    assert abs(bar.scale - 0.8) < 1e-9
    _drag_box(box, bar, 100, 900)
    other = _place(tf, "Baskın")
    assert other and other != kept
    g.UseLayout(1)
    assert _middle(bar) == there

    _drag_box(box, bar, 322, 242)                            # sekmelerin yanına bırakıldı: yine yapışır
    assert _place(tf, "Modern") is False and abs(bar.scale - 0.8) < 1e-9
    assert any("yapıştı" in n for n in g.NOTES.values())
    lib.internal.MoveParent(lib.internal, box, 1, 0)         # ok tuşuyla itmek yapıştırmaz
    assert _place(tf, "Modern") is not False


def test_chat_buttons_saved_place_is_kept_and_reset_position_docks_them():
    lua, g, lib, bar, box = _edit_box(saved='chatBarPos = { "BOTTOMLEFT", "BOTTOMLEFT", 300, 400 }')
    tf = g.TranslateForever
    assert (bar.cx, bar.cy, bar.scale) == (300, 400, 1), "güncelleme eski yeri oynatmaz"
    g.EditModeManagerFrame.Show(g.EditModeManagerFrame)
    dialog = lib.internal.dialog                             # kutu seçiliyken "Reset Position" düğmesi
    dialog.selection = box
    dialog.Buttons = lua.eval("{ ResetPositionButton = { SetEnabled = function() end } }")
    dialog.ResetPosition(dialog)
    dialog.selection = None                                  # kapatıldı
    assert _place(tf, "Modern") is False and abs(bar.scale - 0.8) < 1e-9
    assert tf.GetSetting("chatBarPos")[3] == 300, "eski kayıt durur: başka bir düzende hâlâ o yer"
    g.UseLayout(2, lua.table("Baskın"))
    assert (bar.cx, bar.cy) == (300, 400)

    lock = bar.lock                                          # eski yoldan (kilit açıkken) sürüklemek de düzene yazar
    lock.scripts.OnClick(lock, "LeftButton")
    lock.scripts.OnDragStart(lock)
    bar.cx, bar.cy = 700, 800
    lock.scripts.OnDragStop(lock)
    assert _place(tf, "Baskın")[1:] == (700, 800)
    lock.scripts.OnClick(lock, "RightButton")
    assert _place(tf, "Baskın") is False


def test_chat_buttons_size_and_when_to_show_in_edit_mode():
    lua, g, lib, bar, box = _edit_box()
    tf = g.TranslateForever
    when, size = lib.frameSettings[bar][1], lib.frameSettings[bar][2]
    size.set("Modern", 150)
    assert size.get("Modern") == 150 and abs(bar.scale - 1.2) < 1e-9, "sekmelerin ölçeğiyle çarpılır"
    _drag_box(box, bar, 1000, 700)
    assert bar.scale == 1.5
    at = bar.GetPoint(bar)
    offsets = (at[3], at[4])                                 # asıldığı noktadan uzaklık, düğmelerin ölçüsünde
    size.set("Modern", 100)
    at = bar.GetPoint(bar)
    assert bar.scale == 1 and abs(at[3] - offsets[0] * 1.5) < 1e-6 and abs(at[4] - offsets[1] * 1.5) < 1e-6, \
        "boyut değişince asıldığı yer ekranda aynı kalır"

    when.set("Modern", "peace")
    assert bar.shown
    g.FireEvent("PLAYER_REGEN_DISABLED")
    assert not bar.shown
    g.EditModeManagerFrame.Show(g.EditModeManagerFrame)
    assert bar.shown, "Düzenleme Modu'nda her zaman görünür"
    g.EditModeManagerFrame.Hide(g.EditModeManagerFrame)
    assert not bar.shown
    g.FireEvent("PLAYER_REGEN_ENABLED")
    assert bar.shown

    when.set("Modern", "group")
    assert not bar.shown
    g.IN_GROUP = True
    g.FireEvent("GROUP_ROSTER_UPDATE")
    assert bar.shown
    g.IN_GROUP = False
    when.set("Modern", "instance")
    assert not bar.shown
    lua.execute("function IsInInstance() return true, 'party' end")
    g.FireEvent("ZONE_CHANGED_NEW_AREA")
    assert bar.shown
    tf.SetSetting("chatBar", False)                          # kapatılan düğmeler hiçbir koşulda görünmez
    g.FireEvent("GROUP_ROSTER_UPDATE")
    assert not bar.shown


def test_chat_buttons_follow_edit_mode_layout_changes():
    lua, g, lib, bar, box = _edit_box()
    tf = g.TranslateForever
    g.UseLayout(2, lua.table("Bir"))
    _drag_box(box, bar, 1000, 700)
    place = _place(tf, "Bir")
    g.SaveLayouts(lua.table("Iki"))                          # adı değişti
    assert tf.GetSetting("chatBarLayouts")["Bir"] is None and _place(tf, "Iki") == place
    g.SaveLayouts(lua.table("Iki", "Uc"))                    # kopyası yapıldı: aynı yer
    assert _place(tf, "Uc") == place
    g.SaveLayouts(lua.table("Uc"))                           # silindi
    assert tf.GetSetting("chatBarLayouts")["Iki"] is None


def test_chat_buttons_settings_button_opens_the_window_and_edit_mode_is_translated():
    _, g, lib, bar, box = _edit_box(language="en")
    button = lib.frameButtons[bar][1]
    assert button.text == "Open TranslateForever settings"
    button.click()
    assert g.TranslateForeverFrame.shown
    button.click()
    assert g.TranslateForeverFrame.shown, "ikinci tık pencereyi kapatmaz"
    texts = []
    for setting in lib.frameSettings[bar].values():
        texts.append(setting.name)
        texts.append(setting.desc or "")
        choices = setting["values"]                          # .values lupa'nın kendi yöntemi
        texts += [value.text for value in (choices.values() if choices else [])]
    assert "When to show" in texts and "Size" in texts
    assert not [t for t in texts if TURKISH_LETTERS & set(t)]
    assert lib.frameSettings[bar][2].formatter(110) == "110%"


def test_edit_mode_box_has_only_letters_of_the_games_font():
    _, g, lib, bar, _ = _edit_box()
    texts = []

    def collect(value, depth=0):
        for item in value.values():
            if isinstance(item, str):
                texts.append(item)
            elif depth < 4 and hasattr(item, "values") and item != bar:
                collect(item, depth + 1)
    collect(lib.frameSettings[bar])
    collect(lib.frameButtons[bar])
    assert "Savas disinda" in texts and "Zindan ve baskinlarda" in texts and "TranslateForever ayarlarini aç" in texts, texts
    assert not [text for text in texts if set(text) & set("şŞğĞıİ")], texts


def test_chat_buttons_turned_on_later_get_their_box():
    _, g = boot(edit_mode=True, saved="chatBar = false")
    assert g.TranslateForeverChatBar is None
    g.TranslateForever.SetSetting("chatBar", True)
    assert g.ADDON_NS.LibEditMode.frameSelections[g.TranslateForeverChatBar] is not None


def test_chat_buttons_without_edit_mode_behave_as_before():
    _, g = boot(saved='chatBarWhen = "peace", chatBarLayouts = { Modern = { size = 150 } }')
    bar = g.TranslateForeverChatBar
    assert bar.shown and bar.scale == 1
    g.FireEvent("PLAYER_REGEN_DISABLED")
    assert bar.shown, "ayarlanacağı kutu yokken saklanmaz"


TURKISH_LETTERS = set("çğıöşüÇĞİÖŞÜ")


def test_english_interface_has_no_untranslated_text():
    lua, g = boot(language="en", translate_all=False)
    tf = g.TranslateForever

    # arayüzün her parçasını kur ve her ipucunu aç
    slash(g, "")                                     # pencere
    panel = g.TranslateForeverOptions
    panel.scripts.OnShow(panel)                      # ayar sayfası
    g.TranslateForever_Wheel("down", "click")        # çark
    g.TranslateForeverWheel.scripts.OnMouseUp(g.TranslateForeverWheel, "RightButton")
    for frame in list(g.FRAMES.values()):
        hook = lua.eval("function(f) return rawget(f.hooks, 'OnEnter') end")(frame)
        if hook:
            hook(frame)

    # bildirim ve sohbet çıktısı veren yollar
    bar = g.TranslateForeverChatBar
    for command in ("yardim", "kare", "errors", "add", "lang", "service", "keys", "keys", "marker", "marker",
                    "auto", "auto", "lock", "lock", "minimap", "minimap", "offline", "offline", "offline xx yy", "dict", "dict tank",
                    "dict qwzx", "offline tr en"):
        slash(g, command)
        drain(g)
    minimap = g.TranslateForeverMinimapButton
    minimap.scripts.OnEnter(minimap)
    _click_minimap(g, shift=True)
    bar.autoToggle.scripts.OnDragStart(bar.autoToggle)               # kilitliyken sürükleme uyarısı
    bar.lock.scripts.OnClick(bar.lock, "LeftButton")
    bar.lock.scripts.OnClick(bar.lock, "LeftButton")
    slash(g, "test")
    g.RunTimers()                                    # köprü yanıt vermedi
    lua.execute("NOW = NOW + 100; COMBAT = true")
    g.Filter("CHAT_MSG_SAY", "hello", "Bob", 3, "Player-1-OTHER")
    g.Click(3)                                       # savaşta: çeviri masaüstü penceresinde
    g.FilterLanguage("CHAT_MSG_SAY", "Aesire tiras", "Alli", 4, "Common", 7)
    g.Click(4)                                       # karakterin bilmediği dil: çevrilemez
    lua.execute("COMBAT = false")
    drain(g)
    tf.AddReply("One", "one")
    tf.AddReply("Two", "two")
    tf.AddReply("Three", "three")                    # sınır aşıldı uyarısı
    tf.RemoveReply(1)
    send = tf.SendNow
    send("Thanks!"); send("Thanks!")                 # spam uyarısı
    slash(g, "add hello")                            # savaşta değil ama bekleyen çeviri: zaman aşımı
    g.RunTimers()
    slash(g, "dict")                                 # sözlük penceresi
    slash(g, "dict qwzx")

    shown = [fs.text for fs in g.FONTSTRINGS.values()]
    shown += [lua.eval("function(f) return rawget(f, 'text') end")(f) or "" for f in g.FRAMES.values()]
    shown += lines(g.NOTES) + lines(g.PRINTS)
    leftovers = sorted({str(text) for text in shown
                        if isinstance(text, str) and TURKISH_LETTERS & set(text.replace("Türkçe", ""))})
    assert not leftovers, leftovers
    assert len([s for s in shown if isinstance(s, str) and s.strip()]) > 120, "yeterince yazı toplanmadı"
    assert bar.autoToggle.label.text == "Translate: off" and tf.GetReplies()[1].label == "Ready"


def test_language_default_and_switch():
    lua, g = boot(language=None, translate_all=False)                # yeni kurulum
    tf = g.TranslateForever
    assert tf.GetSetting("uiLanguage") == "en" and tf.GetSetting("askLanguage") is True
    assert tf.GetReplies()[1].label == "Hello" and tf.GetReplies()[1].text == "Hello!"

    tf.UpdateReply(2, "label", "My own label")
    tf.SetLanguage("tr")                             # dil değişir, arayüz yeniden yüklenir
    assert tf.GetSetting("uiLanguage") == "tr" and not tf.GetSetting("askLanguage") and g.RELOADS == 1
    assert tf.GetReplies()[1].label == "Selam", "hazır gelen etiket yeni dile çevrilir"
    assert tf.GetReplies()[2].label == "My own label", "kullanıcının değiştirdiği etikete dokunulmaz"
    tf.SetLanguage("tr")                             # aynı dil: yeniden yükleme yok
    assert g.RELOADS == 1

    slash(g, "lang en")
    assert tf.GetSetting("uiLanguage") == "en" and g.RELOADS == 2 and tf.GetReplies()[1].label == "Hello"

    _, old = boot(language=None, translate_all=False)                 # (karşılaştırma için ikinci yeni kurulum)
    assert old.TranslateForever.T("Çevir") == "Translate"
    _, turkish = boot()                              # önceki sürümden gelen kayıt: Türkçe kalır
    assert turkish.TranslateForever.GetSetting("uiLanguage") == "tr" and turkish.TranslateForever.T("Çevir") == "Çevir"


def test_errors_are_caught_and_recorded():
    lua, g = boot()
    lua.execute("TranslateForever.rethrow = false")
    broken = g.TranslateForever.Safe(lua.eval("function() error('bozuk') end"), "yedek")
    assert broken() == "yedek"
    assert "bozuk" in g.TranslateForeverDB.errors[1] and any("Hata" in n for n in lines(g.NOTES))


def test_timeout_reports_receiver_state():
    _, g = boot()
    slash(g, "test")
    g.RunTimers()
    assert any("alıcı odakta: evet, alıcıdaki metin: 0 bayt" in n for n in lines(g.NOTES)), lines(g.NOTES)


def test_notifications_use_the_toast_not_the_chat():
    _, g = boot(toast=True)
    slash(g, "etiket")
    slash(g, "kare")
    assert lines(g.PRINTS) == [], "bilgi mesajları sohbete yazılmamalı"
    slash(g, "yardim")                               # açıkça istenen yardım sohbete yazılır
    assert len(g.PRINTS) == 2


def test_chat_tab_shows_desktop_window_while_selected():
    _, g = boot()
    bar = g.TranslateForeverChatBar
    assert bar.shown
    tab = bar.appTab
    tab.scripts.OnClick(tab, "LeftButton")
    assert bridge.decode(screen(g)) == bridge.Frame(bridge.KIND_APP_TOGGLE, 1, "show")
    advance(g, 0.35)
    assert bridge.decode(screen(g)) == bridge.Frame(bridge.KIND_REQUEST, 2, "1CL\nmy:lang\n[ping]\nok"), "köprü soruluyor"
    g.ReceiverPaste("[[TF:1]]ok")                    # köprü yanıt verdi: uyarı yok
    assert lines(g.NOTES) == []
    drain(g)
    g.FCFDock_SelectWindow()                         # başka bir sohbet sekmesi seçildi
    assert bridge.decode(screen(g)) == bridge.Frame(bridge.KIND_APP_TOGGLE, 3, "hide")
    drain(g)
    g.FCFDock_SelectWindow()                         # zaten seçili değilken yeniden kare yollanmaz
    assert bridge.decode(screen(g)) is None

    slash(g, "")                                     # "Sohbet sekmesi" ayarı kapatılınca gizlenir
    g.TranslateForever.SetSetting("chatBar", False)
    assert not bar.shown


def test_update_check_compares_versions():
    import updates
    assert updates.parse("v1.6.10") == (1, 6, 10)
    assert updates.parse("1.6.0") == updates.parse("1.6")
    assert updates.is_newer("1.6.10", "1.6.9")
    assert updates.is_newer("v1.7", "1.6.2")
    assert not updates.is_newer("1.6.2", "1.6.2")
    assert not updates.is_newer("1.6.1", "1.6.2")
    assert not updates.is_newer("", "1.6.2") and not updates.is_newer("1.6.3", "")
    with open(os.path.join(ROOT, "addon", "TranslateForever", "TranslateForever.toc"), encoding="utf-8") as f:
        toc = f.read()
    assert "## Version: " + updates.current_version() in toc, "kaynaktan çalışırken sürüm .toc'tan gelir"


# ---- sol üst kare --------------------------------------------------------------------------
def test_frames_are_always_the_top_left_block_even_on_wide_screens():
    _, g = boot(strip=True)
    assert g.TranslateForeverStrip is None, "üst kenar şeridi yok"
    slash(g, "test")
    frame = bridge.decode(screen(g))
    assert frame and frame.text == "1CL\nmy:lang\n[test]\nThe connection works."
    g.ReceiverPaste("[[TF:1:tr:s]]Bağlantı çalışıyor.")   # yeni köprünün şerit işareti bir şey değiştirmez
    assert any("Bağlantı çalışıyor" in p for p in lines(g.NOTES))
    drain(g)
    slash(g, "test")
    assert bridge.decode(screen(g)).text.startswith("2CL\nmy:lang"), "ikinci istek de büyük kare"


def test_long_quest_parts_are_shown_as_blocks_one_after_another():
    lua, g = boot(strip=True)
    lua.execute('TranslateForever.Request("quest", "[q]", string.rep("x", 1000), function() end)')
    seen = []
    for _ in range(100):
        frame = bridge.decode(screen(g))
        if frame and (not seen or seen[-1] != frame):
            seen.append(frame)
        advance(g, 0.05)
        if not g.TranslateForeverBridge.shown:
            break
    assert len(seen) == 3 and all(f.kind == bridge.KIND_PART for f in seen), seen


def test_bridge_skips_a_repeated_outgoing_frame_it_already_took():
    import types
    main = _bridge_main()
    calls = []
    fake = types.SimpleNamespace(config={"my_language": "tr", "game_language": "en"}, _parts={},
                                 _last_auto=None, _translate=lambda *args, **kw: calls.append((args, kw)))
    auto = bridge.KIND_OUTGOING_AUTO
    main.App._on_frame(fake, bridge.Frame(auto, 1, "Say\n/s\nselam"))
    main.App._on_frame(fake, bridge.Frame(auto, 2, "↻ Say\n/s\nselam"))      # ilki alınmıştı: atlanır
    assert len(calls) == 1
    main.App._on_frame(fake, bridge.Frame(auto, 3, "↻ Say\n/s\nnasılsın"))   # ilki kaçırılmıştı: çevrilir
    assert len(calls) == 2 and calls[1][0][2] == "[Say] sen" and calls[1][1]["prefix"] == "/s"
    main.App._on_frame(fake, bridge.Frame(auto, 4, "Say\n/s\nselam"))              # aynı mesajı yeniden yazmak serbest
    assert len(calls) == 3


def test_bridge_skips_a_repeated_request_it_already_took():
    import types
    main = _bridge_main()
    calls, pings = [], []
    fake = types.SimpleNamespace(config={"my_language": "tr", "game_language": "en"}, _parts={},
                                 _recent_requests={}, _translate=lambda *args: calls.append(args),
                                 _submit=lambda work: pings.append(work), _return_to_game=lambda *args: None)
    request = bridge.KIND_REQUEST
    main.App._on_frame(fake, bridge.Frame(request, 1, "5\nmy:lang\n[Say] Bob\nhello"))
    main.App._on_frame(fake, bridge.Frame(request, 2, "5\nmy:lang\n↻ [Say] Bob\nhello"))   # ilki alınmıştı
    assert calls == [("hello", "tr", "[Say] Bob", "return", "5:tr")], calls
    main.App._on_frame(fake, bridge.Frame(request, 3, "6\nmy:lang\n↻ [Say] Bob\nhi"))      # ilki kaçırılmıştı
    assert calls[-1] == ("hi", "tr", "[Say] Bob", "return", "6:tr"), "işaret çeviriye ve pencereye gitmez"
    main.App._on_frame(fake, bridge.Frame(request, 4, "7\nmy:lang\n↻ [ping]\nok"))         # yinelenen "[ping]"
    assert len(pings) == 1 and len(calls) == 2, "ping çevrilmeden yanıtlanır"
    for key in fake._recent_requests:                # 15 sn geçti: aynı no ve metin yeni bir istektir
        fake._recent_requests[key] -= main.RETRY_KEEP_SECONDS + 1
    main.App._on_frame(fake, bridge.Frame(request, 5, "5\nmy:lang\n↻ [Say] Bob\nhello"))
    assert len(calls) == 3 and fake._recent_requests and len(fake._recent_requests) == 1, fake._recent_requests


def _returning_app(main, keys):
    """_return_to_game'in gerçek hâli; pano ve tuşlar sahte. keys: panoya konan ve basılanların listesi."""
    import threading
    import types
    main.get_clipboard = lambda: "pano"
    main.set_clipboard = lambda text: keys.append(("pano", text)) or True
    main.bridge.paste_and_enter = lambda hwnd, wanted=lambda: True: bool(wanted()) and (keys.append("yapıştır") or True)
    app = types.SimpleNamespace(config={"my_language": "tr", "game_language": "en"}, _parts={}, _recent_requests={},
                                _cancelled={}, delivery_lock=threading.Lock(), reader=types.SimpleNamespace(hwnd=1),
                                calls=[])
    app._translate = lambda *args: app.calls.append(args)
    for name in ("_on_frame", "_collect_part", "_cancel_requests", "_is_cancelled", "_return_to_game"):
        setattr(app, name, getattr(main.App, name).__get__(app))
    return app


def test_program_does_not_press_keys_for_a_cancelled_request():
    main, keys = _bridge_main(), []
    paste = main.bridge.paste_and_enter
    try:
        app = _returning_app(main, keys)
        app._on_frame(bridge.Frame(bridge.KIND_REQUEST, 1, "12CL\nmy:lang\n[Say] Bob\nhello"))
        request_id = app.calls[0][-1]
        assert request_id == "12CL:tr>en:c", "eklenti, programın iptali bildiğini yanıttan öğrenir"
        started = main.time.monotonic()
        assert app._return_to_game(request_id, "selam", started) == "returned"
        assert keys == [("pano", "[[TF:12CL:tr>en:c]]selam"), "yapıştır", ("pano", "pano")]

        keys.clear()
        app._on_frame(bridge.Frame(bridge.KIND_CANCEL, 2, "12\n13"))
        assert app._return_to_game(request_id, "selam", started) == "cancelled"
        assert app._return_to_game("13CL:tr>en:c", "selam", started) == "cancelled"
        assert keys == [], "panoya da dokunulmaz"
        assert app._return_to_game("1CL:tr>en:c", "selam", started) == "returned", "öteki istekler etkilenmez"

        keys.clear()                                 # /reload sonrası aynı numaralı yeni istek
        app._cancelled["12"] -= 1
        assert app._return_to_game(request_id, "selam", main.time.monotonic()) == "returned"

        keys.clear()                                 # program tuşlara basmak üzereyken gelen iptal
        wait = main.time.sleep
        main.time.sleep = lambda seconds: app._cancel_requests(["12"])
        try:
            assert app._return_to_game(request_id, "selam", main.time.monotonic()) == "cancelled"
        finally:
            main.time.sleep = wait
        assert "yapıştır" not in keys and keys[-1] == ("pano", "pano"), "pano eski hâline döner"

        app._parts["14"] = {"total": 2, "pieces": {1: "x"}, "at": main.time.monotonic()}
        app._on_frame(bridge.Frame(bridge.KIND_CANCEL, 3, "14"))
        assert app._parts == {}, "yarım kalan parçalar da unutulur"
        app._on_frame(bridge.Frame(bridge.KIND_REQUEST, 4, "5L\nmy:lang\n[Say] Bob\nhi"))      # 1.7.2 eklentisi
        assert app.calls[-1][-1] == "5L:tr>en", "iptali bilmeyen eklentinin yanıtı değişmez"
    finally:
        main.bridge.paste_and_enter = paste


def test_program_copies_the_screen_once_per_poll():
    """Program her bakışta önce hiçbir eklenti sürümünün çizmediği bir şeridi, sonra asıl kareyi kopyalıyordu."""
    import types
    polls, grabs = [], []

    class FakeCapture:
        def __init__(self, width=bridge.WIDTH, height=bridge.HEIGHT):
            self.size = (width, height)

        def grab(self, x, y):
            grabs.append(self.size)
            return bytearray(self.size[0] * self.size[1] * 4)

    reader = bridge.BridgeReader(lambda frame: None, lambda found: None)

    def wait(seconds):
        polls.append(seconds)
        if len(polls) == 20:
            reader._halt.set()

    reader._halt.wait = wait
    saved = {name: getattr(bridge, name) for name in ("Capture", "find_game_window", "client_origin", "user32")}
    try:
        bridge.Capture, bridge.find_game_window = FakeCapture, lambda title: 1
        bridge.client_origin = lambda hwnd: (0, 0)
        bridge.user32 = types.SimpleNamespace(IsWindow=lambda hwnd: True, IsIconic=lambda hwnd: False,
                                              GetClientRect=lambda hwnd, rect: 0)
        reader.run()
    finally:
        for name, value in saved.items():
            setattr(bridge, name, value)
    assert len(polls) == 20 and grabs == [(bridge.WIDTH, bridge.HEIGHT)] * 20, (len(polls), len(grabs), set(grabs))


# ---- görev çevirisi ----------------------------------------------------------------------
QUEST_SETUP = r"""
QuestFrame = CreateFrame("Frame", "QuestFrame")
QuestFrame.CloseButton = CreateFrame("Button")
local function QuestFS(name, font)
    local fs = QuestFrame:CreateFontString()
    fs.font = { font, 13, "" }
    function fs:GetFont() return unpack(self.font) end
    function fs:SetFont(f, size, flags) self.font = { f, size, flags } end
    _G[name] = fs
end
QuestFS("QuestInfoTitleHeader", "Fonts\\MORPHEUS.TTF")
QuestFS("QuestInfoDescriptionText", "Fonts\\FRIZQT__.TTF")
QuestFS("QuestInfoObjectivesText", "Fonts\\FRIZQT__.TTF")
QuestFS("QuestProgressTitleText", "Fonts\\MORPHEUS.TTF")
QuestFS("QuestProgressText", "Fonts\\FRIZQT__.TTF")
PLAYER, QUEST_ID = "Sabri", 176
QUEST_BODY = string.rep("Hogger and his gnolls have been raiding the farms of Elwynn. ", 14)
function UnitName() return PLAYER end
function GetQuestID() return QUEST_ID end
function GetTitleText() return "Wanted: Hogger" end
function GetQuestText() return QUEST_BODY .. "\n\nBring me his claw, " .. PLAYER .. "." end
function GetObjectiveText() return "Kill Hogger." end
function GetProgressText() return "Is Hogger dead yet?" end
function QuestInfo_Display()                      -- oyunun yaptığı gibi yazıları doldurur
    QuestInfoTitleHeader:SetText(GetTitleText())
    QuestInfoDescriptionText:SetText(GetQuestText())
    QuestInfoObjectivesText:SetText(GetObjectiveText())
end
"""
BODY_FONT = "Interface\\AddOns\\TranslateForever\\Fonts\\Alegreya.ttf"
TITLE_FONT = "Interface\\AddOns\\TranslateForever\\Fonts\\Metamorphous-Regular.ttf"


def _bridge_main():
    import importlib.machinery
    import importlib.util
    path = os.path.join(ROOT, "app", "main.pyw")
    loader = importlib.machinery.SourceFileLoader("tf_bridge_main", path)
    spec = importlib.util.spec_from_loader("tf_bridge_main", loader)
    module = importlib.util.module_from_spec(spec)
    loader.exec_module(module)
    return module


# ---- masaüstü penceresinin kanal seçicisi ------------------------------------------------
class _FakeEntry:
    def __init__(self):
        self.text = ""

    def get(self):
        return self.text

    def delete(self, *_):
        self.text = ""

    def insert(self, _index, text):
        self.text = text

    def configure(self, **_):
        pass


def _fake_window(main, **config):
    """App'in yazı kutusu ve kanal yöntemleri, Tk olmadan: gönderilenler sent'e yazılır."""
    import json
    import types
    fake = types.SimpleNamespace(config=json.loads(json.dumps(main.DEFAULT_CONFIG)), _asking_name=False,
                                 entry=_FakeEntry(), sent=[], written=[], saves=[], typing=[], button={})
    fake.config.update(config)
    fake.channel_button = types.SimpleNamespace(configure=lambda **kw: fake.button.update(kw))
    for name in ("_entry_submit", "_show_channel", "_set_channel", "_ask_recipient", "_recipient_entered",
                 "_stop_typing"):
        setattr(fake, name, getattr(main.App, name).__get__(fake))
    fake._translate = lambda text, _target, meta, mode, prefix="": fake.sent.append((prefix, text, meta, mode))
    fake._leave_typing = lambda: fake.typing.append("leave")
    fake._start_typing = lambda: fake.typing.append("start")
    fake._set_activatable = lambda _on: None
    fake._write = lambda parts: fake.written.extend(parts)
    fake._save_channel = lambda: fake.saves.append((fake.config["window_channel"], list(fake.config["recent_whispers"])))
    return fake


def _submit(fake, text):
    fake.entry.text = text
    return fake._entry_submit(None)


def test_window_channel_helpers():
    main = _bridge_main()
    main.i18n.set_language("tr")
    assert main.whisper_prefix("  Dark   Mage ") == "/cw Dark Mage", "iki kelimelik ad /cw ister"
    assert main.whisper_prefix("Jaina") == "/w Jaina" and main.whisper_prefix("  ") == ""
    assert main.whisper_name("/cw Dark Mage") == "Dark Mage" and main.whisper_name("/W Jaina") == "Jaina"
    assert main.whisper_name("/p") == "" and main.whisper_name("/w") == "" and main.whisper_name("") == ""
    assert main.recipient_from_text("/cw Yunoh Dedale") == "Yunoh Dedale"
    assert main.recipient_from_text(" Yunoh  Dedale ") == "Yunoh Dedale"
    assert main.channel_label("") == "Oyundaki kanal ▾" and main.channel_label("/p") == "Grup ▾"
    assert main.channel_label("/cw Dark Mage") == "Fısıltı: Dark Mage ▾"
    assert main.channel_label("/w Averyveryverylongname") == "Fısıltı: Averyveryveryl… ▾"
    assert main.channel_label("/2") == "/2 ▾", "elle yazılmış başka kanal olduğu gibi gösterilir"
    assert main.saved_channel({"window_channel": "/g"}) == "/g"
    assert main.saved_channel({"window_channel": "hello"}) == "" and main.saved_channel({"window_channel": 3}) == ""
    assert main.saved_channel({}) == ""
    recent = main.remember_recipient(["Jaina", "dark mage", "A", "B", "C"], "Dark  Mage")
    assert recent == ["Dark Mage", "Jaina", "A", "B", "C"], "aynı ad bir kez, en yenisi başta"
    assert main.remember_recipient(recent, "Thrall") == ["Thrall", "Dark Mage", "Jaina", "A", "B"], "en fazla 5"
    assert main.remember_recipient("bozuk", "") == [] and main.remember_recipient([3, " ", "Bob"], "") == ["Bob"]
    main.i18n.set_language("en")
    try:
        assert main.channel_label("") == "Game's channel ▾" and main.channel_label("/g") == "Guild ▾"
        assert main.channel_label("/w Jaina") == "Whisper: Jaina ▾"
    finally:
        main.i18n.set_language("tr")


def test_window_sends_to_the_chosen_channel_and_remembers_it():
    main = _bridge_main()
    main.i18n.set_language("tr")
    win = _fake_window(main)
    win._show_channel()
    assert win.button == {"text": "Oyundaki kanal ▾", "fg": main.GOLD}
    _submit(win, "selam")                                # seçim yok: oyundaki kanal (önek yok), bugünkü gibi
    assert win.sent[-1] == ("", "selam", "[elle] sen", "manual") and win.typing[-1] == "leave"

    win._set_channel("/p")
    assert win.button["text"] == "Grup ▾" and win.saves[-1] == ("/p", []), "seçim hemen kaydedilir"
    _submit(win, "tank hazır mı")
    assert win.sent[-1] == ("/p", "tank hazır mı", "[elle /p] sen", "manual")
    _submit(win, "/1 grup arıyoruz")                     # elle yazılan önek yalnızca bu mesaj için
    assert win.sent[-1][:2] == ("/1", "grup arıyoruz") and win.config["window_channel"] == "/p"
    _submit(win, "/cw Yunoh Dedale merhaba")             # elle fısıltı: son alıcılara girer, seçim değişmez
    assert win.sent[-1][:2] == ("/cw Yunoh Dedale", "merhaba")
    assert win.config["recent_whispers"] == ["Yunoh Dedale"] and win.config["window_channel"] == "/p"

    win._ask_recipient()                                 # menüde "Fısıltı…": kutu adı sorar
    assert win._asking_name and win.button["text"] == "Kime?" and win.typing[-1] == "start"
    sent = len(win.sent)
    assert _submit(win, "Dark Mage") == "break"
    assert len(win.sent) == sent, "ad yazılınca mesaj gönderilmez"
    assert not win._asking_name and win.typing[-1] == "start", "yazma sürer: sıradaki mesaj bu kişiye"
    assert win.config["window_channel"] == "/cw Dark Mage"
    assert win.config["recent_whispers"] == ["Dark Mage", "Yunoh Dedale"]
    assert win.button["text"] == "Fısıltı: Dark Mage ▾"
    _submit(win, "nasılsın")
    assert win.sent[-1][:2] == ("/cw Dark Mage", "nasılsın")

    win._ask_recipient()
    _submit(win, "Jaina")                                # tek kelimelik ad /w ile
    _submit(win, "hi")
    assert win.sent[-1][:2] == ("/w Jaina", "hi")

    win._ask_recipient()
    _submit(win, "Bir Iki Uc")                           # en çok iki kelime: alıcı değişmez
    assert win.config["window_channel"] == "/w Jaina" and win.written[-1][1] == "error"
    assert win.typing[-1] == "leave"
    win._ask_recipient()
    win._stop_typing()                                   # ad yazılmadan çıkıldı (Esc ya da oyuna tıklama)
    assert not win._asking_name and win.button["text"] == "Fısıltı: Jaina ▾"

    off = _fake_window(main, window_auto_send=False, window_channel="/g")
    off._show_channel()                                  # yalnızca pano: kanal kullanılmaz, düğme sönük
    assert off.button == {"text": "Lonca ▾", "fg": main.DIM}
    _submit(off, "selam")
    assert off.sent[-1][:3] == ("", "selam", "[elle] sen")

    win._ask_recipient()                                 # Ctrl+Enter de adı kaydeder, çevirmez
    win._entry_translate_only = main.App._entry_translate_only.__get__(win)
    win.entry.text = "Thrall"
    assert win._entry_translate_only(None) == "break" and win.config["window_channel"] == "/w Thrall"


def _quest_boot():
    lua, g = boot()
    lua.execute(QUEST_SETUP)
    for frame in list(g.FRAMES.values()):            # sonradan yüklenen arayüz: düğmeler bağlanır
        if frame.scripts.OnEvent:
            frame.scripts.OnEvent(frame, "ADDON_LOADED", "Blizzard_UIPanels_Game")
    return lua, g


def _fire(g, event):
    for frame in list(g.FRAMES.values()):
        if frame.scripts.OnEvent:
            frame.scripts.OnEvent(frame, event)


def _collect_frames(g):
    seen = []
    for _ in range(400):
        frame = bridge.decode(screen(g))
        if frame and (not seen or seen[-1] != frame):
            seen.append(frame)
        advance(g, 0.05)
        if not g.TranslateForeverBridge.shown:
            break
    return seen


def _assemble(frames):
    import types
    main = _bridge_main()
    fake = types.SimpleNamespace(_parts={})
    whole = None
    for frame in frames:
        whole = main.App._collect_part(fake, frame.text) or whole
    return main, fake, whole


ANSWER = ("Aranıyor: Hogger\n\nHogger ve gnollları |cff Elwynn çiftliklerine saldırıyor.\n\n"
          "Pençesini getir, Sabri.\n\nHogger'ı öldür.\n")


def test_quest_translation_replaces_the_quest_text_in_place():
    lua, g = _quest_boot()
    tf = g.TranslateForever
    lua.execute("QuestInfo_Display()")
    _fire(g, "QUEST_DETAIL")
    button = tf.QuestButtons[1]
    assert button.label.text == "[TR]"
    button.scripts.OnClick(button)
    assert button.label.text == "[...]", "beklerken düğme gösterir"
    assert tf.QuestPanel() is None, "yerinde çeviride panel açılmaz"
    assert g.ReceiverFocused(), "çeviri alıcı kutusuna geri yapıştırılacak"

    frames = _collect_frames(g)
    assert len(frames) == 3 and all(f.kind == bridge.KIND_PART for f in frames), frames
    main, fake, whole = _assemble(frames)
    request_id, target, meta, text = whole.split("\n", 3)
    assert (request_id, target, meta) == ("1CL", "quest", "[görev]")
    assert text.startswith("Wanted: Hogger\n\nHogger and his gnolls")
    assert text.endswith("\n\nBring me his claw, Sabri.\n\nKill Hogger."), text[-80:]
    assert fake._parts == {}, "tamamlanan istek unutulur"

    answer = main.quest_line(ANSWER)
    assert answer == ("Aranıyor: Hogger<br><br>Hogger ve gnollları |cff Elwynn çiftliklerine saldırıyor.<br><br>"
                      "Pençesini getir, Sabri.<br><br>Hogger'ı öldür.")
    g.ReceiverPaste("[[TF:1:tr]]" + answer)
    title, body, goal = g.QuestInfoTitleHeader, g.QuestInfoDescriptionText, g.QuestInfoObjectivesText
    assert title.text == "Araniyor: Hogger", "oyunun yazı tipinde olmayan ı, ş, ğ en yakın harfle yazılır"
    assert title.font[1] == "Fonts\\MORPHEUS.TTF" and title.font[2] == 13, "başlık oyunun kendi yazı tipiyle"
    assert body.text == "Hogger ve gnolllari ||cff Elwynn çiftliklerine saldiriyor.\n\nPençesini getir, Sabri."
    assert body.font[1] == "Fonts\\FRIZQT__.TTF" and body.font[2] == 13, "metin oyunun kendi yazı tipiyle"
    assert goal.text == "Hogger'i öldür."
    assert button.label.text == "[TR]" and tf.QuestPanel() is None, "çeviri yerinde: panel açılmaz"
    assert not g.ReceiverFocused()

    entry = g.TranslateForeverDB.quests.tr[176]          # görev kütüphanesi (hesap geneli)
    assert entry.title == "Aranıyor: Hogger" and entry.who == "Sabri"
    assert entry.objective == "Hogger'ı öldür."

    button.scripts.OnClick(button)                       # özgün metne dön
    assert title.text == "Wanted: Hogger" and goal.text == "Kill Hogger."
    assert body.font[1] == "Fonts\\FRIZQT__.TTF" and title.font[1] == "Fonts\\MORPHEUS.TTF"
    assert g.TranslateForeverDB.questAuto is False

    button.scripts.OnClick(button)                       # yeniden: kütüphaneden, köprüye sorulmaz
    assert not g.TranslateForeverBridge.shown and title.text == "Araniyor: Hogger"

    lua.execute('PLAYER = "Ali"; QuestInfo_Display()')   # başka karakter, aynı görev: çevrimdışı
    g.RunTimers()                                        # çeviri bir sonraki karede yazılır
    assert not g.TranslateForeverBridge.shown
    assert body.text.endswith("Pençesini getir, Ali."), body.text
    assert title.text == "Araniyor: Hogger"

    lua.execute("QUEST_ID = 177; function GetTitleText() return 'Other quest' end; QuestInfo_Display()")
    g.RunTimers()
    assert title.text == "Other quest" and body.font[1] == "Fonts\\FRIZQT__.TTF", "bilinmeyen görev özgün kalır"

    lua.execute("QUEST_ID = 176; function GetTitleText() return 'Wanted: Hogger' end; QuestInfo_Display()")
    g.RunTimers()
    assert title.text == "Araniyor: Hogger"
    g.QuestFrame.hooks.OnHide(g.QuestFrame)              # pencere kapandı: özgün metin ve yazı tipi geri
    assert title.text == "Wanted: Hogger" and body.font[1] == "Fonts\\FRIZQT__.TTF"


def _translated_quest(lang="tr", setup=""):
    lua, g = _quest_boot()
    lua.execute(setup + "\nQuestInfo_Display()")
    _fire(g, "QUEST_DETAIL")
    g.RunTimers()
    button = g.TranslateForever.QuestButtons[1]
    button.scripts.OnClick(button)
    _collect_frames(g)
    g.ReceiverPaste("[[TF:1:" + lang + "]]" + _bridge_main().quest_line(ANSWER))
    return lua, g, button


def test_quest_library_is_only_used_for_the_same_text():
    lua, g, _ = _translated_quest()
    title, body = g.QuestInfoTitleHeader, g.QuestInfoDescriptionText
    assert title.text == "Araniyor: Hogger"
    lua.execute('QUEST_BODY = "The text changed in a patch."; QuestInfo_Display()')
    g.RunTimers()
    assert body.text.startswith("The text changed in a patch."), "başka metne eski çeviri yazılmaz"
    assert title.text == "Araniyor: Hogger", "metni değişmeyen başlığın çevirisi kalır"
    # köprü bu oturumda yanıt verdi: değişen bölüm ondan kendiliğinden istenir (başlık ve hedef gönderilmez)
    frames = _collect_frames(g)
    assert len(frames) == 1 and frames[0].text.endswith("\nThe text changed in a patch.\n\nBring me his claw, Sabri.")
    assert "Wanted: Hogger" not in frames[0].text and "Kill Hogger." not in frames[0].text
    lua.execute('QUEST_BODY = string.rep("Hogger and his gnolls have been raiding the farms of Elwynn. ", 14)')
    lua.execute('PLAYER = "Sabrina"; QuestInfo_Display()')
    g.RunTimers()
    assert body.text.endswith("Pençesini getir, Sabrina."), body.text


def test_quest_fonts_follow_my_language():
    _, g, _ = _translated_quest("ru")                     # Metamorphous'ta Kiril harfleri yok
    title, body = g.QuestInfoTitleHeader, g.QuestInfoDescriptionText
    assert title.text == "Aranıyor: Hogger" and title.font[1] == "Fonts\\MORPHEUS.TTF"
    assert body.font[1] == BODY_FONT
    _, g, _ = _translated_quest("ja")                     # Çince, Japonca...: oyunun yazı tipi kalır
    assert g.QuestInfoTitleHeader.font[1] == "Fonts\\MORPHEUS.TTF"
    assert g.QuestInfoDescriptionText.font[1] == "Fonts\\FRIZQT__.TTF"
    assert g.QuestInfoDescriptionText.text.startswith("Hogger ve gnollları")


def test_quest_title_decoration_is_kept_and_not_translated():
    deco = "|Hquest_decoration:1|h|A:questlog-questtypeicon-dungeon:16:16|a|h "
    lua, g, button = _translated_quest(setup="function GetTitleText() return '" + deco + "Wanted: Hogger' end")
    assert g.QuestInfoTitleHeader.text == deco + "Araniyor: Hogger"
    button.scripts.OnClick(button)
    assert g.QuestInfoTitleHeader.text == deco + "Wanted: Hogger"


def test_quest_translation_with_changed_paragraphs_opens_the_panel():
    lua, g = _quest_boot()
    tf = g.TranslateForever
    lua.execute("QuestInfo_Display()")
    _fire(g, "QUEST_DETAIL")
    button = tf.QuestButtons[1]
    button.scripts.OnClick(button)
    _collect_frames(g)
    g.ReceiverPaste("[[TF:1:tr]]Aranıyor: Hogger<br><br>Hepsi tek paragrafta.")
    panel = tf.QuestPanel()
    assert panel.shown and panel.text.text == "Aranıyor: Hogger\n\nHepsi tek paragrafta."
    assert g.QuestInfoTitleHeader.text == "Wanted: Hogger", "yerine yazılamayan çeviri pencereye dokunmaz"
    assert not g.TranslateForeverDB.quests, "parçaları tutmayan çeviri saklanmaz"


def test_quest_progress_page_and_missing_bridge():
    lua, g = _quest_boot()
    tf = g.TranslateForever
    _fire(g, "QUEST_PROGRESS")
    lua.execute("QuestProgressTitleText:SetText(GetTitleText()); QuestProgressText:SetText(GetProgressText())")
    button = tf.QuestButtons[1]
    button.scripts.OnClick(button)
    frames = _collect_frames(g)
    assert len(frames) == 1 and frames[0].text.endswith("\nWanted: Hogger\n\nIs Hogger dead yet?"), frames
    g.RunTimers()                                    # köprü yanıt vermedi
    panel = tf.QuestPanel()
    assert "TranslateForever.exe" in panel.text.text, panel.text.text
    assert button.label.text == "[TR]"

    _fire(g, "QUEST_DETAIL")                         # yeni sayfa: eski not kapanır
    assert not panel.shown


def test_quest_page_with_a_part_missing_from_the_pack():
    """Pakette görevin başlığı var, ilerleme metni yok (95776): başlık yine çevrilir; eksik bölüm önce
    tıklamayla, köprü yanıt verdikten sonra kendiliğinden istenir ve kütüphaneye girer."""
    lua, g = _quest_boot()
    tf = g.TranslateForever
    lua.execute("""
        TranslateForeverQuestPacks = { tr = { Get = function(id)
            if id == 95776 or id == 95777 then return { title = "Tek İyi Brinescale...", reward = "Döndün." } end
        end } }
        QUEST_ID = 95776
        PROGRESS = "They are a foe worthy of my blade."
        function GetTitleText() return "The Only Good Brinescale..." end
        function GetProgressText() return PROGRESS end
    """)
    title, body = g.QuestProgressTitleText, g.QuestProgressText
    button = tf.QuestButtons[1]

    def open_page():
        _fire(g, "QUEST_PROGRESS")
        lua.execute("QuestProgressTitleText:SetText(GetTitleText()); QuestProgressText:SetText(GetProgressText())")
        g.RunTimers()                                # çeviri bir sonraki karede yazılır

    open_page()
    assert title.text == "Tek Iyi Brinescale...", "paketteki başlık, ilerleme metni olmasa da yazılır"
    assert body.text == "They are a foe worthy of my blade.", "çevirisi olmayan bölüm özgün kalır"
    assert not g.TranslateForeverBridge.shown, "köprü yanıt vermediyse kendiliğinden istek gönderilmez"

    button.scripts.OnClick(button)                   # köprü hiç yanıt vermedi: tıklama özgün metne döner
    assert title.text == "The Only Good Brinescale..." and not g.TranslateForeverBridge.shown
    button.scripts.OnClick(button)                   # çeviri yeniden açılır: yalnızca eksik bölüm istenir
    assert button.label.text == "[...]" and title.text == "Tek Iyi Brinescale..."
    frames = _collect_frames(g)
    assert len(frames) == 1 and frames[0].text.endswith("\nThey are a foe worthy of my blade."), frames
    assert "Brinescale" not in frames[0].text, "paketteki başlık yeniden çevirtilmez"
    g.ReceiverPaste("[[TF:1:tr]]Kılıcıma layık bir düşman.")
    assert body.text == "Kilicima layik bir düsman." and title.text == "Tek Iyi Brinescale..."
    entry = g.TranslateForeverDB.quests.tr[95776]
    assert entry.progress == "Kılıcıma layık bir düşman." and entry.title is None, "yalnızca gelen bölüm saklanır"

    lua.execute("QuestFrame.hooks.OnHide(QuestFrame)")
    open_page()                                      # yeniden: başlık paketten, ilerleme kütüphaneden
    assert body.text == "Kilicima layik bir düsman." and title.text == "Tek Iyi Brinescale..."
    assert not g.TranslateForeverBridge.shown
    button.scripts.OnClick(button)                   # tamamı çevrili: tıklama özgün metne döner
    assert body.text == "They are a foe worthy of my blade." and title.text == "The Only Good Brinescale..."
    button.scripts.OnClick(button)

    lua.execute('QUEST_ID = 95777; PROGRESS = "Is their leader dead?"')
    lua.execute("REAL_PENDING = TranslateForever.ChatPending; TranslateForever.ChatPending = function() return true end")
    open_page()                                      # köprü sohbete bir çeviri yazmak üzere: araya girilmez
    assert title.text == "Tek Iyi Brinescale..." and not g.TranslateForeverBridge.shown
    lua.execute("TranslateForever.ChatPending = REAL_PENDING; QuestFrame.hooks.OnHide(QuestFrame)")
    assert not tf.ChatPending()
    open_page()                                      # köprü artık yanıt verdi: eksik bölüm kendiliğinden istenir
    assert title.text == "Tek Iyi Brinescale..." and button.label.text == "[...]"
    frames = _collect_frames(g)
    assert len(frames) == 1 and frames[0].text.endswith("\nIs their leader dead?"), frames
    g.ReceiverPaste("[[TF:2:tr]]Liderleri öldü mü?")
    assert body.text == "Liderleri öldü mü?" and tf.QuestPanel() is None
    assert g.TranslateForeverDB.quests.tr[95777].progress == "Liderleri öldü mü?"

    lua.execute('QUEST_ID = 95777; PROGRESS = "A third text."')
    open_page()
    _collect_frames(g)
    g.RunTimers()                                    # kendiliğinden istek yanıtsız kaldı: not paneli açılmaz
    assert tf.QuestPanel() is None and body.text == "A third text." and button.label.text == "[TR]"

    lua.execute('NOW = NOW + 61; PROGRESS = "A fourth text."')
    open_page()                                      # bekleme doldu ama köprü yanıt vermedi: kendiliğinden istek yok
    assert not g.TranslateForeverBridge.shown and body.text == "A fourth text."
    assert not tf.BridgeAlive()
    button.scripts.OnClick(button)                   # köprü yanıt vermiyor: tıklama özgün metne döner
    assert title.text == "The Only Good Brinescale..." and not g.TranslateForeverBridge.shown
    button.scripts.OnClick(button)                   # çeviri yeniden açılır, eksik bölüm istenir; köprü çeviremedi
    _collect_frames(g)
    g.ReceiverPaste("[[TF:4:tr]](çeviri yapılamadı: zaman aşımı)")
    assert body.text == "A fourth text.", "köprünün hata satırı görevin yerine yazılmaz"
    assert "zaman aşımı" in tf.QuestPanel().text.text, "hata, not panelinde gösterilir"
    assert g.TranslateForeverDB.quests.tr[95777].progress == "Liderleri öldü mü?", "hata satırı kütüphaneye girmez"


def test_automatic_quest_request_holds_the_keyboard_only_briefly():
    """Kullanıcının tıklamadığı istek: programı iptali bilen oyuncuda klavye en çok 4 sn (ve karelerin süresi)
    tutulur ve pencere kapanınca hemen döner. Eski program geç yanıtı yine yazacağı için ona eskisi kadar süre tanınır."""
    def page(reply):
        lua, g = _quest_boot()
        lua.execute("""
            TranslateForeverQuestPacks = { tr = { Get = function(id) return { title = "Tek İyi Brinescale..." } end } }
            QUEST_ID = 95776
            function GetTitleText() return "The Only Good Brinescale..." end
            function GetProgressText() return PROGRESS or "They are a foe worthy of my blade." end
            DELAYS = {}
            C_Timer.After = function(delay, fn) DELAYS[#DELAYS + 1] = delay; TIMERS[#TIMERS + 1] = fn end
        """)
        g.Filter("CHAT_MSG_SAY", "the weather is weird today", "Bob", 1, "Player-1-OTHER")
        g.Click(1)
        g.ReceiverPaste(reply)                       # program bu oturumda yanıt verdi
        drain(g)
        g.RunTimers()
        open_page(lua, g)
        assert g.ReceiverFocused() and [f.kind for f in _collect_frames(g)] == [bridge.KIND_PART]
        return lua, g, max(lines(g.DELAYS)[-2:])

    def open_page(lua, g):
        _fire(g, "QUEST_PROGRESS")
        lua.execute("QuestProgressTitleText:SetText(GetTitleText()); QuestProgressText:SetText(GetProgressText())")
        g.RunTimers()

    new, old = "[[TF:1CL:tr>en:c]]bugün hava tuhaf", "[[TF:1CL:tr>en]]bugün hava tuhaf"
    lua, g, wait = page(new)
    assert abs(wait - 4.3) < 1e-6, wait
    lua.execute("QuestFrame.hooks.OnHide(QuestFrame)")
    assert not g.ReceiverFocused() and _cancelled(g) == ["2"], "pencere kapandı: klavye hemen oyuna döner"
    g.RunTimers()
    open_page(lua, g)
    assert g.ReceiverFocused(), "sayfa yeniden açılınca eksik bölüm yine istenir"
    drain(g)
    notes = len(g.NOTES)
    g.RunTimers()                                    # bu kez pencere açıkken süre doldu
    assert not g.ReceiverFocused() and _cancelled(g) == ["3"]
    assert len(g.NOTES) == notes and not g.TranslateForever.BridgeKnownDown(), "tıklanmadı: uyarı yok, program yalnızca yavaş olabilir"
    lua.execute('PROGRESS = "Another page."')
    open_page(lua, g)
    assert not g.ReceiverFocused(), "biri yanıtsız kaldı: program yeniden yanıt verene kadar kendiliğinden istek yok"

    lua, g, wait = page(old)
    assert abs(wait - 15.3) < 1e-6, wait
    lua.execute("QuestFrame.hooks.OnHide(QuestFrame)")
    assert g.ReceiverFocused(), "eski program yanıtı yine yazar: alıcı beklemezse Enter'ı sohbeti açardı"


def test_quest_texts_missing_from_the_pack_are_captured():
    """Toplayıcı: paketin bilmediği görev metni, karakter adı ayıklanarak kayda yazılır."""
    lua, g = _quest_boot()
    lua.execute("""
        TranslateForeverQuestPacks = { tr = { Get = function(id)
            if id == 95776 then return { title = "Tek İyi Brinescale..." } end
            if id == 176 then return { title = "Aranıyor: Hogger", progress = "Hogger öldü mü?" } end
        end } }
        QUEST_ID = 95776
        PROGRESS = "They are a foe worthy of my blade, Sabri.\\r\\n\\r\\nReturn when it is done."
        function GetTitleText() return "The Only Good Brinescale..." end
        function GetProgressText() return PROGRESS end
        function GetRewardText() return "You have done well, Sabri." end
        function UnitClass() return "Warrior", "WARRIOR" end
        function UnitRace() return "Orc", "Orc" end
        function GetLocale() return "enUS" end
        function GetBuildInfo() return "1.60.1", "71346" end
    """)
    db = g.TranslateForeverDB
    _fire(g, "QUEST_PROGRESS")
    assert db.questTexts is None, "oyuncuda toplanmaz: yalnızca geliştirici açarsa"
    slash(g, "collect")
    _fire(g, "QUEST_PROGRESS")
    entry = db.questTexts[95776]
    assert entry.progress.text == "They are a foe worthy of my blade, $N.\n\nReturn when it is done."
    assert entry.title is None, "paketin bildiği metin kaydedilmez"
    assert (entry.progress["class"], entry.progress.race) == ("Warrior", "Orc")
    assert (entry.progress.locale, entry.progress.build) == ("enUS", "1.60.1.71346")
    entry.progress.mark = True
    _fire(g, "QUEST_PROGRESS")
    assert db.questTexts[95776].progress.mark, "aynı metin yeniden yazılmaz"
    _fire(g, "QUEST_COMPLETE")
    assert db.questTexts[95776].reward.text == "You have done well, $N."

    lua.execute('QUEST_ID = 176; PROGRESS = "Is Hogger dead yet?"')
    _fire(g, "QUEST_PROGRESS")
    assert db.questTexts[176] is None, "paketin bildiği görev kaydedilmez"
    lua.execute('QUEST_ID = 95999; TranslateForeverDB.questAuto = false')
    _fire(g, "QUEST_PROGRESS")
    assert db.questTexts[95999] is None, "görev çevirisi kapalıyken toplanmaz"
    lua.execute('TranslateForeverDB.questAuto = true; TranslateForeverQuestPacks = nil')
    _fire(g, "QUEST_PROGRESS")
    assert db.questTexts[95999] is None, "paket yoksa neyin eksik olduğu bilinmez: toplanmaz"
    slash(g, "collect")                              # kapatılınca önceden toplananlar silinmez
    assert db.questCapture is False and db.questTexts[95776].reward.text == "You have done well, $N."


def _capture_tool():
    import importlib.util
    spec = importlib.util.spec_from_file_location(
        "tf_import_quest_captures", os.path.join(ROOT, "tools", "import_quest_captures.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_captured_quest_texts_are_imported_without_names():
    """tools/import_quest_captures.py: SavedVariables kaydını okur, adları ayıklar, şüpheli metni işaretler."""
    import contextlib
    import io
    import json
    import tempfile
    tool = _capture_tool()
    quiet = contextlib.redirect_stdout(io.StringIO())
    saved = '''
TranslateForeverDB = {
["uiLanguage"] = "tr",
["replies"] = {
"Thanks!", -- [1]
{
["label"] = "Ready",
}, -- [2]
},
["quests"] = {
["tr"] = {
[95776] = {
["progress"] = "Kılıcıma layık, Sabri.",
["who"] = "Sabri",
["by"] = {
["progress"] = "Ayşe",
},
},
},
},
["questTexts"] = {
[95776] = {
["progress"] = {
["text"] = "They are a \\"foe\\" worthy of my blade, $N.\\n\\nAsk Ayşe; even an orc knows. Orcs do.",
["class"] = "Warrior",
["race"] = "Orc",
["locale"] = "enUS",
["build"] = "1.60.1.71346",
},
["reward"] = {
["text"] = "You have done well, $N.",
["class"] = "Warrior",
["race"] = "Orc",
["locale"] = "enUS",
},
},
[176] = {
["progress"] = {
["text"] = "Is Hogger dead yet?",
["locale"] = "enUS",
},
},
[300] = {
["progress"] = {
["text"] = "Ist er tot?",
["locale"] = "deDE",
},
},
},
["ratio"] = -1.5,
["flag"] = false,
}
'''
    with tempfile.TemporaryDirectory() as folder:
        path = os.path.join(folder, "TranslateForever.lua")
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(saved)
        db = tool.read_saved_variables(path)
        assert db["replies"] == {1: "Thanks!", 2: {"label": "Ready"}} and db["ratio"] == -1.5 and db["flag"] is False
        assert tool.character_names(db) == {"Sabri", "Ayşe"}

        found, stats = tool.collect([db], {"176": {"progress": "Is Hogger dead yet?"}})
        assert stats == {"seen": 4, "otherLocale": 1, "alreadyInDataset": 1} and set(found) == {"95776"}
        progress = found["95776"]["progress"]
        assert progress["text"] == 'They are a "foe" worthy of my blade, $N.\n\nAsk $N; even an orc knows. Orcs do.'
        assert "'Orc' (race" in progress["review"] and "Warrior" not in progress["review"]
        assert found["95776"]["reward"] == {"text": "You have done well, $N."}

        out = os.path.join(folder, "captures", "en-US.json")
        with quiet:
            assert tool.main([path, "--out", out]) == 0
        with open(out, encoding="utf-8") as f:
            written = f.read()
        assert "Sabri" not in written and "Ayşe" not in written and folder not in written
        data = json.loads(written)
        assert data["95776"]["progress"] == progress and "300" not in data
        # elle düzeltilen alan yeniden aktarmada korunur
        data["95776"]["progress"] = {"text": "Edited by hand."}
        with open(out, "w", encoding="utf-8") as f:
            json.dump(data, f)
        with quiet:
            assert tool.main([path, "--out", out]) == 0
        with open(out, encoding="utf-8") as f:
            assert json.load(f)["95776"]["progress"] == {"text": "Edited by hand."}


def _api_quest(g, quest_id=176, **texts):
    """Kendi görev sayfasını çizen eklentinin gördüğü: (çeviriler ya da None, durum)."""
    result = g.TranslateForeverAPI.Quest(quest_id, g.PAGE if not texts else texts["page"])
    translated, state = result if isinstance(result, tuple) else (result, None)
    return (dict(translated.items()) if translated else None), state


def test_other_addons_show_quest_translations_on_their_own_page():
    """Navigator Forever'ın görev sayfası: çeviriyi TranslateForeverAPI'den alır, yazıları kendisi çizer."""
    lua, g = _quest_boot()
    api = g.TranslateForeverAPI
    lua.execute("""
        CHANGES = 0
        TranslateForeverAPI.OnQuestChange(function() CHANGES = CHANGES + 1 end)
        OWN = CreateFrame("Frame")
        PAGE = { title = "Wanted: Hogger", objective = "Kill Hogger.",
                 description = "Hogger is raiding.\\n\\nBring me his claw, Sabri." }
        TranslateForeverQuestPacks = { tr = { Get = function(id)
            if id == 94427 then
                return { title = "Işık Dersi", objective = "Tanis ile konuş.", description = "Ey {name}, ğüç." }
            elseif id == 500 then
                return { title = "Yarım Görev" }
            end
        end } }
    """)
    assert api.version == 1 and api.QuestTag() == "TR" and api.QuestFont() is None
    assert api.QuestTip(176, g.PAGE)[1] == "Görevi çevir"

    # pakette olan görev: masaüstü programı olmadan, tıklamadan
    translated, state = _api_quest(g, 94427)
    assert state == "translated" and translated == {
        "title": "Isik Dersi", "objective": "Tanis ile konus.", "description": "Ey Sabri, güç."}, translated
    assert api.QuestTip(94427, g.PAGE)[1] == "Özgün metin"
    api.ClickQuest(94427, g.PAGE, g.OWN)                 # özgün metne dön: ayar bütün görev pencereleriyle ortak
    assert _api_quest(g, 94427) == (None, "off") and g.TranslateForeverDB.questAuto is False and g.CHANGES > 0
    api.ClickQuest(94427, g.PAGE, g.OWN)
    assert _api_quest(g, 94427)[1] == "translated" and not g.TranslateForeverBridge.shown

    # pakette olmayan görev: tıklayınca köprüden istenir, gelince sayfa yeniden çizilir ve kütüphaneye girer
    assert _api_quest(g) == (None, "none") and not g.TranslateForeverBridge.shown
    before = g.CHANGES
    api.ClickQuest(176, g.PAGE, g.OWN)
    assert _api_quest(g) == (None, "waiting") and g.CHANGES > before
    frames = _collect_frames(g)
    text = "".join(f.text.split("\n", 3)[3] for f in frames)
    assert text.endswith("Wanted: Hogger\n\nKill Hogger.\n\nHogger is raiding.\n\nBring me his claw, Sabri."), text
    before = g.CHANGES
    g.ReceiverPaste("[[TF:1:tr]]Aranıyor<br><br>Öldür.<br><br>Saldırıyor.<br><br>Getir, Sabri.")
    assert g.CHANGES > before and g.TranslateForever.QuestPanel() is None
    translated, state = _api_quest(g)
    assert state == "translated" and translated["description"] == "Saldiriyor.\n\nGetir, Sabri.", translated
    assert g.TranslateForeverDB.quests.tr[176].title == "Aranıyor", "oyunun kendi görev penceresiyle ortak kütüphane"

    # bir bölümü eksik: eldeki gösterilir, tıklama yalnızca eksiği ister
    lua.execute('HALF = { title = "Half a quest", objective = "Find the other half." }')
    assert _api_quest(g, 500, page=g.HALF) == ({"title": "Yarim Görev"}, "partial")
    assert api.QuestTip(500, g.HALF)[1] == "Eksik bölümü çevir"
    api.ClickQuest(500, g.HALF, g.OWN)
    assert _api_quest(g, 500, page=g.HALF) == ({"title": "Yarim Görev"}, "waiting")
    frames = _collect_frames(g)
    assert "Half a quest" not in frames[0].text and "Find the other half." in frames[0].text
    g.ReceiverPaste("[[TF:2:tr]](çeviri yapılamadı: zaman aşımı)")
    assert _api_quest(g, 500, page=g.HALF)[1] == "partial" and "zaman aşımı" in g.TranslateForever.QuestPanel().text.text
    g.OWN.hooks.OnHide(g.OWN)
    assert not g.TranslateForever.QuestPanel().shown, "sayfa kapanınca not da kapanır"


def test_other_addons_pass_odd_values_without_errors():
    lua, g = _quest_boot()
    lua.execute("""
        PAGE = { title = "Wanted: Hogger" }
        SECRET = "gizli"
        function issecretvalue(v) return v == SECRET end
        HIDDEN = { title = SECRET, description = 5 }
        TranslateForeverAPI.OnQuestChange(nil)
    """)
    api = g.TranslateForeverAPI
    for quest_id, page in ((None, g.PAGE), ("x", g.PAGE), ("gizli", g.PAGE), (176, None), (176, g.HIDDEN)):
        assert _api_quest(g, quest_id, page=page) == (None, "none"), (quest_id, page)
        api.ClickQuest(quest_id, page, None)
        assert api.QuestTip(quest_id, page)[1] == "Görevi çevir"
    assert not g.TranslateForeverBridge.shown
    api.ClickQuest(176, g.PAGE, None)                    # çerçeve verilmese de çalışır
    _collect_frames(g)
    g.RunTimers()                                        # köprü yok: neden bir notla söylenir, sayfa özgün kalır
    assert _api_quest(g, page=g.PAGE) == (None, "none") and g.TranslateForever.QuestPanel().shown


def test_no_note_opens_when_the_other_addons_page_was_closed_meanwhile():
    """Sayfa haritanın içinde: harita kapanınca kendisi "gösteriliyor" kalır (IsShown), ama görünmez (IsVisible)."""
    for visible in (True, False):
        lua, g = _quest_boot()
        lua.execute("""
            PAGE = { title = "Wanted: Hogger" }
            OWN = CreateFrame("Frame")
            VISIBLE = true
            function OWN:IsVisible() return VISIBLE end
        """)
        g.TranslateForeverAPI.ClickQuest(176, g.PAGE, g.OWN)
        _collect_frames(g)
        g.VISIBLE = visible
        g.RunTimers()                                    # köprü yanıt vermedi
        panel = g.TranslateForever.QuestPanel()
        assert g.OWN.shown and bool(panel and panel.shown) == visible, visible


def test_other_addons_get_the_open_font_for_languages_the_game_font_lacks():
    lua, g = _quest_boot()
    lua.execute('TranslateForeverDB.bridgeMy = "pl"')
    font = g.TranslateForeverAPI.QuestFont()
    assert g.TranslateForeverAPI.QuestTag() == "PL"
    assert (font is None) or font[0] == BODY_FONT, font


def test_quest_command_without_open_quest():
    lua, g = _quest_boot()
    lua.execute("QuestFrame:Hide()")
    slash(g, "görev")
    assert "görev" in lines(g.NOTES)[-1].lower()


def test_bridge_drops_stale_or_broken_parts():
    import types
    main = _bridge_main()
    fake = types.SimpleNamespace(_parts={})
    assert main.App._collect_part(fake, "7\n2\n2\nworld") is None
    assert main.App._collect_part(fake, "7\nx\n2\nbad") is None
    assert main.App._collect_part(fake, "7\n3\n2\nbad") is None
    assert main.App._collect_part(fake, "7\n1\n2\nhello ") == "hello world"


def _load_quest_pack(lua, addon_name):
    """Gerçek LoadOnDemand görev paketini (Pack.lua + Data_*.lua) Lua 5.1 içinde yükler."""
    pack_dir = os.path.join(ROOT, "addon", addon_name)
    toc_path = os.path.join(pack_dir, addon_name + ".toc")
    ns = lua.table()
    with open(toc_path, encoding="utf-8") as f:
        files = [line.strip() for line in f if line.strip().endswith(".lua") and not line.startswith("#")]
    for fname in files:
        with open(os.path.join(pack_dir, fname), encoding="utf-8") as f:
            chunk = lua.eval("function(...) " + f.read() + "\nend")
            chunk(addon_name, ns)
    return True


def test_every_quest_pack_loads_and_has_its_curseforge_settings():
    packs = sorted(n for n in os.listdir(os.path.join(ROOT, "addon")) if n.startswith("TranslateForever_Quests_"))
    assert {"TranslateForever_Quests_trTR", "TranslateForever_Quests_daDK", "TranslateForever_Quests_svSE",
            "TranslateForever_Quests_hrHR", "TranslateForever_Quests_plPL", "TranslateForever_Quests_roRO"} <= set(packs)
    for name in packs:
        lua = lua51.LuaRuntime(unpack_returned_tuples=True)
        _load_quest_pack(lua, name)
        short = name.rsplit("_", 1)[1][:2].lower()
        pack = lua.globals().TranslateForeverQuestPacks[short]
        assert pack and pack.count > 6000, name
        quest = pack.Get(6)                                  # Bounty on Garrick Padfoot
        text = quest and (quest.title or quest.description or quest.progress)  # Lehçede bazı alanlar eksik
        assert text and not text.startswith("Bounty on Garrick"), (name, text)
        assert os.path.isfile(os.path.join(ROOT, "addon", name, "LICENSES", "ForeverRosettaStone-MIT.md")), name
        locale = name.rsplit("_", 1)[1]
        with open(os.path.join(ROOT, ".pkgmeta-quests-" + locale), encoding="utf-8") as f:
            meta = f.read()
        assert "package-as: " + name in meta and "  - addon/TranslateForever\n" in meta, name
    with open(os.path.join(ROOT, ".pkgmeta"), encoding="utf-8") as f:
        main_meta = f.read()
    assert '"addon/TranslateForever_Quests_*"' in main_meta and "  - tools" in main_meta


def test_romanian_titles_use_the_gothic_font_with_a_close_letter():
    lua, g = _quest_boot()
    lua.execute("QuestInfo_Display()")
    _fire(g, "QUEST_DETAIL")
    g.RunTimers()
    button = g.TranslateForever.QuestButtons[1]
    button.scripts.OnClick(button)
    _collect_frames(g)
    answer = "Țintă: Hogger\n\nP1 ț.\n\nP2, Sabri.\n\nUcide-l.\n"
    g.ReceiverPaste("[[TF:1:ro]]" + _bridge_main().quest_line(answer))
    title = g.QuestInfoTitleHeader
    assert title.text == "Ţintă: Hogger" and title.font[1] == TITLE_FONT, (title.text, title.font[1])
    assert g.QuestInfoDescriptionText.text.startswith("P1 ț."), "metin yazı tipinde ț var"


def test_the_only_installed_pack_sets_the_quest_language_without_the_bridge():
    lua, g = _quest_boot()
    g._py_load_addon = lambda name: name == "TranslateForever_Quests_daDK" and _load_quest_pack(lua, name)
    lua.execute("""
        function LoadAddOn(name) return _py_load_addon(name) end
        function GetAddOnInfo(name)
            if name == "TranslateForever_Quests_daDK" then return name, "x", "", true, "DEMAND_LOADED" end
            return nil, nil, nil, false, "MISSING"
        end
        QUEST_ID = 6
        function GetTitleText() return "Bounty on Garrick Padfoot" end
        function GetQuestText() return "Garrick Padfoot is at the shack." end
        function GetObjectiveText() return "Kill Garrick Padfoot." end
        QuestInfo_Display()
    """)
    _fire(g, "QUEST_DETAIL")
    g.RunTimers()
    button = g.TranslateForever.QuestButtons[1]
    assert button.label.text == "[DA]", button.label.text
    # tıklamadan: paketteki görev açılır açılmaz yerinde çevrili, panel açılmaz
    assert not g.TranslateForeverBridge.shown, "paket kurulu: köprüye sorulmaz"
    assert g.QuestInfoTitleHeader.text not in ("Bounty on Garrick Padfoot", ""), g.QuestInfoTitleHeader.text
    assert g.TranslateForever.QuestPanel() is None
    assert not [n for n in lines(g.NOTES) if "TranslateQuest Forever" in n]

    button.scripts.OnClick(button)                       # özgün metne dön: kendiliğinden çeviri kapanır
    assert g.QuestInfoTitleHeader.text == "Bounty on Garrick Padfoot"
    lua.execute("QuestInfo_Display()")
    g.RunTimers()
    assert g.QuestInfoTitleHeader.text == "Bounty on Garrick Padfoot", "kapatılınca kendiliğinden çevrilmez"
    button.scripts.OnClick(button)                       # yeniden aç
    assert g.QuestInfoTitleHeader.text != "Bounty on Garrick Padfoot"
    lua.execute("QUEST_ID = 999999; function GetTitleText() return 'Unknown quest' end; QuestInfo_Display()")
    g.RunTimers()
    assert g.QuestInfoTitleHeader.text == "Unknown quest", "çevirisi olmayan görev özgün kalır"

    # Ayarlar sayfası: "Görevleri kendiliğinden çevir" varsayılan açık; kapatınca açık görev özgün metne döner
    lua.execute("QUEST_ID = 6; function GetTitleText() return 'Bounty on Garrick Padfoot' end; QuestInfo_Display()")
    g.RunTimers()
    assert g.QuestInfoTitleHeader.text != "Bounty on Garrick Padfoot"
    options = g.TranslateForeverOptions
    options.scripts.OnShow(options)
    check = [f for f in g.FRAMES.values() if f.key == "questAuto"]
    assert len(check) == 1 and check[0].checked, "ayar sayfasında, işaretli"
    check[0].checked = False
    check[0].scripts.OnClick(check[0])
    g.RunTimers()
    assert g.TranslateForeverDB.questAuto is False
    assert g.QuestInfoTitleHeader.text == "Bounty on Garrick Padfoot", "kapatılınca hemen özgün metin"
    lua.execute("QuestInfo_Display()")
    g.RunTimers()
    assert g.QuestInfoTitleHeader.text == "Bounty on Garrick Padfoot", "yeni açılan görev de özgün"
    check[0].checked = True
    check[0].scripts.OnClick(check[0])
    g.RunTimers()
    assert g.QuestInfoTitleHeader.text != "Bounty on Garrick Padfoot", "açılınca hemen çevrili"


def test_missing_quest_pack_is_recommended_once():
    _, g, button = _translated_quest()                    # Türkçe paket kurulu değil: köprüye soruldu
    hint = [n for n in lines(g.NOTES) if "TranslateQuest Forever TR" in n]
    assert len(hint) == 1, lines(g.NOTES)
    button.scripts.OnClick(button)
    button.scripts.OnClick(button)
    assert len([n for n in lines(g.NOTES) if "TranslateQuest Forever" in n]) == 1, "oturumda bir kez"


def test_offline_quest_pack_loads_on_demand_and_expands_tokens():
    lua, g = _quest_boot()
    loaded_names = []

    def fake_load_addon(name):
        loaded_names.append(name)
        if name == "TranslateForever_Quests_trTR":
            return _load_quest_pack(lua, name)
        return False

    g._py_load_addon = fake_load_addon
    lua.execute("""
        function LoadAddOn(name) return _py_load_addon(name) end
        PLAYER = "Sabri"
        function UnitClass() return "Mage", "MAGE" end
        function UnitRace() return "Human", "Human" end
        function UnitSex() return 2 end
        QUEST_ID = 6
        function GetTitleText() return "Bounty on Garrick Padfoot" end
        function GetQuestText() return "Garrick Padfoot is at the shack." end
        function GetObjectiveText() return "Kill Garrick Padfoot." end
        QuestInfo_Display()
    """)
    _fire(g, "QUEST_DETAIL")
    button = g.TranslateForever.QuestButtons[1]
    button.scripts.OnClick(button)

    assert loaded_names == ["TranslateForever_Quests_trTR"], loaded_names
    assert not g.TranslateForeverBridge.shown, "çevrimdışı paketten gelince köprü açılmaz"
    assert g.QuestInfoTitleHeader.text == "Garrick Padfoot'un Basina Ödül"
    assert "Ama dikkatli ol, Sabri." in g.QuestInfoDescriptionText.text, g.QuestInfoDescriptionText.text
    assert "{name}" not in g.QuestInfoDescriptionText.text
    assert "\n\n" in g.QuestInfoDescriptionText.text
    assert "Garrick Padfoot'u öldür" in g.QuestInfoObjectivesText.text

    # İlerleme / ödül sayfasında $n / $N yer tutucusu da açılır (Horde görev #788)
    _fire(g, "QUEST_COMPLETE")
    lua.execute("""
        QUEST_ID = 788
        QuestInfoRewardText = QuestFrame:CreateFontString()
        QuestInfoRewardText.font = { "Fonts\\\\FRIZQT__.TTF", 13, "" }
        function QuestInfoRewardText:GetFont() return unpack(self.font) end
        function QuestInfoRewardText:SetFont(f, s, fl) self.font = { f, s, fl } end
        function GetTitleText() return "Cutting Teeth" end
        function GetRewardText() return "Hmmm, not bad, Sabri." end
        QuestInfoTitleHeader:SetText(GetTitleText())
        QuestInfoRewardText:SetText(GetRewardText())
    """)
    g.RunTimers()
    assert g.QuestInfoTitleHeader.text == "Dis Bileme"
    assert "Sabri" in g.QuestInfoRewardText.text and "$n" not in g.QuestInfoRewardText.text


def test_options_quest_tab_shows_the_pack_and_clears_the_library():
    lua, g = _quest_boot()
    tf = g.TranslateForever
    options = g.TranslateForeverOptions
    options.scripts.OnShow(options)

    def shown(prefix):
        return [fs.text for fs in g.FONTSTRINGS.values() if isinstance(fs.text, str) and fs.text.startswith(prefix)]

    # paket kurulu değil: hangi eklentinin kurulacağı söylenir
    tf.SelectOptionsTab("quests")
    assert shown("Kurulu değil: CurseForge'dan \"TranslateQuest Forever TR\""), shown("Kurulu")
    assert shown("Görev dili: Türkçe (TR)") and shown("Yazı tipi: oyunun kendi yazı tipi; ")

    # Danca paket kurulu (eklenti listesi oturumda bir kez okunur: yeni oturum): sekme açılınca paket
    # yüklenir, sayısı görünür; kütüphanede bu dilde iki görev var
    lua2, g2 = _quest_boot()
    g2._py_load_addon = lambda name: name == "TranslateForever_Quests_daDK" and _load_quest_pack(lua2, name)
    lua2.execute("""
        function LoadAddOn(name) return _py_load_addon(name) end
        function GetAddOnInfo(name)
            if name == "TranslateForever_Quests_daDK" then return name, "x", "", true, "DEMAND_LOADED" end
            return nil, nil, nil, false, "MISSING"
        end
        TranslateForeverDB.quests = { da = { [6] = { title = "A" }, [7] = { title = "B" } }, tr = { [8] = { title = "C" } } }
    """)
    g, tf, options = g2, g2.TranslateForever, g2.TranslateForeverOptions
    options.scripts.OnShow(options)
    tf.SelectOptionsTab("quests")
    assert shown("Görev dili: Dansk (DA)") and "kurulu tek görev paketi" in shown("Görev dili: ")[0]
    pack = shown("Kurulu: TranslateQuest Forever DA  ·  ")
    assert pack and " görev  ·  WoW Forever 1.60" in pack[0], pack
    assert shown("Yazı tipi: oyunun kendi yazı tipi.") and shown("Bu dilde kayıtlı: 2 görev")

    clear = [f for f in g.FRAMES.values() if f.text == "Kütüphaneyi temizle"]
    assert len(clear) == 1 and clear[0].on
    clear[0].scripts.OnClick(clear[0])                    # ilk tıklama sorar, silmez
    assert clear[0].text == "Emin misiniz? Yine tıklayın" and sorted(g.TranslateForeverDB.quests.da.keys()) == [6, 7]
    clear[0].scripts.OnClick(clear[0])                    # ikinci tıklama siler
    assert g.TranslateForeverDB.quests.da is None and g.TranslateForeverDB.quests.tr[8].title == "C", "yalnızca bu dil"
    assert shown("Bu dilde kayıtlı: 0 görev") and not clear[0].on and clear[0].text == "Kütüphaneyi temizle"
    assert lines(g.NOTES)[-1].startswith("Görev kütüphanesi temizlendi: 2 görev silindi.")


def test_window_has_the_quest_option_and_opens_the_quest_settings():
    lua, g = boot()
    tf = g.TranslateForever
    tf.ToggleWindow()
    check = [f for f in g.FRAMES.values() if f.key == "questAuto"]
    assert len(check) == 1 and check[0].checked, "pencerede, varsayılan açık"
    check[0].checked = False
    check[0].scripts.OnClick(check[0])
    assert g.TranslateForeverDB.questAuto is False
    tf.SetSetting("questAuto", True)                     # görev penceresindeki düğme de aynı ayarı değiştirir
    assert check[0].checked is True
    button = [f for f in g.FRAMES.values() if f.text == "Görev ayarları"]
    assert len(button) == 1
    button[0].scripts.OnClick(button[0], "LeftButton")
    assert g.OPENED_CATEGORY == 7


def test_offline_quest_pack_respects_user_library_and_retail_guard():
    lua, g = _quest_boot()
    lua.execute("""
        PLAYER = "Sabri"
        function UnitClass() return "Warrior", "WARRIOR" end
        function UnitRace() return "Orc", "Orc" end
        function UnitSex() return 3 end
        TranslateForeverQuestPacks = {
            tr = {
                flavors = { forever = true, classic = true },
                Get = function(id)
                    if id == 176 then
                        return {
                            title = "Paket Baslik",
                            description = "Selam {name}, {class} {race} $Gbay:bayan; $N!",
                            objective = "Paket Hedef",
                        }
                    end
                end,
            },
        }
        QuestInfo_Display()
    """)
    _fire(g, "QUEST_DETAIL")
    button = g.TranslateForever.QuestButtons[1]
    button.scripts.OnClick(button)
    assert g.QuestInfoTitleHeader.text == "Paket Baslik"
    assert g.QuestInfoDescriptionText.text == "Selam Sabri, Warrior Orc bayan Sabri!"

    # Kullanıcının kendi kayıtlı çevirisi çevrimdışı paketten önceliklidir
    lua.execute("""
        TranslateForeverDB.quests = { tr = { [176] = {
            title = "Kendi Cevirim",
            description = "Kendi Aciklamam",
            objective = "Kendi Hedefim",
            who = "Sabri",
        } } }
    """)
    g.TranslateForever.QuestRefresh()
    assert g.QuestInfoTitleHeader.text == "Kendi Cevirim"

    # Retail istemcide Forever/Classic paketi kullanılmaz
    lua.execute("TranslateForeverDB.quests = nil; WOW_PROJECT_ID = 1; WOW_PROJECT_MAINLINE = 1")
    assert g.TranslateForever.QuestPack("tr") is None


def test_offline_quest_pack_expands_objective_amounts_and_unicode_tokens():
    """$1oa/$2oa/$3oa sayıları, $N”/$rs/$nSavaşa gibi yer tutucular hiçbir zaman ham $ bırakmaz."""
    lua, g = _quest_boot()
    _load_quest_pack(lua, "TranslateForever_Quests_trTR")
    lua.execute("""
        PLAYER = "Sabri"
        function UnitClass() return "Mage", "MAGE" end
        function UnitRace() return "Human", "Human" end
        function UnitSex() return 2 end
        -- 1) Henüz alınmamış görev: sabit sayı (3000) atlanır, $1oa özgün hedef metninden alınır (Q91568)
        QUEST_ID = 91568
        function GetTitleText() return "Highborne Treasures" end
        function GetQuestText() return "Dig them up." end
        function GetObjectiveText()
            return "Use the Treasure Trowel 3000 to dig up 8 Highborne Treasure Fragments for Izvi Glidfizz."
        end
        QuestInfo_Display()
    """)
    _fire(g, "QUEST_DETAIL")
    g.RunTimers()
    assert "$1oa" not in g.QuestInfoObjectivesText.text and "8 Highborne Hazine" in g.QuestInfoObjectivesText.text, (
        g.QuestInfoObjectivesText.text
    )

    # 2) Alınmış görev: C_QuestLog.GetQuestObjectives doğrudan sayıları verir (Q86792: $1oa, $2oa, $3oa)
    lua.execute("""
        C_QuestLog = { GetQuestObjectives = function(id)
            if id == 86792 then return { { numRequired = 12 }, { numRequired = 10 }, { numRequired = 6 } } end
        end }
        QUEST_ID = 86792
        function GetTitleText() return "Legashi" end
        function GetQuestText() return "Kill demons." end
        function GetObjectiveText() return "Kill Legashi demons." end
        QuestInfo_Display()
    """)
    g.RunTimers()
    obj = g.QuestInfoObjectivesText.text
    assert "$" not in obj and "12 Legashi" in obj and "10 Legashi" in obj and "6 Legashi" in obj, obj

    # 3) $N” (UTF-8 tırnak, Q94242) ve $rs (Q1046): ham $ kalmaz
    lua.execute("""
        QUEST_ID = 94242
        QuestInfoRewardText = QuestFrame:CreateFontString()
        QuestInfoRewardText.font = { "Fonts\\\\FRIZQT__.TTF", 13, "" }
        function QuestInfoRewardText:GetFont() return unpack(self.font) end
        function QuestInfoRewardText:SetFont(f, s, fl) self.font = { f, s, fl } end
        function GetTitleText() return "Syndicate" end
        function GetRewardText() return "Good work." end
        QuestInfoTitleHeader:SetText(GetTitleText())
        QuestInfoRewardText:SetText(GetRewardText())
    """)
    _fire(g, "QUEST_COMPLETE")
    g.RunTimers()
    assert "$" not in g.QuestInfoRewardText.text and "Sendika üyesi Sabri" in g.QuestInfoRewardText.text, (
        g.QuestInfoRewardText.text
    )

    lua.execute("""
        QUEST_ID = 1046
        function GetTitleText() return "Raene" end
        function GetProgressText() return "Thanks to humans like you." end
        QuestProgressTitleText:SetText(GetTitleText())
        QuestProgressText:SetText(GetProgressText())
    """)
    _fire(g, "QUEST_PROGRESS")
    g.RunTimers()
    assert "$" not in g.QuestProgressText.text and "Human" in g.QuestProgressText.text, g.QuestProgressText.text


def test_offline_quest_amounts_come_from_the_text_the_game_shows():
    """$1oa, $2oa: oyunun gösterdiği metindeki sayılar, yoksa hedef listesi; ikisi de yoksa yer tutucu silinir."""
    lua, g = _quest_boot()
    _load_quest_pack(lua, "TranslateForever_Quests_trTR")
    lua.execute("""
        function GetQuestText() return BODY end
        function GetObjectiveText() return GOAL end
    """)

    def goal(quest_id, text, objectives=(), body="Body."):
        g.QUEST_ID, g.GOAL, g.BODY = quest_id, text, body
        g.OBJECTIVES = lua.table(*[lua.table(numRequired=n) for n in objectives])
        lua.execute("C_QuestLog = { GetQuestObjectives = function() return OBJECTIVES end }; QuestInfo_Display()")
        _fire(g, "QUEST_DETAIL")
        g.RunTimers()
        assert "$" not in g.QuestInfoObjectivesText.text, g.QuestInfoObjectivesText.text
        return g.QuestInfoObjectivesText.text

    motes = "Nuara Tremorhoof'a %sKararsiz Büyü Zerresi getir."
    assert goal(98477, "Bring 10 Motes of Unstable Magic to Nuara Tremorhoof.") == motes % "10 "
    assert goal(98477, "Bring Motes of Unstable Magic.", [10]) == motes % "10 ", "metinde sayı yok: hedef listesi"
    assert goal(98477, "Bring Motes of Unstable Magic.") == motes % "", "sayı bilinmiyor: boşluğuyla birlikte silinir"
    assert goal(98477, "Bring 10 of the 25 Motes.") == motes % "", "hangi sayı olduğu belirsiz: yanlışı gösterilmez"
    assert goal(98477, "Bring 10 of the 25 Motes.", [10]) == motes % "10 "

    assert goal(94981, "Bring 7 Thick Leather and 3 Iron Bars to Alphonse Dumas.") == (
        "Alphonse Dumas'ya 7 Kalin Deri ve 3 Demir Külçesi getir.")
    # pakette "$2oa ... $1oa" sırasında: sayılar yer değiştirmez
    assert "4 Metal Destek ve 15 Çivi" in goal(96992, "Search for 4 Metal Braces and 15 Nails.", [15, 4])
    assert "4 Metal Destek ve 15 Çivi" in goal(96992, "Search for Metal Braces and Nails.", [15, 4])
    # aynı yer tutucu iki kez
    assert "12 Twilight Ritüelcisi ve 12 Güç" in goal(95643, "Kill 12 Twilight Ritualists and 12 Empowered Brutes.")
    # açıklamada yalnızca $2oa var
    goal(94292, "Bring it.", body="<The note asks for 2 Comfortable Leather Hat.>")
    assert "notta 2 Comfortable Leather Hat" in g.QuestInfoDescriptionText.text, g.QuestInfoDescriptionText.text


def test_offline_quest_amounts_fall_back_to_the_classic_quest_log():
    """C_QuestLog.GetQuestObjectives yoksa sayılar günlükteki "Ad: 0/10" satırlarından gelir."""
    lua, g = _quest_boot()
    _load_quest_pack(lua, "TranslateForever_Quests_trTR")
    lua.execute("""
        C_QuestLog = nil
        QUEST_ID, LOG_ID = 94981, 94981
        function GetQuestText() return "Body." end
        function GetObjectiveText() return "Bring Thick Leather and Iron Bars." end
        function GetQuestLogSelection() return 1 end
        function GetQuestLogTitle() return "Key Materials", 50, nil, false, false, nil, 1, LOG_ID end
        function GetNumQuestLeaderBoards() return 2 end
        function GetQuestLogLeaderBoard(i) return i == 1 and "Thick Leather: 2/7" or "Iron Bar: 0/3", "item", false end
        QuestInfo_Display()
    """)
    _fire(g, "QUEST_DETAIL")
    g.RunTimers()
    assert g.QuestInfoObjectivesText.text == "Alphonse Dumas'ya 7 Kalin Deri ve 3 Demir Külçesi getir."
    lua.execute("LOG_ID = 1; QuestInfo_Display()")          # günlükte başka görev seçili: sayısı kullanılmaz
    g.RunTimers()
    assert g.QuestInfoObjectivesText.text == "Alphonse Dumas'ya Kalin Deri ve Demir Külçesi getir."


if __name__ == "__main__":
    failed = 0
    for name, fn in sorted(globals().items()):
        if name.startswith("test_") and callable(fn):
            try:
                fn()
                print("ok  ", name)
            except Exception as exc:  # noqa: BLE001
                failed += 1
                print("FAIL", name, "->", repr(exc))
    sys.exit(1 if failed else 0)
