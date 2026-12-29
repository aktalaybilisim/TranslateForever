-- TranslateForever çevrimdışı çeviri.
--
-- Masaüstü programı (köprü) yokken ya da "her zaman çevrimdışı" seçiliyken kullanılır. İnternete
-- çıkmaz: OfflineData.lua'daki oyun sözlüğüyle çalışır.
--   * İfadeler en uzun eşleşmeyle bulunur ("need a healer" tek parça çevrilir).
--   * Kalıplar ("need %s" <-> "%s lazım") dillerin sözcük sırası farkını kapatır; %s yerine gelen
--     sözcükler (tank, healer, eşya ya da zindan adı...) ayrıca çevrilir.
--   * Eki atılınca sözlükteki bir isme çıkan sözcükler de tanınır ("zindana", "gruba", "танков").
--   * Uzatılmış yazım ve kısaltmalar sadeleşir ("invvvv" -> inv, "lf2m" -> lfm).
--   * Sözlükte olmayan sözcükler (adlar, eşya ve yer adları) olduğu gibi kalır; kaç sözcüğün
--     tanındığı (kapsama) döner. Kapsama düşükse Core.lua cümleyi kullanmaz: giden mesaj olduğu
--     gibi gider, gelen mesajda yalnızca tanınan sözcüklerin anlamları gösterilir.
--   * Eşya/görev bağlantıları, renk kodları ve {skull} gibi işaretler hiç değiştirilmez.
-- Gelen mesajın dili, sözlükte en çok sözcüğü tanınan dil olarak tahmin edilir.

local TF = _G.TranslateForever
local Offline = {}
TF.Offline = Offline

Offline.LANGS = { "en", "tr", "de", "fr", "es", "it", "pt", "ru" }
local IS_LANG = {}
for _, lang in ipairs(Offline.LANGS) do IS_LANG[lang] = true end
Offline.IS_LANG = IS_LANG

local MAX_SLOT = 4                  -- kalıptaki %s en fazla bu kadar sözcük alır
local PHRASE_WORDS = 8              -- "sözlük cümlesi" en fazla bu kadar sözcüktür (Offline.Translate)
-- Kalıp parçalarında boşluğun yeri sayıdır: %s ve %1 -> 1, %2 -> 2. İki boşluklu kalıpta diller
-- sözcük sırasını değiştirebilir: "need %1 for %2" <-> "%2 için %1 lazım".
local function IsSlot(part) return type(part) == "number" end
local UTF8_CHAR = "[%z\1-\127\194-\244][\128-\191]*"

--------------------------------------------------------------------------------------------
-- Karşılaştırma için sadeleştirme: küçük harf, aksan yok ("Hazırım" = "hazirim", "Später" = "spater")
--------------------------------------------------------------------------------------------
local FOLD = { ["’"] = "'", ["ʼ"] = "'", ["`"] = "'" }
do
    local groups = {
        a = "àáâãäåÀÁÂÃÄÅ", c = "çÇ", e = "èéêëÈÉÊË", i = "ìíîïıİÌÍÎÏ", n = "ñÑ", o = "òóôõöÒÓÔÕÖ",
        u = "ùúûüÙÚÛÜ", y = "ÿŸ", g = "ğĞ", s = "şŞ", ae = "æÆ", oe = "œŒ", ss = "ß",
    }
    for to, chars in pairs(groups) do
        for c in chars:gmatch(UTF8_CHAR) do FOLD[c] = to end
    end
    local function utf8(cp) return string.char(0xC0 + math.floor(cp / 64), 0x80 + cp % 64) end
    for cp = 0x410, 0x42F do FOLD[utf8(cp)] = utf8(cp + 0x20) end          -- Kiril büyük harf -> küçük
    FOLD[utf8(0x401)], FOLD[utf8(0x451)] = utf8(0x435), utf8(0x435)         -- Ё, ё -> е
end

-- Yalnızca ASCII harfler küçültülür ([A-Z] baytla karşılaştırılır; yerel ayardan etkilenmez).
-- Büyük harf mi? (adlar: Sabri, Ahmet, Thrall, Ankara...)
local UPPER = {}
for c in ("ÀÁÂÃÄÅÇÈÉÊËÌÍÎÏÑÒÓÔÕÖÙÚÛÜŸĞİŞÆŒ"):gmatch(UTF8_CHAR) do UPPER[c] = true end
do
    local function utf8(cp) return string.char(0xC0 + math.floor(cp / 64), 0x80 + cp % 64) end
    for cp = 0x410, 0x42F do UPPER[utf8(cp)] = true end
    UPPER[utf8(0x401)] = true
end
local function IsCapitalized(word)
    local first = word:match("^" .. UTF8_CHAR)
    return first ~= nil and (first:find("^[A-Z]") ~= nil or UPPER[first] == true)
end

local function AsciiLower(c) return string.char(c:byte() + 32) end
local function Fold(s)
    return ((s:gsub(UTF8_CHAR, FOLD)):gsub("[A-Z]", AsciiLower))
