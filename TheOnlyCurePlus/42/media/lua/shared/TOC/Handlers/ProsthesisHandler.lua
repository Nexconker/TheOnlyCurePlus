local CommandsData = require("TOC/CommandsData")
local CommonMethods = require("TOC/CommonMethods")
local StaticData = require("TOC/StaticData")
local DataController = require("TOC/Controllers/DataController")
local CachedDataHandler = require("TOC/Handlers/CachedDataHandler")
local OverridenMethodsArchive = require("TOC/OverridenMethodsArchive")
-------------------------

LuaEventManager.AddEvent("OnProsthesisUnequipped")  -- args: playerObj, limbName
LuaEventManager.AddEvent("OnProsthesisEquipped")    -- args: playerObj, group, fullType

---@class ProsthesisHandler
local ProsthesisHandler = {}

local ARM_PREFIX = "toc:armprost_"
local LEG_PREFIX = "toc:legprost_"

---@param item InventoryItem?
---@return boolean
function ProsthesisHandler.CheckIfProst(item)
    if item == nil or item:getBodyLocation() == nil then return false end
    local bl = string.lower(item:getBodyLocation():toString())
    return string.contains(bl, ARM_PREFIX) or string.contains(bl, LEG_PREFIX)
end

---@param item InventoryItem
---@return string? group Top_L / Bottom_R ...
function ProsthesisHandler.GetGroup(item)
    local fullType = item:getFullType()
    local side = CommonMethods.GetSide(fullType)
    local bl = string.lower(item:getBodyLocation():toString())
    local position
    if string.contains(bl, ARM_PREFIX) then position = "Top_" elseif string.contains(bl, LEG_PREFIX) then position = "Bottom_" else return nil end
    return StaticData.AMP_GROUPS_IND_STR[position .. side]
end

---Tier data for an item type
---@param fullType string
---@return table?
function ProsthesisHandler.GetTier(fullType)
    return StaticData.GetProsthesisTier(fullType)
end

---3.3.11: la amputación más alta por grupo. En el servidor la caché puede no estar calculada todavía (recién
---arrancado): sin ella toda prótesis se rechazaba.
---@param username string
---@return table?
local function GetHighest(username)
    local highest = CachedDataHandler.GetHighestAmputatedLimbs(username)
    local empty = true
    for _ in pairs(highest or {}) do empty = false; break end
    if empty and not isClient() then
        local dcInst = DataController.GetReady(username)
        if dcInst and dcInst:getIsAnyLimbCut() then
            CachedDataHandler.CalculateCacheableValues(username)
            highest = CachedDataHandler.GetHighestAmputatedLimbs(username)
        end
    end
    return highest
end

---Recipes and loot give the LEFT variant. If that side has no amputation in this group but the other side does,
---the prosthesis goes on the other side (same tier and level): the player does not have to find the
---"install on the right" option. Tiers that exist on one side only (chainsaw arm) are never flipped.
---@param username string
---@param fullType string
---@return string fullType
function ProsthesisHandler.ResolveSide(username, fullType)
    local tier = ProsthesisHandler.GetTier(fullType)
    if not tier then return fullType end
    local side = CommonMethods.GetSide(fullType)
    local other = side == "L" and "R" or "L"
    local highest = GetHighest(username)
    if not highest or highest[tier.group .. "_" .. side] or not highest[tier.group .. "_" .. other] then return fullType end
    local flipped = string.gsub(fullType, "_" .. side .. "$", "_" .. other)
    if flipped ~= fullType and getScriptManager():FindItem(flipped) then return flipped end
    return fullType
end

