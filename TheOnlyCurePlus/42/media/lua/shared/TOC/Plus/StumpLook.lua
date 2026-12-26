-- TOC+ 3.3.12: el muñón respeta la ropa (Workshop: Kimaii, AdSkie, krevetka, Snag, Commando, Bearalaika, judesg...).
-- Las camisetas, medias, ropa interior... van PINTADAS sobre el cuerpo. El muñón de antes ocultaba el brazo entero del cuerpo
-- y ponía otro de piel desnuda: cualquier camiseta perdía la manga y el hombro. Ahora el cuerpo se recorta sólo donde está la
-- amputación y el muñón es únicamente la punta. Aquí se elige QUÉ aspecto usar según lo que lleve puesto cada personaje:
--   "StumpLook_<parte>_<lado>_<código>"      nada raro encima: cuerpo recortado (código = las cuatro extremidades)
--   "..._v<k>"                               chaleco / peto / camiseta de bolos: su máscara combinada con la nuestra
--   "Amputation_<parte>_<lado>"              chaqueta u otra prenda con máscara propia: muñón completo, dentro de la manga
-- Sólo cambia el ASPECTO (ItemVisual:setItemType): el objeto puesto, los datos y lo que viaja por la red son los de siempre.
-- Cada cliente lo calcula para los personajes que ve. Si algo falla queda el muñón de siempre.
-- Máscaras, modelos y tabla de prendas: tools/make_stump_look.py (ahí está explicado cómo compone el juego las texturas).
local StaticData = require("TOC/StaticData")
local Data = require("TOC/Plus/StumpLookData")
local LegWear = require("TOC/Plus/LegWear")
local LookSync = require("TOC/Plus/LookSync")
------------------

local StumpLook = {}

local LEVEL = { ForeArm = 1, UpperArm = 2, LowerLeg = 1, UpperLeg = 2 }
local SLOT = { Arm_L = 1, Arm_R = 2, Leg_L = 3, Leg_R = 4 }
local LOWEST_FIRST = { 3, 4, 1, 2 }                 -- de la ubicación más baja a la más alta (BodyLocations.lua)
local VEST_FOLDERS = { ["bulletvest/masks_bulletvest"] = "1", ["bulletvest/masks_highviz"] = "2", ["bulletvest/masks_sheepskinvest"] = "3",
                       ["dungarees/masks_dungarees"] = "4", ["shirt_tshirt_textures/bowling_masks"] = "5" }

--* Ropa de otros mods: se lee su XML una vez *--

local modded = {}           -- fullType -> { underlay = nil | "0".."5", short = bool }

