-- TOC+ 3.6.0: ropa y calzado sobre las piernas ortopédicas.
--   PRÓTESIS: qué modelo toca según el largo de la prenda que la cubre. Bajo un pantalón largo el juego ya usa el modelo
--     alternativo (BodyLocations.lua); con bermudas, shorts o piratas hace falta otro o queda un hueco (o el encaje atraviesa la tela).
--   ZAPATOS: el calzado del juego va pintado sobre el cuerpo y el muñón lo borra. Se vuelve a dibujar encima del pie ortopédico con un
--     "body visual" (ShoeShell). Nunca se toca el zapato: ni su aspecto, ni sus datos, ni lo que se guarda o se intercambia.
--   El jugador elige si con zapatos puestos se ve el zapato o el pie de la prótesis (clic derecho en la prótesis). La elección viaja en el
--     textureChoice de la pieza (0-10 color, 11-21 color con el pie a la vista): se guarda y la ven los demás sin mensajes propios.
-- Aquí no se crea ni se cambia ningún objeto del jugador. Aspectos y texturas: tools/make_leg_wear.py
local Data = require("TOC/Plus/LegWearData")
------------------

local LegWear = {}

LegWear.FOOT_CHOICE = 11            -- textureChoices de color de cada pierna; a partir de aquí, "pie a la vista"
LegWear.MAX_BODY_VISUALS = 120      -- el juego guarda el número en un byte con signo (127): margen para heridas y otros mods

local BL = ItemBodyLocation
local RANK = { S = 1, L = 2, mid = 3, long = 4 }

--* Cálculo (sin tocar el juego: se prueba aparte) *--

---Largo de una prenda sobre la pierna
---@param where string? "short" / "shortshort" / "pants" / "full"
---@param info table { mesh, legMask (nil = no se sabe), shorts }
---@return string? "S" / "L" / "mid" / "long"
function LegWear.Hem(where, info)
    if not where or info.mesh == false then return nil end      -- pintada: no tapa nada
    if where == "full" then return "long" end
    if info.legMask == true then return "long" end              -- (sólo se sabe de prendas de mods: su XML oculta la pantorrilla)
    if where == "shortshort" then return "S" end
    if where == "short" then return "L" end
    if info.legMask == nil then return "long" end               -- pantalones del juego: todos largos
    return info.shorts and "L" or "mid"
end

---@param t string fullType de un aspecto o de la pieza
---@return string? name "MechLegThigh", string? side, string? tier, string? level
function LegWear.ParseLeg(t)
    local name, side = string.match(t, "^TOC%.Prost_(%a+)_([LR])$")
    if not name then name, side = string.match(t, "^TOC%.ProstLeg%a+_(%a+)_([LR])$") end
    if not name then return nil end
    local tier, level = string.match(name, "^(%a+)Leg(%a*)$")
    if not tier or not (level == "" or level == "Ankle" or level == "Thigh") then return nil end
    return name, side, tier, level
end

---@param t string aspecto actual de la prótesis
---@param hem string? prenda más larga que la cubre
---@param shoe table? calzado que se va a dibujar encima { i, tall }
---@return string? want aspecto que le toca, table? shell { name, i }
function LegWear.Resolve(t, hem, shoe)
    local name, side, tier, level = LegWear.ParseLeg(t)
    if not name then return nil end
    if tier == "Peg" then shoe = nil end                        -- la pata de palo no tiene pie
    local kind = nil
    if level == "Ankle" then
        if hem ~= "long" then
            if shoe and shoe.tall then kind = "Boot" elseif hem then kind = "Full" end
        end
    elseif hem == "L" then kind = "L"
    elseif hem == "S" then kind = level == "Thigh" and "S" or "Full" end
    local want = kind and ("TOC.ProstLeg" .. kind .. "_" .. name .. "_" .. side) or ("TOC.Prost_" .. name .. "_" .. side)
    return want, shoe and { name = "ShoeShell" .. (hem == "long" and "L" or "H") .. "_" .. side, i = shoe.i } or nil
end

--* Lectura de lo que lleva puesto *--

local WHERE = {}
for where, list in pairs({ short = { BL.SHORT_PANTS }, shortshort = { BL.SHORTS_SHORT }, pants = { BL.PANTS, BL.PANTS_EXTRA },
                           full = { BL.BOILERSUIT, BL.FULL_SUIT, BL.FULL_SUIT_HEAD, BL.FULL_ROBE } }) do
    for _, loc in ipairs(list) do WHERE[tostring(loc)] = where end
