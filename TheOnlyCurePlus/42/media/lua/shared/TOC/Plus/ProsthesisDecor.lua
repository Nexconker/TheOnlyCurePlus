-- TOC+ 3.5.0: stickers and signatures on prostheses (bases and legs). The game draws ONE decal per garment, so every
-- combination (sticker x signed or not) is its own decal: TOCD_<atlas>_<L|R>_<sticker|None>[_s], made by
-- tools/make_decor_decals.py. What it has lives in the item's modData (TOCSticker, TOCSigns); the visual follows from it.

require "TimedActions/ISClothingExtraAction"
require "TimedActions/ISWearClothing"
local StaticData = require("TOC/StaticData")
------------------

local Decor = {}

-- same names as STICKERS in tools/make_decor_decals.py
Decor.STICKERS = { "Smiley", "Skull", "Heart", "Star", "Lightning", "Paw", "Flower", "Biohazard", "Bandage", "EightBall" }
Decor.INDEX = {}
for i, s in ipairs(Decor.STICKERS) do Decor.INDEX[s] = i end
Decor.SHEET = "TOC.StickerSheet"
Decor.MAX_SIGNS = 8
Decor.MAX_TEXT = 40
Decor.MAX_NAME = 30

-- prosthesis -> atlas its decals are measured for. Pieces of other mods (TOC_Modular) are not here: no decals for them
local ATLAS = { Prost_BaseWood = "pegArm", Prost_BaseScrap = "knifeArm", Prost_BaseMech = "normalArm", Prost_BaseMed = "medicalArm",
    Prost_BaseCyber = "cyberArm", Prost_PegLeg = "pegLeg", Prost_MechLeg = "mechLeg", Prost_MedicalLeg = "medicalLeg", Prost_CyberLeg = "cyberLeg" }

-- where else a sticker can go, besides the socket (3.6.0). Only the shells with their own place in the texture: the steel
-- skeleton has nowhere to stick it. Signatures always stay on the socket
local SHELLS = { Prost_PegLeg = true, Prost_MedicalLeg = true, Prost_CyberLeg = true }
local PLACES = { [""] = { "Shin" }, Ankle = {}, Thigh = { "Thigh", "Shin" } }

---@param item InventoryItem?
---@return table list of place names, without the socket
function Decor.GetPlaces(item)
    if not item or not item.getFullType then return {} end
    local base = StaticData.GetProsthesisBase(item:getFullType())
    if not base or not SHELLS[base] then return {} end
    return PLACES[string.match(item:getFullType(), "Leg(%a+)_[LR]$") or ""] or {}
end

---Place of the sticker if this piece has it (nil = socket). A piece refitted to another stump may lose the place it had
---@param item InventoryItem
---@return string?
function Decor.GetPlace(item)
    local place = item:getModData().TOCStickerPlace
    for _, p in ipairs(Decor.GetPlaces(item)) do if p == place then return p end end
    return nil
end

---@param item InventoryItem?
---@return string? atlas, string? side
local function atlasOf(item)
    if not item or not item.getFullType then return nil end
    local base, side = StaticData.GetProsthesisBase(item:getFullType())
    if not base then return nil end
    local atlas = ATLAS[base]
    -- el encaje cambia de sitio y de tamaño con el nivel, así que cada uno tiene sus calcomanías (…LegAnkle, …Leg, …LegThigh; …ArmWrist, …Arm, …ArmUpper)
    if atlas then
        local ft = item:getFullType()
        atlas = atlas .. (string.match(ft, "Leg(%a+)_[LR]$") or string.match(ft, "Wrist_[LR]$") and "Wrist" or string.match(ft, "Upper_[LR]$") and "Upper" or "")
    end
    return atlas, side
end

---@param item InventoryItem?
---@return boolean
function Decor.IsDecorable(item)
    return atlasOf(item) ~= nil
end

---Plain one-line text: no control characters, no rich text tags, no translation parameters
---@param text any
---@param max integer
---@return string
function Decor.Clean(text, max)
    if type(text) ~= "string" then return "" end
    text = string.gsub(text, "[%c<>%%]", " ")
    text = string.gsub(text, "%s+", " ")
    text = string.gsub(text, "^ ", "")
    text = string.sub(text, 1, max)
    return (string.gsub(text, " $", ""))
end

---@param item InventoryItem
---@return string? sticker name
function Decor.GetSticker(item)
    local s = item:getModData().TOCSticker
    return Decor.INDEX[s or ""] and s or nil
end

---@param item InventoryItem
---@return table list of { name, text }
function Decor.GetSigns(item)
    local s = item:getModData().TOCSigns
    return type(s) == "table" and s or {}
end

---Name of the decal the piece should show (nil = none)
---@param item InventoryItem
---@return string?
function Decor.DecalName(item)
    local atlas, side = atlasOf(item)
    if not atlas then return nil end
    local sticker, signed = Decor.GetSticker(item), #Decor.GetSigns(item) > 0
    if not sticker and not signed then return nil end
    local place = sticker and Decor.GetPlace(item)
    return "TOCD_" .. atlas .. "_" .. side .. "_" .. (sticker or "None") .. (signed and "_s" or "") .. (place and "_" .. place or "")
end