---Can this player (the local one if not given) wear this prosthesis? Needs an amputation on that side (or on the other side, see
---ResolveSide), in that group, and not the highest part of the group (upper arm / upper leg: nothing to strap it to).
---@param fullType string
---@param player IsoPlayer?
---@return boolean
function ProsthesisHandler.CheckIfEquippable(fullType, player)
    player = player or getPlayer()
    if not player then return false end
    fullType = ProsthesisHandler.ResolveSide(player:getUsername(), fullType)
    local side = CommonMethods.GetSide(fullType)
    local tier = ProsthesisHandler.GetTier(fullType)
    if not tier then return false end
    local highest = GetHighest(player:getUsername())
    if not highest then return false end
    local hal = highest[tier.group .. "_" .. side]
    if not hal then return false end
    local part = string.match(hal, "^(%a+)_")
    if StaticData.NO_PROSTHESIS_PARTS_IND_STR[part] then return false end
    return true
end

---Type of the variant modelled for the stump the LOCAL/given player has on that side.
---@param username string
---@param fullType string
---@return string fullType (unchanged when no variant applies)
function ProsthesisHandler.GetFittedType(username, fullType)
    local tier = ProsthesisHandler.GetTier(fullType)
    if not tier then return fullType end
    fullType = ProsthesisHandler.ResolveSide(username, fullType)
    local side = CommonMethods.GetSide(fullType)
    local highest = GetHighest(username)
    local hal = highest and highest[tier.group .. "_" .. side]
    if not hal then return fullType end
    local part = string.match(hal, "^(%a+)_")
    local want = StaticData.GetProsthesisTypeForPart(fullType, part)
    if want and want ~= fullType and getScriptManager():FindItem(want) then return want end
    return fullType
end

---Replace a just-worn prosthesis by the variant modelled for the stump level (visual only: same
---name, stats, condition and mod data). Mirrors vanilla ISClothingExtraAction so MP stays in sync.
---@param character IsoPlayer
---@param item InventoryItem
---@return InventoryItem item worn after the swap
function ProsthesisHandler.FitToStump(character, item)
    local want = ProsthesisHandler.GetFittedType(character:getUsername(), item:getFullType())
    if want == item:getFullType() then return item end
    local newItem = instanceItem(want)
    if not newItem then return item end
    local ok = pcall(function()
        if copyClothingItem then copyClothingItem(item, newItem) else newItem:setCondition(item:getCondition()) end
        local inv = character:getInventory()
        character:removeFromHands(item)
        character:removeWornItem(item, false)
        inv:Remove(item)
        if sendRemoveItemFromContainer then sendRemoveItemFromContainer(inv, item) end
        inv:AddItem(newItem)
        if sendAddItemToContainer then sendAddItemToContainer(inv, newItem) end
        character:setWornItem(newItem:getBodyLocation(), newItem)
        if sendClothing then sendClothing(character, newItem:getBodyLocation(), newItem) end
        if syncVisuals then syncVisuals(character) end
        character:resetModelNextFrame()
    end)
    if not ok then return item end
    return newItem
end

---Handle equipping or unequipping prosthetics (runs on the client that owns the character).
---@param character IsoPlayer
---@param item InventoryItem
---@param isEquipping boolean
---@return boolean
function ProsthesisHandler.SearchAndSetupProsthesis(character, item, isEquipping)
    if not ProsthesisHandler.CheckIfProst(item) then return false end
    local username = character:getUsername()
    local group = ProsthesisHandler.GetGroup(item)
    if not group then return false end
    local dcInst = DataController.GetReady(username)
    if not dcInst then return false end

    local fullType = item:getFullType()
    dcInst:setIsProstEquipped(group, isEquipping)
    dcInst:setProstType(group, isEquipping and fullType or nil)
    if not isEquipping then dcInst:setProstHead(group, nil) end          -- 3.3: sin base no hay cabezal

    if isClient() and character:isLocalPlayer() then
        sendClientCommand(CommandsData.modules.TOC_RELAY, CommandsData.server.Relay.RelayProsthesisState,
            {group = group, isEquipped = isEquipping, prostType = isEquipping and fullType or nil})
    end
    dcInst:apply(character)
    if not isClient() then
        CachedDataHandler.CalculateCacheableValues(username)
        -- 3.3.8: en multijugador ponerse o quitarse una prótesis lo termina el servidor (complete); sin esto la caché del
        -- cliente (manos, piernas) no se enteraba hasta el siguiente cambio
        if isServer() then pcall(CachedDataHandler.SendCache, character, username, false) end
    end
    if isEquipping then triggerEvent("OnProsthesisEquipped", character, group, fullType) end
    return true
