-- TranslateForever offline quest pack (sv-SE / Swedish).
-- Lazy-indexed by bucket floor(questID / 1000); parses only the quest opened by the player.
-- License: MIT (Världen av Krigskraft + ForeverRosettaStoneAI)

local _, ns = ...

local buckets = {}
local decoded = {}

function ns.AddBucket(bucket, raw)
    buckets[bucket] = raw
end

local UNESC = { n = "\n", ["\\"] = "\\" }
local function Unescape(s)
    if s == "" then return nil end
    return (s:gsub("\\([n\\])", UNESC))
end

local function GetQuest(id)
    id = tonumber(id)
    if not id then return nil end
    local cached = decoded[id]
    if cached ~= nil then
        return cached or nil
    end
    local raw = buckets[math.floor(id / 1000)]
    if not raw then
        decoded[id] = false
        return nil
    end
    local needle = "\n" .. id .. "\t"
    local startPos = raw:find(needle, 1, true)
    if not startPos then
        decoded[id] = false
        return nil
    end
    local lineStart = startPos + #needle
    local lineEnd = raw:find("\n", lineStart, true)
    local line = lineEnd and raw:sub(lineStart, lineEnd - 1) or raw:sub(lineStart)
    local t, o, d, p, r = line:match("^([^\t]*)\t([^\t]*)\t([^\t]*)\t([^\t]*)\t([^\t]*)$")
    if not t then
        decoded[id] = false
        return nil
    end
    local entry = {
        title = Unescape(t),
        objective = Unescape(o),
        description = Unescape(d),
        progress = Unescape(p),
        reward = Unescape(r),
    }
    decoded[id] = entry
    return entry
end

local pack = {
    locale = "sv-SE",
    wowLocale = "svSE",
    build = "1.60.1.71309",
    count = 6855,
    flavors = { forever = true, classic = true },
    Get = GetQuest,
}

_G.TranslateForeverQuestPacks = _G.TranslateForeverQuestPacks or {}
_G.TranslateForeverQuestPacks["sv"] = pack
_G.TranslateForeverQuestPacks["sv-se"] = pack