---Who signed, for the tooltip of the item
---@param item InventoryItem
---@return string?
function Decor.TooltipText(item)
    local signs = Decor.GetSigns(item)
    if #signs == 0 then return nil end
    local lines = { getText("Tooltip_TOC_Signed") }
    for _, s in ipairs(signs) do
        local name, text = Decor.Clean(s.name, Decor.MAX_NAME), Decor.Clean(s.text, Decor.MAX_TEXT)
        table.insert(lines, "- " .. (text ~= "" and (name .. ": " .. text) or name))
    end
    return table.concat(lines, "\n")
end

---Makes the look match the mod data. Safe to call at any time
---@param item InventoryItem?
---@return boolean changed
function Decor.Refresh(item)
    if not Decor.IsDecorable(item) then return false end
    local vis = item:getVisual()
    if not vis then return false end
    local want = Decor.DecalName(item)
    if vis:getDecal(item:getClothingItem()) == want then return false end
    vis:setDecal(want)
    item:synchWithVisual()
    return true
end

---@param character IsoPlayer?
---@param item InventoryItem
function Decor.Show(character, item)
    Decor.Refresh(item)
    if character and character:isEquippedClothing(item) then
        character:resetModelNextFrame()
        if isServer() or isClient() then sendClothing(character, item:getBodyLocation(), item) end
        require("TOC/Plus/LookSync").Send(character, item)
    end
end

---@param item InventoryItem
---@param sticker string? nil = none
---@param place string? nil = socket
function Decor.SetSticker(item, sticker, place)
    local data = item:getModData()
    data.TOCSticker = Decor.INDEX[sticker or ""] and sticker or nil
    data.TOCStickerPlace = nil
    if not data.TOCSticker then return end
    for _, p in ipairs(Decor.GetPlaces(item)) do if p == place then data.TOCStickerPlace = p end end
end

---@param item InventoryItem
---@param name string
---@param text string
---@return boolean added
function Decor.AddSign(item, name, text)
    name, text = Decor.Clean(name, Decor.MAX_NAME), Decor.Clean(text, Decor.MAX_TEXT)
    if name == "" and text == "" then return false end
    local signs = Decor.GetSigns(item)
    if #signs >= Decor.MAX_SIGNS then return false end
    table.insert(signs, { name = name, text = text })
    item:getModData().TOCSigns = signs
    return true
end

---@param item InventoryItem
function Decor.WipeSigns(item)
    item:getModData().TOCSigns = nil
end

---One change to a piece: kind = "sticker" (value = name or name:place), "peel", "sign" (name, value = text), "wipe"
---@param character IsoPlayer? who wears or carries it
---@param item InventoryItem
---@param kind string
---@param value string?
---@param name string?
---@return boolean done
function Decor.Do(character, item, kind, value, name)
    if not Decor.IsDecorable(item) then return false end
    if kind == "sticker" then
        if type(value) ~= "string" then return false end
        local sticker, place = string.match(value, "^(%a+):?(%a*)$")
        if not Decor.INDEX[sticker or ""] then return false end
        Decor.SetSticker(item, sticker, place)
    elseif kind == "peel" then Decor.SetSticker(item, nil)
    elseif kind == "sign" then
        if not Decor.AddSign(item, name or "", value or "") then return false end
    elseif kind == "wipe" then Decor.WipeSigns(item)
    else return false end
    Decor.Show(character, item)
    return true
end

---@param character IsoPlayer
---@return string
function Decor.SignerName(character)
    local ok, n = pcall(function() local d = character:getDescriptor(); return d:getForename() .. " " .. d:getSurname() end)
    return ok and n or character:getUsername() or "?"
end

---Something to write with
---@param character IsoPlayer
---@return boolean
function Decor.HasPen(character)
    return character:getInventory():containsTagRecurse(ItemTag.WRITE) == true
end

---@param character IsoPlayer
---@return InventoryItem?
function Decor.FindSheet(character)
    return character:getInventory():getFirstEvalRecurse(function(it) return it:getFullType() == Decor.SHEET and it:getCurrentUsesFloat() > 0 end)
end

---Decorable pieces a character wears
---@param character IsoPlayer
---@return table
function Decor.Worn(character)
    local out, worn = {}, character:getWornItems()
    for i = 0, (worn and worn:size() or 0) - 1 do
        local it = worn:get(i):getItem()
        if Decor.IsDecorable(it) then table.insert(out, it) end
    end
    return out
end

-- changing the side or the length of a prosthesis makes a NEW item with the old visual and mod data: the decal has to be
-- the one of the new side. copyClothingItem (used by FitToStump) goes through here too
local og_createItemNew = ISClothingExtraAction.createItemNew
---@diagnostic disable-next-line: duplicate-set-field
function ISClothingExtraAction:createItemNew(item, newItem)
    local r = og_createItemNew(self, item, newItem)
    pcall(Decor.Refresh, newItem)
    return r
end

if not isServer() then
    local ticks = 0
    Events.OnPlayerUpdate.Add(function(player)
        if not player or not instanceof(player, "IsoPlayer") or not player:isLocalPlayer() then return end
        ticks = ticks + 1
        if ticks % 300 ~= 150 then return end
        pcall(function()
            for _, it in ipairs(Decor.Worn(player)) do if Decor.Refresh(it) then player:resetModelNextFrame() end end
        end)
    end)
end

return Decor
