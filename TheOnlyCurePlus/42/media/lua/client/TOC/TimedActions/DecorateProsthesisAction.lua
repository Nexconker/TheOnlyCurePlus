require "TimedActions/ISBaseTimedAction"
local Decor = require("TOC/Plus/ProsthesisDecor")
local Messages = require("TOC/Plus/Messages")
-----------------------------

-- TOC+ 3.5.0: put a sticker on a prosthesis, peel it off, sign it or wipe the signatures. On your own piece it is applied
-- here and asked to the server (which saves it); on another player's worn piece only the server applies it.

---@class TOCDecorateProsthesisAction : ISBaseTimedAction
local DecorAction = ISBaseTimedAction:derive("TOCDecorateProsthesisAction")

local TIME = { sticker = 90, peel = 90, sign = 150, wipe = 150 }

---@param character IsoPlayer
---@param item InventoryItem
---@param kind string "sticker" / "peel" / "sign" / "wipe"
---@param value string? sticker name or text of the signature
---@param sheet InventoryItem? sheet of stickers
---@param patient IsoPlayer? another player who wears the piece (only "sign")
function DecorAction:new(character, item, kind, value, sheet, patient)
    local o = ISBaseTimedAction.new(self, character)
    o.character = character
    o.item = item
    o.kind = kind
    o.value = value
    o.sheet = sheet
    o.patient = patient ~= character and patient or nil
    o.stopOnWalk = true
    o.stopOnRun = true
    o.skipTOC = true
    o.maxTime = character:isTimedActionInstant() and 1 or TIME[kind]
    return o
end

function DecorAction:isValid()
    if self.patient then
        if self.patient:isDead() or not self.patient:isEquippedClothing(self.item) or self.character:DistTo(self.patient) > 2.5 then return false end
    elseif not self.character:getInventory():containsRecursive(self.item) then return false end
    if self.kind == "sign" then return Decor.HasPen(self.character) and #Decor.GetSigns(self.item) < Decor.MAX_SIGNS end
    if self.kind == "sticker" then
        return self.sheet ~= nil and self.character:getInventory():containsRecursive(self.sheet) and self.sheet:getCurrentUsesFloat() > 0
    end
    return true
end

function DecorAction:waitToStart()
    if not self.patient then return false end
    self.character:faceThisObject(self.patient)
    return self.character:shouldBeTurning()
end

function DecorAction:start()
    self:setActionAnim("Craft")
    self.character:setMetabolicTarget(Metabolics.LightDomestic)
end

function DecorAction:update()
    self.item:setJobDelta(self:getJobDelta())
    if self.patient then self.character:faceThisObject(self.patient) end
end

function DecorAction:stop()
    self.item:setJobDelta(0.0)
    ISBaseTimedAction.stop(self)
end

function DecorAction:perform()
    self.item:setJobDelta(0.0)
    if self.patient then
        sendClientCommand("TOC_ITEMS", "SignOther", { patientNum = self.patient:getOnlineID(), itemType = self.item:getFullType(), text = self.value })
    else
        local done = Decor.Do(self.character, self.item, self.kind, self.value, Decor.SignerName(self.character))
        if done and isClient() then
            sendClientCommand("TOC_ITEMS", "Decorate", { itemId = self.item:getID(), kind = self.kind, value = self.value })
        end
        if done and self.sheet then self.sheet:UseAndSync() end
        if done and self.kind == "sign" then Messages.Say(self.character, getText("IGUI_TOC_SignedOwn"), false) end
    end
    ISInventoryPage.renderDirty = true
    ISBaseTimedAction.perform(self)
end

return DecorAction