end

---Equipped prosthesis tier for a group (or nil)
---@param username string
---@param group string
---@return table? tier, string? fullType
function ProsthesisHandler.GetEquippedTier(username, group)
    local dcInst = DataController.GetReady(username)
    if not dcInst then return nil end
    local t = dcInst:getProstType(group)
    if not t then
        -- legacy data without prostType: assume the classic arm
        if dcInst:getIsProstEquippedGroup(group) then
            return StaticData.PROSTHESIS_TIERS.Prost_NormalArm, nil
        end
        return nil
    end
    -- 3.3: base modular + cabezal
    return StaticData.CombineTier(StaticData.GetProsthesisTier(t), dcInst:getProstHead(group)), t
end

---Find the worn prosthesis item for a group
---@param character IsoPlayer
---@param group string
---@return InventoryItem?
function ProsthesisHandler.FindWornProsthesis(character, group)
    local worn = character:getWornItems()
    if not worn then return nil end
    for i = 1, worn:size() do
        local it = worn:get(i - 1)
        local item = it and it:getItem()
        if item and ProsthesisHandler.CheckIfProst(item) and ProsthesisHandler.GetGroup(item) == group then
            return item
        end
    end
    return nil
end

---Wear: one point per timed action, scaled by tier. Breaks the prosthesis at condition 0.
---LOCAL PLAYER ONLY (item condition is owned by the client that wears it; synced with syncItemFields).
---@param character IsoPlayer
function ProsthesisHandler.AddWearForAction(character)
    if isServer() then return end
    if isClient() and not character:isLocalPlayer() then return end
    if not (SandboxVars.TOC and SandboxVars.TOC.ProsthesisWear ~= false) then return end
    local username = character:getUsername()
    local dcInst = DataController.GetReady(username)
    if not dcInst then return end
    for i = 1, #StaticData.AMP_GROUPS_STR do
        local group = StaticData.AMP_GROUPS_STR[i]
        if dcInst:getIsProstEquippedGroup(group) then
            local tier = ProsthesisHandler.GetEquippedTier(username, group)
            -- 3.3.4 (Workshop: "the wear is too fast"): multiplicador de sandbox
            local per = (tier and tier.wearPerAction or 0.5) * ((SandboxVars.TOC and SandboxVars.TOC.ProsthesisWearMultiplier) or 1)
            local wear = dcInst:getProstWear(group) + per
            if wear >= StaticData.PROSTHESIS_WEAR_PER_CONDITION then
                wear = wear - StaticData.PROSTHESIS_WEAR_PER_CONDITION
                local item = ProsthesisHandler.FindWornProsthesis(character, group)
                if item then
                    local cond = item:getCondition() - 1
                    item:setCondition(math.max(0, cond))
                    if isClient() then pcall(function() item:syncItemFields() end) end
                    if cond <= 0 then
                        -- broken: falls off
                        character:removeWornItem(item)
                        ProsthesisHandler.SearchAndSetupProsthesis(character, item, false)
                        character:resetModelNextFrame()
                        local Messages = require("TOC/Plus/Messages")
                        Messages.Say(character, getText("IGUI_TOC_ProsthesisBroke"), true)
                    elseif cond <= 3 then
                        local Messages = require("TOC/Plus/Messages")
                        Messages.Say(character, getText("IGUI_TOC_ProsthesisWorn"), true)
                    end
                end
            end
            dcInst:setProstWear(group, wear)
            if isClient() and ZombRand(10) == 0 then
                sendClientCommand(CommandsData.modules.TOC_RELAY, CommandsData.server.Relay.RelayProsthesisWear, {group = group, wear = wear})
            end
        end
    end