local function readModXml(modId, clothingItem)
    local ids = { modId, (string.gsub(modId, "^\\", "")) }
    for _, id in ipairs(ids) do
        local ok, reader = pcall(getModFileReader, id, "media/clothing/clothingItems/" .. clothingItem .. ".xml", false)
        if ok and reader then
            local lines = {}
            pcall(function()
                local l = reader:readLine()
                while l ~= nil and #lines < 400 do
                    lines[#lines + 1] = l
                    l = reader:readLine()
                end
            end)
            pcall(function() reader:close() end)
            return table.concat(lines, "\n")
        end
    end
    return nil
end

---@param xml string
---@return table info
function StumpLook.ParseXml(xml)
    local info = {}
    local folder = string.match(xml, "<m_UnderlayMasksFolder>%s*(.-)%s*</m_UnderlayMasksFolder>")
    if folder and folder ~= "" then
        folder = string.lower((string.gsub(folder, "\\", "/")))
        folder = (string.gsub(folder, "/+$", ""))
        if not string.find(folder, "textures/body/masks", 1, true) then
            local short = (string.gsub(folder, "^media/textures/clothes/", ""))
            info.underlay = VEST_FOLDERS[short] or "0"
        end
    end
    local hidesArm = string.find(xml, "<m_Masks>%s*[35]%s*</m_Masks>") ~= nil
    local model = string.match(xml, "<m_MaleModel>%s*(.-)%s*</m_MaleModel>") or string.match(xml, "<m_FemaleModel>%s*(.-)%s*</m_FemaleModel>")
    -- una prenda de malla que no oculta el brazo del cuerpo deja el antebrazo al aire (chalecos, mangas remangadas)
    info.short = model ~= nil and model ~= "" and not hidesArm
    -- 3.6.0: sin máscara de pantorrilla la prenda no llega al tobillo (piratas, bermudas)
    info.legMask = string.find(xml, "<m_Masks>%s*[79]%s*</m_Masks>") ~= nil
    return info
end

---@param fullType string
---@return table
local function garment(fullType)
    local g = modded[fullType]
    if g then return g end
    g = { underlay = Data.UNDERLAY[fullType], short = Data.SHORT[fullType] == true }
    if string.sub(fullType, 1, 4) ~= "TOC." and not g.underlay and not g.short then
        pcall(function()
            local script = getScriptManager():getItem(fullType)
            local modId = script and script:getModID()
            local ci = script and script:getClothingItem()
            if modId and modId ~= "" and modId ~= "pz-vanilla" and ci and ci ~= "" then
                local xml = readModXml(modId, ci)
                if xml then g = StumpLook.ParseXml(xml) end
            end
        end)
    end
    modded[fullType] = g
    return g
end

--* Cálculo *--

---@param t string fullType de un aspecto
---@return string? part, string? side
local function stumpOf(t)
    local part, side = string.match(t, "^TOC%.Amputation_(%a+)_([LR])$")
    if not part then part, side = string.match(t, "^TOC%.StumpLook_(%a+)_([LR])_") end
    return part, side
end

---Qué aspecto le toca a cada pieza. types: fullType de cada aspecto, de abajo a arriba (orden de la ropa puesta).
---covers: función(fullType) -> ¿va en una ubicación de manga larga? (sólo para las prótesis de brazo)
---@param types string[]
---@param covers function?
---@return table<number, string> cambios índice -> fullType
function StumpLook.Resolve(types, covers)
    local out, code, stumps = {}, { 0, 0, 0, 0 }, {}
    local first, custom, customIndex = nil, nil, nil
    local anyCover, anyLong = false, false
    for i, t in ipairs(types) do
        local part, side = stumpOf(t)
        if part then
            local limb = StaticData.LEG_PARTS_IND_STR[part] and "Leg" or "Arm"
            local slot = SLOT[limb .. "_" .. side]
            stumps[#stumps + 1] = { i = i, part = part, side = side, slot = slot, level = LEVEL[part] or 0 }
            if LEVEL[part] then
                code[slot] = LEVEL[part]
                if not first then first = i end
            end
        elseif string.sub(t, 1, 4) ~= "TOC." then
            local g = garment(t)
            if g.underlay and not custom then custom, customIndex = g.underlay, i end       -- la más baja es la que manda
            if covers and covers(t) then
                anyCover = true
                if not g.short then anyLong = true end
            end
        end
    end

    local mode = "cut"
    if custom then
        -- con la máscara de otra prenda POR DEBAJO de la nuestra (o en un zombi, donde el muñón va el último) manda la suya
        if custom == "0" or (first and customIndex < first) then mode = "full" else mode = "vest" end
    end
    local use = { code[1], code[2], code[3], code[4] }
    if mode == "vest" then use[3], use[4] = 0, 0 end                                         -- piernas: muñón completo
    local carrier = nil
    for _, s in ipairs(LOWEST_FIRST) do if use[s] > 0 then carrier = s; break end end
    local folder = table.concat(use, "") .. (mode == "vest" and ("_v" .. custom) or "")
    for _, s in ipairs(stumps) do
        local want = "TOC.Amputation_" .. s.part .. "_" .. s.side
        if s.level > 0 and mode ~= "full" and use[s.slot] > 0 then
            want = "TOC.StumpLook_" .. s.part .. "_" .. s.side .. "_" .. (s.slot == carrier and folder or "N")
        end
        if types[s.i] ~= want then out[s.i] = want end
    end

    -- prótesis de brazo bajo una prenda "de manga larga" que en realidad es corta (poncho, camiseta de fútbol, chaleco de
    -- punto, mangas remangadas): el modelo recortado para ir dentro de la manga dejaba el antebrazo invisible
    local full = anyCover and not anyLong
    for i, t in ipairs(types) do
        local base = string.match(t, "^TOC%.Prost_(Base%a+_[LR])$") or string.match(t, "^TOC%.ProstFull_(Base%a+_[LR])$")
        if base then
            local want = (full and "TOC.ProstFull_" or "TOC.Prost_") .. base
            if want ~= t then out[i] = want end
        end
    end
    return out
end

local coverCache = {}
local function covers(fullType)
    local c = coverCache[fullType]
    if c == nil then
        c = false
        pcall(function()
            local script = getScriptManager():getItem(fullType)
            local loc = script and script:getBodyLocation()
            local list = StaticData.ARM_COVER_LOCATIONS
            if loc and list then
                for _, l in ipairs(list) do if l == loc then c = true end end
            end
        end)
        coverCache[fullType] = c
    end
    return c
end

---Aplica el aspecto a una lista de ItemVisual (tabla Lua, de abajo a arriba). Devuelve si cambió algo.
---@param visuals ItemVisual[]
---@return boolean
function StumpLook.ApplyTo(visuals)
    local types, ours = {}, false
    for i, v in ipairs(visuals) do
        types[i] = v:getItemType() or ""
        if stumpOf(types[i]) or string.find(types[i], "^TOC%.Prost") then ours = true end
    end
    if not ours then return false end
    local changed = false
    for i, want in pairs(StumpLook.Resolve(types, covers)) do
        if getScriptManager():FindItem(want) then
            visuals[i]:setItemType(want)
            changed = true
        end
    end
    return changed
end

---@param character IsoGameCharacter
function StumpLook.Update(character)
    local worn = character and character:getWornItems()
    if not worn then return end
    local visuals = {}
    for i = 0, worn:size() - 1 do
        local item = worn:get(i):getItem()
        local v = item and item:getVisual()
        if v then visuals[#visuals + 1] = v end
    end
    local changed = StumpLook.ApplyTo(visuals)
    local ok, legs = pcall(LegWear.Update, character, garment)              -- 3.6.0: aparte, para que un fallo aquí no toque los muñones
    if not ok and not LegWear.warned then
        LegWear.warned = true
        print("[TOC+] LegWear: " .. tostring(legs))
    end
    if changed or (ok and legs) then character:resetModelNextFrame() end
end

---Zombi: sus prendas son sólo aspectos (ItemVisuals)
---@param zombie IsoZombie
function StumpLook.UpdateZombie(zombie)
    local list = zombie:getItemVisuals()
    local visuals = {}
    for i = 0, (list and list:size() or 0) - 1 do visuals[#visuals + 1] = list:get(i) end
    if StumpLook.ApplyTo(visuals) then zombie:resetModelNextFrame() end
end

if Events.OnDeadBodySpawn then Events.OnDeadBodySpawn.Add(function(body) pcall(LegWear.ClearShells, body) end) end

if isServer() then
    -- 3.6.0: partidas guardadas con prendas pintadas en su sitio de antes
    Events.EveryTenMinutes.Add(function()
        local players = getOnlinePlayers()
        for i = 0, (players and players:size() or 0) - 1 do
            local player = players:get(i)
            pcall(LegWear.FixPlaces, player)
            pcall(LookSync.SendDecals, player)
        end
    end)
    -- en un servidor OnDeadBodySpawn no se dispara: se limpia antes de que el cadáver copie el cuerpo
    Events.OnCharacterDeath.Add(function(character)
        if instanceof(character, "IsoPlayer") then pcall(LegWear.ClearShells, character) end
    end)
    return StumpLook
end

local function safe(character)
    local ok, err = pcall(StumpLook.Update, character)
    if not ok and not StumpLook.warned then
        StumpLook.warned = true
        print("[TOC+] StumpLook: " .. tostring(err))
    end
end

Events.OnClothingUpdated.Add(function(character)
    if character and instanceof(character, "IsoPlayer") then safe(character) end
end)

-- repaso cada pocos segundos: jugadores que entran en pantalla, partidas recién cargadas, ropa cambiada por otros mods
local ticks = 0
Events.OnTick.Add(function()
    ticks = ticks + 1
    if ticks % 120 ~= 0 then return end
    if isClient() then
        local players = getOnlinePlayers()
        for i = 0, (players and players:size() or 0) - 1 do safe(players:get(i)) end
    else
        for i = 0, getNumActivePlayers() - 1 do
            local pl = getSpecificPlayer(i)
            if pl then safe(pl) end
        end
    end
end)

return StumpLook
