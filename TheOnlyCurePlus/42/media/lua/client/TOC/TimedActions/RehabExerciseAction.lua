require "TimedActions/ISBaseTimedAction"
local CommandsData = require("TOC/CommandsData")
local DataController = require("TOC/Controllers/DataController")
local PostOp = require("TOC/Plus/PostOp")
local Rehab = require("TOC/Plus/Rehab")
local RehabProgress = require("TOC/Plus/RehabProgress")
-----------------------------

-- TOC+ (3.4.0): one session of rehabilitation exercises for a stump. With the prosthesis on: weights or squats; without
-- it: massaging and moving the stump. Costs endurance and hurts a little.
---@class RehabExerciseAction : ISBaseTimedAction
local RehabExerciseAction = ISBaseTimedAction:derive("RehabExerciseAction")

RehabExerciseAction.ENDURANCE = 0.12
RehabExerciseAction.MIN_ENDURANCE = 0.35
RehabExerciseAction.PAIN = 12
RehabExerciseAction.XP = 15

---Why the session cannot start now (translation key + argument), or nil
---@param player IsoPlayer
---@param group string
---@return string? key, string? arg
function RehabExerciseAction.Blocked(player, group)
    local dcInst = DataController.GetReady(player:getUsername())
    if not dcInst then return "Tooltip_TOC_Rehab_Done" end
    local value, hasProst = dcInst:getRehab(group), dcInst:getIsProstEquippedGroup(group)
    if value >= 100 then return "Tooltip_TOC_Rehab_Done" end
    if PostOp.IsInShock(dcInst) then return "Tooltip_TOC_Rehab_Shock" end
    if not hasProst and value >= Rehab.STUMP_CAP then return "Tooltip_TOC_Rehab_NeedProst" end
    local wait = (dcInst:prost(group).rehabNext or 0) - PostOp.Now()
    if wait > 0 and wait <= Rehab.SESSION_GAP then return "Tooltip_TOC_Rehab_Wait", tostring(math.ceil(wait)) end
    if (player:getStats():get(CharacterStat.ENDURANCE) or 1) < RehabExerciseAction.MIN_ENDURANCE then return "Tooltip_TOC_Rehab_Tired" end
    if player:getVehicle() then return "Tooltip_TOC_Rehab_Vehicle" end
    return nil
end

---@param character IsoPlayer
---@param limbName string
---@param group string
---@param bodyPart BodyPart
function RehabExerciseAction:new(character, limbName, group, bodyPart)
    local o = ISBaseTimedAction.new(self, character)
    o.limbName = limbName
    o.group = group
    o.bodyPart = bodyPart
    o.stopOnWalk = true
    o.stopOnRun = true
    o.stopOnAim = true
    o.skipTOC = true
    o.maxTime = character:isTimedActionInstant() and 1 or 900
    return o
end

function RehabExerciseAction:isValid() return RehabExerciseAction.Blocked(self.character, self.group) == nil end

function RehabExerciseAction:start()
    local dcInst = DataController.GetReady(self.character:getUsername())
    if dcInst and dcInst:getIsProstEquippedGroup(self.group) then
        self:setActionAnim(string.sub(self.group, 1, 3) == "Top" and "TOC_RehabArm" or "TOC_RehabLeg")
    else
        self:setActionAnim(CharacterActionAnims.Bandage)
        self:setAnimVariable("BandageType", ISHealthPanel.getBandageType(self.bodyPart))
    end
    pcall(function() self:setOverrideHandModels(nil, nil) end)
end

function RehabExerciseAction:update()
    ISHealthPanel.setBodyPartActionForPlayer(self.character, self.bodyPart, self, getText("ContextMenu_TOC_Rehab"), {})
    self.character:setMetabolicTarget(Metabolics.FitnessHeavy or Metabolics.LightDomestic)
end

function RehabExerciseAction:stop()
    ISHealthPanel.setBodyPartActionForPlayer(self.character, self.bodyPart, nil, nil, nil)
    ISBaseTimedAction.stop(self)
end

function RehabExerciseAction:addXp(perkName)
    if self.character:getPerkLevel(Perks[perkName]) >= 10 then return end
    if isClient() then
        sendClientCommand(CommandsData.modules.TOC_RELAY, CommandsData.server.Relay.RelayAddXp, {perkName = perkName, xp = RehabExerciseAction.XP})
    else
        addXp(self.character, Perks[perkName], RehabExerciseAction.XP)
    end
end

function RehabExerciseAction:perform()
    ISHealthPanel.setBodyPartActionForPlayer(self.character, self.bodyPart, nil, nil, nil)
    local dcInst = DataController.GetReady(self.character:getUsername())
    if dcInst then
        local hasProst = dcInst:getIsProstEquippedGroup(self.group)
        RehabProgress.Set(self.character, dcInst, self.group, Rehab.Add(dcInst:getRehab(self.group), Rehab.SessionGain(), hasProst),
            PostOp.Now() + Rehab.SESSION_GAP)
        self:addXp("Side_" .. string.sub(self.group, -1))
        if hasProst then self:addXp("ProstFamiliarity") end
        local stats = self.character:getStats()
        stats:set(CharacterStat.ENDURANCE, math.max(0, (stats:get(CharacterStat.ENDURANCE) or 1) - RehabExerciseAction.ENDURANCE))
        -- an open wound hurts twice as much
        local fx = { pain = RehabExerciseAction.PAIN * (dcInst:getIsCicatrized(self.limbName) and 1 or 2) }
        if isClient() then
            sendClientCommand(CommandsData.modules.TOC_RELAY, CommandsData.server.Relay.RelayPostOpApply, {limbName = self.limbName, fx = fx})
        else
            PostOp.ApplyEffects(self.character, self.limbName, fx)
        end
    end
    ISBaseTimedAction.perform(self)
end

return RehabExerciseAction