end

---@param item InventoryItem
---@param isEquippable boolean
---@param character IsoPlayer quien hace la acción
---@return boolean
function ProsthesisHandler.Validate(item, isEquippable, character)
    if not ProsthesisHandler.CheckIfProst(item) then return isEquippable end
    if not isEquippable then return false end
    -- 3.3.11 (Workshop, s0muchm0tta y medrawr; juego 42.23): esto también corre en el servidor, donde getPlayer() es nil:
    -- sin el personaje se rechazaba siempre y en multijugador no se podía poner ninguna prótesis. El aviso lo da sólo
    -- el cliente, que hace la misma comprobación.
    local ok = ProsthesisHandler.CheckIfEquippable(item:getFullType(), character)
    if not ok and not isServer() then
        local Messages = require("TOC/Plus/Messages")
        Messages.Say(character or getPlayer(), getText("UI_Say_CantEquip"), false)
    end
    return ok
end

-------------------------
--* Overrides *--

local og_ISWearClothing_isValid = ISWearClothing.isValid
---@diagnostic disable-next-line: duplicate-set-field
function ISWearClothing:isValid()
    local isEquippable = og_ISWearClothing_isValid(self)
    return ProsthesisHandler.Validate(self.item, isEquippable, self.character)
end

---3.3.4 (Workshop, Mr Beehead: dos manos cibernéticas y "I need something to hold this"): las recetas dan siempre la
---pieza IZQUIERDA. Con los dos lados amputados, la segunda se ponía también a la izquierda: el juego quitaba la primera
---y el lado derecho se quedaba sin nada. Antes de vestirla se cambia en el inventario por la del lado libre.
---@param character IsoPlayer
---@param item InventoryItem
---@param wantType string
---@return InventoryItem
function ProsthesisHandler.SwapInInventory(character, item, wantType)
    local newItem = instanceItem(wantType)
    if not newItem then return item end
    local ok = pcall(function()
        if copyClothingItem then copyClothingItem(item, newItem) else newItem:setCondition(item:getCondition()) end
        local cont = item:getContainer()
        if cont then
            cont:Remove(item)
            if sendRemoveItemFromContainer then sendRemoveItemFromContainer(cont, item) end
        end
        local inv = character:getInventory()
        inv:AddItem(newItem)
        if sendAddItemToContainer then sendAddItemToContainer(inv, newItem) end
    end)
    return ok and newItem or item
end

---Tipo del lado libre si el lado de la pieza ya tiene una puesta y el otro está amputado y vacío (o nil)
---@param character IsoPlayer
---@param item InventoryItem
---@return string?
function ProsthesisHandler.FreeSideType(character, item)
    local fullType = item:getFullType()
    local tier = ProsthesisHandler.GetTier(fullType)
    if not tier then return nil end
    local side = CommonMethods.GetSide(fullType)
    local other = side == "L" and "R" or "L"
    local here = ProsthesisHandler.FindWornProsthesis(character, tier.group .. "_" .. side)
    if not here or here == item then return nil end
    local highest = CachedDataHandler.GetHighestAmputatedLimbs(character:getUsername())
    if not highest or not highest[tier.group .. "_" .. other] then return nil end
    if ProsthesisHandler.FindWornProsthesis(character, tier.group .. "_" .. other) then return nil end
    local flipped = string.gsub(fullType, "_" .. side .. "$", "_" .. other)
    if flipped ~= fullType and getScriptManager():FindItem(flipped) then return flipped end
    return nil
end