end
Offline.Fold = Fold

-- Küçük harfin büyüğü (cümle başı için): aksanlı, Türkçe ve Kiril harfler. ASCII harfler baytla
-- büyütülür. Türkçede "i"nin büyüğü "İ"dir; onu Capitalize hedef dile bakarak seçer.
local TO_UPPER = { ["ı"] = "I" }
do
    local lower, upper = {}, {}
    for c in ("àáâãäåçèéêëìíîïñòóôõöùúûüÿğşæœ"):gmatch(UTF8_CHAR) do lower[#lower + 1] = c end
    for c in ("ÀÁÂÃÄÅÇÈÉÊËÌÍÎÏÑÒÓÔÕÖÙÚÛÜŸĞŞÆŒ"):gmatch(UTF8_CHAR) do upper[#upper + 1] = c end
    for i, c in ipairs(lower) do TO_UPPER[c] = upper[i] end
    local function utf8(cp) return string.char(0xC0 + math.floor(cp / 64), 0x80 + cp % 64) end
    for cp = 0x430, 0x44F do TO_UPPER[utf8(cp)] = utf8(cp - 0x20) end        -- Kiril küçük harf -> büyük
    TO_UPPER[utf8(0x451)] = utf8(0x401)                                     -- ё -> Ё
end

-- Aksanları koruyarak küçültür ("Üç" -> "üç"); sadeleşince aynı olan iki yazılışı ayırmak için.
local TO_LOWER = { ["İ"] = "i" }
for lower, upper in pairs(TO_UPPER) do if upper ~= "I" then TO_LOWER[upper] = lower end end
local function Lower(s)
    return ((s:gsub(UTF8_CHAR, TO_LOWER)):gsub("[A-Z]", AsciiLower))
end

-- Sohbet yazımını sadeleştirir: uzatılmış harfler ("invvvv", "plsss", "nooo") ve "lf1m/lf2m" -> "lfm".
local function Normalize(k)
    if k:find("(%a)%1%1") then                       -- 3 ve fazla aynı harf -> 1 ("gg" kalır)
        local out, i = {}, 1
        while i <= #k do
            local c, j = k:sub(i, i), i
            while k:sub(j + 1, j + 1) == c do j = j + 1 end
            out[#out + 1] = (j - i >= 2 and c:find("^%a$")) and c or k:sub(i, j)
            i = j + 1
        end
        k = table.concat(out)
    end
    if k:find("^lf%dm$") then k = "lfm" end
    return k
end

--------------------------------------------------------------------------------------------
-- Sözcüklere ayırma
--------------------------------------------------------------------------------------------
-- Çok baytlı noktalama işaretleri ayırıcıdır; geri kalan çok baytlı karakterler harf sayılır.
local PUNCT = {}
for c in ("¿¡«»“”„…–—·•€£°"):gmatch(UTF8_CHAR) do PUNCT[c] = true end

local function CharClass(c)
    if #c == 1 then
        if c:find("^[%w]$") then return "w" end
        if c == "'" or c == "-" then return "j" end           -- sözcük içinde kalırsa birleştirir
        return "s"
    end
    return PUNCT[c] and "s" or "w"
end

-- Bağlantılar, renk kodları ve {işaret}ler "\1n\1" yer tutucusuyla korunur.
local PROTECT = {
    "|c%x%x%x%x%x%x%x%x|H.-|h.-|h|r", "|cn[^:|]*:|H.-|h.-|h|r", "|H.-|h.-|h", "|c%x%x%x%x%x%x%x%x.-|r", "|T.-|t", "|A.-|a", "{[^{}]+}",
    "%[%u[^%[%]\1]*%]",                                -- elle yazılmış eşya adı: [Copper Bar] ([ogrinmar] değil)
}

local function Protect(text)
    local saved = {}
    for _, pattern in ipairs(PROTECT) do
        text = text:gsub(pattern, function(s)
            saved[#saved + 1] = s
            return "\1" .. #saved .. "\1"
        end)
    end
    return text, saved
end

local function Restore(text, saved)
    return (text:gsub("\1(%d+)\1", function(n) return saved[tonumber(n)] or "" end))
end

-- Metni sözcüklere ayırır. tokens[i] = { t = asıl yazılış, k = sadeleşmiş hâl, p = yer tutucu mu,
-- num = sayı mı }; seps[i] i. sözcükten önceki ayırıcı, seps[#tokens + 1] sondaki.
local function Tokenize(text)
    local chars = {}
    for c in text:gmatch(UTF8_CHAR) do chars[#chars + 1] = c end
    local tokens, seps = {}, {}
    local sep, word = {}, {}
    local function flush()
        if #word == 0 then return end
        local t = table.concat(word)
        seps[#tokens + 1] = table.concat(sep)
        tokens[#tokens + 1] = { t = t, k = Normalize(Fold(t)), num = t:find("^[xX]?%d+[kgscxKGSCX]?$") ~= nil }   -- 20, 30g, 50s, 1k, x20
        sep, word = {}, {}
    end
    local i = 1
    while i <= #chars do
        local c = chars[i]
        if c == "\1" then                                   -- yer tutucu: tek başına bir sözcük
            flush()
            local j = i + 1
            while j <= #chars and chars[j] ~= "\1" do j = j + 1 end
            local t = table.concat(chars, "", i, math.min(j, #chars))
            seps[#tokens + 1] = table.concat(sep)
            tokens[#tokens + 1] = { t = t, p = true }
            sep = {}
            i = j + 1
        else
            local class = CharClass(c)
            if class == "j" then                            -- ' ve - yalnızca iki harf arasında sözcüğe aittir
                local nextClass = chars[i + 1] and CharClass(chars[i + 1])
                class = (#word > 0 and nextClass == "w") and "w" or "s"
            end
            if class == "w" then
                word[#word + 1] = c
            else
                flush()
                sep[#sep + 1] = c
            end
            i = i + 1
        end
    end
    flush()
    seps[#tokens + 1] = table.concat(sep)
    return tokens, seps
end

--------------------------------------------------------------------------------------------
-- Sözlük dizini (ilk kullanımda kurulur)
--------------------------------------------------------------------------------------------
local fixed, byFirst, slotFirst, built       -- fixed[lang][ilk sözcük] = { {words, concept}... }
local stems, suffixes                        -- stems[lang][kök] = isim kavramı; suffixes[lang] = { ek... }

-- Kökün sonunda atılabilen sesliler: "группа" -> "групп", "tanque" -> "tanqu" ("группу", "tanques" bulunsun)
local STEM_VOWELS = { ["a"] = true, ["e"] = true, ["i"] = true, ["o"] = true, ["u"] = true, ["y"] = true }
do
    local function utf8(cp) return string.char(0xC0 + math.floor(cp / 64), 0x80 + cp % 64) end
    for _, cp in ipairs({ 0x430, 0x44F, 0x44B, 0x438, 0x435, 0x43E, 0x443, 0x44E, 0x44D, 0x44C, 0x439 }) do
        STEM_VOWELS[utf8(cp)] = true
    end
end
-- Türkçede ek alınca yumuşayan son ünsüz: "gruba" -> "grub" -> "grup", "kitabı" -> "kitap"
local SOFTEN = { b = "p", d = "t", g = "k", c = "c" }

local function CharCount(s)
    local _, n = s:gsub(UTF8_CHAR, "")
    return n
end

local function SplitVariants(s)
    local list = {}
    for v in (s or ""):gmatch("[^|]+") do
        v = v:match("^%s*(.-)%s*$")
        if v ~= "" then list[#list + 1] = v end
    end
    return list
end

local function Words(variant)
    local tokens = Tokenize((variant:gsub("%%s", "\1S1\1"):gsub("%%(%d)", "\1S%1\1")))
    local words = {}
    for i, token in ipairs(tokens) do words[i] = token.p and tonumber(token.t:match("%d")) or token.k end
    return words
end

-- Kullanıcının çeviri belleğinden sözlüğe eklediği çeviriler ({ { tr = "...", en = "..." }, ... },
-- TranslateForeverDB.userPhrases). Kopyaları tutulur: Build kavrama "out" yazar, kayda girmesin.
-- Yerleşik sözlükten önce gelir: aynı yazılışta kullanıcınınki kazanır.
local userPhrases = {}
function Offline.SetUserPhrases(list)
    userPhrases = {}
    for _, item in ipairs(type(list) == "table" and list or {}) do
        local concept, count = { user = true }, 0
        for _, lang in ipairs(Offline.LANGS) do
            if type(item[lang]) == "string" and item[lang]:find("%S") then
                concept[lang] = item[lang]
                count = count + 1
            end
        end
        if count >= 2 then userPhrases[#userPhrases + 1] = concept end
    end
    built = false
end

local function AllPhrases(data)
    local all = {}
    for _, concept in ipairs(userPhrases) do all[#all + 1] = concept end
    for _, concept in ipairs(data.phrases) do all[#all + 1] = concept end
    return all
end

local function Build()
    if built then return end
    built = true
    fixed, byFirst, slotFirst, stems, suffixes = {}, {}, {}, {}, {}
    local data = TranslateForeverOfflineData or { phrases = {}, templates = {} }
    for _, lang in ipairs(Offline.LANGS) do
        fixed[lang], byFirst[lang], slotFirst[lang], stems[lang] = {}, {}, {}, {}
        local list = {}
        for _, suffix in ipairs(SplitVariants((data.suffixes or {})[lang])) do list[#list + 1] = Fold(suffix) end
        table.sort(list, function(a, b) return #a > #b end)          -- uzun ek önce denenir
        suffixes[lang] = list
    end
    local seen = {}
    for _, concept in ipairs(AllPhrases(data)) do
        concept.out = {}
        for _, lang in ipairs(Offline.LANGS) do
            local variants = SplitVariants(concept[lang] or concept.all)
            concept.out[lang] = variants[1]
            for _, variant in ipairs(variants) do
                local words = Words(variant)
                local key = lang .. "\0" .. table.concat(words, " ")
                local first = seen[key]
                -- Sadeleşince aynı olan, başka kavramdaki tek sözcük ("üç" ve Undercity'nin "uc"su)
                -- ayrıca kaydedilir; sözcük nasıl yazıldıysa o kavram seçilir (FixedAt).
                local twin = first and first.concept ~= concept and #words == 1 and first.spelling ~= variant
                if #words > 0 and (not first or twin) then       -- aynı dilde ilk kavram kazanır
                    local list = fixed[lang][words[1]] or {}
                    fixed[lang][words[1]] = list
                    local entry = { words = words, concept = concept, order = #list, spelling = variant }
                    seen[key] = first or entry
                    if twin then first.exact, entry.exact = first.spelling, variant end
                    list[#list + 1] = entry
                    if concept.n and #words == 1 and not IsSlot(words[1]) then
                        local word = words[1]
                        stems[lang][word] = stems[lang][word] or concept
                        local last = word:match(UTF8_CHAR .. "$")
                        local stem = word:sub(1, #word - #last)
                        if STEM_VOWELS[last] and CharCount(stem) >= 3 then
                            stems[lang][stem] = stems[lang][stem] or concept
                        end
                    end
                end
            end
        end
    end
    for _, template in ipairs(data.templates) do
        template.out = {}
        for _, lang in ipairs(Offline.LANGS) do
            local variants = SplitVariants(template[lang])
            template.out[lang] = variants[1]
            for _, variant in ipairs(variants) do
                local parts = Words(variant)
                local entry = { parts = parts, template = template }
                if IsSlot(parts[1]) then
                    table.insert(slotFirst[lang], entry)
                elseif #parts > 0 then
                    local list = byFirst[lang][parts[1]] or {}
                    byFirst[lang][parts[1]] = list
                    list[#list + 1] = entry
                end
            end
        end
    end
    for _, lang in ipairs(Offline.LANGS) do                       -- uzun ifade önce denenir
        for _, list in pairs(fixed[lang]) do
            table.sort(list, function(a, b)
                if #a.words ~= #b.words then return #a.words > #b.words end
                return a.order < b.order
            end)
        end
    end
end

--------------------------------------------------------------------------------------------
-- Eşleştirme
--------------------------------------------------------------------------------------------
local CONNECTORS = { ["and"] = true, ve = true, und = true, et = true, y = true, e = true, ed = true,
                     ["и"] = true, ["or"] = true, veya = true, oder = true, ou = true, o = true, ["или"] = true }

-- İki dizinin harf farkı (Levenshtein), en çok limit+1'e kadar sayılır.
local function Distance(a, b, limit)
    local x, y = {}, {}
    for c in a:gmatch(UTF8_CHAR) do x[#x + 1] = c end
    for c in b:gmatch(UTF8_CHAR) do y[#y + 1] = c end
    if math.abs(#x - #y) > limit then return limit + 1 end
    local prev = {}
    for j = 0, #y do prev[j] = j end
    for i = 1, #x do
        local row, best = { [0] = i }, i
        for j = 1, #y do
            local cost = (x[i] == y[j]) and 0 or 1
            row[j] = math.min(prev[j] + 1, row[j - 1] + 1, prev[j - 1] + cost)
            if row[j] < best then best = row[j] end
        end
        if best > limit then return limit + 1 end
        prev = row
    end
    return prev[#y]
end

-- Yanlış yazılmış uzun isim ("ogrinmar" -> orgrimmar, "ogrinmara" -> sondaki ek/sesli atılarak):
-- en az 6 harfli isimlerde 1, 8 ve üstünde 2 harf farkına izin verilir. Döner: kavram ya da nil.
local function Fuzzy(lang, word)
    local length = CharCount(word)
    if length < 6 then return nil end
    local tries = { word }
    local last = word:match(UTF8_CHAR .. "$")
    if STEM_VOWELS[last] then tries[2] = word:sub(1, #word - #last) end
    local best, bestDistance, bestVariant
    for _, try in ipairs(tries) do
        local tryLength = CharCount(try)
        for variant, concept in pairs(stems[lang]) do
            local variantLength = CharCount(variant)
            if variantLength >= 6 then
                local limit = math.min(tryLength, variantLength) >= 8 and 2 or 1
                local d = Distance(try, variant, limit)
                if d <= limit and (not bestDistance or d < bestDistance
                                   or (d == bestDistance and variant < bestVariant)) then
                    best, bestDistance, bestVariant = concept, d, variant
                end
            end
        end
    end
    return best
end

-- Sözlükte olmayan sözcük, eki atılınca bir isme çıkıyor mu? ("zindana" -> zindan, "gruba" -> grup,
-- "танков" -> танк, "tanques" -> tanque). Döner: isim kavramı ya da nil.
local stemCache = {}
-- Hızlı bakış (Detect, Translate ve Incoming'in quick'i): yazım yanlışı aranmaz (Fuzzy bütün isimlere bakar,
-- bilinmeyen sözcük başına 10 ms'yi bulur). Sohbete düşen her mesajda kullanılır: buldukları stemCache'i
-- büyütmesin diye her bakışın kendi önbelleği olur (quickCache; hızlı bakış değilse nil).
local quickCache
local function StemOf(lang, token)
    if token.p or token.num then return nil end
    local key = lang .. "\0" .. token.k
    local cache = quickCache or stemCache
    local cached = cache[key]
    if cached ~= nil then return cached or nil end
    local found = false
    local word = token.k
    for _, suffix in ipairs(suffixes[lang]) do
        if found then break end
        if #word > #suffix and word:sub(-#suffix) == suffix then
            local stem = word:sub(1, #word - #suffix)
            if CharCount(stem) >= 3 then
                local concept = stems[lang][stem]
                if not concept and lang == "tr" then
                    local last = stem:sub(-1)
                    if SOFTEN[last] then concept = stems[lang][stem:sub(1, -2) .. SOFTEN[last]] end
                end
                if concept then found = concept end
            end
        end
    end
    if not found and not quickCache then found = Fuzzy(lang, word) or false end
    cache[key] = found
    return found or nil
end

-- i. sözcükte başlayan en uzun sabit ifade (b'yi aşmadan): uzunluk, kayıt
local function FixedAt(lang, tokens, i, b)
    local token = tokens[i]
    if token.p then return 0 end
    local lower, twin
    for _, entry in ipairs(fixed[lang][token.k] or {}) do
        local n = #entry.words
        if entry.exact then                              -- ikizi olan sözcük: yazılışı tutan seçilir
            lower = lower or Lower(token.t)
            if lower == entry.exact then return 1, entry end
            twin = twin or entry
        elseif i + n - 1 <= b then
            local ok = true
            for w = 2, n do
                local other = tokens[i + w - 1]
                if other.p or other.k ~= entry.words[w] then ok = false break end
            end
            if ok then return n, entry end
        end
    end
    if twin then return 1, twin end                      -- hiçbiri tutmadı: ilk kavram
    local concept = StemOf(lang, token)
    if concept then
        concept.stemEntry = concept.stemEntry or { words = { token.k }, concept = concept }
        return 1, concept.stemEntry
    end
    return 0
end

-- tokens[a..b] bir kalıbın %s'sine girebilir mi? (isim, sayı, bilinmeyen sözcük ya da bağlantı;
-- "ve/and" yalnızca ortada; "the/bu/this" yalnızca sonda değil). İkinci dönüş: hiç bilinmeyen
-- küçük harfli sözcük yoksa true (böyle bir %s daha güvenilirdir).
local function SlotOk(lang, tokens, a, b)
    local clean = true
    local j = a
    while j <= b do
        local token, step = tokens[j], 1
        if not (token.p or token.num) then
            if CONNECTORS[token.k] then
                if j == a or j == b then return false end
            else
                local n, entry = FixedAt(lang, tokens, j, b)
                if n == 0 then
                    if not IsCapitalized(token.t) then clean = false end
                elseif not entry.concept.n and not ((entry.concept.drop or entry.concept.det) and j + n - 1 < b) then
                    return false
                else
                    step = n                             -- çok sözcüklü isim ("auction house") tek parçadır
                end
            end
        end
        j = j + step
    end
    return true, clean
end

-- parts[p..] pos. sözcükten başlayarak eşleşirse: bitiş, boşluklar ({ [numara] = { baş, son } }) ve
-- boşlukların hepsi bilinmeyen sözcüksüz mü. Her boşlukta önce bilinmeyen sözcük içermeyen en uzun
-- seçenek, yoksa en uzun uygun seçenek alınır.
local function PartsAt(lang, tokens, pos, n, parts, p)
    local part = parts[p]
    if part == nil then return pos - 1, {}, true end
    if not IsSlot(part) then
        local token = tokens[pos]
        if pos > n or token.p or token.k ~= part then return nil end
        return PartsAt(lang, tokens, pos + 1, n, parts, p + 1)
    end
    local fallback
    for len = math.min(MAX_SLOT, n - pos + 1), 1, -1 do
        local ok, clean = SlotOk(lang, tokens, pos, pos + len - 1)
        if ok then
            local last, slots, restClean = PartsAt(lang, tokens, pos + len, n, parts, p + 1)
            if last then
                slots[part] = { pos, pos + len - 1 }
                if clean and restClean then return last, slots, true end
                fallback = fallback or { last, slots }
            end
        end
    end
    if fallback then return fallback[1], fallback[2], false end
    return nil
end

-- Kalıp i. sözcükte eşleşirse: bitiş ve boşluklar ({ [numara] = { baş, son } })
local function TemplateAt(lang, tokens, i, n, parts)
    local last, slots = PartsAt(lang, tokens, i, n, parts, 1)
    if not (last and next(slots)) then return nil end    -- %s içermeyen kalıp kullanılmaz
    return last, slots
end

-- Asıl sözcük büyük harfle başlıyorsa çevirinin ilk harfini de büyütür. İki tarafta da ASCII dışı
-- harfler tanınır ("Özür dilerim" -> "Sorry", "Sorry" -> "Özür dilerim", "Good game" -> "İyi oyundu").
local function Capitalize(form, original, lang)
    if not IsCapitalized(original) then return form end
    local first = form:match("^" .. UTF8_CHAR)
    if not first then return form end
    local upper
    if lang == "tr" and first == "i" then
        upper = "İ"
    elseif first:find("^[a-z]$") then
        upper = string.char(first:byte() - 32)
    else
        upper = TO_UPPER[first]
    end
    return upper and (upper .. form:sub(#first + 1)) or form
end

local function Source(tokens, seps, a, b)
    local parts = { tokens[a].t }
    for j = a + 1, b do parts[#parts + 1] = seps[j] .. tokens[j].t end
    return table.concat(parts)
end

-- Tanınan bir parçayı stats.glosses'a ekler ("dead" = "ölü"); çeviri yarım kalırsa anlam listesi
-- olarak gösterilir. Aynı yazılan ("lol" = "lol") eklenmez.
-- Çeviriye giren bir parça (kalıp, ifade, sözcük ya da ad). Yalnızca en üst düzeyde sayılır (kalıbın
-- %s'si içindekiler sayılmaz). Önündeki ayırıcıda noktalama yoksa önceki parçaya "eklenmiş" sayılır:
-- "selam, nasılsın" iki ayrı cümledir, "ben gel" iki sözcüğün yan yana dizilmesidir.
local function Piece(stats, seps, i, slot)
    if slot then return end
    if stats.pieces > 0 and not (seps[i] or ""):find("[%.,!%?;:]") then stats.joins = stats.joins + 1 end
    stats.pieces = stats.pieces + 1
end

local function Gloss(stats, source, target)
    if Fold(source) == Fold(target) then return end
    for _, pair in ipairs(stats.glosses) do
        if pair[1] == source then return end
    end
    stats.glosses[#stats.glosses + 1] = { source, target }
end

-- tokens[a..b] çevrilir; stats.known / stats.unknown sözcük sayılarını toplar. Adlar (büyük harfle
-- başlayan ya da ad kalıbının %s'sine düşen sözcükler) eksik sayılmaz; olduğu gibi kalır.
-- slot: nil (kalıp dışı), "slot" (kalıbın %s'si) ya da "name" (ad kalıbının %s'si: "my name is %s").
local function Render(tokens, seps, a, b, from, to, templates, stats, slot)
    local out = {}
    local i = a
    while i <= b do
        local sep = (#out == 0) and "" or seps[i]
        local fixedLen, fixedEntry = FixedAt(from, tokens, i, b)
        local best, bestSlots, template, bestFilled
        if templates and not tokens[i].p then
            local candidates = { byFirst[from][tokens[i].k] or {}, slotFirst[from] }
            for _, list in ipairs(candidates) do
                for _, entry in ipairs(list) do
                    local last, slots = TemplateAt(from, tokens, i, b, entry.parts)
                    if last then
                        -- Aynı uzunlukta, sabit sözcüğü çok olan kalıp kazanır: "kılıç satan var mı" için
                        -- "%s satan var mı", "%s var mı"dan önce gelir.
                        local filled = 0
                        for _, range in pairs(slots) do filled = filled + range[2] - range[1] + 1 end
                        if not best or last > best or (last == best and filled < bestFilled) then
                            best, bestSlots, template, bestFilled = last, slots, entry.template, filled
                        end
                    end
                end
            end
        end
        if best and best - i + 1 > fixedLen and template.out[to] then
            local inner, slotWords = {}, 0
            for number, range in pairs(bestSlots) do
                local slotA, slotB = range[1], range[2]
                local text = Render(tokens, seps, slotA, slotB, from, to, false, stats, template.name and "name" or "slot")
                if slotA > i then                        -- "wts [Copper Bar]": %s'den önceki "[" kalır
                    text = (seps[slotA]:gsub("%s", "")) .. text
                end
                inner[number] = text
                slotWords = slotWords + (slotB - slotA + 1)
            end
            local form = template.out[to]:gsub("%%([s%d])", function(c) return inner[tonumber(c) or 1] or "" end)
            Piece(stats, seps, i, slot)
            out[#out + 1] = sep .. Capitalize(form, tokens[i].t, to)
            stats.known = stats.known + (best - i + 1) - slotWords
            i = best + 1
        elseif fixedLen > 0 and (fixedEntry.concept.drop or fixedEntry.concept.out[to] == "-") then
            -- "the", "der", "le"... ya da hedef dilde karşılığı olmayan sözcük ("-"): çeviride atılır
            stats.known = stats.known + fixedLen
            i = i + fixedLen
        elseif fixedLen > 0 and fixedEntry.concept.keep then
            -- her dilde aynı yazılan kısaltma (sm, zg, aq40...): olduğu gibi kalır
            Piece(stats, seps, i, slot)
            out[#out + 1] = sep .. Source(tokens, seps, i, i + fixedLen - 1)
            stats.known = stats.known + fixedLen
            i = i + fixedLen
        elseif fixedLen > 0 and fixedEntry.concept.out[to] then
            local form = Capitalize(fixedEntry.concept.out[to], tokens[i].t, to)
            Gloss(stats, Source(tokens, seps, i, i + fixedLen - 1), form)
            Piece(stats, seps, i, slot)
            out[#out + 1] = sep .. form
            stats.known = stats.known + fixedLen
            i = i + fixedLen
        else
            local token = tokens[i]
            Piece(stats, seps, i, slot)
            out[#out + 1] = sep .. token.t
            -- Büyük harfle başlayan sözcük ad sayılır ("Ahmet gel", "Thrall nerede"); ad kalıbının
            -- %s'sindeki her sözcük de ("my name is sabri").
            local name = slot == "name" or IsCapitalized(token.t)
            if not (token.p or token.num or name) then
                stats.unknown = stats.unknown + 1
                -- Kalıbın %s'si dışındaki bilinmeyen sözcük cümlenin anlamını bozar ("bu mob hits zor");
                -- %s'deki çoğunlukla bir yer ya da eşya adıdır ("crossroads tarafına git").
                if not slot then stats.loose = stats.loose + 1 end
            end
            i = i + 1
        end
    end
    return table.concat(out)
end

--------------------------------------------------------------------------------------------
-- Dışarıya açık işlevler
--------------------------------------------------------------------------------------------
-- Metni from dilinden to diline çevirir. Döner: çeviri (sözlükte hiçbir şey bulunamadıysa nil) ve
-- kapsama (tanınan sözcüklerin oranı, 0-1; 1 ise her sözcük çevrildi) ve anlam listesi
-- ({ {"dead", "ölü"}, ... }: çeviri yarım kaldığında cümle yerine gösterilebilir) ve tanınmayan
-- sözcük sayısı (adlar, sayılar ve bağlantılar sayılmaz; metin çözümlenmediyse nil) ve bunlardan
-- kalıp boşluğu (%s) dışında kalanların sayısı ve "sözlük cümlesi" mi: kısa (en fazla PHRASE_WORDS
-- sözcük), her sözcüğü tanınan ve tek bir ifade ya da kalıpla (ya da noktalamayla ayrılmış birkaç
-- ifadeyle: "selam, nasılsın") karşılanan mesaj. Böyle mesajın sözlük çevirisi güvenilirdir; köprü
-- açıkken de servise sorulmaz. Sözcük sözcük dizilen çeviri ("ben çok gel") sözlük cümlesi sayılmaz.
function Offline.Translate(text, from, to, quick)
    quickCache = quick and {} or nil
    if type(text) ~= "string" or not (IS_LANG[from] and IS_LANG[to]) then return nil, 0, {} end
    if from == to then return text, 1, {} end
    Build()
    local protected, saved = Protect(text)
    local tokens, seps = Tokenize(protected)
    if #tokens == 0 then return nil, 0, {} end
    local stats = { known = 0, unknown = 0, loose = 0, glosses = {}, pieces = 0, joins = 0 }
    local body = Render(tokens, seps, 1, #tokens, from, to, true, stats)
    if stats.known == 0 then return nil, 0, {}, stats.unknown, stats.loose, false end
    local result = Restore(seps[1] .. body .. seps[#tokens + 1], saved)
    for _, pair in ipairs(stats.glosses) do pair[1] = Restore(pair[1], saved) end
    local phrase = stats.unknown == 0 and stats.loose == 0 and stats.joins == 0 and #tokens <= PHRASE_WORDS
    return result, stats.known / (stats.known + stats.unknown), stats.glosses, stats.unknown, stats.loose, phrase
end

-- "Sözlük cümlesi" olamayacak kadar uzun mu? Sözlük taranmadan, yalnızca sözcükler sayılarak söylenir.
function Offline.TooLong(text)
    return #(Tokenize((Protect(text)))) > PHRASE_WORDS
end

-- Çeviri cümle olarak kullanılabilir mi: kalıp boşluğu (%s) dışında bilinmeyen sözcük yok. Boşluktaki
-- bilinmeyen sözcük bir addır ("gnoll camps nerede"); başka yerdeki cümleyi bozar ("bu mob hits zor").
-- Kullanılamazsa giden mesaj olduğu gibi gider, gelen mesajda sözcük anlamları gösterilir.
function Offline.Whole(loose)
    return (loose or 0) == 0
end

-- Yazıya göre ipuçları: bu harfler başka dillerde pek geçmez.
local HINTS = {
    tr = { "ğ", "ı", "ş", "İ", "Ğ", "Ş" }, de = { "ß", "ä", "Ä" }, es = { "ñ", "¿", "¡" }, pt = { "ã", "õ" },
}

-- Metnin dilini tahmin eder. prefer (kullanıcının dili) berabere kalınca seçilir. Döner: dil ya da nil ve
-- (yalnızca beraberlikte) metnin prefer dilinde tanınmayan sözcük sayısı.
local function Guess(text, prefer, quick)
    quickCache = quick and {} or nil
    if type(text) ~= "string" then return nil end
    Build()
    local protected = Protect(text)
    local tokens, seps = Tokenize(protected)
    if #tokens == 0 then return nil end
    local cyrillic = protected:find("[\208\209][\128-\191]") ~= nil
    local best, bestScore, tied, unknown = nil, 0, {}, 0
    for _, lang in ipairs(Offline.LANGS) do
        if (lang == "ru") == cyrillic then
            local stats = { known = 0, unknown = 0, loose = 0, glosses = {}, pieces = 0, joins = 0 }
            Render(tokens, seps, 1, #tokens, lang, lang, true, stats)
            local score = stats.known
            if lang == prefer then unknown = stats.unknown end
            for _, letter in ipairs(HINTS[lang] or {}) do
                if protected:find(letter, 1, true) then score = score + 0.5 break end
            end
            if score > bestScore then
                best, bestScore, tied = lang, score, { [lang] = true }
            elseif score > 0 and score == bestScore then
                tied[lang] = true
            end
        end
    end
    if best and prefer and tied[prefer] then
        tied[prefer] = nil
        return prefer, next(tied) and unknown or nil
    end
    return best
end

function Offline.Detect(text, prefer, quick)
    return (Guess(text, prefer, quick))
end

-- Gelen mesajı kullanıcının diline çevirir. Döner: çeviri, kaynak dil, kapsama, neden, anlam listesi,
-- kalıp dışında kalan bilinmeyen sözcük sayısı ve sözlük cümlesi mi (Offline.Translate).
-- Çeviri yoksa nil ve neden: "same" = zaten sizin dilinizde (başka bir dil de aynı ölçüde uyuyorsa altıncı
-- değer sizin dilinizde tanınmayan sözcük sayısıdır), "unknown" = sözlükte yok.
function Offline.Incoming(text, my, quick)
    local from, doubt = Guess(text, my, quick)
    if not from then return nil, nil, 0, "unknown", {} end
    if from == my then return nil, from, 0, "same", {}, doubt end
    local result, coverage, glosses, _, loose, phrase = Offline.Translate(text, from, my, quick)
    if not result then return nil, from, 0, "unknown", {} end
    return result, from, coverage, nil, glosses, loose, phrase
end

-- Sözlüğün dökümü (/tf sözlük): lang dilindeki yazılışlar, to dilindeki karşılıklarıyla. Döner:
-- { phrases, nouns, templates, kept }, her öğe { yazılış, karşılık }; karşılık yoksa nil (kısaltmalar
-- olduğu gibi kalır). query verilirse yalnızca onu içerenler döner: iki dilin her yazılışında aranır
-- ve lang dilinde eşleşen yazılış gösterilir ("kaçtım" -> { "kaçtım", "gotta go" }).
function Offline.List(lang, to, query)
    local list = { phrases = {}, nouns = {}, templates = {}, kept = {} }
    if not (IS_LANG[lang] and IS_LANG[to]) then return list end
    Build()
    query = query and Fold(query) or ""
    local function Matches(variant) return query == "" or Fold(variant):find(query, 1, true) ~= nil end
    local seen = {}
    local function Add(into, entry)
        if entry.drop then return end
        local target = entry.out[to]
        if entry.keep or target == "-" or lang == to then target = nil end
        local own, found = SplitVariants(entry[lang] or entry.all), {}
        for _, variant in ipairs(own) do
            if variant ~= "-" and Matches(variant) then
                found[#found + 1] = variant
                if not entry.keep then break end                 -- kısaltmaların her biri ayrı sözcüktür
            end
        end
        if #found == 0 and query ~= "" and own[1] and own[1] ~= "-" then
            for _, variant in ipairs(SplitVariants(entry[to] or entry.all)) do   -- karşı dilde aranmış olabilir
                if Matches(variant) then found[1] = own[1] break end
            end
        end
        for _, variant in ipairs(found) do
            local key = Fold(variant)
            if not seen[key] then                                -- aynı yazılışta ilk kavram kazanır
                seen[key] = true
                into[#into + 1] = { variant, target }
            end
        end
    end
    local data = TranslateForeverOfflineData or { phrases = {}, templates = {} }
    for _, concept in ipairs(AllPhrases(data)) do
        Add(concept.keep and list.kept or concept.n and list.nouns or list.phrases, concept)
    end
    for _, template in ipairs(data.templates) do Add(list.templates, template) end
    return list
end