end

local garments = {}                 -- fullType -> { mesh, legMask, shorts }

---@param item InventoryItem
---@param modInfo function? fullType -> datos leídos del XML de un mod (StumpLook)
local function garmentInfo(item, modInfo)
    local t = item:getFullType()
    local g = garments[t]
    if g then return g end
    g = { mesh = true, legMask = nil, shorts = false }         -- si algo falla: pantalón largo, como hasta ahora
    pcall(function()
        local ci = item:getClothingItem()
        local male, female = ci:getModel(false), ci:getModel(true)
        g.mesh = (male ~= nil and male ~= "") or (female ~= nil and female ~= "")
    end)
    pcall(function()
        local types = item:getScriptItem():getBloodClothingType()
        for i = 0, types:size() - 1 do
            if string.find(string.lower(tostring(types:get(i))), "shorts", 1, true) then g.shorts = true end
        end
    end)
    local info = modInfo and modInfo(t)
    if info and info.legMask ~= nil then g.legMask = info.legMask end
    garments[t] = g
    return g
end

---Calzado cerrado y pintado (el único que hay que volver a dibujar). nil: descalzo, sandalias, calzado de malla o desconocido
---@param item InventoryItem
---@return table? shoe
local function shoeOf(item)
    local vis = item:getVisual()
    local ci = vis and vis:getClothingItem()
    if not ci then return nil end
    local model = ci:getModel(false)
    if model ~= nil and model ~= "" then return nil end
    local bases, idx = ci:getBaseTextures(), vis:getBaseTexture()
    if not bases or bases:size() == 0 then return nil end
    if not idx or idx < 0 or idx >= bases:size() then idx = 0 end
    local tex = string.lower((string.gsub(tostring(bases:get(idx)), "\\", "/")))
    if not string.find(tex, "shoes_socks_textres/", 1, true) then return nil end
    return Data.SHOES[(string.gsub(string.match(tex, "([^/]+)$") or "", "%.png$", ""))]
end

---¿Ha elegido ver el pie de la prótesis aunque lleve zapatos?
---@param vis ItemVisual
function LegWear.ShowsFoot(vis)
    return (vis:getTextureChoice() or 0) >= LegWear.FOOT_CHOICE
end

---Prótesis con forma de pie (todas menos la pata de palo)
---@param item InventoryItem?
function LegWear.HasFoot(item)
    if not item then return false end
    local name, _, tier = LegWear.ParseLeg(item:getFullType())
    return name ~= nil and tier ~= "Peg"
end

--* Aplicar *--

local SHELLS = { "ShoeShellH_L", "ShoeShellL_L", "ShoeShellH_R", "ShoeShellL_R" }

local function findShell(human, name)
    local list = human:getBodyVisuals()
    for i = 0, list:size() - 1 do
        if list:get(i):getClothingItemName() == name then return list:get(i) end
    end
    return nil
end

local PARTS = { BloodBodyPartType.Foot_L, BloodBodyPartType.Foot_R, BloodBodyPartType.LowerLeg_L, BloodBodyPartType.LowerLeg_R }

---Color, sangre, suciedad y agujeros del zapato de verdad. Devuelve si algo cambió a la vista
local function copyLook(shell, shoeVis, i)
    local changed = false
    if shell:getTextureChoice() ~= i then shell:setTextureChoice(i); changed = true end
    local ci = shoeVis:getClothingItem()
    local tint = shoeVis:getTint(ci) or ImmutableColor.white
    local old = shell:getTint()
    if not old or math.abs(old:getRedFloat() - tint:getRedFloat()) + math.abs(old:getGreenFloat() - tint:getGreenFloat())
        + math.abs(old:getBlueFloat() - tint:getBlueFloat()) > 0.01 then shell:setTint(tint); changed = true end
    for _, part in ipairs(PARTS) do
        if math.abs(shell:getBlood(part) - shoeVis:getBlood(part)) > 0.05 or math.abs(shell:getDirt(part) - shoeVis:getDirt(part)) > 0.05
            or shell:getHole(part) ~= shoeVis:getHole(part) then
            shell:copyBlood(shoeVis); shell:copyDirt(shoeVis); shell:copyHoles(shoeVis)
            changed = true
            break
        end
    end
    return changed