local og_ISWearClothing_complete = ISWearClothing.complete
---@diagnostic disable-next-line: duplicate-set-field
function ISWearClothing:complete()
    if ProsthesisHandler.CheckIfProst(self.item) and not self.character:isEquippedClothing(self.item) then
        local want = ProsthesisHandler.FreeSideType(self.character, self.item)
        if want then self.item = ProsthesisHandler.SwapInInventory(self.character, self.item, want) end
    end
    local result = og_ISWearClothing_complete(self)
    if result and ProsthesisHandler.CheckIfProst(self.item) then
        -- the variant modelled for this stump (foot / calf / thigh, hand / forearm)
        local fitted = ProsthesisHandler.FitToStump(self.character, self.item)
        self.item = fitted
        ProsthesisHandler.SearchAndSetupProsthesis(self.character, fitted, true)
    end
    return result
end

local og_ISClothingExtraAction_isValid = OverridenMethodsArchive.Save("ISClothingExtraAction_isValid", ISClothingExtraAction.isValid)
---@diagnostic disable-next-line: duplicate-set-field
function ISClothingExtraAction:isValid()
    local isEquippable = og_ISClothingExtraAction_isValid(self)
    if not self._tocExtraItem and self.extra then self._tocExtraItem = instanceItem(self.extra) end     -- 3.3.5: uno por acción
    return ProsthesisHandler.Validate(self._tocExtraItem, isEquippable, self.character)
end

local og_ISClothingExtraAction_complete = OverridenMethodsArchive.Save("ISClothingExtraAction_complete", ISClothingExtraAction.complete)
---@diagnostic disable-next-line: duplicate-set-field
function ISClothingExtraAction:complete()
    -- 3.3.11 (Workshop: "health says it is on but it is not equipped"): en la 42.23 el complete del juego vuelve a llamar
    -- a isValid, que sólo acepta los tipos de ClothingItemExtra. Antes se cambiaba self.extra por la variante del muñón
    -- (muñeca / tobillo) y se daba la prótesis por puesta ANTES de llamarlo: fallaba y quedaba "puesta" sin estarlo.
    -- Ahora primero lo hace el juego, y si salió bien se ajusta al muñón y se guarda el estado.
    if not ProsthesisHandler.CheckIfProst(self.item) then return og_ISClothingExtraAction_complete(self) end
    -- the old side is unequipped by the swap, but ONLY if this very item was being worn: converting a
    -- spare prosthesis from the inventory must not clear the state of the one on the other leg/arm
    local oldItem, wornHere = self.item, false
    pcall(function() wornHere = self.character:getWornItem(oldItem:getBodyLocation()) == oldItem end)
    local result = og_ISClothingExtraAction_complete(self)
    if not result then return result end
    if wornHere then ProsthesisHandler.SearchAndSetupProsthesis(self.character, oldItem, false) end
    local sample = instanceItem(self.extra)
    local group = sample and ProsthesisHandler.CheckIfProst(sample) and ProsthesisHandler.GetGroup(sample)
    local newItem = group and ProsthesisHandler.FindWornProsthesis(self.character, group)
    if newItem then
        ProsthesisHandler.SearchAndSetupProsthesis(self.character, ProsthesisHandler.FitToStump(self.character, newItem), true)
    end
    return result
end

local og_ISUnequipAction_complete = ISUnequipAction.complete
---@diagnostic disable-next-line: duplicate-set-field
function ISUnequipAction:complete()
    -- 3.3.12 (GitHub #9): en un servidor el objeto puede haber desaparecido entre medias (otro mod lo quitó) y el complete del
    -- juego falla con "isTwoHandWeapon of non-table: null". No hay nada que desequipar.
    if self.item == nil then return false end
    local isProst = ProsthesisHandler.SearchAndSetupProsthesis(self.character, self.item, false)
    local result = og_ISUnequipAction_complete(self)
    if isProst then
        local group = ProsthesisHandler.GetGroup(self.item)
        local highest = CachedDataHandler.GetHighestAmputatedLimbs(self.character:getUsername())
        if group and highest and highest[group] then
            triggerEvent("OnProsthesisUnequipped", self.character, highest[group])
        end
    end
    return result
end

return ProsthesisHandler