end

---Partidas guardadas: el juego recuerda dónde iba puesta cada prenda. Las pintadas que han pasado a otra ubicación (BodyLocations.lua) se
---recolocan, o quedarían dibujadas sobre el muñón. Con WornItems:setItem y sólo si el sitio está libre: setWornItem puede soltar ropa.
---@param character IsoGameCharacter
---@return boolean changed
function LegWear.FixPlaces(character)
    local worn, group = character:getWornItems(), BodyLocations.getGroup("Human")
    if not worn then return false end
    for i = 0, worn:size() - 1 do
        local item, loc = worn:get(i):getItem(), worn:get(i):getLocation()
        local want = item and item:getBodyLocation()
        if want == BL.PANTS_SKINNY and want ~= loc and WHERE[tostring(loc)] and not worn:getItem(want) then
            for k = 0, worn:size() - 1 do
                if k ~= i and group:isExclusive(want, worn:get(k):getLocation()) then return false end
            end
            worn:setItem(want, item)
            return true
        end
    end
    return false
end

---Al morir: el cadáver copia el aspecto del cuerpo, y el zapato dibujado seguiría ahí después de saquear los zapatos o la prótesis
---(con botas altas la prótesis de pie usa el modelo recortado: vuelve al entero, o el cadáver quedaría con un hueco)
---@param body IsoDeadBody|IsoPlayer
function LegWear.ClearShells(body)
    local worn = body:getWornItems()
    for i = 0, (worn and worn:size() or 0) - 1 do
        local item = worn:get(i):getItem()
        local vis = item and item:getVisual()
        local t = vis and vis:getItemType() or ""
        if string.find(t, "^TOC%.ProstLegBoot_") then vis:setItemType((string.gsub(t, "ProstLegBoot_", "ProstLegFull_"))) end
    end
    local human = body:getHumanVisual()
    if not human then return end
    for _, name in ipairs(SHELLS) do
        if findShell(human, name) then human:removeBodyVisualFromItemType("TOC." .. name) end
    end
end

---Ajusta prótesis y calzado de un personaje. Devuelve si hay que rehacer el modelo.
---@param character IsoGameCharacter
---@param modInfo function?
---@return boolean
function LegWear.Update(character, modInfo)
    local worn, human = character:getWornItems(), character:getHumanVisual()
    if not worn or not human then return false end
    -- multijugador: de un jugador que acaba de aparecer sólo se conoce el aspecto; sus prendas llegan con el primer SyncClothing
    if worn:size() == 0 and isClient() and not character:isLocalPlayer() then return false end
    local moved = LegWear.FixPlaces(character)
    local legs, hem, shoe, shoeVis = {}, nil, nil, nil
    for i = 0, worn:size() - 1 do
        local w = worn:get(i)
        local item, loc = w:getItem(), w:getLocation()
        local vis = item and item:getVisual()
        if vis then
            if LegWear.ParseLeg(item:getFullType()) then legs[#legs + 1] = vis
            elseif loc == BL.SHOES then shoe, shoeVis = shoeOf(item), vis
            else
                local where = WHERE[tostring(loc)]
                local h = where and LegWear.Hem(where, garmentInfo(item, modInfo))
                if h and (not hem or RANK[h] > RANK[hem]) then hem = h end
            end
        end
    end

    local changed, want = moved, {}
    for _, vis in ipairs(legs) do
        local t = vis:getItemType() or ""
        local look, shell = LegWear.Resolve(t, hem, not LegWear.ShowsFoot(vis) and shoe or nil)
        if look and look ~= t and getScriptManager():FindItem(look) then vis:setItemType(look); changed = true end
        if shell then want[shell.name] = shell.i end
    end
    for _, name in ipairs(SHELLS) do
        local have = findShell(human, name)
        if want[name] then
            if not have and human:getBodyVisuals():size() < LegWear.MAX_BODY_VISUALS then
                have = human:addBodyVisualFromItemType("TOC." .. name)
                changed = changed or have ~= nil
            end
            if have and copyLook(have, shoeVis, want[name]) then changed = true end
        elseif have then
            human:removeBodyVisualFromItemType("TOC." .. name)
            changed = true
        end
    end
    return changed
end

return LegWear
